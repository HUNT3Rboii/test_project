"""Main FastAPI application."""
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from datetime import datetime

from app.core.database import init_db, close_db
from app.routers import auth, courses, enrollments

# Lifecycle events
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan context manager."""
    # Startup
    await init_db()
    print("✓ Database initialized")
    
    yield
    
    # Shutdown
    await close_db()
    print("✓ Database closed")


# Create app
app = FastAPI(
    title="CourseHub API",
    description="REST API for an online learning platform",
    version="0.1.0",
    lifespan=lifespan,
)


# Exception handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "data": None,
            "meta": {
                "timestamp": datetime.utcnow().isoformat(),
                "path": str(request.url.path),
                "status": exc.status_code,
            },
            "errors": [{"code": "HTTP_ERROR", "message": exc.detail}],
        },
    )


# Include routers
app.include_router(auth.router)
app.include_router(courses.router)
app.include_router(enrollments.router)


# Health check
@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "ok"}
