from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
from tests.helpers import run_task_and_get_output


class TestTaskIntegration:
    """Integration tests for task execution through the API"""
    
    def test_integration_sum_task(self, client: TestClient) -> None:
        """Integration test for sum_task - tests full flow through API"""
        output_data = run_task_and_get_output(
            client,
            "sum_task",
            {"num1": 10, "num2": 20}
        )
        
        # Verify output
        assert output_data["task_output"]["result"] == 30
        assert output_data["task_output"]["num1"] == 10
        assert output_data["task_output"]["num2"] == 20

    def test_integration_sum_task_with_negative_numbers(self, client: TestClient) -> None:
        """Integration test for sum_task with negative numbers"""
        output_data = run_task_and_get_output(
            client,
            "sum_task",
            {"num1": -5, "num2": 3}
        )
        
        assert output_data["task_output"]["result"] == -2

    def test_integration_reverse_task(self, client: TestClient) -> None:
        """Integration test for reverse_task - tests full flow through API"""
        output_data = run_task_and_get_output(
            client,
            "reverse_task",
            {"text": "hello"}
        )
        
        # Verify output
        assert output_data["task_output"]["reversed"] == "olleh"
        assert output_data["task_output"]["original"] == "hello"

    def test_integration_reverse_task_empty_string(self, client: TestClient) -> None:
        """Integration test for reverse_task with empty string"""
        output_data = run_task_and_get_output(
            client,
            "reverse_task",
            {"text": ""}
        )
        
        assert output_data["task_output"]["reversed"] == ""
        assert output_data["task_output"]["original"] == ""

    @patch('app.managers.task_executions.chatgpt_tasks_manager.OpenAI')
    @patch('app.managers.task_executions.chatgpt_tasks_manager.openai_settings')
    def test_integration_chatgpt_task(self, mock_settings: MagicMock, mock_openai_class: MagicMock, client: TestClient) -> None:
        """Integration test for chatgpt_task - tests full flow through API"""
        # Mock OpenAI settings to provide a fake API key (so the API key check passes)
        mock_settings.openai_api_key = "test-api-key-12345"
        
        # Mock OpenAI API response
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = "Hello"
        
        mock_client = MagicMock()
        mock_client.chat.completions.create.return_value = mock_response
        mock_openai_class.return_value = mock_client
        
        output_data = run_task_and_get_output(
            client,
            "chatgpt_task",
            {"query": "Say hello in one word"},
            wait_time=0.5  # Mocked response is instant
        )
        
        # Verify output
        assert "query" in output_data["task_output"]
        assert "response" in output_data["task_output"]
        assert output_data["task_output"]["query"] == "Say hello in one word"
        assert output_data["task_output"]["response"] == "Hello"
        assert len(output_data["task_output"]["response"]) > 0
        
        # Verify OpenAI API was called correctly
        mock_openai_class.assert_called_once_with(api_key="test-api-key-12345")
        mock_client.chat.completions.create.assert_called_once_with(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": "Say hello in one word"}],
            max_tokens=500
        )
