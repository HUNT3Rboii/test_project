"""Authentication endpoint tests."""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_register_student(test_client: AsyncClient):
    """Test student registration."""
    response = await test_client.post(
        "/api/v1/auth/register",
        json={
            "email": "newstudent@example.com",
            "password": "securepass123",
            "display_name": "New Student",
        },
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["data"]["user"]["email"] == "newstudent@example.com"
    assert data["data"]["tokens"]["access_token"]
    assert data["data"]["tokens"]["refresh_token"]


@pytest.mark.asyncio
async def test_register_duplicate_email(test_client: AsyncClient, student_user):
    """Test registration with duplicate email."""
    response = await test_client.post(
        "/api/v1/auth/register",
        json={
            "email": "student@example.com",
            "password": "securepass123",
            "display_name": "Another Student",
        },
    )
    
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_login_success(test_client: AsyncClient, student_user):
    """Test successful login."""
    response = await test_client.post(
        "/api/v1/auth/login",
        json={
            "email": "student@example.com",
            "password": "password123",
        },
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["data"]["user"]["email"] == "student@example.com"
    assert data["data"]["tokens"]["access_token"]


@pytest.mark.asyncio
async def test_login_invalid_password(test_client: AsyncClient, student_user):
    """Test login with invalid password."""
    response = await test_client.post(
        "/api/v1/auth/login",
        json={
            "email": "student@example.com",
            "password": "wrongpassword",
        },
    )
    
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_refresh_token(test_client: AsyncClient, student_user):
    """Test token refresh."""
    from app.core.security import create_refresh_token
    
    refresh_token = create_refresh_token({"sub": str(student_user.id)})
    
    response = await test_client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": refresh_token},
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["data"]["access_token"]
