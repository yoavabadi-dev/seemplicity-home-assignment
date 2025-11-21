from typing import Any
from app.tasks.celery_app import celery_app
from app.database import SessionLocal
from app.cache import set_cached_task_output
from app.managers.tasks_manager import get_task_by_uuid_or_404, set_task_processing, set_task_completed, set_task_failed
from app.managers.task_executions.string_reverse_tasks_manager import execute_string_reverse_task


@celery_app.task(name="reverse_task")
def reverse_task(task_uuid: str, text: str) -> dict[str, Any]:
    """Task to reverse a string"""
    with SessionLocal() as db:
        task = None
        result = None
        try:
            # Get task and update status to PROCESSING
            task = get_task_by_uuid_or_404(db, task_uuid)
            task = set_task_processing(task)
            
            # Execute task - reverse the string
            output = execute_string_reverse_task(text)
            
            # Update task with result
            task = set_task_completed(task, output)
            
            # Cache the result
            set_cached_task_output(str(task_uuid), output)
            
            result = {"status": "completed", "output": output}
        except Exception as e:
            # Update task with error
            if task:
                task = set_task_failed(task, str(e))
            result = {"status": "failed", "error": str(e)}
        
        # Commit once at the end, then return
        db.commit()
        return result

