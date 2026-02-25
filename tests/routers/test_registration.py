from __future__ import annotations

import base64
import json
import re
from datetime import datetime
from datetime import timedelta
from datetime import timezone

import pytest
from faker import Faker
from fastapi import status
from freezegun import freeze_time
from httpx import Response

from app.services.user_repository import UserRepository
from app.settings import settings

fake = Faker()


def build_basic_auth(email: str, password: str) -> str:
    token = base64.b64encode(f"{email}:{password}".encode("utf-8")).decode("utf-8")
    return f"Basic {token}"


def extract_activation_code(email_request) -> str:
    # Extract code from email body "Your activation code is 1234"
    email_body = json.loads(email_request.content)["body"]
    match = re.search(r"\d{4}", email_body)
    if not match:
        raise ValueError("Activation code not found in email body")
    return match.group()


@pytest.mark.asyncio
async def test_register_user_flow_successful(async_client, respx_mock):
    respx_mock.post(settings.email_api_url).mock(return_value=Response(200))

    email = fake.email()
    password = fake.password(special_chars=True, digits=True, upper_case=True, lower_case=True)

    response = await async_client.post(
        "/api/users/",
        json={"email": email, "password": password},
    )

    assert response.status_code == status.HTTP_201_CREATED
    payload = response.json()
    assert payload["email"] == email
    assert payload["is_active"] is False

    activation_code = extract_activation_code(respx_mock.calls.last.request)

    response = await async_client.post(
        "/api/users/activate",
        json={"code": activation_code},
        headers={"Authorization": build_basic_auth(email, password)},
    )

    assert response.status_code == status.HTTP_200_OK
    payload = response.json()
    assert payload["message"] == "User activated successfully."


@pytest.mark.asyncio
async def test_register_user_with_existing_email(async_client, respx_mock):
    respx_mock.post(settings.email_api_url).mock(return_value=Response(200))

    email = fake.email()
    password = fake.password()

    # First registration should succeed
    response1 = await async_client.post("/api/users/", json={"email": email, "password": password})
    assert response1.status_code == status.HTTP_201_CREATED, response1.text

    # Second registration with the same email should fail
    response2 = await async_client.post("/api/users/", json={"email": email, "password": password})
    assert response2.status_code == status.HTTP_202_ACCEPTED, response2.text


@pytest.mark.asyncio
async def test_register_user_with_mailer_error(app, async_client, respx_mock):
    respx_mock.post(settings.email_api_url).mock(return_value=Response(500))

    email = fake.email()
    password = fake.password()

    response = await async_client.post("/api/users/", json={"email": email, "password": password})

    assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE

    user = await UserRepository(app.state.database.pool).get_user_by_email(email)
    assert user is None, "User should not be created if email sending fails"


@pytest.mark.asyncio
async def test_register_user_with_short_password(async_client):
    email = fake.email()
    short_password = "a" * 7  # shorter than minimum length of 8

    response = await async_client.post(
        "/api/users/",
        json={"email": email, "password": short_password},
    )

    assert response.status_code != status.HTTP_201_CREATED
    body = response.json()

    detail = body.get("detail", "")
    if isinstance(detail, list) and detail:
        detail = " ".join(str(item.get("msg", "")) for item in detail)

    assert "Password must be between 8 and 128 characters long" in str(detail)


@pytest.mark.asyncio
async def test_register_user_with_long_password(async_client):
    email = fake.email()
    long_password = "a" * 129  # longer than maximum length of 128

    response = await async_client.post(
        "/api/users/",
        json={"email": email, "password": long_password},
    )

    assert response.status_code != status.HTTP_201_CREATED
    body = response.json()

    detail = body.get("detail", "")
    if isinstance(detail, list) and detail:
        detail = " ".join(str(item.get("msg", "")) for item in detail)

    assert "Password must be between 8 and 128 characters long" in str(detail)


