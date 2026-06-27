"""Courses endpoint tests."""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_course(
    test_client: AsyncClient,
    instructor_token: str,
):
    """Test course creation by instructor."""
    response = await test_client.post(
        "/api/v1/courses",
        json={
            "title": "Advanced Python",
            "description": "Advanced Python concepts",
            "price_cents": 19999,
            "modules": [
                {"title": "Module 1", "order": 0},
                {"title": "Module 2", "order": 1},
            ],
        },
        headers={"Authorization": f"Bearer {instructor_token}"},
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["data"]["title"] == "Advanced Python"
    assert len(data["data"]["modules"]) == 2


@pytest.mark.asyncio
async def test_list_courses_by_instructor(
    test_client: AsyncClient,
    instructor_token: str,
    test_course,
):
    """Test listing courses by instructor."""
    response = await test_client.get(
        "/api/v1/courses",
        headers={"Authorization": f"Bearer {instructor_token}"},
    )
    
    assert response.status_code == 200
    data = response.json()
    assert len(data["data"]) >= 1


@pytest.mark.asyncio
async def test_get_published_course(
    test_client: AsyncClient,
    test_course,
):
    """Test getting a published course without auth."""
    response = await test_client.get(f"/api/v1/courses/{test_course.id}")
    
    # Published courses can be accessed without auth
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_get_course_as_owner(
    test_client: AsyncClient,
    instructor_token: str,
    test_course,
):
    """Test getting own course as owner."""
    response = await test_client.get(
        f"/api/v1/courses/{test_course.id}",
        headers={"Authorization": f"Bearer {instructor_token}"},
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["data"]["id"] == str(test_course.id)


@pytest.mark.asyncio
async def test_update_course(
    test_client: AsyncClient,
    instructor_token: str,
    test_course,
):
    """Test updating course."""
    response = await test_client.put(
        f"/api/v1/courses/{test_course.id}",
        json={
            "title": "Updated Python Basics",
            "published": False,
        },
        headers={"Authorization": f"Bearer {instructor_token}"},
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["data"]["title"] == "Updated Python Basics"


@pytest.mark.asyncio
async def test_delete_course_no_enrollments(
    test_client: AsyncClient,
    instructor_token: str,
    test_course,
):
    """Test deleting course with no enrollments."""
    # First, unpublish it to allow deletion
    await test_client.put(
        f"/api/v1/courses/{test_course.id}",
        json={"published": False},
        headers={"Authorization": f"Bearer {instructor_token}"},
    )
    
    response = await test_client.delete(
        f"/api/v1/courses/{test_course.id}",
        headers={"Authorization": f"Bearer {instructor_token}"},
    )
    
    assert response.status_code == 204


@pytest.mark.asyncio
async def test_delete_course_with_enrollments(
    test_client: AsyncClient,
    instructor_token: str,
    test_course,
    test_enrollment,
):
    """Test deleting course with active enrollments (409 Conflict)."""
    response = await test_client.delete(
        f"/api/v1/courses/{test_course.id}",
        headers={"Authorization": f"Bearer {instructor_token}"},
    )
    
    assert response.status_code == 409
    data = response.json()
    assert "ACTIVE_ENROLLMENT_CONSTRAINT" in str(data) or "enrollments" in data["errors"][0]["message"].lower()
