# Quickstart Guide: Authenticated Backend & Data Layer

**Feature**: 1-auth-backend | **Date**: 2026-01-09 | **Plan**: [Link to plan](plan.md)

## Getting Started

This guide walks you through setting up and running the authenticated backend for the todo application.

### Prerequisites

- Python 3.11+
- pip package manager
- Access to Neon Serverless PostgreSQL database
- Better Auth JWT secret key

### Installation

1. **Clone the repository** (if applicable):
   ```bash
   git clone <repository-url>
   cd <repository-directory>
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install fastapi uvicorn sqlmodel pyjwt python-multipart psycopg2-binary
   ```

4. **Set up environment variables**:
   Create a `.env` file with the following variables:
   ```
   DATABASE_URL=postgresql+psycopg2://username:password@ep-xxx.us-east-1.aws.neon.tech/dbname?sslmode=require
   BETTER_AUTH_SECRET=your_better_auth_secret_here
   ```

### Running the Backend

1. **Start the development server**:
   ```bash
   uvicorn backend.src.main:app --reload
   ```

2. **Access the API**:
   - API documentation: http://localhost:8000/docs
   - Health check: GET http://localhost:8000/health

### API Usage Examples

**Authentication required**: All task endpoints require a valid JWT token in the Authorization header.

1. **Get user's tasks**:
   ```bash
   curl -H "Authorization: Bearer YOUR_JWT_TOKEN" \
        http://localhost:8000/tasks
   ```

2. **Create a new task**:
   ```bash
   curl -X POST -H "Authorization: Bearer YOUR_JWT_TOKEN" \
        -H "Content-Type: application/json" \
        -d '{"title":"Sample task","description":"Task description"}' \
        http://localhost:8000/tasks
   ```

3. **Update a task**:
   ```bash
   curl -X PUT -H "Authorization: Bearer YOUR_JWT_TOKEN" \
        -H "Content-Type: application/json" \
        -d '{"title":"Updated task title","is_completed":true}' \
        http://localhost:8000/tasks/1
   ```

### Configuration

- **Database**: Update `DATABASE_URL` in environment variables
- **JWT Secret**: Set `BETTER_AUTH_SECRET` to match your Better Auth configuration
- **Port**: Change port by modifying uvicorn command (add `--port 8001` for port 8001)

### Development

1. **Run tests**:
   ```bash
   pytest tests/
   ```

2. **Database migrations**: SQLModel will handle automatic table creation in development
   - Production deployments will require proper migration strategies

### Troubleshooting

- **JWT Validation Errors**: Verify that `BETTER_AUTH_SECRET` matches your Better Auth configuration
- **Database Connection Issues**: Check that the `DATABASE_URL` is correct and accessible
- **User Access Issues**: Confirm that JWT tokens contain the required user claims
- **API Documentation**: Visit `/docs` endpoint to interact with the API interface