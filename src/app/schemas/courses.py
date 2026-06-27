"""Courses schemas."""
from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime


class ModuleCreate(BaseModel):
    """Create module request."""
    title: str = Field(..., min_length=1, max_length=255)
    order: int = Field(..., ge=0)


class ModuleResponse(BaseModel):
    """Module response."""
    id: UUID
    title: str
    order: int
    created_at: datetime


class CourseCreate(BaseModel):
    """Create course request."""
    title: str = Field(..., min_length=1, max_length=255)
    description: str = Field(..., min_length=1)
    price_cents: int = Field(default=0, ge=0)
    modules: list[ModuleCreate] = Field(default_factory=list)


class CourseUpdate(BaseModel):
    """Update course request."""
    title: str = Field(None, min_length=1, max_length=255)
    description: str = Field(None, min_length=1)
    price_cents: int = Field(None, ge=0)
    published: bool = None


class CourseResponse(BaseModel):
    """Course response."""
    id: UUID
    title: str
    description: str
    price_cents: int
    published: bool
    created_at: datetime
    updated_at: datetime
    instructor_id: UUID
    modules: list[ModuleResponse] = []
