# Data Model: Full-Stack Integration, Security Hardening & Validation

## Authentication Token Entity

**Definition**: Represents a JWT token with validation requirements and lifecycle management

**Fields**:
- `token`: The JWT token string (string, required)
- `userId`: Reference to the user associated with this token (string/UUID, required)
- `type`: Type of token (string, required, value: "access" or "refresh")
- `expiresAt`: Timestamp when the token expires (ISO date string, required)
- `createdAt`: Timestamp when the token was issued (ISO date string, required)
- `revoked`: Boolean indicating if token has been revoked (boolean, default: false)

**Validation Rules**:
- Token must be a valid JWT format
- Token must not be expired at time of use
- Token must not be revoked
- User ID must reference an existing user
- Type must be either "access" or "refresh"

## User Session Entity

**Definition**: Represents an authenticated session with associated token lifecycle management

**Fields**:
- `sessionId`: Unique identifier for the session (string/UUID, required)
- `userId`: Reference to the user associated with this session (string/UUID, required)
- `accessTokenId`: Reference to the current access token (string/UUID, required)
- `refreshTokenId`: Reference to the refresh token (string/UUID, required)
- `createdAt`: Timestamp when the session was created (ISO date string, required)
- `lastActiveAt`: Timestamp when the session was last used (ISO date string, required)
- `isActive`: Boolean indicating if session is currently active (boolean, default: true)

**Validation Rules**:
- Session ID must be unique
- User ID must reference an existing user
- Access token ID must reference an existing, valid access token
- Refresh token ID must reference an existing, valid refresh token
- Session must be active to be used
- Last active time must be updated regularly

## API Request Entity

**Definition**: Represents a request with authentication headers and validation requirements

**Fields**:
- `requestId`: Unique identifier for the request (string/UUID, required)
- `method`: HTTP method (string, required, values: "GET", "POST", "PUT", "DELETE", etc.)
- `path`: Request path (string, required)
- `headers`: Request headers including authorization (object, required)
- `timestamp`: When the request was received (ISO date string, required)
- `authenticatedUserId`: User ID if request was authenticated (string/UUID, optional)
- `statusCode`: HTTP response status code (number, optional)
- `responseTime`: Time taken to process request (number in ms, optional)

**Validation Rules**:
- Request ID must be unique
- Method must be a valid HTTP method
- Headers must include proper authorization if endpoint requires authentication
- Authenticated user ID must reference an existing user if present
- Status code must be a valid HTTP status code

## Error Response Entity

**Definition**: Represents standardized error responses for authentication failures

**Fields**:
- `errorId`: Unique identifier for the error (string/UUID, required)
- `errorCode`: Machine-readable error code (string, required)
- `errorMessage`: Human-readable error message (string, required)
- `timestamp`: When the error occurred (ISO date string, required)
- `requestId`: Reference to the associated request (string/UUID, required)
- `statusCode`: HTTP status code for the error response (number, required)
- `details`: Additional error details (object, optional)

**Validation Rules**:
- Error ID must be unique
- Error code must be a predefined value
- Error message must be non-empty
- Status code must be an error status code (400-599)
- Request ID must reference an existing request

## Relationships

**User → Authentication Token** (One-to-Many)
- A user can have multiple tokens simultaneously
- A token belongs to exactly one user
- When a user is deleted, their tokens should also be invalidated

**User → User Session** (One-to-Many)
- A user can have multiple active sessions
- A session belongs to exactly one user
- When a user is deleted, their sessions should be terminated

**Authentication Token → User Session** (One-to-One)
- Each session is associated with one access token and one refresh token
- Tokens are linked to sessions for lifecycle management

**API Request → Error Response** (One-to-Zero-or-One)
- An API request may result in an error response
- An error response is associated with exactly one request

## Validation Constraints

**JWT Token Validation**:
- Signature must be valid against the shared secret
- Expiration time must be in the future (considering clock skew)
- Issuer claim must match the expected value
- Audience claim must match the expected value (if present)
- Subject claim must correspond to a valid user

**User Isolation Requirements**:
- All queries must be filtered by the authenticated user ID
- Resources accessed must be owned by the authenticated user
- Cross-user access attempts must be rejected
- User-specific data must be properly isolated

**Security Validation**:
- Requests without valid authentication must return 401 Unauthorized
- Requests with expired tokens must return 401 Unauthorized
- Requests with malformed tokens must return 401 Unauthorized
- Requests attempting cross-user access must return 403 Forbidden

## Data Lifecycle

**Token Lifecycle**:
1. Token is generated upon successful authentication
2. Token is validated on each protected request
3. Token expires after the specified duration
4. Token can be revoked before expiration
5. Expired or revoked tokens become invalid

**Session Lifecycle**:
1. Session is created upon successful authentication
2. Session is validated on each request requiring authentication
3. Session is marked as inactive upon logout
4. Session data is eventually purged based on retention policy