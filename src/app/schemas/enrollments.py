"""Enrollments schemas."""
from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime
from typing import Optional


class EnrollmentCreate(BaseModel):
    """Create enrollment request."""
    course_id: UUID


class EnrollmentUpdate(BaseModel):
    """Update enrollment request."""
    progress: int = Field(..., ge=0, le=100)


class EnrollmentResponse(BaseModel):
    """Enrollment response."""
    id: UUID
    student_id: UUID
    course_id: UUID
    progress: int
    completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
