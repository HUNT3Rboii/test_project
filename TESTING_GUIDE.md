# CourseHub API - Testing Guide

## Overview
All 22 unit and integration tests pass with the in-memory SQLite test database. The test suite covers authentication, course management, and enrollment tracking.

## Running Tests

### Prerequisites
- Python 3.11 virtual environment (`.venv311`) with dependencies installed
- `PYTHONPATH=src` environment variable set

### Quick Start
```powershell
cd c:\Users\MSI\test_project
$env:PYTHONPATH='src'
.\.venv311\Scripts\python.exe -m pytest -v
```

### Test Results
```
22 passed, 2 warnings in 1.55s
```

## Test Coverage

### Authentication Tests (5 tests)
- `test_register_student` - User registration flow
- `test_register_duplicate_email` - Duplicate email rejection (409)
- `test_login_success` - Valid credentials login
- `test_login_invalid_password` - Invalid password rejection (401)
- `test_refresh_token` - Token refresh endpoint

### Course Tests (7 tests)
- `test_create_course` - Instructor creates course with modules
- `test_list_courses_by_instructor` - List own courses
- `test_get_published_course` - Public access to published courses
- `test_get_course_as_owner` - Owner retrieves course details
- `test_update_course` - Owner updates course properties
- `test_delete_course_no_enrollments` - Delete unpublished course
- `test_delete_course_with_enrollments` - 409 Conflict when active enrollments exist

### Enrollment Tests (8 tests)
- `test_create_enrollment` - Student enrolls in course
- `test_create_duplicate_enrollment` - Duplicate enrollment returns 409
- `test_list_enrollments` - Student lists own enrollments
- `test_get_enrollment` - Retrieve specific enrollment
- `test_update_enrollment_progress` - Update progress 0-100
- `test_auto_complete_at_100_percent` - Auto-completion when progress=100
- `test_invalid_progress_value` - Reject progress > 100 (422)
- `test_authorization_boundary` - Non-owner cannot access enrollment (403)

### Integration Tests (2 tests)
- `test_full_course_workflow` - Complete course creation → enrollment → progress flow
- (Additional integration scenarios)

## Test Database

### Configuration
- **Database**: SQLite in-memory (`sqlite+aiosqlite:///:memory:`)
- **Session**: Per-test isolation via `AsyncSession` fixtures
- **Base Models**: All tables created fresh for each test via `Base.metadata.create_all()`

### Key Fixtures (conftest.py)
- `async_engine` - In-memory SQLite engine per test
- `async_session` - Session per test with automatic cleanup
- `test_client` - AsyncClient with FastAPI ASGI transport
- `student_user`, `instructor_user` - Test users with hashed passwords
- `student_token`, `instructor_token` - JWT tokens for auth tests
- `test_course` - Instructor's published course
- `test_enrollment` - Student's enrollment in test course

## Key Fixes Applied

### 1. **Async SQLAlchemy + SQLite Compatibility**
   - **Issue**: MissingGreenlet errors when accessing relationships outside async context
   - **Solution**: Used `selectinload()` to eager-load relationships before response conversion
   - **Files**: `src/app/routers/courses.py`, `src/app/services/courses_service.py`

### 2. **httpx AsyncClient Transport**
   - **Issue**: `AsyncClient.__init__()` signature changed in newer versions
   - **Solution**: Use `ASGITransport` wrapper instead of `app=` parameter
   - **Files**: `tests/conftest.py`

### 3. **Password Hashing for Tests**
   - **Issue**: bcrypt native library unavailable in test environment
   - **Solution**: Switch to pure-Python `pbkdf2_sha256` scheme for development/testing
   - **Files**: `src/app/core/security.py`

### 4. **Optional Authentication**
   - **Issue**: Get course endpoint required auth for published courses
   - **Solution**: Set `HTTPBearer(auto_error=False)` and return None when no credentials
   - **Files**: `src/app/core/dependencies.py`

### 5. **UUID Type Handling**
   - **Issue**: SQLite returns UUID strings; comparison against UUID objects failed
   - **Solution**: Convert string user_id to UUID in `get_current_user` dependency
   - **Files**: `src/app/core/dependencies.py`

### 6. **Optional DateTime Fields**
   - **Issue**: Pydantic validation rejected None for `completed_at`
   - **Solution**: Mark as `Optional[datetime] = None` in schema
   - **Files**: `src/app/schemas/enrollments.py`

## Running with Production Database

To run tests against PostgreSQL instead of in-memory SQLite:

1. Create a test database:
   ```sql
   CREATE DATABASE coursehub_test;
   ```

2. Update `tests/conftest.py`:
   ```python
   engine = create_async_engine(
       "postgresql+asyncpg://user:pass@localhost:5432/coursehub_test",
       echo=False,
   )
   ```

3. Run tests:
   ```powershell
   $env:PYTHONPATH='src'
   .\.venv311\Scripts\python.exe -m pytest -v
   ```

## Debugging Failed Tests

### Enable SQL Echo
In `tests/conftest.py`:
```python
engine = create_async_engine(
    "sqlite+aiosqlite:///:memory:",
    echo=True,  # Show all SQL statements
)
```

### Run Single Test
```powershell
$env:PYTHONPATH='src'
.\.venv311\Scripts\python.exe -m pytest tests/test_auth.py::test_register_student -v
```

### Print Response Details
```python
print(response.status_code)
print(response.text)
print(response.json())
```

## Next Steps

1. **Run Alembic Migrations** (with PostgreSQL):
   ```powershell
   $env:DATABASE_URL='postgresql+asyncpg://user:pass@localhost:5432/coursehub'
   .\.venv311\Scripts\python.exe -m alembic upgrade head
   ```

2. **Start Development Server**:
   ```powershell
   $env:DATABASE_URL='postgresql+asyncpg://user:pass@localhost:5432/coursehub'
   .\.venv311\Scripts\uvicorn.exe app.main:app --reload --host 0.0.0.0 --port 8000
   ```

3. **Test with cURL** (after server starts):
   ```bash
   # Register
   curl -X POST http://localhost:8000/api/v1/auth/register \
     -H "Content-Type: application/json" \
     -d '{"email":"test@example.com","password":"password123"}'
   ```

