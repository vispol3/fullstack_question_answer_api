import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_register(client: AsyncClient):
    response = await client.post("/auth/register", 
                                 json={"username": "newuser", "password": "newpassword", "bio": "This is test bio"},) 
    assert response.status_code==201
    result = response.json()
    assert result["username"]=="newuser"
    assert result["bio"]=="This is test bio"
    assert "password" not in result

@pytest.mark.asyncio
async def test_register_duplicate_username(client: AsyncClient, test_user):
    response = await client.post("/auth/register",
                                 json={"username": "testuser", "password": "testpassword"})
    assert response.status_code==400
    assert response.json()["detail"] == "User already exists"

@pytest.mark.asyncio
async def test_login_success(client: AsyncClient, test_user):
    response = await client.post("/auth/login", data={"username": "testuser", "password": "testpassword123"})

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert "refresh_token" in response.json()
    assert response.json()["token_type"] == "bearer"

@pytest.mark.asyncio
async def test_login_wrong_password(client: AsyncClient, test_user):
    response=await client.post("/auth/login", data={"username": "testuser", "password": "wrongpassword"})

    assert response.status_code == 401
    assert response.json()["detail"] == "Wrong password"