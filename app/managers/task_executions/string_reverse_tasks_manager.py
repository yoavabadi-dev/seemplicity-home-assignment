from typing import Any


def execute_string_reverse_task(text: str) -> dict[str, Any]:
    """
    Execute a string reverse operation and return the result.
    
    Args:
        text: The text string to reverse
        
    Returns:
        Dictionary containing the original and reversed text
    """
    # Execute task - reverse the string
    reversed_text = text[::-1]
    output = {"original": text, "reversed": reversed_text}
    
    return output

