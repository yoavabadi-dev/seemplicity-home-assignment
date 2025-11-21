from typing import Any


def execute_sum_task(num1: float, num2: float) -> dict[str, Any]:
    """
    Execute a sum calculation and return the result.
    
    Args:
        num1: First number to add
        num2: Second number to add
        
    Returns:
        Dictionary containing the result and input numbers
    """
    # Execute task
    calculation_result = num1 + num2
    output = {"result": calculation_result, "num1": num1, "num2": num2}
    
    return output

