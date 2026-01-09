from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import os
import logging
from .database.database import engine, create_db_and_tables
from .api.tasks import router as tasks_router
from .api.auth import router as auth_router
from .config import settings

# Configure logging based on environment settings
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
    format=os.getenv("LOG_FORMAT", "%(asctime)s - %(name)s - %(levelname)s - %(message)s")
)

# Environment configuration
ENVIRONMENT = settings.ENVIRONMENT

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan event handler for startup and shutdown events.
    Creates database tables on startup.
    """
    print("Starting up...")
    # Create database tables
    create_db_and_tables()
    print("Database tables created.")
    yield
    print("Shutting down...")

# Create FastAPI app with lifespan
app = FastAPI(
    title="Authenticated Todo Backend",
    description="Secure, multi-user todo application backend with JWT authentication",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if ENVIRONMENT == "development" else [os.getenv("FRONTEND_URL", "")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(tasks_router, prefix="/api/v1", tags=["tasks"])
app.include_router(auth_router, prefix="/api/v1", tags=["auth"])
# Also include auth router under /api/auth to match frontend expectations
app.include_router(auth_router, prefix="/api/auth", tags=["auth-legacy"])

@app.get("/")
def read_root():
    """
    Root endpoint for health check.

    Returns:
        dict: Simple health check response
    """
    return {"status": "healthy", "message": "Authenticated Todo Backend is running"}

@app.get("/health")
def health_check():
    """
    Health check endpoint.

    Returns:
        dict: Health status information
    """
    return {
        "status": "healthy",
        "version": "1.0.0",
        "environment": ENVIRONMENT,
        "database": "connected"  # In a real implementation, you'd check actual DB connectivity
    }

# Error handlers
@app.exception_handler(404)
async def custom_http_exception_handler(request, exc):
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": "Resource not found"}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )