from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session
from typing import Dict
from datetime import timedelta
from pydantic import BaseModel
import os
from ..database.database import get_session
from ..models.user import UserLogin, UserRead
from ..middleware.jwt_middleware import create_access_token, verify_jwt_token
from ..config import settings
from ..auth.dependencies import get_current_user, require_authenticated_user
from ..auth.schemas import UNAUTHORIZED_ERROR

router = APIRouter()

@router.post("/sign-in", response_model=Dict[str, str])
def sign_in(
    *,
    form_data: OAuth2PasswordRequestForm = Depends(),
    session: Session = Depends(get_session)
):
    """
    User sign in endpoint that returns a JWT token.

    Args:
        form_data: Login credentials (username and password)
        session: Database session

    Returns:
        Dictionary containing access token and token type
    """
    # For this implementation, we'll simulate login validation
    # In a real Better Auth integration, this would be handled by Better Auth
    username = form_data.username
    password = form_data.password

    # In a real implementation, you would validate the user against your database
    # For now, we'll just return a token with the user info
    if not username or not password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username and password are required"
        )

    # Create a token with user information
    # For this demo, we'll use a static numeric ID as string (in a real implementation, this would come from DB)
    user_info = {
        "sub": "1",  # Using numeric ID 1 as string for demo purposes
        "username": username,
        "email": f"{username}@example.com",  # In real implementation, get from DB
        "role": "user"
    }

    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data=user_info, expires_delta=access_token_expires
    )

    return {
        "token": access_token,  # Changed to match frontend expectation
        "access_token": access_token,
        "token_type": "bearer"
    }


class SignUpRequest(BaseModel):
    email: str
    password: str
    name: str = None

@router.post("/sign-up", response_model=Dict[str, str])
def sign_up(
    *,
    sign_up_data: SignUpRequest,
    session: Session = Depends(get_session)
):
    """
    User sign up endpoint that creates a new user and returns a JWT token.

    Args:
        sign_up_data: Sign up data (email, password, name)
        session: Database session

    Returns:
        Dictionary containing access token and token type
    """
    # For this implementation, we'll simulate user creation
    # In a real Better Auth integration, this would be handled by Better Auth
    email = sign_up_data.email
    password = sign_up_data.password
    name = sign_up_data.name

    if not email or not password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email and password are required"
        )

    # In a real implementation, you would create a new user in your database
    # For now, we'll just return a token with the user info
    user_info = {
        "sub": "2",  # Using numeric ID 2 as string for demo purposes
        "username": name or email.split('@')[0],  # Use name if provided, else derive from email
        "email": email,
        "role": "user"
    }

    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data=user_info, expires_delta=access_token_expires
    )

    return {
        "token": access_token,  # Changed to match frontend expectation
        "access_token": access_token,
        "token_type": "bearer"
    }


@router.get("/verify-token")
def verify_token(
    current_user: dict = Depends(verify_jwt_token)
):
    """
    Verify if the provided JWT token is valid.

    Args:
        current_user: Decoded JWT token payload (from middleware)

    Returns:
        User information from the token
    """
    return {
        "user_id": current_user.get("sub"),
        "username": current_user.get("username"),
        "email": current_user.get("email"),
        "valid": True
    }


@router.get("/validate", response_model=Dict)
def validate_token_endpoint(current_user: dict = Depends(get_current_user)):
    """
    Validate an existing JWT token and return user information.

    Args:
        current_user: Currently authenticated user (validated via JWT)

    Returns:
        Dictionary containing user information and token validity status
    """
    from datetime import datetime, timedelta

    return {
        "user": {
            "id": current_user.get("sub", ""),
            "email": current_user.get("email", ""),
            "username": current_user.get("username", ""),
        },
        "valid": True,
        "expiresAt": (datetime.utcnow() + timedelta(minutes=30)).isoformat()
    }


@router.get("/me", response_model=dict)
def get_current_user_profile(
    current_user: dict = Depends(get_current_user)
):
    """
    Get information about the currently authenticated user.

    Args:
        current_user: Current authenticated user (from JWT token)

    Returns:
        User information
    """
    # Return the user info obtained from the JWT token via our dependency
    return {
        "id": current_user.get("sub", ""),
        "email": current_user.get("email", ""),
        "username": current_user.get("username", ""),
        "role": current_user.get("role", "user")
    }


@router.post("/logout")
def logout():
    """
    User logout endpoint.
    In a real implementation with JWT, this might involve token blacklisting.
    """
    return {"message": "Successfully logged out"}


@router.post("/sign-out")
def sign_out():
    """
    User sign out endpoint (alias for logout).
    Matches frontend expectations for sign-out functionality.
    """
    return {"message": "Successfully signed out"}