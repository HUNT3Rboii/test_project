"""Enrollments router."""
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_student
from app.models import User, Enrollment
from app.schemas.enrollments import EnrollmentCreate, EnrollmentUpdate, EnrollmentResponse
from app.schemas.envelope import APIResponse
from app.services.enrollments_service import (
    create_enrollment,
    update_enrollment_progress,
)

router = APIRouter(prefix="/api/v1/enrollments", tags=["enrollments"])


def _enrollment_to_response(enrollment: Enrollment) -> EnrollmentResponse:
    """Convert Enrollment model to EnrollmentResponse."""
    return EnrollmentResponse(
        id=enrollment.id,
        student_id=enrollment.student_id,
        course_id=enrollment.course_id,
        progress=enrollment.progress,
        completed_at=enrollment.completed_at,
        created_at=enrollment.created_at,
        updated_at=enrollment.updated_at,
    )


@router.post("", status_code=201)
async def create_enrollment_endpoint(
    request: EnrollmentCreate,
    student: User = Depends(get_current_student),
    session: AsyncSession = Depends(get_db),
) -> APIResponse[EnrollmentResponse]:
    """Create a new enrollment (student only)."""
    enrollment = await create_enrollment(student, request.course_id, session)
    
    await session.commit()
    await session.refresh(enrollment)
    
    return APIResponse(
        data=_enrollment_to_response(enrollment),
        meta={"path": "/api/v1/enrollments", "status": 201},
    )


@router.get("")
async def list_enrollments(
    student: User = Depends(get_current_student),
    session: AsyncSession = Depends(get_db),
) -> APIResponse[list[EnrollmentResponse]]:
    """List enrollments for current student."""
    result = await session.execute(
        select(Enrollment).where(Enrollment.student_id == student.id)
    )
    enrollments = result.scalars().all()
    
    return APIResponse(
        data=[_enrollment_to_response(e) for e in enrollments],
        meta={"path": "/api/v1/enrollments", "status": 200},
    )


@router.get("/{enrollment_id}")
async def get_enrollment(
    enrollment_id: UUID,
    student: User = Depends(get_current_student),
    session: AsyncSession = Depends(get_db),
) -> APIResponse[EnrollmentResponse]:
    """Get an enrollment by ID (student owner only)."""
    result = await session.execute(
        select(Enrollment).where(Enrollment.id == enrollment_id)
    )
    enrollment = result.scalars().first()
    
    if not enrollment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Enrollment not found",
        )
    
    if enrollment.student_id != student.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only student owner can view enrollment",
        )
    
    return APIResponse(
        data=_enrollment_to_response(enrollment),
        meta={"path": f"/api/v1/enrollments/{enrollment_id}", "status": 200},
    )


@router.put("/{enrollment_id}")
async def update_enrollment(
    enrollment_id: UUID,
    request: EnrollmentUpdate,
    student: User = Depends(get_current_student),
    session: AsyncSession = Depends(get_db),
) -> APIResponse[EnrollmentResponse]:
    """Update enrollment progress (student owner only)."""
    result = await session.execute(
        select(Enrollment).where(Enrollment.id == enrollment_id)
    )
    enrollment = result.scalars().first()
    
    if not enrollment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Enrollment not found",
        )
    
    if enrollment.student_id != student.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only student owner can update enrollment",
        )
    
    enrollment = await update_enrollment_progress(
        enrollment, request.progress, session
    )
    
    await session.commit()
    await session.refresh(enrollment)
    
    return APIResponse(
        data=_enrollment_to_response(enrollment),
        meta={"path": f"/api/v1/enrollments/{enrollment_id}", "status": 200},
    )
