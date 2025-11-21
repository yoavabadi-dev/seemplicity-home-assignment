from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import RunTaskRequest, RunTaskResponse, TaskOutputResponse
from app.utils import validate_task_name, validate_task_parameters
from app.managers.task_creation_manager import (
    create_task_in_db,
    submit_task_to_celery,
    get_cached_task_by_input,
)
from app.managers.task_output_manager import get_task_output_with_cache

router = APIRouter()


@router.post("/run-task", response_model=RunTaskResponse)
async def run_task(request: RunTaskRequest, db: Session = Depends(get_db)) -> RunTaskResponse:
    """Submit a new task for execution"""
    validate_task_name(request.task_name)
    validate_task_parameters(request.task_name, request.task_parameters)

    # Check input cache first - if same input exists, return cached task UUID
    cached_task = get_cached_task_by_input(
        db, request.task_name, request.task_parameters
    )
    if cached_task:
        return RunTaskResponse(task_uuid=str(cached_task.uuid))

    # No cached task found, create new task
    task = create_task_in_db(db, request.task_name, request.task_parameters)

    db.commit()

    submit_task_to_celery(request.task_name, str(task.uuid), request.task_parameters)

    return RunTaskResponse(task_uuid=str(task.uuid))


@router.get("/get-task-output", response_model=TaskOutputResponse)
async def get_task_output(task_uuid: str, db: Session = Depends(get_db)) -> TaskOutputResponse:
    """Retrieve task output by UUID"""
    return get_task_output_with_cache(db, task_uuid)
