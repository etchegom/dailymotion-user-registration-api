from __future__ import annotations

import pytest
from fastapi import status


@pytest.mark.asyncio
async def test_register_user(async_client):
    response = await async_client.post(
        "/api/users/", json={"email": "anakin@jedi.com", "password": "strongpassword"}
    )
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["email"] == "anakin@jedi.com"
