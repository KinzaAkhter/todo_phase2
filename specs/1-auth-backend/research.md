# Research: Authenticated Backend & Data Layer

**Feature**: 1-auth-backend | **Date**: 2026-01-09 | **Plan**: [Link to plan](plan.md)

## Technical Research Findings

### JWT Authentication Implementation

Based on the requirement to use JWT tokens issued by Better Auth, we need to implement middleware that:
- Extracts and validates JWT tokens from Authorization headers
- Decodes the token using the shared secret (`BETTER_AUTH_SECRET`)
- Extracts user identity information from the token payload
- Makes user identity available to API endpoints

#### JWT Payload Structure
Expected JWT claims:
- `sub`: Subject (user identifier)
- `exp`: Expiration timestamp
- `iat`: Issued at timestamp
- `user`: User information (email, username, etc.)

### FastAPI Middleware Approach

We'll implement a dependency that can be used across all protected endpoints:

```python
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt
from typing import Dict

security = HTTPBearer()

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> Dict:
    try:
        token = credentials.credentials
        payload = jwt.decode(token, settings.better_auth_secret, algorithms=["HS256"])
        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials"
            )
        return payload
    except jwt.JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials"
        )
```

### SQLModel Query Patterns

For enforcing user-based filtering, all queries must include a user_id filter:

```python
# Safe query pattern
tasks = session.exec(
    select(Task).where(Task.user_id == current_user_id)
).all()

# Unsafe query pattern (to avoid)
tasks = session.exec(select(Task)).all()  # Missing user filter!
```

### Neon PostgreSQL Considerations

- Neon Serverless PostgreSQL supports standard PostgreSQL features
- Connection pooling should be configured appropriately for the expected load
- SSL mode should be set to 'require' for security
- Consider using connection string parameters for optimal performance

### Security Best Practices

1. **Token Validation**: Always validate JWT signatures using the shared secret
2. **User Isolation**: Enforce user_id filters in all database queries
3. **Input Validation**: Validate all user inputs using Pydantic models
4. **Error Handling**: Don't expose sensitive information in error messages
5. **Rate Limiting**: Consider implementing rate limiting for API endpoints
6. **Logging**: Log security-relevant events without exposing sensitive data

### API Endpoint Design

RESTful endpoints for task management:
- `GET /tasks` - Retrieve current user's tasks
- `POST /tasks` - Create a new task for current user
- `GET /tasks/{task_id}` - Retrieve a specific task
- `PUT /tasks/{task_id}` - Update a specific task
- `DELETE /tasks/{task_id}` - Delete a specific task

Each endpoint will require authentication and enforce user ownership checks.