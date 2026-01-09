from sqlmodel import create_engine, Session, SQLModel
from sqlalchemy import event
from contextlib import contextmanager
import os
from typing import Generator
import logging

# Get database URL from environment variable
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./test.db")  # Fallback to SQLite for testing

# Create engine with connection pooling settings appropriate for Neon
engine = create_engine(
    DATABASE_URL,
    pool_size=5,
    max_overflow=10,
    pool_pre_ping=True,  # Verify connections before use
    pool_recycle=300,    # Recycle connections every 5 minutes
    echo=False           # Set to True for SQL query logging
)

def create_db_and_tables():
    """
    Create database tables.
    This function should be called during application startup.
    """
    # Import models to ensure they're registered with SQLModel before creating tables
    from ..models.user import User
    from ..models.task import Task

    logging.info("Creating database tables...")
    SQLModel.metadata.create_all(bind=engine)
    logging.info("Database tables created successfully.")

def get_session() -> Generator[Session, None, None]:
    """
    Get a database session using a context manager.
    Ensures proper session cleanup after use.
    """
    with Session(engine) as session:
        yield session

# Optional: Add connection event listeners for debugging
@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    """Set SQLite pragmas for better performance (only for SQLite, not Neon)"""
    if 'sqlite' in DATABASE_URL.lower():
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

logging.info(f"Database engine initialized with URL: {DATABASE_URL.replace(os.getenv('DATABASE_URL', ''), '***') if os.getenv('DATABASE_URL') else DATABASE_URL}")