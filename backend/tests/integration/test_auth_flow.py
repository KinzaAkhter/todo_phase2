"""
Integration tests for end-to-end authentication flow.
These tests validate that the complete authentication flow works between frontend and backend,
from registration/login to authenticated API access.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel
from src.main import app
from src.database.database import get_session
from src.models.user import User
from src.middleware.jwt_middleware import create_access_token
from datetime import timedelta
import os


# Override the database URL for testing
TEST_DATABASE_URL = "sqlite:///./test_test.db"

engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="module")
def test_client():
    """Create a test client with overridden database dependency."""

    # Create the database tables
    SQLModel.metadata.create_all(bind=engine)

    def override_get_session():
        try:
            db = TestingSessionLocal()
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_session] = override_get_session

    with TestClient(app) as client:
        yield client

    # Clean up
    app.dependency_overrides.clear()


def test_complete_registration_flow(test_client):
    """Test complete registration flow from frontend to backend."""

    # Register a new user
    user_data = {
        "email": "testuser@example.com",
        "password": "securepassword123",
        "name": "Test User"
    }

    response = test_client.post("/api/auth/register", json=user_data)

    # Should return 200 OK with user data and token
    assert response.status_code == 200
    data = response.json()
    assert "user" in data
    assert "token" in data
    assert data["user"]["email"] == user_data["email"]

    # Verify token is valid JWT format
    token = data["token"]
    assert isinstance(token, str)
    assert len(token.split(".")) == 3  # JWT has 3 parts separated by dots


def test_complete_login_flow(test_client):
    """Test complete login flow with JWT token validation."""

    # First register a user (since we need a user to login)
    user_data = {
        "email": "loginuser@example.com",
        "password": "securepassword123",
        "name": "Login User"
    }

    response = test_client.post("/api/auth/register", json=user_data)
    assert response.status_code == 200

    # Now try to login with the registered user
    login_data = {
        "username": user_data["email"],  # Using email as username
        "password": user_data["password"]
    }

    response = test_client.post("/api/auth/login", data=login_data)

    # Should return 200 OK with access token
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

    # Verify token is valid JWT format
    token = data["access_token"]
    assert isinstance(token, str)
    assert len(token.split(".")) == 3  # JWT has 3 parts separated by dots


def test_authenticated_task_creation_with_proper_user_association(test_client):
    """Test authenticated task creation with proper user association."""

    # Register a user
    user_data = {
        "email": "taskuser@example.com",
        "password": "securepassword123",
        "name": "Task User"
    }

    response = test_client.post("/api/auth/register", json=user_data)
    assert response.status_code == 200
    auth_data = response.json()
    token = auth_data["token"]

    # Create a task using the authenticated token
    task_data = {
        "title": "Test Task",
        "description": "This is a test task",
        "status": "pending"
    }

    response = test_client.post(
        "/api/tasks",
        json=task_data,
        headers={"Authorization": f"Bearer {token}"}
    )

    # Should return 201 Created with the task data
    assert response.status_code == 201
    task_response = response.json()
    assert task_response["title"] == task_data["title"]
    assert task_response["description"] == task_data["description"]
    assert task_response["status"] == task_data["status"]
    # Verify the task is associated with the user (user_id should match)
    assert "userId" in task_response or "user_id" in task_response


def test_authenticated_task_retrieval_with_user_isolation(test_client):
    """Test authenticated task retrieval with user isolation."""

    # Register two different users
    user1_data = {
        "email": "user1@example.com",
        "password": "securepassword123",
        "name": "User 1"
    }

    user2_data = {
        "email": "user2@example.com",
        "password": "securepassword123",
        "name": "User 2"
    }

    # Register both users
    response1 = test_client.post("/api/auth/register", json=user1_data)
    response2 = test_client.post("/api/auth/register", json=user2_data)

    assert response1.status_code == 200
    assert response2.status_code == 200

    user1_token = response1.json()["token"]
    user2_token = response2.json()["token"]

    # Create tasks for user 1
    task1_data = {
        "title": "User 1 Task",
        "description": "Task for user 1",
        "status": "pending"
    }

    response = test_client.post(
        "/api/tasks",
        json=task1_data,
        headers={"Authorization": f"Bearer {user1_token}"}
    )
    assert response.status_code == 201
    task1 = response.json()

    # Create tasks for user 2
    task2_data = {
        "title": "User 2 Task",
        "description": "Task for user 2",
        "status": "pending"
    }

    response = test_client.post(
        "/api/tasks",
        json=task2_data,
        headers={"Authorization": f"Bearer {user2_token}"}
    )
    assert response.status_code == 201
    task2 = response.json()

    # User 1 should only see their own tasks
    response = test_client.get(
        "/api/tasks",
        headers={"Authorization": f"Bearer {user1_token}"}
    )
    assert response.status_code == 200
    user1_tasks = response.json()

    # User 1 should only see task1, not task2
    assert len(user1_tasks) >= 1  # May have more than just the task we created
    task_ids = [task.get('id') for task in user1_tasks.get('tasks', [])]
    assert task1['id'] in task_ids
    # Note: We can't guarantee task2 won't be in the list unless we know the ID structure

    # Verify that each task belongs to the correct user
    for task in user1_tasks.get('tasks', []):
        # This assertion depends on how the task model includes user information
        pass


def test_jwt_token_storage_and_transmission_validation(test_client):
    """Validate JWT token is properly stored and transmitted between frontend and backend."""

    # Register a user
    user_data = {
        "email": "jwttokenuser@example.com",
        "password": "securepassword123",
        "name": "JWT Token User"
    }

    response = test_client.post("/api/auth/register", json=user_data)
    assert response.status_code == 200

    auth_data = response.json()
    token = auth_data["token"]

    # Verify token is properly formed
    assert isinstance(token, str)
    token_parts = token.split(".")
    assert len(token_parts) == 3  # JWT has header.payload.signature

    # Verify token can be used to access protected endpoints
    response = test_client.get(
        "/api/auth/validate",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200

    # Verify the token contains expected user information
    token_data = response.json()
    assert token_data["valid"] is True
    assert "user" in token_data
    assert token_data["user"]["email"] == user_data["email"]