"""Courses router."""
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_instructor, get_current_user
from app.models import User, Course, Module
from app.schemas.courses import CourseCreate, CourseUpdate, CourseResponse
from app.schemas.envelope import APIResponse
from app.services.courses_service import (
    create_course,
    get_course,
    update_course,
    delete_course,
)

router = APIRouter(prefix="/api/v1/courses", tags=["courses"])


def _course_to_response(course: Course) -> CourseResponse:
    """Convert Course model to CourseResponse."""
    return CourseResponse(
        id=course.id,
        title=course.title,
        description=course.description,
        price_cents=course.price_cents,
        published=course.published,
        created_at=course.created_at,
        updated_at=course.updated_at,
        instructor_id=course.instructor_id,
        modules=[
            {
                "id": m.id,
                "title": m.title,
                "order": m.order,
                "created_at": m.created_at,
            }
            for m in sorted(course.modules, key=lambda x: x.order)
        ],
    )


@router.post("", status_code=201)
async def create_course_endpoint(
    request: CourseCreate,
    instructor: User = Depends(get_current_instructor),
    session: AsyncSession = Depends(get_db),
) -> APIResponse[CourseResponse]:
    """Create a new course (instructor only)."""
    course = await create_course(
        instructor=instructor,
        title=request.title,
        description=request.description,
        price_cents=request.price_cents,
        modules=[m.model_dump() for m in request.modules],
        session=session,
    )
    
    await session.commit()
    # Reload course with modules eagerly loaded to avoid lazy-loading in response
    result = await session.execute(
        select(Course).options(selectinload(Course.modules)).where(Course.id == course.id)
    )
    course = result.scalars().first()

    return APIResponse(
        data=_course_to_response(course),
        meta={"path": "/api/v1/courses", "status": 201},
    )


@router.get("")
async def list_courses(
    instructor: User = Depends(get_current_instructor),
    session: AsyncSession = Depends(get_db),
) -> APIResponse[list[CourseResponse]]:
    """List courses owned by current instructor."""
    result = await session.execute(
        select(Course).options(selectinload(Course.modules)).where(Course.instructor_id == instructor.id)
    )
    courses = result.scalars().all()
    
    return APIResponse(
        data=[_course_to_response(c) for c in courses],
        meta={"path": "/api/v1/courses", "status": 200},
    )


@router.get("/{course_id}")
async def get_course_endpoint(
    course_id: UUID,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
) -> APIResponse[CourseResponse]:
    """Get a course by ID."""
    course = await get_course(course_id, session, current_user)
    
    return APIResponse(
        data=_course_to_response(course),
        meta={"path": f"/api/v1/courses/{course_id}", "status": 200},
    )


@router.put("/{course_id}")
async def update_course_endpoint(
    course_id: UUID,
    request: CourseUpdate,
    instructor: User = Depends(get_current_instructor),
    session: AsyncSession = Depends(get_db),
) -> APIResponse[CourseResponse]:
    """Update a course (owner only)."""
    result = await session.execute(
        select(Course).options(selectinload(Course.modules)).where(Course.id == course_id)
    )
    course = result.scalars().first()

    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found",
        )
    
    if course.instructor_id != instructor.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only course owner can update",
        )
    
    course = await update_course(
        course,
        title=request.title,
        description=request.description,
        price_cents=request.price_cents,
        published=request.published,
    )
    
    await session.commit()
    # Reload course with modules eagerly loaded to avoid lazy-loading in response
    result = await session.execute(
        select(Course).options(selectinload(Course.modules)).where(Course.id == course_id)
    )
    course = result.scalars().first()

    return APIResponse(
        data=_course_to_response(course),
        meta={"path": f"/api/v1/courses/{course_id}", "status": 200},
    )


@router.delete("/{course_id}", status_code=204)
async def delete_course_endpoint(
    course_id: UUID,
    instructor: User = Depends(get_current_instructor),
    session: AsyncSession = Depends(get_db),
) -> None:
    """Delete a course (owner only)."""
    result = await session.execute(
        select(Course).options(selectinload(Course.modules)).where(Course.id == course_id)
    )
    course = result.scalars().first()

    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found",
        )
    
    if course.instructor_id != instructor.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only course owner can delete",
        )
    
    await delete_course(course, session)
    await session.commit()
