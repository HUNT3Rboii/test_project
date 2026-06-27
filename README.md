# CourseHub API

REST API for an online learning platform built with FastAPI, PostgreSQL, and SQLAlchemy.

## Quick Start

### Prerequisites
- Python 3.12+
- PostgreSQL 16+
- pip

### Installation

1. **Clone the repository**
   ```bash
   git clone <repo-url>
   cd coursehub-api
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -e ".[dev]"
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your PostgreSQL credentials
   ```

5. **Run migrations**
   ```bash
   alembic upgrade head
   ```

6. **Start development server**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

### Testing

Run all tests:
```bash
pytest -v
```

Run with coverage:
```bash
pytest --cov=app --cov-report=html
```

## API Documentation

Once the server is running, visit:
- **API docs**: http://localhost:8000/docs
- **Health check**: http://localhost:8000/health

## Architecture

### Tech Stack
- **Framework**: FastAPI 0.104+
- **Database**: PostgreSQL 16 + SQLAlchemy 2.0 (async)
- **Migrations**: Alembic
- **Authentication**: JWT (python-jose)
- **Password Hashing**: bcrypt
- **Email**: Resend SDK
- **Testing**: pytest + pytest-asyncio + httpx

### Project Structure
```
src/app/
├── core/
│   ├── config.py       # Environment configuration
│   ├── database.py     # Async session factory
│   ├── security.py     # JWT & password utilities
│   └── dependencies.py # FastAPI dependencies
├── models.py           # SQLAlchemy ORM models
├── schemas/            # Pydantic request/response models
│   ├── envelope.py     # API response envelope
│   ├── auth.py
│   ├── courses.py
│   └── enrollments.py
├── routers/            # API endpoint routers
│   ├── auth.py
│   ├── courses.py
│   └── enrollments.py
├── services/           # Business logic
│   ├── email_service.py
│   ├── courses_service.py
│   └── enrollments_service.py
└── main.py             # FastAPI app initialization

alembic/               # Database migrations
tests/                 # Test suite
```

### API Endpoints

#### Authentication
- `POST /api/v1/auth/register` - Register new student
- `POST /api/v1/auth/login` - Login
- `POST /api/v1/auth/refresh` - Refresh access token

#### Courses
- `POST /api/v1/courses` - Create course (instructor)
- `GET /api/v1/courses` - List own courses (instructor)
- `GET /api/v1/courses/{id}` - Get course details
- `PUT /api/v1/courses/{id}` - Update course (owner)
- `DELETE /api/v1/courses/{id}` - Delete course (owner)

#### Enrollments
- `POST /api/v1/enrollments` - Enroll in course (student)
- `GET /api/v1/enrollments` - List own enrollments (student)
- `GET /api/v1/enrollments/{id}` - Get enrollment details (owner)
- `PUT /api/v1/enrollments/{id}` - Update progress (owner)

## Business Rules

### ACTIVE_ENROLLMENT_CONSTRAINT
Courses with active enrollments cannot be deleted. Returns 409 Conflict.

### Auto-completion
Enrollments automatically mark as completed when progress reaches 100%.

## Database Schema

### Users
- `id` (UUID): Primary key
- `email` (String, unique): User email
- `hashed_password` (String): Bcrypt hash
- `display_name` (String): Display name
- `role` (Enum): "student" or "instructor"
- `created_at` (DateTime): Account creation timestamp

### Courses
- `id` (UUID): Primary key
- `instructor_id` (UUID, FK): Instructor
- `title` (String): Course title
- `description` (String): Course description
- `price_cents` (Integer): Price in cents
- `published` (Boolean): Publication status
- `created_at` (DateTime): Creation timestamp
- `updated_at` (DateTime): Last update timestamp

### Modules
- `id` (UUID): Primary key
- `course_id` (UUID, FK): Parent course
- `title` (String): Module title
- `order` (Integer): Sequence order
- `created_at` (DateTime): Creation timestamp
- **Constraint**: Unique (course_id, order)

### Enrollments
- `id` (UUID): Primary key
- `student_id` (UUID, FK): Student user
- `course_id` (UUID, FK): Enrolled course
- `progress` (Integer): 0-100%
- `completed_at` (DateTime, nullable): Completion timestamp
- `created_at` (DateTime): Creation timestamp
- `updated_at` (DateTime): Last update timestamp
- **Constraint**: Unique (student_id, course_id)

## Response Envelope

All API responses follow this format:

```json
{
  "data": {
    // Response payload
  },
  "meta": {
    "timestamp": "2026-06-27T10:30:00.000Z",
    "path": "/api/v1/endpoint",
    "status": 200
  },
  "errors": [
    // Error details (if any)
  ]
}
```

## Error Codes

- `400 Bad Request` - Validation error
- `401 Unauthorized` - Missing or invalid authentication
- `403 Forbidden` - Insufficient permissions
- `404 Not Found` - Resource not found
- `409 Conflict` - Business rule violation (e.g., ACTIVE_ENROLLMENT_CONSTRAINT)
- `500 Internal Server Error` - Server error

## Development

### Adding New Dependencies
```bash
pip install <package>
pip freeze > requirements.txt
```

### Creating Database Migrations
```bash
alembic revision --autogenerate -m "Description"
alembic upgrade head
```

### Running Tests with Coverage
```bash
pytest --cov=app --cov-report=term-report
```

## Deployment

See `deployment.md` for production deployment guidelines.

## License

MIT License - See LICENSE file for details.
