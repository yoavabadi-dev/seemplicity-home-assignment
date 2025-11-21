from typing import Union, Any
from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.models import Task, TaskStatus
from app.cache import set_cached_task_output_by_input


def get_task_by_uuid_or_404(db: Session, task_uuid: str) -> Task:
    """
    Retrieve a task from the database by UUID string.
    
    Args:
        db: SQLAlchemy database session
        task_uuid: UUID string of the task
        
    Returns:
        Task object if found
        
    Raises:
        HTTPException: 404 if task not found
    """
    task = db.query(Task).filter(Task.uuid == task_uuid).one_or_none()
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


def set_task_processing(task: Task) -> Task:
    """
    Set task status to PROCESSING.
    Note: Caller is responsible for committing the transaction.
    
    Args:
        task: Task object to update
        
    Returns:
        Updated Task object
    """
    return _set_task_status(task, TaskStatus.PROCESSING)


def set_task_completed(task: Task, output: dict[str, Any]) -> Task:
    """
    Set task status to COMPLETED and set output.
    Also caches the input -> task_uuid mapping for future lookups.
    Note: Caller is responsible for committing the transaction.
    
    Args:
        task: Task object to update
        output: Task output dictionary
        
    Returns:
        Updated Task object
    """
    task = _set_task_status(task, TaskStatus.COMPLETED)
    task.output = output
    
    # Cache the input -> task_uuid mapping when task completes successfully
    set_cached_task_output_by_input(task.task_name, task.task_parameters, str(task.uuid))
    
    return task


def set_task_failed(task: Task, error_message: str) -> Task:
    """
    Set task status to FAILED and set error message.
    Note: Caller is responsible for committing the transaction.
    
    Args:
        task: Task object to update
        error_message: Error message string
        
    Returns:
        Updated Task object
    """
    task = _set_task_status(task, TaskStatus.FAILED)
    task.error_message = error_message
    return task


def _set_task_status(task: Task, task_status: Union[TaskStatus, str]) -> Task:
    """
    Helper function to set and validate task status.
    
    Args:
        task: Task object to update
        task_status: TaskStatus enum value to set
        
    Returns:
        Updated Task object
        
    Raises:
        ValueError: If task_status is not a valid TaskStatus enum value
    """
    # Validate that task_status is a valid TaskStatus enum value
    if not task_status or not isinstance(task_status, TaskStatus):
        valid_statuses = [status.value for status in TaskStatus]
        raise ValueError(f"Invalid task status: {task_status}. Must be one of: {valid_statuses}")
    
    task.status = task_status
    return task

