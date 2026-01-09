# Data Model: Frontend Application & Authentication Flow

## User Entity

**Definition**: Represents a registered user in the system

**Fields**:
- `id`: Unique identifier for the user (string/UUID)
- `email`: User's email address (string, required, unique, valid email format)
- `name`: User's display name (string, optional)
- `createdAt`: Timestamp when the account was created (ISO date string)
- `updatedAt`: Timestamp when the account was last updated (ISO date string)

**Validation Rules**:
- Email must be unique across all users
- Email must follow valid email format
- Email must not be empty
- Name, if provided, must be between 1 and 100 characters

## Task Entity

**Definition**: Represents a task created by a user

**Fields**:
- `id`: Unique identifier for the task (string/UUID)
- `title`: Title of the task (string, required, max 200 characters)
- `description`: Detailed description of the task (string, optional, max 1000 characters)
- `status`: Current status of the task (string, required, values: "pending", "in-progress", "completed")
- `userId`: Reference to the user who owns this task (string/UUID, required)
- `createdAt`: Timestamp when the task was created (ISO date string)
- `updatedAt`: Timestamp when the task was last updated (ISO date string)

**Validation Rules**:
- Title must not be empty
- Title must be between 1 and 200 characters
- Description, if provided, must be between 1 and 1000 characters
- Status must be one of the allowed values
- User ID must reference an existing user
- User can only create, read, update, or delete their own tasks

## Session Entity

**Definition**: Represents an authenticated user session

**Fields**:
- `token`: JWT token for the session (string, required)
- `userId`: Reference to the user associated with this session (string/UUID, required)
- `expiresAt`: Timestamp when the token expires (ISO date string)
- `createdAt`: Timestamp when the session was created (ISO date string)

**Validation Rules**:
- Token must be a valid JWT format
- User ID must reference an existing user
- ExpiresAt must be in the future
- Session must be validated against the authentication system

## Authentication Token Entity

**Definition**: Represents a secure authentication token

**Fields**:
- `token`: The JWT token string (string, required)
- `userId`: Reference to the user associated with this token (string/UUID, required)
- `type`: Type of token (string, required, value: "bearer")
- `expiresAt`: Timestamp when the token expires (ISO date string)
- `createdAt`: Timestamp when the token was issued (ISO date string)

**Validation Rules**:
- Token must be a valid JWT format
- Token must not be expired at time of use
- User ID must reference an existing user
- Type must be "bearer"

## Relationships

**User → Task** (One-to-Many)
- A user can own multiple tasks
- A task belongs to exactly one user
- When a user is deleted, their tasks should also be deleted (cascading delete)

**User → Session** (One-to-Many)
- A user can have multiple active sessions
- A session belongs to exactly one user

**User → Authentication Token** (One-to-Many)
- A user can have multiple authentication tokens
- An authentication token belongs to exactly one user

## State Transitions

**Task Status Transitions**:
- `pending` → `in-progress` (when user starts working on task)
- `in-progress` → `completed` (when user finishes task)
- `completed` → `in-progress` (if user needs to reopen task)
- `in-progress` → `pending` (if user decides not to work on task)

## Data Constraints

- All timestamps must be in ISO 8601 format
- All string fields must be properly sanitized to prevent injection attacks
- User ID references must be validated against the user database
- Task ownership must be enforced at both the application and database levels
- Authentication tokens must be validated for each protected API request