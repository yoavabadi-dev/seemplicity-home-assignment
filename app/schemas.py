from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime


class RunTaskRequest(BaseModel):
    task_name: str
    task_parameters: dict[str, Any]


class RunTaskResponse(BaseModel):
    task_uuid: str


class TaskOutputResponse(BaseModel):
    task_output: dict[str, Any]
    status: str
    created_at: datetime
    updated_at: datetime


class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None

