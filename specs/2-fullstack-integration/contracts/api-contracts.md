# API Contracts: Full-Stack Integration, Security Hardening & Validation

## Security Validation Endpoints

### GET /api/auth/validate
**Description**: Validate an existing JWT token and return user information

**Headers**:
- Authorization: Bearer {valid_jwt_token}

**Response (200 OK)**:
```json
{
  "user": {
    "id": "uuid-string",
    "email": "user@example.com",
    "name": "John Doe",
    "createdAt": "2026-01-09T10:00:00Z"
  },
  "valid": true,
  "expiresAt": "2026-01-09T10:30:00Z"
}
```

**Response (401 Unauthorized)**:
```json
{
  "error": {
    "code": "INVALID_TOKEN",
    "message": "Invalid or expired token"
  }
}
```

**Validation**:
- Token must be present in Authorization header
- Token must be a valid JWT format
- Token must not be expired
- Token signature must be valid against shared secret

## User Isolation Validation Endpoints

### GET /api/tasks (for validation)
**Description**: Retrieve user's own tasks (validation of user isolation)

**Headers**:
- Authorization: Bearer {valid_jwt_token}

**Response (200 OK)**:
```json
{
  "tasks": [
    {
      "id": "uuid-string",
      "title": "Task title",
      "description": "Task description",
      "status": "pending",
      "userId": "user-uuid",  // Should match authenticated user
      "createdAt": "2026-01-09T10:00:00Z",
      "updatedAt": "2026-01-09T10:00:00Z"
    }
  ]
}
```

**Response (401 Unauthorized)**:
```json
{
  "error": {
    "code": "UNAUTHORIZED",
    "message": "Missing or invalid authentication token"
  }
}
```

**Validation**:
- User must be authenticated
- Only returns tasks belonging to authenticated user
- Does not expose other users' tasks

## Token Validation Requirements

### All Protected Endpoints
For all endpoints requiring authentication, the following validation must occur:

**Required Headers**:
- Authorization: Bearer {jwt_token}

**Validation Sequence**:
1. Check that Authorization header is present
2. Verify that header value starts with "Bearer "
3. Validate JWT token format
4. Verify token signature against shared secret
5. Check that token has not expired
6. Extract and validate user identity from token

**Response (401 Unauthorized) for any validation failure**:
```json
{
  "error": {
    "code": "UNAUTHORIZED",
    "message": "Authentication required"
  }
}
```

## Error Response Format

All error responses follow this format:

**Response (4xx/5xx)**:
```json
{
  "error": {
    "code": "error-code",
    "message": "Descriptive error message",
    "timestamp": "2026-01-09T10:00:00Z"
  }
}
```

## Security Validation Scenarios

### Unauthorized Access Attempt
**Request**:
```
GET /api/tasks HTTP/1.1
Host: localhost:8000
```

**Expected Response**:
```
HTTP/1.1 401 Unauthorized
Content-Type: application/json

{
  "error": {
    "code": "UNAUTHORIZED",
    "message": "Authentication required"
  }
}
```

### Invalid Token Access Attempt
**Request**:
```
GET /api/tasks HTTP/1.1
Host: localhost:8000
Authorization: Bearer invalid.token.format
```

**Expected Response**:
```
HTTP/1.1 401 Unauthorized
Content-Type: application/json

{
  "error": {
    "code": "INVALID_TOKEN",
    "message": "Invalid or expired token"
  }
}
```

### Expired Token Access Attempt
**Request**:
```
GET /api/tasks HTTP/1.1
Host: localhost:8000
Authorization: Bearer expired_jwt_token_here
```

**Expected Response**:
```
HTTP/1.1 401 Unauthorized
Content-Type: application/json

{
  "error": {
    "code": "TOKEN_EXPIRED",
    "message": "Token has expired"
  }
}
```

## Cross-User Access Validation

### Attempt to Access Another User's Resource
**Scenario**: User A tries to access a resource that belongs to User B

**Request**:
```
GET /api/tasks/some-task-owned-by-user-b HTTP/1.1
Host: localhost:8000
Authorization: Bearer valid_token_for_user_a
```

**Expected Response**:
```
HTTP/1.1 403 Forbidden  # or 404 Not Found to avoid revealing existence
Content-Type: application/json

{
  "error": {
    "code": "FORBIDDEN",
    "message": "Access to resource denied"
  }
}
```

## Common Security Validation Headers

### Required Security Headers for All Responses
- X-Content-Type-Options: nosniff
- X-Frame-Options: DENY
- X-XSS-Protection: 1; mode=block
- Strict-Transport-Security: max-age=31536000; includeSubDomains

## Validation Requirements Summary

### JWT Validation Requirements
- [ ] Verify token signature against shared secret
- [ ] Validate token expiration (exp claim)
- [ ] Validate token issuer (iss claim) if present
- [ ] Validate token audience (aud claim) if present
- [ ] Verify token is not in revocation list if applicable

### User Isolation Requirements
- [ ] Filter all queries by authenticated user ID
- [ ] Validate resource ownership before allowing access
- [ ] Return 403/404 for unauthorized resource access
- [ ] Log access attempts for security monitoring

### Error Handling Requirements
- [ ] Return consistent error format
- [ ] Include appropriate HTTP status codes
- [ ] Avoid revealing sensitive information in error messages
- [ ] Log security-related errors for monitoring