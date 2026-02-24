from __future__ import annotations

import pytest
from faker import Faker
from fastapi import status

fake = Faker()


@pytest.mark.asyncio
async def test_register_user(async_client):
    email = fake.email()
    password = fake.password()

    response = await async_client.post("/api/users/", json={"email": email, "password": password})
    assert response.status_code == status.HTTP_201_CREATED

    payload = response.json()
    assert payload["email"] == email
    assert payload["is_active"] is False


@pytest.mark.asyncio
async def test_register_user_with_existing_email(async_client):
    email = fake.email()
    password = fake.password()

    # First registration should succeed
    response1 = await async_client.post("/api/users/", json={"email": email, "password": password})
    assert response1.status_code == status.HTTP_201_CREATED

    # Second registration with the same email should fail
    response2 = await async_client.post("/api/users/", json={"email": email, "password": password})
    assert response2.status_code == status.HTTP_409_CONFLICT
    assert response2.json()["detail"] == "User already exists"
