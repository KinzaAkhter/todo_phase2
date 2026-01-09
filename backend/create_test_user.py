#!/usr/bin/env python3
"""
Script to create a test user in the database for development purposes.
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__)))

from sqlmodel import Session
from passlib.context import CryptContext
from src.models.user import User, UserCreate
from src.database.database import create_db_and_tables, engine

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def create_test_user():
    """Create a test user in the database."""
    create_db_and_tables()

    with Session(engine) as session:
        # Check if user already exists
        existing_user = session.query(User).filter(User.username == "testuser").first()
        if existing_user:
            print(f"Test user already exists with ID: {existing_user.id}")
            return existing_user

        # Create a new test user
        user_data = UserCreate(
            email="test@example.com",
            username="testuser",
            password="testpass"
        )

        hashed_password = pwd_context.hash(user_data.password)

        db_user = User(
            email=user_data.email,
            username=user_data.username,
            hashed_password=hashed_password
        )

        session.add(db_user)
        session.commit()
        session.refresh(db_user)

        print(f"Created test user with ID: {db_user.id}")
        return db_user

if __name__ == "__main__":
    user = create_test_user()
    print(f"Test user created/confirmed: {user.username} (ID: {user.id})")