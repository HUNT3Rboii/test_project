"""Request/response schemas for the API."""
from pydantic import BaseModel, EmailStr, Field
from uuid import UUID
from datetime import datetime
from typing import TypeVar, Generic, Any

T = TypeVar("T")


class APIResponse(BaseModel, Generic[T]):
    """Standard response envelope for all API endpoints."""
    data: T = None
    meta: dict[str, Any] = Field(default_factory=dict)
    errors: list[dict[str, Any]] = Field(default_factory=list)


class ErrorDetail(BaseModel):
    """Error detail in response."""
    code: str
    message: str
    field: str = None
    business_rule: str = None
