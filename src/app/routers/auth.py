"""Authentication router."""
from datetime import datetime, timedelta
from uuid import UUID
from fastapi import BackgroundTasks as BGTasks

from fastapi import APIRouter, HTTPException, status, Depends, BackgroundTasks
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import (
    get_password_hash,
    verify_password,
    create_access_token,
    create_refresh_token,
    verify_token,
)
from app.models import User, UserRole
from app.schemas.auth import (
    UserRegister,
    UserLogin,
    TokenResponse,
    UserResponse,
    RefreshTokenRequest,
)
from app.services.email_service import send_welcome_email
from app.schemas.envelope import APIResponse
from app.core.config import settings

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


def _user_to_response(user: User) -> UserResponse:
    """Convert User model to UserResponse."""
    return UserResponse(
        id=user.id,
        email=user.email,
        display_name=user.display_name,
        role=user.role,
        created_at=user.created_at,
    )


@router.post("/register", status_code=201)
async def register(
    request: UserRegister,
    session: AsyncSession = Depends(get_db),
    background_tasks: BackgroundTasks = BackgroundTasks(),
) -> APIResponse[dict]:
    """Register a new student."""
    # Check if email already exists
    result = await session.execute(
        select(User).where(User.email == request.email)
    )
    existing_user = result.scalars().first()
    
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )
    
    # Create new user
    hashed_password = get_password_hash(request.password)
    user = User(
        email=request.email,
        hashed_password=hashed_password,
        display_name=request.display_name,
        role=UserRole.STUDENT,
    )
    
    session.add(user)
    await session.commit()
    await session.refresh(user)
    
    # Generate tokens
    access_token = create_access_token({"sub": str(user.id)})
    refresh_token = create_refresh_token({"sub": str(user.id)})
    
    # Queue welcome email (Phase 3)
    background_tasks.add_task(send_welcome_email, user.email, user.display_name)
    
    return APIResponse(
        data={
            "user": _user_to_response(user).model_dump(),
            "tokens": {
                "access_token": access_token,
                "refresh_token": refresh_token,
                "token_type": "bearer",
                "expires_in": settings.access_token_expire_minutes * 60,
            },
        },
        meta={"path": "/api/v1/auth/register", "status": 201},
    )


@router.post("/login")
async def login(
    request: UserLogin,
    session: AsyncSession = Depends(get_db),
) -> APIResponse[dict]:
    """Login with email and password."""
    # Find user by email
    result = await session.execute(
        select(User).where(User.email == request.email)
    )
    user = result.scalars().first()
    
    if not user or not verify_password(request.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    
    # Generate tokens
    access_token = create_access_token({"sub": str(user.id)})
    refresh_token = create_refresh_token({"sub": str(user.id)})
    
    return APIResponse(
        data={
            "user": _user_to_response(user).model_dump(),
            "tokens": {
                "access_token": access_token,
                "refresh_token": refresh_token,
                "token_type": "bearer",
                "expires_in": settings.access_token_expire_minutes * 60,
            },
        },
        meta={"path": "/api/v1/auth/login", "status": 200},
    )


@router.post("/refresh")
async def refresh(
    request: RefreshTokenRequest,
    session: AsyncSession = Depends(get_db),
) -> APIResponse[dict]:
    """Refresh access token using refresh token."""
    try:
        payload = verify_token(request.refresh_token, token_type="refresh")
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
        )
    
    user_id = payload.get("sub")
    
    # Generate new access token
    access_token = create_access_token({"sub": user_id})
    
    return APIResponse(
        data={
            "access_token": access_token,
            "token_type": "bearer",
            "expires_in": settings.access_token_expire_minutes * 60,
        },
        meta={"path": "/api/v1/auth/refresh", "status": 200},
    )
