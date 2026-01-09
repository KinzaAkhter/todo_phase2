# API Contracts: Frontend Application & Authentication Flow

## Authentication Endpoints

### POST /api/auth/sign-up
**Description**: Register a new user account

**Request**:
```json
{
  "email": "user@example.com",
  "password": "securePassword123",
  "name": "John Doe"
}
```

**Response (201 Created)**:
```json
{
  "user": {
    "id": "uuid-string",
    "email": "user@example.com",
    "name": "John Doe",
    "createdAt": "2026-01-09T10:00:00Z"
  },
  "token": "jwt-token-string"
}
```

**Validation**:
- Email must be valid format
- Password must be at least 8 characters
- Email must be unique

### POST /api/auth/sign-in
**Description**: Authenticate user and return JWT token

**Request**:
```json
{
  "email": "user@example.com",
  "password": "securePassword123"
}
```

**Response (200 OK)**:
```json
{
  "user": {
    "id": "uuid-string",
    "email": "user@example.com",
    "name": "John Doe",
    "createdAt": "2026-01-09T10:00:00Z"
  },
  "token": "jwt-token-string"
}
```

**Validation**:
- Email and password combination must be valid
- Return 401 for invalid credentials

### POST /api/auth/sign-out
**Description**: End user session

**Request**: (No body required)
**Headers**:
- Authorization: Bearer {token}

**Response (200 OK)**:
```json
{
  "message": "Successfully signed out"
}
```

## Task Management Endpoints

### GET /api/tasks
**Description**: Retrieve user's tasks

**Headers**:
- Authorization: Bearer {token}

**Response (200 OK)**:
```json
{
  "tasks": [
    {
      "id": "uuid-string",
      "title": "Task title",
      "description": "Task description",
      "status": "pending|in-progress|completed",
      "userId": "user-uuid",
      "createdAt": "2026-01-09T10:00:00Z",
      "updatedAt": "2026-01-09T10:00:00Z"
    }
  ]
}
```

**Validation**:
- User must be authenticated
- Only return tasks owned by the authenticated user

### POST /api/tasks
**Description**: Create a new task

**Headers**:
- Authorization: Bearer {token}

**Request**:
```json
{
  "title": "New task title",
  "description": "Task description",
  "status": "pending"
}
```

**Response (201 Created)**:
```json
{
  "id": "uuid-string",
  "title": "New task title",
  "description": "Task description",
  "status": "pending",
  "userId": "user-uuid",
  "createdAt": "2026-01-09T10:00:00Z",
  "updatedAt": "2026-01-09T10:00:00Z"
}
```

**Validation**:
- User must be authenticated
- Title is required and must be between 1-200 characters
- Status must be one of: "pending", "in-progress", "completed"

### GET /api/tasks/{id}
**Description**: Retrieve a specific task

**Headers**:
- Authorization: Bearer {token}

**Response (200 OK)**:
```json
{
  "id": "uuid-string",
  "title": "Task title",
  "description": "Task description",
  "status": "pending",
  "userId": "user-uuid",
  "createdAt": "2026-01-09T10:00:00Z",
  "updatedAt": "2026-01-09T10:00:00Z"
}
```

**Validation**:
- User must be authenticated
- Task must exist and belong to the authenticated user
- Return 404 if task doesn't exist
- Return 403 if task doesn't belong to user

### PUT /api/tasks/{id}
**Description**: Update a specific task

**Headers**:
- Authorization: Bearer {token}

**Request**:
```json
{
  "title": "Updated task title",
  "description": "Updated task description",
  "status": "in-progress"
}
```

**Response (200 OK)**:
```json
{
  "id": "uuid-string",
  "title": "Updated task title",
  "description": "Updated task description",
  "status": "in-progress",
  "userId": "user-uuid",
  "createdAt": "2026-01-09T10:00:00Z",
  "updatedAt": "2026-01-09T10:00:00Z"
}
```

**Validation**:
- User must be authenticated
- Task must exist and belong to the authenticated user
- Return 404 if task doesn't exist
- Return 403 if task doesn't belong to user

### DELETE /api/tasks/{id}
**Description**: Delete a specific task

**Headers**:
- Authorization: Bearer {token}

**Response (200 OK)**:
```json
{
  "message": "Task deleted successfully"
}
```

**Validation**:
- User must be authenticated
- Task must exist and belong to the authenticated user
- Return 404 if task doesn't exist
- Return 403 if task doesn't belong to user

## Error Response Format

All error responses follow this format:

**Response (4xx/5xx)**:
```json
{
  "error": {
    "message": "Descriptive error message",
    "code": "error-code",
    "timestamp": "2026-01-09T10:00:00Z"
  }
}
```

## Common Error Codes

- `400 Bad Request`: Invalid request format or validation error
- `401 Unauthorized`: Missing or invalid authentication token
- `403 Forbidden`: User doesn't have permission to access resource
- `404 Not Found`: Requested resource doesn't exist
- `422 Unprocessable Entity`: Request validation failed
- `500 Internal Server Error`: Server-side error