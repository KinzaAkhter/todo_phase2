from typing import Dict, Optional, List
from fastapi import HTTPException, status
from ..models.user import UserRead
from ..models.task import TaskRead
from ..middleware.jwt_middleware import decode_token
import logging
import os


def validate_user_owns_resource(user: UserRead, resource: Dict) -> bool:
    """
    Validate that the authenticated user owns a specific resource.

    Args:
        user: The authenticated user
        resource: The resource to check ownership for

    Returns:
        True if user owns the resource, False otherwise
    """
    if hasattr(resource, 'user_id'):
        return str(resource.user_id) == str(user.id)
    elif isinstance(resource, dict) and 'user_id' in resource:
        return str(resource['user_id']) == str(user.id)
    elif hasattr(resource, 'owner_id'):
        return str(resource.owner_id) == str(user.id)
    elif isinstance(resource, dict) and 'owner_id' in resource:
        return str(resource['owner_id']) == str(user.id)

    # If no user identification found in resource, assume ownership check failed
    return False


def filter_resources_by_user(resources: List[Dict], user: UserRead) -> List[Dict]:
    """
    Filter a list of resources to only include those owned by the authenticated user.

    Args:
        resources: List of resources to filter
        user: The authenticated user

    Returns:
        List of resources owned by the user
    """
    filtered_resources = []
    for resource in resources:
        if validate_user_owns_resource(user, resource):
            filtered_resources.append(resource)
    return filtered_resources


def validate_token_expiration(token: str) -> bool:
    """
    Validate that a JWT token has not expired.

    Args:
        token: JWT token string

    Returns:
        True if token is not expired, False otherwise
    """
    from jwt.exceptions import ExpiredSignatureError

    try:
        # This will raise ExpiredSignatureError if the token is expired
        payload = decode_token(token)
        if payload is None:
            return False

        # Additional checks could be performed here
        # Check if 'exp' claim exists and is in the future
        import datetime
        current_time = datetime.datetime.utcnow()

        if 'exp' in payload:
            exp_time = datetime.datetime.fromtimestamp(payload['exp'])
            if current_time >= exp_time:
                return False

        return True
    except ExpiredSignatureError:
        # Token is expired
        return False
    except Exception:
        # Other validation errors
        return False


def validate_malformed_token(token: str) -> bool:
    """
    Validate that a JWT token is properly formatted.

    Args:
        token: JWT token string

    Returns:
        True if token is properly formatted, False otherwise
    """
    if not token or not isinstance(token, str):
        return False

    # Check if token has correct JWT format (header.payload.signature)
    parts = token.split('.')
    if len(parts) != 3:
        return False

    # Check if each part is valid base64
    import base64
    try:
        for part in parts:
            # Add padding if necessary for base64 decoding
            padded_part = part + '=' * (4 - len(part) % 4)
            base64.b64decode(padded_part)
    except Exception:
        return False

    return True


def log_authentication_failure(request_details: Dict, reason: str):
    """
    Log authentication failures for security monitoring.

    Args:
        request_details: Details about the request that failed authentication
        reason: Reason for the authentication failure
    """
    import json
    # Log with structured format for security monitoring
    log_entry = {
        "timestamp": datetime.datetime.utcnow().isoformat(),
        "event": "auth_failure",
        "reason": reason,
        "request_details": request_details,
        "severity": "HIGH"
    }
    logging.warning(json.dumps(log_entry))


def log_security_event(event_type: str, details: Dict, severity: str = "MEDIUM"):
    """
    Log security-related events.

    Args:
        event_type: Type of security event (e.g., "token_validation_failed", "cross_user_access")
        details: Details about the security event
        severity: Severity level (LOW, MEDIUM, HIGH, CRITICAL)
    """
    import json
    log_entry = {
        "timestamp": datetime.datetime.utcnow().isoformat(),
        "event": event_type,
        "details": details,
        "severity": severity
    }
    if severity == "CRITICAL":
        logging.critical(json.dumps(log_entry))
    elif severity == "HIGH":
        logging.error(json.dumps(log_entry))
    else:
        logging.warning(json.dumps(log_entry))


def validate_cross_user_access_attempt(user: UserRead, target_user_id: str) -> bool:
    """
    Validate if a user is attempting to access another user's data.

    Args:
        user: The authenticated user
        target_user_id: The ID of the user whose data is being accessed

    Returns:
        True if the user is trying to access another user's data, False otherwise
    """
    return str(user.id) != str(target_user_id)


def check_user_permissions(user: UserRead, required_permissions: List[str]) -> bool:
    """
    Check if a user has the required permissions.

    Args:
        user: The authenticated user
        required_permissions: List of permissions required

    Returns:
        True if user has all required permissions, False otherwise
    """
    # In a real implementation, this would check the user's role/permissions
    # For now, we'll just return True for all users
    return True


def sanitize_response_data(resource: Dict, user: UserRead) -> Dict:
    """
    Sanitize response data to remove sensitive information that shouldn't be exposed.

    Args:
        resource: The resource data to sanitize
        user: The requesting user

    Returns:
        Sanitized resource data
    """
    sanitized = resource.copy()

    # Remove sensitive fields that shouldn't be exposed
    sensitive_fields = ['password', 'hashed_password', 'salt', 'secret']
    for field in sensitive_fields:
        if field in sanitized:
            del sanitized[field]

    return sanitized