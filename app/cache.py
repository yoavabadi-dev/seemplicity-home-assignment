import json
import logging
import os
import redis
import hashlib
from typing import Optional, Any
from pydantic_settings import BaseSettings

logger = logging.getLogger(__name__)


class CacheSettings(BaseSettings):
    redis_url: str = "redis://redis:6379/0"
    cache_ttl: int = 3600  # 1 hour default
    
    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"  # Ignore extra fields from environment variables


cache_settings = CacheSettings()

# Create Redis connection pool - lazy initialization for tests
redis_client = None


def _get_redis_client():
    """Get Redis client, creating it if necessary"""
    global redis_client
    # In test mode, skip Redis entirely
    if os.getenv("TESTING"):
        return None

    if redis_client is None:
        try:
            redis_client = redis.from_url(
                cache_settings.redis_url,
                decode_responses=True,
                socket_connect_timeout=1,
                socket_timeout=1
            )
            # Test connection
            redis_client.ping()
        except Exception:
            # If Redis is unavailable, raise (only in non-test mode)
            raise
    return redis_client


def get_cached_task_output(task_uuid: str) -> Optional[dict[str, Any]]:
    """Retrieve task output from cache"""
    try:
        client = _get_redis_client()
        if client is None:
            return None
        cached_data = client.get(f"task_output:{task_uuid}")
        if cached_data:
            return json.loads(cached_data)
    except Exception:
        # Log error but don't fail the request
        logger.exception("Cache read error")
    return None


def set_cached_task_output(task_uuid: str, output: dict[str, Any]) -> None:
    """Store task output in cache"""
    try:
        client = _get_redis_client()
        if client is None:
            return
        client.setex(
            f"task_output:{task_uuid}",
            cache_settings.cache_ttl,
            json.dumps(output)
        )
    except Exception:
        # Log error but don't fail the request
        logger.exception("Cache write error")


def _generate_input_hash(task_name: str, task_parameters: dict[str, Any]) -> str:
    """Generate a hash from task_name and task_parameters"""
    # Sort parameters to ensure consistent hashing regardless of order
    sorted_params = json.dumps(task_parameters, sort_keys=True)
    input_string = f"{task_name}:{sorted_params}"
    return hashlib.md5(input_string.encode()).hexdigest()


def get_cached_task_output_by_input(task_name: str, task_parameters: dict[str, Any]) -> Optional[str]:
    """Retrieve task UUID from cache based on input hash (task_name + task_parameters)"""
    try:
        client = _get_redis_client()
        if client is None:
            return None
        input_hash = _generate_input_hash(task_name, task_parameters)
        cached_task_uuid = client.get(f"task_input:{input_hash}")
        if cached_task_uuid:
            return cached_task_uuid
    except Exception:
        # Log error but don't fail the request
        logger.exception("Input cache read error")
    return None


def set_cached_task_output_by_input(task_name: str, task_parameters: dict[str, Any], task_uuid: str) -> None:
    """Store task UUID in cache based on input hash (task_name + task_parameters)"""
    try:
        client = _get_redis_client()
        if client is None:
            return
        input_hash = _generate_input_hash(task_name, task_parameters)
        client.setex(
            f"task_input:{input_hash}",
            cache_settings.cache_ttl,
            task_uuid
        )
    except Exception:
        # Log error but don't fail the request
        logger.exception("Input cache write error")