@pytest.mark.asyncio
async def test_register_user_with_weak_password(async_client):
    email = fake.email()
    weak_password = "password"  # does not meet complexity requirements

    response = await async_client.post(
        "/api/users/",
        json={"email": email, "password": weak_password},
    )

    assert response.status_code != status.HTTP_201_CREATED
    body = response.json()

    detail = body.get("detail", "")
    if isinstance(detail, list) and detail:
        detail = " ".join(str(item.get("msg", "")) for item in detail)

    assert (
        "Password must contain at least one lowercase letter, one uppercase letter, "
        "one digit, and one special character." in str(detail)
    )


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "invalid_email",
    [
        "notanemail",
        "missing@domain",
        "@example.com",
    ],
)
async def test_register_user_with_invalid_email(async_client, invalid_email):
    password = fake.password()

    response = await async_client.post(
        "/api/users/",
        json={"email": invalid_email, "password": password},
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT

    payload = response.json()
    assert "detail" in payload
    # Ensure there is a validation error specifically for the email field
    assert any(
        isinstance(err, dict)
        and err.get("loc", [])[-1] == "email"
        and "email" in err.get("msg", "").lower()
        for err in payload["detail"]
    )


@pytest.mark.asyncio
async def test_register_user_invalid_code(async_client, respx_mock):
    respx_mock.post(settings.email_api_url).mock(return_value=Response(200))

    email = fake.email()
    password = fake.password(special_chars=True, digits=True, upper_case=True, lower_case=True)

    response = await async_client.post(
        "/api/users/",
        json={"email": email, "password": password},
    )

    assert response.status_code == status.HTTP_201_CREATED

    response = await async_client.post(
        "/api/users/activate",
        json={"code": "wrongcode"},
        headers={"Authorization": build_basic_auth(email, password)},
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    payload = response.json()
    assert payload["detail"] == "Invalid activation code"


@pytest.mark.asyncio
async def test_register_user_expired_code(async_client, respx_mock):
    respx_mock.post(settings.email_api_url).mock(return_value=Response(200))

    email = fake.email()
    password = fake.password(special_chars=True, digits=True, upper_case=True, lower_case=True)

    base_now = datetime.now(timezone.utc)
    with freeze_time(base_now) as frozen_time:
        response = await async_client.post(
            "/api/users/",
            json={"email": email, "password": password},
        )

        assert response.status_code == status.HTTP_201_CREATED

        activation_code = extract_activation_code(respx_mock.calls.last.request)

        frozen_time.move_to(base_now + timedelta(seconds=settings.code_ttl_seconds + 1))
        response = await async_client.post(
            "/api/users/activate",
            json={"code": activation_code},
            headers={"Authorization": build_basic_auth(email, password)},
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        payload = response.json()
        assert payload["detail"] == "Activation code has expired"


@pytest.mark.asyncio
async def test_resend_activation_code_successful(app, async_client, respx_mock):
    respx_mock.post(settings.email_api_url).mock(return_value=Response(200))

    email = fake.email()
    password = fake.password(special_chars=True, digits=True, upper_case=True, lower_case=True)

    response = await async_client.post(
        "/api/users/",
        json={"email": email, "password": password},
    )

    assert response.status_code == status.HTTP_201_CREATED

    user = await UserRepository(app.state.database.pool).get_user_by_email(email)
    first_code_created_at = user.code_created_at
    first_activation_code = user.activation_code

    response = await async_client.post(
        "/api/users/resend-activation",
        headers={"Authorization": build_basic_auth(email, password)},
    )

    assert response.status_code == status.HTTP_200_OK

    user = await UserRepository(app.state.database.pool).get_user_by_email(email)
    assert user.code_created_at > first_code_created_at
    assert user.activation_code != first_activation_code

    activation_code = extract_activation_code(respx_mock.calls.last.request)
    assert activation_code == user.activation_code


@pytest.mark.asyncio
async def test_basic_auth_protection(async_client, respx_mock):
    respx_mock.post(settings.email_api_url).mock(return_value=Response(200))

    email = fake.email()
    password = fake.password(special_chars=True, digits=True, upper_case=True, lower_case=True)

    response = await async_client.post(
        "/api/users/",
        json={"email": email, "password": password},
    )
    assert response.status_code == status.HTTP_201_CREATED

    response = await async_client.post(
        "/api/users/activate",
        json={"code": "anycode"},
        headers={"Authorization": build_basic_auth(email, "wrongpassword")},
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED

    response = await async_client.post(
        "/api/users/resend-activation",
        headers={"Authorization": build_basic_auth(email, "wrongpassword")},
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
