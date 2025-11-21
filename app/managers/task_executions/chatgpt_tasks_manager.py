from typing import Any
from openai import OpenAI
from pydantic_settings import BaseSettings
import os


class OpenAISettings(BaseSettings):
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = "ignore"  # Ignore extra fields from environment variables


openai_settings = OpenAISettings()


def execute_chatgpt_query_task(query: str) -> dict[str, Any]:
    """
    Execute a ChatGPT query and return the response.
    
    Args:
        query: The query string to send to ChatGPT
        
    Returns:
        Dictionary containing the query and response
        
    Raises:
        ValueError: If OpenAI API key is not configured
    """
    # Check if API key is configured
    if not openai_settings.openai_api_key or openai_settings.openai_api_key == "your_openai_api_key_here":
        raise ValueError("OpenAI API key not configured. Please set OPENAI_API_KEY in .env file")
    
    # Execute task - query ChatGPT
    client = OpenAI(api_key=openai_settings.openai_api_key)
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "user", "content": query}
        ],
        max_tokens=500
    )
    
    chat_response = response.choices[0].message.content
    output = {"query": query, "response": chat_response}
    
    return output

