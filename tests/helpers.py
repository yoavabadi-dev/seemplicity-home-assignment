import time
from typing import Any
from fastapi import status
from fastapi.testclient import TestClient


def submit_task(client: TestClient, task_name: str, task_parameters: dict[str, Any]) -> str:
    """
    Submit a task via API and return the task UUID.
    
    Args:
        client: FastAPI test client
        task_name: Name of the task to run
        task_parameters: Task parameters dictionary
        
    Returns:
        Task UUID string
        
    Raises:
        AssertionError: If task submission fails
    """
    response = client.post(
        "/run-task",
        json={
            "task_name": task_name,
            "task_parameters": task_parameters
        }
    )
    assert response.status_code == status.HTTP_200_OK, f"Task submission failed with status {response.status_code}: {response.text}"
    data = response.json()
    assert "task_uuid" in data, "Response missing task_uuid"
    return data["task_uuid"]


def get_task_output(client: TestClient, task_uuid: str) -> dict[str, Any]:
    """
    Get task output via API.
    
    Args:
        client: FastAPI test client
        task_uuid: UUID of the task
        
    Returns:
        Task output data dictionary
        
    Raises:
        AssertionError: If getting task output fails
    """
    output_response = client.get(f"/get-task-output?task_uuid={task_uuid}")
    assert output_response.status_code == status.HTTP_200_OK, f"Getting task output failed with status {output_response.status_code}: {output_response.text}"
    return output_response.json()


def wait_for_task_completion(wait_time: float = 0.1) -> None:
    """
    Wait for task to complete.
    
    Args:
        wait_time: Time to wait in seconds (default: 0.1)
    """
    time.sleep(wait_time)


def assert_task_completed(output_data: dict[str, Any]) -> None:
    """
    Assert that task status is COMPLETED.
    
    Args:
        output_data: Task output data dictionary
        
    Raises:
        AssertionError: If task is not completed
    """
    assert output_data["status"] == "COMPLETED", f"Expected status COMPLETED, got {output_data.get('status')}"


def run_task_and_get_output(
    client: TestClient,
    task_name: str,
    task_parameters: dict[str, Any],
    wait_time: float = 0.1
) -> dict[str, Any]:
    """
    Run a task and get its output - complete integration test flow.
    
    Args:
        client: FastAPI test client
        task_name: Name of the task to run
        task_parameters: Task parameters dictionary
        wait_time: Time to wait for task completion in seconds (default: 0.1)
        
    Returns:
        Task output data dictionary
    """
    task_uuid = submit_task(client, task_name, task_parameters)
    wait_for_task_completion(wait_time)
    output_data = get_task_output(client, task_uuid)
    assert_task_completed(output_data)
    return output_data

