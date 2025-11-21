from typing import Any
from uuid import UUID
from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.models import Task, TaskStatus
from app.schemas import TaskOutputResponse
from app.cache import get_cached_task_output, set_cached_task_output
from app.managers.tasks_manager import get_task_by_uuid_or_404


def parse_and_validate_uuid(task_uuid: str) -> UUID:
    """Parse and validate UUID string"""
    try:
        return UUID(task_uuid)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid UUID format")


def get_task_by_uuid(db: Session, uuid_obj: UUID) -> Task:
    """Retrieve a task from the database by UUID"""
    return get_task_by_uuid_or_404(db, str(uuid_obj))


def build_task_output_response(task: Task, task_output: dict[str, Any]) -> TaskOutputResponse:
    """Build a TaskOutputResponse from task and output data"""
    return TaskOutputResponse(
        task_output=task_output,
        status=task.status.value,
        created_at=task.created_at,
        updated_at=task.updated_at
    )


def validate_task_status_for_output(task: Task) -> None:
    """Validate that task status allows output retrieval"""
    if task.status == TaskStatus.FAILED:
        raise HTTPException(
            status_code=400,
            detail=f"Task failed: {task.error_message or 'Unknown error'}"
        )
    
    if task.status == TaskStatus.PENDING or task.status == TaskStatus.PROCESSING:
        raise HTTPException(
            status_code=202,
            detail=f"Task is still {task.status.value.lower()}"
        )


def get_task_output_with_cache(db: Session, task_uuid: str) -> TaskOutputResponse:
    """Retrieve task output, checking cache first, then database"""
    uuid_obj = parse_and_validate_uuid(task_uuid)
    
    # Check cache first
    cached_output = get_cached_task_output(task_uuid)
    if cached_output:
        task = get_task_by_uuid(db, uuid_obj)
        if task:
            return build_task_output_response(task, cached_output)
    
    # Query database
    task = get_task_by_uuid(db, uuid_obj)
    
    # Validate task status
    validate_task_status_for_output(task)
    
    if not task.output:
        raise HTTPException(status_code=404, detail="Task output not available")
    
    # Cache the output for future requests
    set_cached_task_output(task_uuid, task.output)
    return build_task_output_response(task, task.output)

