"""Enrollments endpoint tests."""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_enrollment(
    test_client: AsyncClient,
    student_token: str,
    test_course,
):
    """Test creating enrollment."""
    response = await test_client.post(
        "/api/v1/enrollments",
        json={"course_id": str(test_course.id)},
        headers={"Authorization": f"Bearer {student_token}"},
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["data"]["progress"] == 0


@pytest.mark.asyncio
async def test_create_duplicate_enrollment(
    test_client: AsyncClient,
    student_token: str,
    test_enrollment,
):
    """Test creating duplicate enrollment returns 409."""
    response = await test_client.post(
        "/api/v1/enrollments",
        json={"course_id": str(test_enrollment.course_id)},
        headers={"Authorization": f"Bearer {student_token}"},
    )
    
    assert response.status_code == 409


@pytest.mark.asyncio
async def test_list_enrollments(
    test_client: AsyncClient,
    student_token: str,
    test_enrollment,
):
    """Test listing student's enrollments."""
    response = await test_client.get(
        "/api/v1/enrollments",
        headers={"Authorization": f"Bearer {student_token}"},
    )
    
    assert response.status_code == 200
    data = response.json()
    assert len(data["data"]) >= 1


@pytest.mark.asyncio
async def test_get_enrollment(
    test_client: AsyncClient,
    student_token: str,
    test_enrollment,
):
    """Test getting enrollment details."""
    response = await test_client.get(
        f"/api/v1/enrollments/{test_enrollment.id}",
        headers={"Authorization": f"Bearer {student_token}"},
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["data"]["id"] == str(test_enrollment.id)


@pytest.mark.asyncio
async def test_update_enrollment_progress(
    test_client: AsyncClient,
    student_token: str,
    test_enrollment,
):
    """Test updating enrollment progress."""
    response = await test_client.put(
        f"/api/v1/enrollments/{test_enrollment.id}",
        json={"progress": 50},
        headers={"Authorization": f"Bearer {student_token}"},
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["data"]["progress"] == 50


@pytest.mark.asyncio
async def test_auto_complete_at_100_percent(
    test_client: AsyncClient,
    student_token: str,
    test_enrollment,
):
    """Test auto-completion when progress reaches 100%."""
    response = await test_client.put(
        f"/api/v1/enrollments/{test_enrollment.id}",
        json={"progress": 100},
        headers={"Authorization": f"Bearer {student_token}"},
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["data"]["progress"] == 100
    assert data["data"]["completed_at"] is not None


@pytest.mark.asyncio
async def test_invalid_progress_value(
    test_client: AsyncClient,
    student_token: str,
    test_enrollment,
):
    """Test invalid progress value (>100)."""
    response = await test_client.put(
        f"/api/v1/enrollments/{test_enrollment.id}",
        json={"progress": 150},
        headers={"Authorization": f"Bearer {student_token}"},
    )
    
    # Pydantic validation errors return 422 (Unprocessable Entity)
    assert response.status_code == 422
