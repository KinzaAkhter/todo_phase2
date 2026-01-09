from fastapi import HTTPException, status, Request, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Dict, Optional
import os
import logging
from ..middleware.jwt_middleware import decode_token
from ..models.user import UserRead
from .dependencies import get_current_user
from .utils import validate_user_owns_resource, log_authentication_failure
from .schemas import UNAUTHORIZED_ERROR, FORBIDDEN_ERROR, INVALID_TOKEN_ERROR


class JWTValidationMiddleware:
    """
    Enhanced JWT validation middleware that provides comprehensive security checks
    for protecting API endpoints.
    """

    def __init__(self):
        self.security = HTTPBearer()
        self.JWT_SECRET = os.getenv("BETTER_AUTH_SECRET", "")

        if not self.JWT_SECRET:
            logging.error("BETTER_AUTH_SECRET environment variable not set")

    async def __call__(self, request: Request) -> Dict:
        """
        Validate JWT token from request.

        Args:
            request: The incoming request

        Returns:
            Decoded token payload if valid

        Raises:
            HTTPException: If token is invalid, expired, or missing
        """
        # Get the authorization header
        auth_header = request.headers.get("authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            log_authentication_failure(
                {"path": request.url.path, "method": request.method},
                "Missing or invalid Authorization header"
            )
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=UNAUTHORIZED_ERROR.error.message,
                headers={"WWW-Authenticate": "Bearer"},
            )

        # Extract token
        token = auth_header[7:]  # Remove "Bearer " prefix

        # Validate token
        payload = decode_token(token)
        if payload is None:
            log_authentication_failure(
                {"path": request.url.path, "method": request.method, "token_present": bool(token)},
                "Invalid or expired token"
            )
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=INVALID_TOKEN_ERROR.error.message,
                headers={"WWW-Authenticate": "Bearer"},
            )

        return payload

    def require_authentication(self):
        """Dependency to enforce authentication on endpoints."""
        async def auth_required(credentials: HTTPAuthorizationCredentials = Depends(self.security)):
            return await self.__call__(None)  # This will be called differently in actual use
        return auth_required


# Global instance of the middleware
jwt_validator = JWTValidationMiddleware()


def get_jwt_validator():
    """Get the JWT validator instance."""
    return jwt_validator


def validate_user_data_isolation(current_user: UserRead, target_resource_user_id: str):
    """
    Validate that the current user is only accessing their own data.

    Args:
        current_user: The authenticated user
        target_resource_user_id: The ID of the user whose resource is being accessed

    Raises:
        HTTPException: If user attempts to access another user's data
    """
    if str(current_user.id) != str(target_resource_user_id):
        log_authentication_failure(
            {"user_id": current_user.id, "target_user_id": target_resource_user_id},
            "Attempted cross-user data access"
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=FORBIDDEN_ERROR.error.message,
            headers={"WWW-Authenticate": "Bearer"},
        )


def require_valid_token():
    """
    Dependency to require a valid JWT token for protected endpoints.
    """
    async def token_required(credentials: HTTPAuthorizationCredentials = Depends(jwt_validator.security)):
        token = credentials.credentials

        # Validate token
        payload = decode_token(token)
        if payload is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=INVALID_TOKEN_ERROR.error.message,
                headers={"WWW-Authenticate": "Bearer"},
            )

        return payload

    return token_required


def require_valid_token_or_deny():
    """
    Dependency to require a valid JWT token for protected endpoints.
    Specifically designed to return 401 for all invalid token scenarios.
    """
    async def token_validation(credentials: HTTPAuthorizationCredentials = Depends(jwt_validator.security)):
        token = credentials.credentials

        # Validate token format first
        if not token or len(token.split('.')) != 3:
            log_authentication_failure(
                {"token_length": len(token) if token else 0, "has_correct_parts": len(token.split('.')) == 3 if token else False},
                "Malformed token: incorrect number of parts"
            )
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Malformed token",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # Validate token
        payload = decode_token(token)
        if payload is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=INVALID_TOKEN_ERROR.error.message,
                headers={"WWW-Authenticate": "Bearer"},
            )

        return payload

    return token_validation


def require_authenticated_user():
    """
    Dependency to require an authenticated user for protected endpoints.
    """
    return get_current_user