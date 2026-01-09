# Quickstart Guide: Full-Stack Integration, Security Hardening & Validation

## Prerequisites

- Python 3.8+ installed (for backend)
- Node.js 18+ installed (for frontend)
- pip for Python package management
- npm or yarn for JavaScript package management
- Git for version control

## Setup Instructions

### 1. Clone and Initialize the Project

```bash
# Clone the repository
git clone <repository-url>
cd <project-directory>

# Navigate to backend and install dependencies
cd backend
pip install -r requirements.txt

# Navigate to frontend and install dependencies
cd ../frontend
npm install
# or
yarn install
```

### 2. Environment Configuration

Create environment files for both backend and frontend:

**Backend (.env in backend/ directory):**
```env
# Database configuration
DATABASE_URL=sqlite:///./test.db

# Authentication Configuration
BETTER_AUTH_SECRET=your-super-secret-jwt-key-here-make-it-long-and-random
```

**Frontend (.env.local in frontend/ directory):**
```env
# Backend API URL
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000

# Authentication Configuration
NEXT_PUBLIC_BETTER_AUTH_SECRET=your-super-secret-jwt-key-here-make-it-long-and-random
```

### 3. Start the Applications

**Backend (in backend/ directory):**
```bash
# Start the backend server
python -m uvicorn src.main:app --reload --port 8000
```

**Frontend (in frontend/ directory):**
```bash
# Start the frontend development server
npm run dev
# or
yarn dev
```

The frontend will be available at http://localhost:3000 and the backend API at http://localhost:8000.

## Validation Steps

### 1. End-to-End Authentication Flow Test

1. Open the frontend application in your browser (http://localhost:3000)
2. Register a new user account using the sign-up form
3. Verify that registration completes successfully with JWT token stored
4. Log in with the created account
5. Verify that authentication succeeds and you're redirected to the dashboard
6. Create a new task to verify authenticated API access
7. Verify that the task is created successfully and appears in your task list

### 2. Security Validation Tests

#### Unauthorized Access Test
1. Log out of the application
2. Try to access the tasks page directly (http://localhost:3000/tasks)
3. Verify that you're redirected to the sign-in page

#### Invalid Token Test
1. Manually modify the JWT token in browser's localStorage
2. Refresh the page or navigate to a protected route
3. Verify that you're redirected to the sign-in page

#### Cross-User Data Access Test
1. Register two different user accounts
2. Log in as User A and create a task
3. Log out and log in as User B
4. Try to access User A's task directly using its URL
5. Verify that User B cannot access User A's task

### 3. Error Handling Validation

1. Temporarily stop the backend server
2. Try to perform an action that requires API communication
3. Verify that appropriate error messages are displayed
4. Restart the backend server
5. Verify that the application recovers gracefully

## Troubleshooting

### Common Issues

**Issue**: Authentication works on frontend but backend rejects requests
- **Solution**: Verify that `BETTER_AUTH_SECRET` is identical in both backend and frontend environments

**Issue**: "401 Unauthorized" errors despite valid login
- **Solution**: Check that the JWT token is properly included in request headers

**Issue**: Users can access other users' data
- **Solution**: Verify that all database queries filter by authenticated user ID

**Issue**: "Network Error" messages
- **Solution**: Verify that the backend server is running and accessible at the configured URL

## Next Steps

1. Implement refresh token functionality for extended sessions
2. Add additional security measures like rate limiting
3. Implement comprehensive logging and monitoring
4. Add unit and integration tests for all components
5. Deploy to a staging environment for further validation