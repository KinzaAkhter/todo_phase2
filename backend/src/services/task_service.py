from sqlmodel import Session, select, and_, func
from typing import List, Optional
from ..models.task import Task, TaskCreate, TaskUpdate, TaskRead
from ..models.user import User

class TaskService:
    """
    Service class for handling task-related business logic and database operations.
    """

    @staticmethod
    def create_task(*, session: Session, task_create: TaskCreate, user_id: int) -> TaskRead:
        """
        Create a new task for a specific user.

        Args:
            session: Database session
            task_create: Task creation data
            user_id: ID of the user creating the task

        Returns:
            Created task as TaskRead object
        """
        # Create task object with user_id
        task = Task.from_orm(task_create) if hasattr(TaskCreate, 'from_orm') else Task.model_validate(task_create)
        task.user_id = user_id

        session.add(task)
        session.commit()
        session.refresh(task)

        # Convert to TaskRead for return
        return TaskRead(
            id=task.id,
            title=task.title,
            description=task.description,
            is_completed=task.is_completed,
            due_date=task.due_date,
            user_id=task.user_id,
            created_at=task.created_at,
            updated_at=task.updated_at
        )

    @staticmethod
    def get_task_by_id(*, session: Session, task_id: int, user_id: int) -> Optional[TaskRead]:
        """
        Get a specific task by ID for a specific user.

        Args:
            session: Database session
            task_id: ID of the task to retrieve
            user_id: ID of the user who owns the task

        Returns:
            Task as TaskRead object or None if not found
        """
        statement = select(Task).where(and_(Task.id == task_id, Task.user_id == user_id))
        task = session.exec(statement).first()

        if not task:
            return None

        return TaskRead(
            id=task.id,
            title=task.title,
            description=task.description,
            is_completed=task.is_completed,
            due_date=task.due_date,
            user_id=task.user_id,
            created_at=task.created_at,
            updated_at=task.updated_at
        )

    @staticmethod
    def get_tasks_by_user(*, session: Session, user_id: int, skip: int = 0, limit: int = 100) -> List[TaskRead]:
        """
        Get all tasks for a specific user with pagination.

        Args:
            session: Database session
            user_id: ID of the user whose tasks to retrieve
            skip: Number of records to skip (for pagination)
            limit: Maximum number of records to return

        Returns:
            List of tasks as TaskRead objects
        """
        statement = select(Task).where(Task.user_id == user_id).offset(skip).limit(limit)
        tasks = session.exec(statement).all()

        return [
            TaskRead(
                id=task.id,
                title=task.title,
                description=task.description,
                is_completed=task.is_completed,
                due_date=task.due_date,
                user_id=task.user_id,
                created_at=task.created_at,
                updated_at=task.updated_at
            )
            for task in tasks
        ]

    @staticmethod
    def update_task(*, session: Session, task_id: int, task_update: TaskUpdate, user_id: int) -> Optional[TaskRead]:
        """
        Update a specific task for a specific user.

        Args:
            session: Database session
            task_id: ID of the task to update
            task_update: Task update data
            user_id: ID of the user who owns the task

        Returns:
            Updated task as TaskRead object or None if not found
        """
        statement = select(Task).where(and_(Task.id == task_id, Task.user_id == user_id))
        task = session.exec(statement).first()

        if not task:
            return None

        # Update task fields
        update_data = task_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(task, field, value)

        task.updated_at = func.now()  # Update the timestamp

        session.add(task)
        session.commit()
        session.refresh(task)

        return TaskRead(
            id=task.id,
            title=task.title,
            description=task.description,
            is_completed=task.is_completed,
            due_date=task.due_date,
            user_id=task.user_id,
            created_at=task.created_at,
            updated_at=task.updated_at
        )

    @staticmethod
    def delete_task(*, session: Session, task_id: int, user_id: int) -> bool:
        """
        Delete a specific task for a specific user.

        Args:
            session: Database session
            task_id: ID of the task to delete
            user_id: ID of the user who owns the task

        Returns:
            True if task was deleted, False if not found
        """
        statement = select(Task).where(and_(Task.id == task_id, Task.user_id == user_id))
        task = session.exec(statement).first()

        if not task:
            return False

        session.delete(task)
        session.commit()

        return True

    @staticmethod
    def get_user_task_count(*, session: Session, user_id: int) -> int:
        """
        Get the total count of tasks for a specific user.

        Args:
            session: Database session
            user_id: ID of the user whose task count to retrieve

        Returns:
            Total number of tasks for the user
        """
        statement = select(func.count(Task.id)).where(Task.user_id == user_id)
        count = session.exec(statement).one()

        return count