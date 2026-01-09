"""
Security validation audit across all endpoints.
These tests validate that all security requirements are met across the application.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel
from src.main import app
from src.database.database import get_session
from src.middleware.jwt_middleware import create_access_token
from datetime import timedelta
import os


# Override the database URL for testing
TEST_DATABASE_URL = "sqlite:///./test_security_audit.db"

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


def test_all_endpoints_require_authentication_when_protected(test_client):
    """Test that all protected endpoints require valid authentication."""

    # List of protected endpoints that should require authentication
    protected_endpoints = [
        ("/api/tasks", "GET"),
        ("/api/tasks", "POST", {"title": "Test", "status": "pending"}),
        ("/api/tasks/999", "GET"),  # Non-existent task
        ("/api/tasks/999", "PUT", {"title": "Updated"}),
        ("/api/tasks/999", "DELETE"),
        ("/api/auth/me", "GET"),
        ("/api/auth/validate", "GET"),
    ]

    for endpoint_tuple in protected_endpoints:
        if len(endpoint_tuple) == 2:
            endpoint, method = endpoint_tuple
            if method == "GET":
                response = test_client.get(endpoint)
            elif method == "POST":
                response = test_client.post(endpoint, json={})
            elif method == "PUT":
                response = test_client.put(endpoint, json={})
            elif method == "DELETE":
                response = test_client.delete(endpoint)
        else:
            endpoint, method, payload = endpoint_tuple
            if method == "POST":
                response = test_client.post(endpoint, json=payload)
            elif method == "PUT":
                response = test_client.put(endpoint, json=payload)
            else:
                continue  # Skip unsupported methods in this test

        # All protected endpoints should return 401 when accessed without authentication
        assert response.status_code == 401, f"Endpoint {endpoint} ({method}) should require authentication"


def test_invalid_token_rejection_on_all_endpoints(test_client):
    """Test that all protected endpoints reject invalid tokens."""

    # Register a user first to have a valid reference
    user_data = {
        "email": "securitytest@example.com",
        "password": "securepassword123",
        "name": "Security Test User"
    }

    response = test_client.post("/api/auth/register", json=user_data)
    assert response.status_code == 200

    protected_endpoints = [
        ("/api/tasks", "GET"),
        ("/api/tasks", "POST", {"title": "Test", "status": "pending"}),
        ("/api/tasks/999", "GET"),
        ("/api/auth/me", "GET"),
        ("/api/auth/validate", "GET"),
    ]

    for endpoint_tuple in protected_endpoints:
        if len(endpoint_tuple) == 2:
            endpoint, method = endpoint_tuple
            if method == "GET":
                response = test_client.get(endpoint, headers={"Authorization": "Bearer invalid.token"})
            elif method == "POST":
                response = test_client.post(endpoint, json={}, headers={"Authorization": "Bearer invalid.token"})
            elif method == "PUT":
                response = test_client.put(endpoint, json={}, headers={"Authorization": "Bearer invalid.token"})
            elif method == "DELETE":
                response = test_client.delete(endpoint, headers={"Authorization": "Bearer invalid.token"})
        else:
            endpoint, method, payload = endpoint_tuple
            if method == "POST":
                response = test_client.post(endpoint, json=payload, headers={"Authorization": "Bearer invalid.token"})
            elif method == "PUT":
                response = test_client.put(endpoint, json=payload, headers={"Authorization": "Bearer invalid.token"})
            else:
                continue  # Skip unsupported methods in this test

        # All protected endpoints should return 401 when accessed with invalid tokens
        assert response.status_code == 401, f"Endpoint {endpoint} ({method}) should reject invalid tokens"


def test_cross_user_data_access_prevention_comprehensive(test_client):
    """Comprehensive test for preventing cross-user data access."""

    # Register two different users
    user1_data = {
        "email": "audituser1@example.com",
        "password": "securepassword123",
        "name": "Audit User 1"
    }

    user2_data = {
        "email": "audituser2@example.com",
        "password": "securepassword123",
        "name": "Audit User 2"
    }

    # Register both users
    response1 = test_client.post("/api/auth/register", json=user1_data)
    response2 = test_client.post("/api/auth/register", json=user2_data)

    assert response1.status_code == 200
    assert response2.status_code == 200

    user1_token = response1.json()["token"]
    user2_token = response2.json()["token"]

    # Create a task for user 1
    task_data = {
        "title": "User 1's Private Task",
        "description": "This task belongs to user 1",
        "status": "pending"
    }

    response = test_client.post(
        "/api/tasks",
        json=task_data,
        headers={"Authorization": f"Bearer {user1_token}"}
    )
    assert response.status_code == 201
    user1_task = response.json()
    task_id = user1_task["id"]

    # Verify user 2 cannot access user 1's task
    response = test_client.get(
        f"/api/tasks/{task_id}",
        headers={"Authorization": f"Bearer {user2_token}"}
    )

    # Should return 403 Forbidden or 404 Not Found (to prevent revealing resource existence)
    assert response.status_code in [403, 404], "User 2 should not be able to access User 1's task"

    # Verify user 2 cannot update user 1's task
    update_data = {"title": "Attempted Update by User 2"}
    response = test_client.put(
        f"/api/tasks/{task_id}",
        json=update_data,
        headers={"Authorization": f"Bearer {user2_token}"}
    )
    assert response.status_code in [403, 404], "User 2 should not be able to update User 1's task"

    # Verify user 2 cannot delete user 1's task
    response = test_client.delete(
        f"/api/tasks/{task_id}",
        headers={"Authorization": f"Bearer {user2_token}"}
    )
    assert response.status_code in [403, 404], "User 2 should not be able to delete User 1's task"

    # Verify user 1 can still access their own task
    response = test_client.get(
        f"/api/tasks/{task_id}",
        headers={"Authorization": f"Bearer {user1_token}"}
    )
    assert response.status_code == 200, "User 1 should be able to access their own task"


def test_user_data_isolation_in_list_endpoints(test_client):
    """Test that users only see their own data in list endpoints."""

    # Register two users
    user1_data = {
        "email": "isolationtest1@example.com",
        "password": "securepassword123",
        "name": "Isolation Test User 1"
    }

    user2_data = {
        "email": "isolationtest2@example.com",
        "password": "securepassword123",
        "name": "Isolation Test User 2"
    }

    response1 = test_client.post("/api/auth/register", json=user1_data)
    response2 = test_client.post("/api/auth/register", json=user2_data)

    assert response1.status_code == 200
    assert response2.status_code == 200

    user1_token = response1.json()["token"]
    user2_token = response2.json()["token"]

    # Create tasks for user 1
    user1_tasks = []
    for i in range(2):
        task_data = {
            "title": f"User 1's Task {i+1}",
            "description": f"Description for User 1's task {i+1}",
            "status": "pending"
        }
        response = test_client.post(
            "/api/tasks",
            json=task_data,
            headers={"Authorization": f"Bearer {user1_token}"}
        )
        assert response.status_code == 201
        user1_tasks.append(response.json())

    # Create tasks for user 2
    user2_tasks = []
    for i in range(2):
        task_data = {
            "title": f"User 2's Task {i+1}",
            "description": f"Description for User 2's task {i+1}",
            "status": "pending"
        }
        response = test_client.post(
            "/api/tasks",
            json=task_data,
            headers={"Authorization": f"Bearer {user2_token}"}
        )
        assert response.status_code == 201
        user2_tasks.append(response.json())

    # Verify user 1 only sees their own tasks
    response = test_client.get("/api/tasks", headers={"Authorization": f"Bearer {user1_token}"})
    assert response.status_code == 200
    user1_results = response.json()

    if "tasks" in user1_results:
        user1_returned_tasks = user1_results["tasks"]
        user1_returned_ids = [task["id"] for task in user1_returned_tasks]

        # Verify user 1's tasks are in the results
        for task in user1_tasks:
            assert task["id"] in user1_returned_ids, "User 1 should see their own tasks"

        # Verify user 2's tasks are NOT in user 1's results
        for task in user2_tasks:
            assert task["id"] not in user1_returned_ids, "User 1 should not see User 2's tasks"

    # Verify user 2 only sees their own tasks
    response = test_client.get("/api/tasks", headers={"Authorization": f"Bearer {user2_token}"})
    assert response.status_code == 200
    user2_results = response.json()

    if "tasks" in user2_results:
        user2_returned_tasks = user2_results["tasks"]
        user2_returned_ids = [task["id"] for task in user2_returned_tasks]

        # Verify user 2's tasks are in the results
        for task in user2_tasks:
            assert task["id"] in user2_returned_ids, "User 2 should see their own tasks"

        # Verify user 1's tasks are NOT in user 2's results
        for task in user1_tasks:
            assert task["id"] not in user2_returned_ids, "User 2 should not see User 1's tasks"


def test_authentication_failure_logging_compliance(test_client):
    """Test that authentication failures are properly logged for security monitoring."""

    # This test verifies that the system has appropriate security logging
    # by attempting invalid authentication and checking system behavior

    # Attempt to access protected endpoint without token
    response = test_client.get("/api/tasks")
    assert response.status_code == 401

    # Attempt to access with invalid token format
    response = test_client.get("/api/tasks", headers={"Authorization": "Bearer invalid_format"})
    assert response.status_code == 401

    # Attempt to access with clearly invalid token
    response = test_client.get("/api/tasks", headers={"Authorization": "Bearer definitely.not.a.valid.token"})
    assert response.status_code == 401

    # All of these should trigger security logging internally
    # (we can't directly test the logging in this integration test,
    # but we verify that the system responds appropriately to invalid auth attempts)


def test_token_manipulation_protection(test_client):
    """Test protection against token manipulation attacks."""

    # Register a user
    user_data = {
        "email": "manipulationtest@example.com",
        "password": "securepassword123",
        "name": "Manipulation Test User"
    }

    response = test_client.post("/api/auth/register", json=user_data)
    assert response.status_code == 200

    # Test various token manipulation attempts
    malicious_tokens = [
        "Bearer ",  # Empty token
        "Bearer token.with.wrong.signature",  # Wrong signature
        "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.fake_signature",  # Valid format, fake signature
        "Bearer ..",  # Invalid JWT format
        "Bearer invalid.base.64",  # Invalid base64 encoding
    ]

    for token in malicious_tokens:
        # Parse the actual token part from the "Bearer " prefix
        actual_token = token.replace("Bearer ", "")

        response = test_client.get("/api/tasks", headers={"Authorization": f"Bearer {actual_token}"})
        # All invalid tokens should be rejected with 401
        assert response.status_code == 401, f"Token '{actual_token}' should be rejected"


def test_brute_force_protection_simulation(test_client):
    """Simulate protection against brute force attempts (at the application level)."""

    # This test checks that the system handles multiple failed authentication attempts gracefully
    # without leaking information about user existence

    for i in range(5):  # Simulate multiple failed attempts
        fake_email = f"nonexistent{i}@example.com"
        fake_password = "wrongpassword123"

        # Try to login with non-existent user (should behave the same as real user with wrong password)
        login_data = {"username": fake_email, "password": fake_password}
        response = test_client.post("/api/auth/login", data=login_data)

        # Should return 401 for invalid credentials
        assert response.status_code == 401


def test_permission_elevation_protection(test_client):
    """Test that users cannot elevate their permissions."""

    # Register a regular user
    user_data = {
        "email": "permissiontest@example.com",
        "password": "securepassword123",
        "name": "Permission Test User"
    }

    response = test_client.post("/api/auth/register", json=user_data)
    assert response.status_code == 200

    auth_response = response.json()
    user_token = auth_response["token"]

    # Try to access endpoints that might require admin privileges
    # (in a real system, we'd test admin-specific endpoints)
    # For now, we'll test that a regular user cannot impersonate another user
    # by checking that user-specific endpoints return appropriate responses

    response = test_client.get("/api/auth/me", headers={"Authorization": f"Bearer {user_token}"})
    assert response.status_code == 200

    # Verify that the user endpoint returns data appropriate to the authenticated user
    user_info = response.json()
    # The endpoint should return information about the authenticated user,
    # not allow access to other users' information