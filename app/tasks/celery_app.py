import os
from celery import Celery
from pydantic_settings import BaseSettings


class CelerySettings(BaseSettings):
    celery_broker_url: str = "amqp://guest:guest@rabbitmq:5672//"
    celery_result_backend: str = "redis://redis:6379/0"

    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"  # Ignore extra fields from environment variables


celery_settings = CelerySettings()

celery_app = Celery(
    "tasker",
    broker=celery_settings.celery_broker_url,
    backend=celery_settings.celery_result_backend,
    include=["app.tasks.sum_task", "app.tasks.chatgpt_task", "app.tasks.reverse_task"],
)

# Configure Celery - use eager mode in tests
celery_config = {
    "task_serializer": "json",
    "accept_content": ["json"],
    "result_serializer": "json",
    "timezone": "UTC",
    "enable_utc": True,
    "task_track_started": True,
    "task_time_limit": 300,  # 5 minutes
    "task_soft_time_limit": 240,  # 4 minutes
}

# In test mode, use memory backend and eager mode
if os.getenv("TESTING"):
    celery_config["task_always_eager"] = True
    celery_config["task_eager_propagates"] = True
    celery_config["result_backend"] = "cache+memory://"  # Use memory backend in tests

celery_app.conf.update(celery_config)
