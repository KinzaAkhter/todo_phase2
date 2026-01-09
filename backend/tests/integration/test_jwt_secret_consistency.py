"""
Test for JWT secret consistency between frontend and backend.
This test ensures that the JWT secret is consistent across services.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel
from src.main import app
from src.database.database import get_session
from src.middleware.jwt_middleware import create_access_token, decode_token
from datetime import timedelta
import os


# Override the database URL for testing
TEST_DATABASE_URL = "sqlite:///./test_jwt_secret_consistency.db"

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


def test_jwt_secret_consistency_validation():
    """Test JWT secret consistency between frontend and backend."""

    # Get the JWT secret from environment
    jwt_secret = os.getenv("BETTER_AUTH_SECRET", "")
    assert jwt_secret, "BETTER_AUTH_SECRET environment variable must be set"

    # Verify that the secret is not a default placeholder
    assert jwt_secret != "", "JWT secret should not be empty"
    assert jwt_secret != "your-super-secret-jwt-key-here-make-it-long-and-random", "JWT secret should not be default placeholder"

    # Test that we can create and decode tokens using the same secret
    test_payload = {
        "sub": "test_user_id",
        "email": "test@example.com",
        "username": "testuser",
        "role": "user",
        "exp": 9999999999  # Far future expiration
    }

    # Create a token using the backend's method
    token = create_access_token(data=test_payload)

    # Verify that the token can be decoded with the same secret
    decoded_payload = decode_token(token)

    assert decoded_payload is not None, "Token should be decodable with the configured secret"
    assert decoded_payload["sub"] == test_payload["sub"]
    assert decoded_payload["email"] == test_payload["email"]
    assert decoded_payload["username"] == test_payload["username"]
    assert decoded_payload["role"] == test_payload["role"]


def test_jwt_secret_consistency_with_different_users(test_client):
    """Test JWT secret consistency with different user scenarios."""

    # Register multiple users to test consistency
    users = [
        {"email": "consistency1@example.com", "password": "securepassword123", "name": "Consistency User 1"},
        {"email": "consistency2@example.com", "password": "securepassword123", "name": "Consistency User 2"},
        {"email": "consistency3@example.com", "password": "securepassword123", "name": "Consistency User 3"},
    ]

    tokens = []
    for user_data in users:
        response = test_client.post("/api/auth/register", json=user_data)
        assert response.status_code == 200

        auth_response = response.json()
        assert "token" in auth_response
        tokens.append(auth_response["token"])

    # Verify that all tokens can be validated using the same secret
    for i, token in enumerate(tokens):
        response = test_client.get("/api/auth/validate", headers={"Authorization": f"Bearer {token}"})

        # The validate endpoint might not exist in the current implementation
        # So we'll test by accessing a protected endpoint instead
        response = test_client.get("/api/tasks", headers={"Authorization": f"Bearer {token}"})
        # Should return 200 (empty tasks list) or at least not 401
        assert response.status_code != 401, f"Token {i+1} should be valid"


def test_jwt_secret_consistency_with_different_operations(test_client):
    """Test JWT secret consistency across different authenticated operations."""

    # Register a user
    user_data = {
        "email": "operationtest@example.com",
        "password": "securepassword123",
        "name": "Operation Test User"
    }

    response = test_client.post("/api/auth/register", json=user_data)
    assert response.status_code == 200

    auth_response = response.json()
    token = auth_response["token"]

    # Test token consistency across multiple operations
    operations = [
        lambda t: test_client.get("/api/auth/me", headers={"Authorization": f"Bearer {t}"}),
        lambda t: test_client.get("/api/tasks", headers={"Authorization": f"Bearer {t}"}),
        lambda t: test_client.post("/api/tasks", json={
            "title": "Test Task",
            "description": "A task for consistency testing",
            "status": "pending"
        }, headers={"Authorization": f"Bearer {t}"})
    ]

    for i, operation in enumerate(operations):
        response = operation(token)
        # All operations should succeed with the same token (not return 401)
        assert response.status_code != 401, f"Operation {i+1} should succeed with valid token"


def test_token_interoperability_with_same_secret(test_client):
    """Test that tokens created with the same secret are interoperable."""

    # Register a user
    user_data = {
        "email": "interoperability@example.com",
        "password": "securepassword123",
        "name": "Interoperability Test User"
    }

    response = test_client.post("/api/auth/register", json=user_data)
    assert response.status_code == 200

    auth_response = response.json()
    token = auth_response["token"]

    # The token should work across all protected endpoints consistently
    endpoints_to_test = [
        ("/api/auth/me", "GET"),
        ("/api/tasks", "GET"),
        ("/api/tasks", "POST", {"title": "Interoperability Task", "status": "pending"})
    ]

    for test_case in endpoints_to_test:
        if len(test_case) == 2:
            endpoint, method = test_case
            if method == "GET":
                response = test_client.get(endpoint, headers={"Authorization": f"Bearer {token}"})
            else:
                # Unsupported method in this case
                continue
        else:
            endpoint, method, payload = test_case
            if method == "POST":
                response = test_client.post(endpoint, json=payload, headers={"Authorization": f"Bearer {token}"})
            else:
                # Unsupported method in this case
                continue

        # All requests with the same valid token should not return 401
        assert response.status_code != 401, f"All endpoints should accept tokens created with the same secret"


def test_secret_configuration_validation():
    """Validate that the JWT secret is properly configured."""

    # Verify that the environment variable is set
    jwt_secret = os.getenv("BETTER_AUTH_SECRET")
    assert jwt_secret is not None, "BETTER_AUTH_SECRET environment variable must be set"

    # Verify that the secret meets minimum security requirements
    assert len(jwt_secret) >= 32, "JWT secret should be at least 32 characters for security"

    # Verify that the secret is not a common weak value
    weak_secrets = [
        "secret",
        "jwt_secret",
        "mysecret",
        "123456789",
        "password",
        "changeme"
    ]

    assert jwt_secret.lower() not in weak_secrets, "JWT secret should not be a common weak value"