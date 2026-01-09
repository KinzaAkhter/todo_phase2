# Authenticated Todo Backend

This is a secure, multi-user todo application backend built with FastAPI and SQLModel, featuring JWT-based authentication and user-isolated data access.

## Features

- Secure JWT-based authentication
- User-isolated task management
- RESTful API endpoints
- PostgreSQL database with SQLModel ORM
- Neon Serverless PostgreSQL ready

## Tech Stack

- Python 3.11+
- FastAPI
- SQLModel
- PyJWT
- PostgreSQL (Neon Serverless ready)

## Installation

1. Clone the repository
2. Navigate to the backend directory
3. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Set up environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your actual database URL and JWT secret
   ```

## Environment Variables

- `DATABASE_URL`: PostgreSQL connection string (defaults to SQLite for development)
- `BETTER_AUTH_SECRET`: JWT secret key for token signing/verification
- `ENVIRONMENT`: Environment type (development, production)

## Running the Application

```bash
# With uvicorn directly
uvicorn src.main:app --reload

# Or run the main module
python -m src.main
```

## Database Initialization

The database tables are automatically created when the application starts up. Alternatively, you can initialize the database manually:

```bash
python init_db.py
```

This script will create all necessary tables (users and tasks) in your configured database.

## API Documentation

Once the application is running, visit:
- Interactive API docs: http://localhost:8000/docs
- Alternative API docs: http://localhost:8000/redoc

## Testing

Run the tests with pytest:

```bash
cd backend
python -m pytest tests/
```

## API Endpoints

### Authentication
- `POST /api/v1/login` - User login
- `GET /api/v1/verify-token` - Verify JWT token
- `GET /api/v1/me` - Get current user info
- `POST /api/v1/logout` - User logout

### Tasks
- `GET /api/v1/tasks` - Get user's tasks
- `POST /api/v1/tasks` - Create a new task
- `GET /api/v1/tasks/{task_id}` - Get a specific task
- `PUT /api/v1/tasks/{task_id}` - Update a task
- `DELETE /api/v1/tasks/{task_id}` - Delete a task
- `GET /api/v1/tasks/stats` - Get task statistics

## Security

- All task endpoints require valid JWT authentication
- Users can only access their own tasks
- JWT tokens are validated using the BETTER_AUTH_SECRET
- Passwords should be hashed before storage (in a complete implementation)

## Database Models

### User
- id (int, primary key)
- email (str, unique, indexed)
- username (str, unique, indexed)
- hashed_password (str)
- is_active (bool)
- role (UserRole)
- created_at (datetime)
- updated_at (datetime)

### Task
- id (int, primary key)
- title (str, required, max 100 chars)
- description (str, optional, max 500 chars)
- is_completed (bool)
- due_date (datetime, optional)
- user_id (int, foreign key to user)
- created_at (datetime)
- updated_at (datetime)

## Architecture

The application follows a clean architecture pattern:

- `models/` - SQLModel database models
- `services/` - Business logic and database operations
- `api/` - API route definitions
- `middleware/` - Authentication and other middleware
- `database/` - Database connection and session management
- `config.py` - Application settings and configuration