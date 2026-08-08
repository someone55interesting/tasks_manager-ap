 # ФАЙЛ: ./tests/test_auth.py
import pytest
from httpx import AsyncClient

async def test_register_user_success(client: AsyncClient):
    response = await client.post(
        "/api/v1/auth/register",
        json={"username": "newuser", "password": "password123"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "newuser"
    assert "id" in data
    assert "hashed_password" not in data

async def test_register_duplicate_user(client: AsyncClient):
    user_data = {"username": "uniqueuser", "password": "password123"}
    await client.post("/api/v1/auth/register", json=user_data)
    response = await client.post("/api/v1/auth/register", json=user_data)
    assert response.status_code == 400
    assert response.json()["detail"] == "Username already taken"

async def test_login_success(client: AsyncClient):
    user_data = {"username": "loginuser", "password": "password123"}
    await client.post("/api/v1/auth/register", json=user_data)
    response = await client.post("/api/v1/auth/login", data=user_data)
    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"
