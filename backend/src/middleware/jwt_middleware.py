from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt
from jwt.exceptions import InvalidTokenError, ExpiredSignatureError
from typing import Dict, Optional
import os
import datetime
from sqlmodel import Session
from ..database.database import get_session
from ..models.user import UserRead
import logging

# Initialize security scheme for Swagger/OpenAPI documentation
security = HTTPBearer()

# Get JWT secret from config settings
from ..config import settings
JWT_SECRET = settings.BETTER_AUTH_SECRET
# Ensure JWT_SECRET is properly formatted (remove any potential whitespace)
JWT_SECRET = JWT_SECRET.strip() if isinstance(JWT_SECRET, str) else JWT_SECRET
JWT_ALGORITHM = settings.JWT_ALGORITHM

from functools import lru_cache
import time


@lru_cache(maxsize=1024)
def decode_token_cached(token: str, current_time: float) -> Optional[Dict]:
    """
    Cached JWT token decoding for performance optimization.

    Args:
        token: JWT token string
        current_time: Current time to check expiration against

    Returns:
        Decoded token payload or None if invalid
    """
    if not JWT_SECRET:
        logging.error("BETTER_AUTH_SECRET environment variable not set")
        return None

    try:
        # Decode without verification first to check expiration
        unverified_payload = jwt.decode(token, options={"verify_signature": False})

        # Check expiration manually with current time
        exp = unverified_payload.get("exp")
        if exp and current_time > exp:
            logging.warning("JWT token has expired")
            return None

        # Now verify signature
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except ExpiredSignatureError:
        logging.warning("JWT token has expired")
        return None
    except InvalidTokenError:
        logging.warning("Invalid JWT token")
        return None
    except Exception as e:
        logging.error(f"Error decoding JWT token: {str(e)}")
        return None


def decode_token(token: str) -> Optional[Dict]:
    """
    Decode JWT token and return payload if valid.
    Uses caching for performance optimization.

    Args:
        token: JWT token string

    Returns:
        Decoded token payload or None if invalid
    """
    if not JWT_SECRET:
        logging.error("BETTER_AUTH_SECRET environment variable not set")
        return None

    try:
        # Ensure the secret is properly handled
        secret_to_use = JWT_SECRET
        if isinstance(secret_to_use, str):
            # Make sure we're using the raw string as the secret
            pass

        # Direct decode with the same algorithm used for encoding
        payload = jwt.decode(token, secret_to_use, algorithms=[JWT_ALGORITHM])

        # Check expiration
        exp = payload.get("exp")
        if exp:
            current_timestamp = int(time.time())
            if current_timestamp >= exp:
                logging.warning("JWT token has expired")
                return None

        return payload
    except Exception as e:
        logging.error(f"Error decoding JWT token: {str(e)}")
        return None

def get_current_user_from_token(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    session: Session = Depends(get_session)
) -> UserRead:
    """
    Dependency to get current user from JWT token.

    Args:
        credentials: HTTP authorization credentials containing the JWT token
        session: Database session for user lookup

    Returns:
        UserRead object for the authenticated user

    Raises:
        HTTPException: If token is invalid, expired, or user doesn't exist
    """
    token = credentials.credentials

    # Decode the token
    payload = decode_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Extract user information from token
    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Look up user in database (in a real implementation, we'd probably store user info in the JWT)
    # For now, we'll just return a minimal user representation
    # In practice, you might want to fetch user details from the database using user_id
    from datetime import datetime
    user_data = {
        "id": user_id,  # Keep as string since it might not be numeric
        "email": payload.get("email", ""),
        "username": payload.get("username", f"user_{user_id}"),
        "role": payload.get("role", "user"),
        "is_active": True,
        "created_at": payload.get("created_at", datetime.utcnow()),
        "updated_at": payload.get("updated_at", datetime.utcnow())
    }

    return UserRead(**user_data)

def verify_jwt_token(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> Dict:
    """
    Verify JWT token without fetching user details.

    Args:
        credentials: HTTP authorization credentials containing the JWT token

    Returns:
        Decoded token payload

    Raises:
        HTTPException: If token is invalid or expired
    """
    token = credentials.credentials

    payload = decode_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return payload

# Convenience function to create tokens (would typically be in auth service)
def create_access_token(data: dict, expires_delta: Optional[datetime.timedelta] = None):
    """
    Create access token (for testing purposes).

    Args:
        data: Data to encode in the token
        expires_delta: Token expiration time delta

    Returns:
        Encoded JWT token string
    """
    if not JWT_SECRET:
        raise ValueError("BETTER_AUTH_SECRET environment variable not set")

    to_encode = data.copy()
    if expires_delta:
        expire = datetime.datetime.utcnow() + expires_delta
    else:
        expire = datetime.datetime.utcnow() + datetime.timedelta(minutes=15)

    to_encode.update({"exp": expire})
    # Ensure the secret is properly handled
    encoded_jwt = jwt.encode(to_encode, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return encoded_jwt