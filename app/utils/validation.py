import json
import re
from typing import Any, List, TypeVar, Type
from pydantic import BaseModel, ValidationError

T = TypeVar('T', bound=BaseModel)

class ExtractionError(Exception):
    pass

class SchemaValidationError(Exception):
    def __init__(self, message: str, errors: Any):
        super().__init__(message)
        self.errors = errors

def extract_json_array_from_text(text: str) -> List[dict]:
    """
    Attempts to extract a JSON array from an unstructured text.
    Handles markdown backticks and leading/trailing explanatory text.
    """
    # Remove markdown codeblocks if they exist
    text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"```\s*", "", text, flags=re.MULTILINE)
    
    # Try finding an array structure
    match = re.search(r"(\[[^\]]*\])", text, flags=re.DOTALL)
    if not match:
        raise ExtractionError("No JSON array structure found in text.")
        
    json_candidate = match.group(1)
    
    try:
        parsed = json.loads(json_candidate)
        if not isinstance(parsed, list):
             raise ExtractionError("Extracted JSON is not a list/array.")
        return parsed
    except json.JSONDecodeError as e:
        raise ExtractionError(f"Failed to decode extracted JSON: {str(e)}")

def validate_json_with_schema(parsed_json: List[dict], schema_model: Type[T]) -> List[T]:
    """
    Validates a parsed JSON array against strictly defined Pydantic schema models.
    """
    validated_objects = []
    try:
        for item in parsed_json:
            validated_objects.append(schema_model.model_validate(item))
    except ValidationError as e:
        raise SchemaValidationError("Failed strictly validating schema", errors=e.errors())
    
    return validated_objects
