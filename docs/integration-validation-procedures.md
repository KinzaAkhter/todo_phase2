# Integration Validation Procedures

## Overview
This document describes the procedures for validating the integration between frontend and backend authentication systems, ensuring JWT tokens are properly validated, user data isolation is enforced, and all security requirements are met.

## Prerequisites
- Backend server running on `http://localhost:8000`
- Frontend server running on `http://localhost:3000`
- Valid JWT secret configured in both backend and frontend environments
- Python 3.8+ and Node.js 18+ installed

## Environment Configuration
Ensure the following environment variables are consistent between frontend and backend:

### Backend (.env)
```env
BETTER_AUTH_SECRET=your-super-secret-jwt-key-here-make-it-long-and-random
```

### Frontend (.env.local)
```env
NEXT_PUBLIC_BETTER_AUTH_SECRET=your-super-secret-jwt-key-here-make-it-long-and-random
```

## Validation Procedures

### 1. End-to-End Authentication Flow
**Objective**: Verify that the complete authentication flow works from frontend to backend.

**Steps**:
1. Navigate to the frontend application
2. Register a new user account
3. Verify registration succeeds and JWT token is stored
4. Log in with the created account
5. Verify authentication succeeds and token is updated
6. Access protected routes (e.g., dashboard, tasks)
7. Verify that the backend validates the JWT token

**Expected Results**:
- Registration completes successfully with 200 response
- JWT token is stored in localStorage
- Protected endpoints return 200 with valid data
- All requests to backend include valid Authorization header

### 2. Security Validation Tests

#### 2.1 Unauthorized Access Test
**Objective**: Verify that requests without valid JWT tokens are rejected.

**Steps**:
1. Try to access a protected endpoint without a JWT token
2. Verify that the backend returns 401 Unauthorized
3. Verify that the frontend handles this appropriately

**Expected Results**:
- Backend returns 401 Unauthorized with appropriate error message
- Frontend redirects to login page or shows appropriate error

#### 2.2 Invalid Token Test
**Objective**: Verify that requests with invalid JWT tokens are rejected.

**Steps**:
1. Modify the JWT token in localStorage to be invalid
2. Try to access a protected endpoint
3. Verify that the backend returns 401 Unauthorized
4. Verify that the frontend handles this appropriately

**Expected Results**:
- Backend returns 401 Unauthorized
- Frontend handles the error and prompts for re-authentication

#### 2.3 Expired Token Test
**Objective**: Verify that requests with expired JWT tokens are rejected.

**Steps**:
1. Use a JWT token that has expired
2. Try to access a protected endpoint
3. Verify that the backend returns 401 Unauthorized
4. Verify that the frontend handles this appropriately

**Expected Results**:
- Backend returns 401 Unauthorized
- Frontend handles the error and redirects to login

#### 2.4 Cross-User Data Access Test
**Objective**: Verify that users cannot access other users' data.

**Steps**:
1. Log in as User A
2. Note the ID of a task created by User A
3. Log out and log in as User B
4. Try to access User A's task using its ID
5. Verify that the backend rejects the request

**Expected Results**:
- Backend returns 403 Forbidden or 404 Not Found
- User B cannot access User A's data

### 3. Error Handling Validation

#### 3.1 Backend Unavailability
**Objective**: Verify error handling when backend is unavailable.

**Steps**:
1. Stop the backend server
2. Perform actions requiring backend communication
3. Verify that the frontend displays appropriate error messages

**Expected Results**:
- Frontend shows network error message
- No crash or unhandled exceptions

#### 3.2 JWT Verification Failures
**Objective**: Verify handling of JWT verification failures.

**Steps**:
1. Temporarily change the JWT secret in the backend
2. Try to make authenticated requests
3. Verify that the frontend handles the authentication failure

**Expected Results**:
- User is prompted to re-authenticate
- Invalid tokens are cleared from storage

### 4. Performance Validation
**Objective**: Verify JWT validation performance.

**Steps**:
1. Make multiple concurrent authenticated requests
2. Measure response times for JWT validation
3. Verify that validation completes under 50ms for 95% of requests

**Expected Results**:
- JWT validation completes quickly (sub-50ms)
- System maintains stability under load

## Automated Testing

### Running Backend Integration Tests
```bash
cd backend
pytest tests/integration/ -v
```

### Running Frontend Integration Tests
```bash
cd frontend
npm run test
# or
yarn test
```

### Running Complete End-to-End Tests
```bash
# Make sure both backend and frontend servers are running
# Then run the integration tests
cd backend
python -m pytest tests/integration/test_full_integration.py -v
```

## Common Issues and Troubleshooting

### Issue: JWT Secret Mismatch
**Symptoms**: Authentication works on frontend but backend rejects requests
**Solution**: Verify that `BETTER_AUTH_SECRET` is identical in both backend and frontend environments

### Issue: Cross-Origin Requests Blocked
**Symptoms**: Frontend cannot communicate with backend
**Solution**: Ensure backend CORS settings allow frontend origin

### Issue: User Data Not Isolated
**Symptoms**: Users can see each other's data
**Solution**: Verify that all database queries filter by authenticated user ID

### Issue: Token Expiration Not Handled
**Symptoms**: Expired tokens continue to work or cause unhandled errors
**Solution**: Verify JWT validation middleware checks expiration times

## Security Considerations

### JWT Token Security
- Use strong, randomly generated secrets (minimum 32 characters)
- Store tokens securely (avoid XSS vulnerabilities)
- Validate all token claims
- Consider token binding to prevent replay attacks

### User Isolation
- Always verify user ownership of resources
- Implement proper authorization checks
- Use UUIDs or other non-predictable IDs
- Log access attempts for monitoring

### Frontend Security
- Sanitize user inputs before sending to backend
- Protect against XSS attacks
- Secure token storage and transmission
- Validate responses from backend

## Compliance Checklist

- [ ] Authentication flow works end-to-end (login → JWT → API access)
- [ ] All API endpoints reject requests without valid JWT (401 Unauthorized)
- [ ] Invalid or expired tokens are handled correctly
- [ ] Cross-user data access is prevented
- [ ] Frontend and backend behavior matches all defined specs
- [ ] Error conditions are handled gracefully
- [ ] JWT secret is consistent across services
- [ ] User data isolation is enforced
- [ ] Performance requirements are met (sub-50ms JWT validation)
- [ ] Security audit passes all validation tests