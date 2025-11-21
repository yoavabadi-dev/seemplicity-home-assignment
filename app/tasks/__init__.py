from app.tasks.celery_app import celery_app
from app.tasks.sum_task import sum_task
from app.tasks.chatgpt_task import chatgpt_task
from app.tasks.reverse_task import reverse_task

__all__ = ["celery_app", "sum_task", "chatgpt_task", "reverse_task"]

