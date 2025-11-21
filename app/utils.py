from typing import Any
from fastapi import HTTPException

from app.task_config import SUPPORTED_TASKS, TASK_PARAMETER_REQUIREMENTS


def validate_task_name(task_name: str) -> None:
    """Validate that the task name is supported"""
    if task_name not in SUPPORTED_TASKS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported task: {task_name}. Supported tasks: {list(SUPPORTED_TASKS.keys())}"
        )


def validate_task_parameters(task_name: str, task_parameters: dict[str, Any]) -> None:
    """Validate that required parameters are present for the given task"""
    required_params = TASK_PARAMETER_REQUIREMENTS.get(task_name, [])
    missing_params = [param for param in required_params if param not in task_parameters]
    
    if missing_params:
        param_list = ", ".join([f"'{p}'" for p in missing_params])
        raise HTTPException(
            status_code=400,
            detail=f"{task_name} requires {param_list} parameter{'s' if len(missing_params) > 1 else ''}"
        )

