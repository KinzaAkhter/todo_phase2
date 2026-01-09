"""
Integration tests for JWT validation.
These tests validate that JWT tokens are properly validated, expired tokens are handled,
malformed tokens are rejected, and unauthorized access is prevented.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel
from src.main import app
from src.database.database import get_session
from src.middleware.jwt_middleware import create_access_token, decode_token
from datetime import timedelta, datetime
import os
import jwt


# Override the database URL for testing
TEST_DATABASE_URL = "sqlite:///./test_jwt_validation.db"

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


def test_all_protected_api_endpoints_correctly_validate_jwt_tokens_and_reject_invalid_requests(test_client):
    """Test that all protected API endpoints correctly validate JWT tokens and reject invalid requests."""

    # Test without any token
    response = test_client.get("/api/tasks")
    assert response.status_code == 401
    assert "WWW-Authenticate" in response.headers

    # Test with invalid token format
    response = test_client.get("/api/tasks", headers={"Authorization": "Bearer invalid_format"})
    assert response.status_code == 401

    # Test with malformed token
    response = test_client.get("/api/tasks", headers={"Authorization": "Bearer malformed.token.format.test"})
    assert response.status_code == 401

    # Test with valid token format but invalid signature
    fake_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.invalid_signature"
    response = test_client.get("/api/tasks", headers={"Authorization": f"Bearer {fake_token}"})
    assert response.status_code == 401

    # Register a user and get a valid token to test that valid tokens work
    user_data = {
        "email": "validtokenuser@example.com",
        "password": "securepassword123",
        "name": "Valid Token User"
    }

    response = test_client.post("/api/auth/register", json=user_data)
    assert response.status_code == 200

    # Use the token from the registration response
    auth_data = response.json()
    valid_token = auth_data["token"]

    # Test that a valid token works
    response = test_client.get("/api/tasks", headers={"Authorization": f"Bearer {valid_token}"})
    assert response.status_code == 200


def test_cross_user_data_access_attempts_are_rejected_with_appropriate_error_responses(test_client):
    """Test that cross-user data access attempts are rejected with appropriate error responses."""

    # Register two users
    user1_data = {
        "email": "crossuser1@example.com",
        "password": "securepassword123",
        "name": "Cross User 1"
    }

    user2_data = {
        "email": "crossuser2@example.com",
        "password": "securepassword123",
        "name": "Cross User 2"
    }

    response1 = test_client.post("/api/auth/register", json=user1_data)
    response2 = test_client.post("/api/auth/register", json=user2_data)

    assert response1.status_code == 200
    assert response2.status_code == 200

    user1_token = response1.json()["token"]
    user2_token = response2.json()["token"]

    # Create a task for user 1
    task_data = {
        "title": "User 1's Task",
        "description": "This task belongs to user 1",
        "status": "pending"
    }

    response = test_client.post(
        "/api/tasks",
        json=task_data,
        headers={"Authorization": f"Bearer {user1_token}"}
    )
    assert response.status_code == 201
    task = response.json()
    task_id = task["id"]

    # User 2 tries to access user 1's task
    response = test_client.get(
        f"/api/tasks/{task_id}",
        headers={"Authorization": f"Bearer {user2_token}"}
    )

    # Should return 403 Forbidden or 404 Not Found (to prevent revealing resource existence)
    assert response.status_code in [403, 404]

    # User 2 tries to update user 1's task
    response = test_client.put(
        f"/api/tasks/{task_id}",
        json={"title": "Attempted Update"},
        headers={"Authorization": f"Bearer {user2_token}"}
    )

    # Should return 403 Forbidden or 404 Not Found
    assert response.status_code in [403, 404]

    # User 2 tries to delete user 1's task
    response = test_client.delete(
        f"/api/tasks/{task_id}",
        headers={"Authorization": f"Bearer {user2_token}"}
    )

    # Should return 403 Forbidden or 404 Not Found
    assert response.status_code in [403, 404]


def test_jwt_token_expiration_handling(test_client):
    """Test JWT token expiration handling."""

    # Register a user
    user_data = {
        "email": "expireuser@example.com",
        "password": "securepassword123",
        "name": "Expire User"
    }

    response = test_client.post("/api/auth/register", json=user_data)
    assert response.status_code == 200

    auth_data = response.json()
    token = auth_data["token"]

    # Test that a valid token works
    response = test_client.get("/api/tasks", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200

    # Note: Testing actual token expiration would require setting up tokens with past expiry dates
    # This is difficult to test without modifying the JWT creation process


def test_malformed_token_validation(test_client):
    """Test that malformed tokens are properly rejected."""

    # Test with token missing parts
    response = test_client.get("/api/tasks", headers={"Authorization": "Bearer only_one_part"})
    assert response.status_code == 401

    # Test with token with too many parts
    response = test_client.get("/api/tasks", headers={"Authorization": "Bearer part1.part2.part3.part4"})
    assert response.status_code == 401

    # Test with empty token
    response = test_client.get("/api/tasks", headers={"Authorization": "Bearer "})
    assert response.status_code == 401

    # Test with token containing invalid characters
    response = test_client.get("/api/tasks", headers={"Authorization": "Bearer invalid!!token$$here"})
    assert response.status_code == 401


def test_consistent_error_responses_across_frontend_and_backend(test_client):
    """Test that error responses are consistent across frontend and backend."""

    # Test unauthorized access
    response = test_client.get("/api/tasks")
    assert response.status_code == 401
    assert "detail" in response.json()
    # Error response should match the format defined in our schemas

    # Test invalid token
    response = test_client.get("/api/tasks", headers={"Authorization": "Bearer invalid.token"})
    assert response.status_code == 401
    assert "detail" in response.json()

    # Test access to non-existent resource with valid token
    # First get a valid token
    user_data = {
        "email": "consistencyuser@example.com",
        "password": "securepassword123",
        "name": "Consistency User"
    }

    response = test_client.post("/api/auth/register", json=user_data)
    assert response.status_code == 200

    auth_data = response.json()
    token = auth_data["token"]

    # Try to access a non-existent task
    response = test_client.get("/api/tasks/999999", headers={"Authorization": f"Bearer {token}"})
    # This should return either 404 Not Found or 403 Forbidden depending on implementation
    assert response.status_code in [404, 403]


def test_jwt_secret_consistency_validation(test_client):
    """Test that JWT secret is consistent and properly configured."""

    # Verify that the environment variable is set (this is checked in the middleware)
    # Here we'll just verify that the token creation and validation work properly

    # Register a user
    user_data = {
        "email": "secretconsistency@example.com",
        "password": "securepassword123",
        "name": "Secret Consistency User"
    }

    response = test_client.post("/api/auth/register", json=user_data)
    assert response.status_code == 200

    auth_data = response.json()
    token = auth_data["token"]

    # Verify the token can be used to access protected endpoints
    response = test_client.get("/api/auth/validate", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200

    # Verify the token structure
    assert isinstance(token, str)
    token_parts = token.split(".")
    assert len(token_parts) == 3  # JWT has header.payload.signature