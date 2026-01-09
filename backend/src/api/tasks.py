from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlmodel import Session
from typing import List
from ..database.database import get_session
from ..middleware.jwt_middleware import get_current_user_from_token
from ..auth.utils import validate_user_owns_resource, filter_resources_by_user
from ..auth.dependencies import get_current_user
from ..models.user import UserRead
from ..models.task import TaskCreate, TaskRead, TaskUpdate
from ..services.task_service import TaskService

router = APIRouter()

@router.post("/tasks", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
def create_task(
    *,
    session: Session = Depends(get_session),
    current_user: UserRead = Depends(get_current_user_from_token),
    task_create: TaskCreate
):
    """
    Create a new task for the authenticated user.

    Args:
        session: Database session
        current_user: Currently authenticated user
        task_create: Task creation data

    Returns:
        Created task as TaskRead object

    Raises:
        HTTPException: If there's an error creating the task
    """
    try:
        task = TaskService.create_task(
            session=session,
            task_create=task_create,
            user_id=current_user.id
        )
        return task
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating task: {str(e)}"
        )


@router.get("/tasks", response_model=List[TaskRead])
def read_tasks(
    *,
    session: Session = Depends(get_session),
    current_user: UserRead = Depends(get_current_user_from_token),
    skip: int = Query(0, ge=0, description="Number of tasks to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of tasks to return")
):
    """
    Get all tasks for the authenticated user.

    Args:
        session: Database session
        current_user: Currently authenticated user
        skip: Number of tasks to skip (for pagination)
        limit: Maximum number of tasks to return

    Returns:
        List of tasks for the user
    """
    try:
        tasks = TaskService.get_tasks_by_user(
            session=session,
            user_id=current_user.id,
            skip=skip,
            limit=limit
        )
        return tasks
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving tasks: {str(e)}"
        )


@router.get("/tasks/{task_id}", response_model=TaskRead)
def read_task(
    *,
    task_id: int,
    session: Session = Depends(get_session),
    current_user: UserRead = Depends(get_current_user_from_token)
):
    """
    Get a specific task by ID for the authenticated user.

    Args:
        task_id: ID of the task to retrieve
        session: Database session
        current_user: Currently authenticated user

    Returns:
        Task as TaskRead object

    Raises:
        HTTPException: If task doesn't exist or doesn't belong to user
    """
    task = TaskService.get_task_by_id(
        session=session,
        task_id=task_id,
        user_id=current_user.id
    )

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    return task


@router.put("/tasks/{task_id}", response_model=TaskRead)
def update_task(
    *,
    task_id: int,
    task_update: TaskUpdate,
    session: Session = Depends(get_session),
    current_user: UserRead = Depends(get_current_user_from_token)
):
    """
    Update a specific task for the authenticated user.

    Args:
        task_id: ID of the task to update
        task_update: Task update data
        session: Database session
        current_user: Currently authenticated user

    Returns:
        Updated task as TaskRead object

    Raises:
        HTTPException: If task doesn't exist or doesn't belong to user
    """
    task = TaskService.update_task(
        session=session,
        task_id=task_id,
        task_update=task_update,
        user_id=current_user.id
    )

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    return task


@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    *,
    task_id: int,
    session: Session = Depends(get_session),
    current_user: UserRead = Depends(get_current_user_from_token)
):
    """
    Delete a specific task for the authenticated user.

    Args:
        task_id: ID of the task to delete
        session: Database session
        current_user: Currently authenticated user

    Raises:
        HTTPException: If task doesn't exist or doesn't belong to user
    """
    success = TaskService.delete_task(
        session=session,
        task_id=task_id,
        user_id=current_user.id
    )

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    # Return 204 No Content on successful deletion
    return


@router.get("/tasks/stats", response_model=dict)
def get_task_stats(
    *,
    session: Session = Depends(get_session),
    current_user: UserRead = Depends(get_current_user_from_token)
):
    """
    Get statistics about the user's tasks.

    Args:
        session: Database session
        current_user: Currently authenticated user

    Returns:
        Dictionary with task statistics
    """
    try:
        total_tasks = TaskService.get_user_task_count(session=session, user_id=current_user.id)

        # In a more advanced implementation, you might also return:
        # - Count of completed vs pending tasks
        # - Upcoming due tasks
        # - etc.

        return {
            "total_tasks": total_tasks,
            "user_id": current_user.id
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving task stats: {str(e)}"
        )