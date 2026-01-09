from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Dict, Optional
from ..middleware.jwt_middleware import get_current_user_from_token, verify_jwt_token
from ..models.user import UserRead


# Initialize security scheme for Swagger/OpenAPI documentation
security = HTTPBearer()


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> UserRead:
    """
    Dependency to get current user from JWT token.

    Args:
        credentials: HTTP authorization credentials containing the JWT token

    Returns:
        UserRead object for the authenticated user

    Raises:
        HTTPException: If token is invalid, expired, or user doesn't exist
    """
    return get_current_user_from_token(credentials)


def validate_jwt_token(credentials: HTTPAuthorizationCredentials = Depends(security)) -> Dict:
    """
    Validate JWT token without fetching user details.

    Args:
        credentials: HTTP authorization credentials containing the JWT token

    Returns:
        Decoded token payload

    Raises:
        HTTPException: If token is invalid or expired
    """
    return verify_jwt_token(credentials)


def require_authenticated_user():
    """
    Dependency to require an authenticated user for protected endpoints.
    This is a wrapper that enforces authentication.
    """
    def auth_dependency(current_user: UserRead = Depends(get_current_user)):
        return current_user
    return auth_dependency