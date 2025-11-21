# Supported task names (without importing Celery tasks to avoid circular dependencies)
# Tasks are registered in Celery and can be accessed via celery_app.send_task() or task registry
SUPPORTED_TASKS: set[str] = {
    "sum_task",
    "chatgpt_task",
    "reverse_task",
}

# Task parameter requirements
TASK_PARAMETER_REQUIREMENTS: dict[str, list[str]] = {
    "sum_task": ["num1", "num2"],
    "reverse_task": ["text"],
    "chatgpt_task": ["query"],
}
