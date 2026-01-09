#!/usr/bin/env python3
"""
Database initialization script for the authenticated todo backend.
This script creates all necessary database tables.
"""

import sys
import os

# Add the src directory to the path so we can import our modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.database.database import create_db_and_tables, engine
from src.config import settings
import logging

def init_db():
    """
    Initialize the database by creating all tables.
    """
    print(f"Initializing database with URL: {settings.DATABASE_URL.replace(settings.BETTER_AUTH_SECRET, '***') if settings.BETTER_AUTH_SECRET else settings.DATABASE_URL}")

    try:
        create_db_and_tables()
        print("Database initialization completed successfully!")

        # Test the connection
        with engine.connect() as conn:
            print("Database connection test: SUCCESS")

    except Exception as e:
        print(f"Error during database initialization: {str(e)}")
        return False

    return True

if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(
        level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
        format=settings.LOG_FORMAT
    )

    success = init_db()
    if not success:
        sys.exit(1)
    else:
        print("Database setup complete!")