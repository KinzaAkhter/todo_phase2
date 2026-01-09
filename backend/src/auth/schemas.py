from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime


class ErrorDetails(BaseModel):
    """Standard error details for authentication failures."""
    code: str
    message: str
    timestamp: datetime = datetime.now()
    details: Optional[Dict[str, Any]] = None


class ErrorResponse(BaseModel):
    """Standard error response format."""
    error: ErrorDetails


class ValidationErrorResponse(ErrorResponse):
    """Error response specifically for validation errors."""
    error: ErrorDetails
    validation_errors: Optional[Dict[str, str]] = None


class UnauthorizedErrorResponse(ErrorResponse):
    """Error response specifically for unauthorized access attempts."""
    error: ErrorDetails
    # Additional fields specific to auth errors can be added here if needed


class ForbiddenErrorResponse(ErrorResponse):
    """Error response specifically for forbidden access attempts."""
    error: ErrorDetails
    # Additional fields specific to permission errors can be added here if needed


# Predefined error responses
UNAUTHORIZED_ERROR = UnauthorizedErrorResponse(
    error=ErrorDetails(
        code="UNAUTHORIZED",
        message="Authentication required"
    )
)

FORBIDDEN_ERROR = ForbiddenErrorResponse(
    error=ErrorDetails(
        code="FORBIDDEN",
        message="Access to resource denied"
    )
)

INVALID_TOKEN_ERROR = ErrorResponse(
    error=ErrorDetails(
        code="INVALID_TOKEN",
        message="Invalid or expired token"
    )
)

TOKEN_EXPIRED_ERROR = ErrorResponse(
    error=ErrorDetails(
        code="TOKEN_EXPIRED",
        message="Token has expired"
    )
)

MALFORMED_TOKEN_ERROR = ErrorResponse(
    error=ErrorDetails(
        code="MALFORMED_TOKEN",
        message="Malformed token"
    )
)

CROSS_USER_ACCESS_ERROR = ForbiddenErrorResponse(
    error=ErrorDetails(
        code="CROSS_USER_ACCESS",
        message="Cross-user access not allowed"
    )
)


# Function to create error responses dynamically
def create_error_response(code: str, message: str, details: Optional[Dict[str, Any]] = None) -> ErrorResponse:
    """
    Create a standardized error response dynamically.

    Args:
        code: Error code
        message: Error message
        details: Additional error details

    Returns:
        Standardized error response
    """
    return ErrorResponse(
        error=ErrorDetails(
            code=code,
            message=message,
            details=details
        )
    )


def create_validation_error_response(code: str, message: str, validation_errors: Optional[Dict[str, str]] = None) -> ValidationErrorResponse:
    """
    Create a standardized validation error response.

    Args:
        code: Error code
        message: Error message
        validation_errors: Dictionary of field-specific validation errors

    Returns:
        Standardized validation error response
    """
    return ValidationErrorResponse(
        error=ErrorDetails(
            code=code,
            message=message,
        ),
        validation_errors=validation_errors
    )


def create_unauthorized_error_response(message: str = "Authentication required") -> UnauthorizedErrorResponse:
    """
    Create a standardized unauthorized error response.

    Args:
        message: Error message

    Returns:
        Standardized unauthorized error response
    """
    return UnauthorizedErrorResponse(
        error=ErrorDetails(
            code="UNAUTHORIZED",
            message=message
        )
    )


def create_forbidden_error_response(message: str = "Access to resource denied") -> ForbiddenErrorResponse:
    """
    Create a standardized forbidden error response.

    Args:
        message: Error message

    Returns:
        Standardized forbidden error response
    """
    return ForbiddenErrorResponse(
        error=ErrorDetails(
            code="FORBIDDEN",
            message=message
        )
    )