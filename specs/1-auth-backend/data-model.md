# Data Model: Authenticated Backend & Data Layer

**Feature**: 1-auth-backend | **Date**: 2026-01-09 | **Plan**: [Link to plan](plan.md)

## Entity Relationships

```
User (1) <---> (Many) Task
```

## SQLModel Schemas

### User Model
```python
from sqlmodel import SQLModel, Field
from typing import Optional

class UserBase(SQLModel):
    email: str = Field(unique=True, index=True)
    username: str = Field(unique=True, index=True)

class User(UserBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    hashed_password: str
    is_active: bool = True

class UserCreate(UserBase):
    password: str

class UserRead(UserBase):
    id: int
```

### Task Model
```python
from sqlmodel import SQLModel, Field, Relationship
from typing import Optional
import datetime

class TaskBase(SQLModel):
    title: str = Field(min_length=1, max_length=100)
    description: Optional[str] = Field(default=None, max_length=500)
    is_completed: bool = False
    due_date: Optional[datetime.datetime] = None

class Task(TaskBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    created_at: datetime.datetime = Field(default=datetime.datetime.utcnow())
    updated_at: datetime.datetime = Field(default=datetime.datetime.utcnow())

    # Relationship to user
    user: User = Relationship(back_populates="tasks")

class TaskCreate(TaskBase):
    pass

class TaskRead(TaskBase):
    id: int
    user_id: int
    created_at: datetime.datetime
    updated_at: datetime.datetime

class TaskUpdate(SQLModel):
    title: Optional[str] = None
    description: Optional[str] = None
    is_completed: Optional[bool] = None
    due_date: Optional[datetime.datetime] = None
```

## Database Configuration

### Connection String
```
postgresql+psycopg2://username:password@ep-xxx.us-east-1.aws.neon.tech/dbname?sslmode=require
```

### Environment Variables
- `DATABASE_URL`: Connection string for Neon PostgreSQL
- `BETTER_AUTH_SECRET`: Secret key for JWT token verification

## Indexes

- User.email: Unique index for authentication
- User.username: Unique index for identification
- Task.user_id: Index for efficient user-based filtering
- Task.is_completed: Index for filtering completed tasks
- Task.due_date: Index for date-based queries

## Security Considerations

- User passwords must be hashed before storing
- JWT tokens must be validated for all authenticated endpoints
- All queries must enforce user_id filtering to prevent unauthorized access
- Task access is restricted to the owner user only