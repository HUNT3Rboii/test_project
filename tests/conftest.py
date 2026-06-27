"""Pytest configuration and fixtures."""
import asyncio
import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.core.database import get_db
from app.models import Base
from httpx import AsyncClient, ASGITransport


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="function")
async def async_engine():
    """Create async SQLAlchemy engine for testing (in-memory SQLite)."""
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        echo=False,
        poolclass=StaticPool,
    )
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    yield engine
    
    await engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def async_session(async_engine):
    """Create async session for tests."""
    async_session_maker = async_sessionmaker(
        async_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
    
    async with async_session_maker() as session:
        yield session


@pytest_asyncio.fixture(scope="function")
async def test_client(async_session):
    """Create test client with dependency override."""
    async def override_get_db():
        yield async_session
    
    app.dependency_overrides[get_db] = override_get_db
    
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
    
    app.dependency_overrides.clear()


@pytest_asyncio.fixture(scope="function")
async def student_user(async_session):
    """Create a test student user."""
    from app.models import User, UserRole
    from app.core.security import get_password_hash
    
    user = User(
        email="student@example.com",
        hashed_password=get_password_hash("password123"),
        display_name="Test Student",
        role=UserRole.STUDENT,
    )
    async_session.add(user)
    await async_session.commit()
    await async_session.refresh(user)
    return user


@pytest_asyncio.fixture(scope="function")
async def instructor_user(async_session):
    """Create a test instructor user."""
    from app.models import User, UserRole
    from app.core.security import get_password_hash
    
    user = User(
        email="instructor@example.com",
        hashed_password=get_password_hash("password123"),
        display_name="Test Instructor",
        role=UserRole.INSTRUCTOR,
    )
    async_session.add(user)
    await async_session.commit()
    await async_session.refresh(user)
    return user


@pytest_asyncio.fixture(scope="function")
async def student_token(student_user):
    """Create JWT token for test student."""
    from app.core.security import create_access_token
    return create_access_token({"sub": str(student_user.id)})


@pytest_asyncio.fixture(scope="function")
async def instructor_token(instructor_user):
    """Create JWT token for test instructor."""
    from app.core.security import create_access_token
    return create_access_token({"sub": str(instructor_user.id)})


@pytest_asyncio.fixture(scope="function")
async def test_course(async_session, instructor_user):
    """Create a test course."""
    from app.models import Course
    
    course = Course(
        instructor_id=instructor_user.id,
        title="Python Basics",
        description="Learn Python programming",
        price_cents=9999,
        published=True,
    )
    async_session.add(course)
    await async_session.commit()
    await async_session.refresh(course)
    return course


@pytest_asyncio.fixture(scope="function")
async def test_enrollment(async_session, student_user, test_course):
    """Create a test enrollment."""
    from app.models import Enrollment
    
    enrollment = Enrollment(
        student_id=student_user.id,
        course_id=test_course.id,
        progress=0,
    )
    async_session.add(enrollment)
    await async_session.commit()
    await async_session.refresh(enrollment)
    return enrollment
