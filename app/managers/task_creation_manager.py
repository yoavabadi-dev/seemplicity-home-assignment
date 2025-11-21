import os
import logging
from sqlalchemy.orm import Session
from typing import Optional, Any

from app.models import Task, TaskStatus
from app.task_config import SUPPORTED_TASKS, TASK_PARAMETER_REQUIREMENTS
from app.cache import get_cached_task_output_by_input
from app.managers.tasks_manager import get_task_by_uuid_or_404
from app.tasks.celery_app import celery_app
from app.tasks.sum_task import sum_task
from app.tasks.reverse_task import reverse_task
from app.tasks.chatgpt_task import chatgpt_task


logger = logging.getLogger(__name__)


def get_cached_task_by_input(db: Session, task_name: str, task_parameters: dict[str, Any]) -> Optional[Task]:
    """Check if a task with the same input already exists in cache and return it"""
    cached_task_uuid = get_cached_task_output_by_input(task_name, task_parameters)
    if cached_task_uuid:
        try:
            task = get_task_by_uuid_or_404(db, cached_task_uuid)
            # Only return if task is completed and has output
            if task.status == TaskStatus.COMPLETED and task.output:
                return task
        except Exception as e:
            logger.warning(f"Could not retrieve cached task {cached_task_uuid}: {e}")
    return None


def create_task_in_db(db: Session, task_name: str, task_parameters: dict[str, Any]) -> Task:
    """Create a new task record in the database and commit"""
    task = Task(
        task_name=task_name,
        task_parameters=task_parameters,
        status=TaskStatus.PENDING
    )
    db.add(task)
    db.flush()  # Flush to get the UUID without committing
    return task


def submit_task_to_celery(task_name: str, task_uuid: str, task_parameters: dict[str, Any]) -> None:
    """Submit a task to the Celery queue using send_task to avoid importing Celery tasks"""
    if task_name not in SUPPORTED_TASKS:
        raise ValueError(f"Unsupported task: {task_name}")
    
    required_params = TASK_PARAMETER_REQUIREMENTS[task_name]
    
    # Build arguments list based on required parameters
    args = [str(task_uuid)] + [task_parameters[param] for param in required_params]
    
    # In test mode, call tasks directly (task_always_eager doesn't work with send_task)
    if os.getenv("TESTING"):
        execute_task_synchronously_in_test(task_name, args)
        return

    # Submit to Celery using send_task (avoids importing task functions)
    try:
        celery_app.send_task(task_name, args=args)
    except Exception as e:
        # If Celery broker is unavailable, log error but don't fail the request
        logger.exception(f"Could not submit task to Celery: {e}")




def execute_task_synchronously_in_test(task_name: str, args: list[Any]) -> None:
    """Execute a task synchronously in test mode"""
    try:
        if task_name == "sum_task":
            sum_task(*args)
        elif task_name == "reverse_task":
            reverse_task(*args)
        elif task_name == "chatgpt_task":
            chatgpt_task(*args)
        else:
            raise ValueError(f"Unknown task: {task_name}")
    except Exception as e:
        logger.exception(f"Could not execute task synchronously in test: {e}")
