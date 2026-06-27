"""Courses service."""
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from app.models import Course, Module, User, Enrollment


async def create_course(
    instructor: User,
    title: str,
    description: str,
    price_cents: int,
    modules: list[dict],
    session: AsyncSession,
) -> Course:
    """Create a new course."""
    course = Course(
        instructor_id=instructor.id,
        title=title,
        description=description,
        price_cents=price_cents,
    )
    
    # Add modules
    for idx, module_data in enumerate(modules):
        module = Module(
            title=module_data["title"],
            order=module_data.get("order", idx),
        )
        course.modules.append(module)
    
    session.add(course)
    await session.flush()
    return course


async def get_course(
    course_id: UUID,
    session: AsyncSession,
    current_user: User = None,
) -> Course:
    """Get a course by ID."""
    result = await session.execute(
        select(Course).options(selectinload(Course.modules)).where(Course.id == course_id)
    )
    course = result.scalars().first()
    
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found",
        )
    
    # Check access: published or own course
    if not course.published and (not current_user or course.instructor_id != current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Course not accessible",
        )
    
    return course


async def update_course(
    course: Course,
    title: str = None,
    description: str = None,
    price_cents: int = None,
    published: bool = None,
) -> Course:
    """Update a course."""
    if title is not None:
        course.title = title
    if description is not None:
        course.description = description
    if price_cents is not None:
        course.price_cents = price_cents
    if published is not None:
        course.published = published
    return course


async def delete_course(
    course: Course,
    session: AsyncSession,
) -> None:
    """Delete a course."""
    # Check for active enrollments (business rule: ACTIVE_ENROLLMENT_CONSTRAINT)
    result = await session.execute(
        select(Enrollment).where(Enrollment.course_id == course.id)
    )
    enrollments = result.scalars().all()
    
    if enrollments:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete course with active enrollments",
            headers={"X-Business-Rule": "ACTIVE_ENROLLMENT_CONSTRAINT"},
        )
    
    await session.delete(course)
