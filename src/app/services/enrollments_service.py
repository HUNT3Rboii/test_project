"""Enrollments service."""
from uuid import UUID
from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from app.models import Enrollment, Course, User


async def create_enrollment(
    student: User,
    course_id: UUID,
    session: AsyncSession,
) -> Enrollment:
    """Create a new enrollment."""
    # Check if course exists and is published
    result = await session.execute(
        select(Course).where(Course.id == course_id)
    )
    course = result.scalars().first()
    
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found",
        )
    
    if not course.published:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot enroll in unpublished course",
        )
    
    # Check if already enrolled
    result = await session.execute(
        select(Enrollment).where(
            Enrollment.student_id == student.id,
            Enrollment.course_id == course_id,
        )
    )
    existing = result.scalars().first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Already enrolled in this course",
        )
    
    enrollment = Enrollment(
        student_id=student.id,
        course_id=course_id,
        progress=0,
    )
    
    session.add(enrollment)
    await session.flush()
    return enrollment


async def update_enrollment_progress(
    enrollment: Enrollment,
    progress: int,
    session: AsyncSession,
) -> Enrollment:
    """Update enrollment progress."""
    if progress < 0 or progress > 100:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Progress must be between 0 and 100",
        )
    
    enrollment.progress = progress
    
    # Auto-complete at 100%
    if progress == 100 and not enrollment.completed_at:
        enrollment.completed_at = datetime.utcnow()
    
    return enrollment
