import json
from typing import List
from openai import AsyncOpenAI
from openai.types.chat import ChatCompletion

from app.core.config import config
from app.core.logger import logger
from app.schemas.review import ReviewComment
from app.utils.validation import extract_json_array_from_text, validate_json_with_schema, ExtractionError, SchemaValidationError

client = AsyncOpenAI(api_key=config.OPENAI_API_KEY)

class LLMServiceError(Exception):
    """Base exception for LLM service failures"""
    pass

class LLMRetryLimitExceeded(LLMServiceError):
    """Exception when LLM fails to return valid JSON after max retries"""
    pass

SYSTEM_PROMPT = """
You are MergeSafe, a strict AI code reviewer.
Review the provided code diffs and return an array of JSON objects with your comments.
You MUST output ONLY a valid JSON array. Do NOT wrap it in Markdown or backticks.
Do NOT include any explanations or greetings.

The JSON array must contain objects matching this exact structure:
[
  {
    "file": "string (the exact filepath as it appears in the diff)",
    "line": integer (the line number in the added diff corresponding to the issue),
    "severity": "low|medium|high",
    "comment": "string (your review comment)"
  }
]

Rules:
1. "file" must exactly correspond to a file in the diff.
2. "line" must correspond to a line added in the diff. 
3. "severity" must be strictly one of: low, medium, high.
4. "comment" must be actionable and concise.
"""

async def get_pr_review(diff_content: str, max_retries: int = 3) -> List[ReviewComment]:
    """
    Submits diff content to LLM, extracts JSON from the response text,
    validates via Pydantic schema, and retries if the output structure is invalid.
    """
    
    if not config.OPENAI_API_KEY:
         logger.warning("OPENAI_API_KEY is missing. Returning empty review.")
         return []
         
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Please review the following git diff:\n\n{diff_content}"}
    ]

    for attempt in range(max_retries):
        try:
            logger.info("Calling LLM for PR review", extra={"attempt": attempt + 1})
            
            response = await client.chat.completions.create(
                model="gpt-4o",
                messages=messages,
                temperature=0.2,
            )
            
            response_text = response.choices[0].message.content
            
            # Step 1: Extract JSON from text
            try:
                raw_json_array = extract_json_array_from_text(response_text)
            except ExtractionError as e:
                logger.error("JSON Extraction Error", extra={"error": str(e), "response_text": response_text})
                # Add a message to prompt the LLM to fix the formatting
                messages.append({"role": "assistant", "content": response_text})
                messages.append({"role": "user", "content": f"Extraction Error: {str(e)}. Please provide ONLY a valid JSON array."})
                continue
            
            # Step 2: Strict schema parsing
            try:
                validated_comments = validate_json_with_schema(raw_json_array, ReviewComment)
                logger.info("Successfully validated LLM output")
                return validated_comments
            except SchemaValidationError as e:
                logger.error("Schema Validation Error", extra={"errors": e.errors, "raw_json": raw_json_array})
                # Prompt the LLM to fix the specific schema violations
                messages.append({"role": "assistant", "content": json.dumps(raw_json_array)})
                messages.append({"role": "user", "content": f"Schema Validation Error: {e.errors}. Ensure 'file', 'line', 'severity', and 'comment' keys are exact."})
                continue
                
        except Exception as e:
            logger.exception("Unexpected error during LLM call")
            raise LLMServiceError(f"Unexpected error communicating with LLM: {str(e)}")
            
    # Step 4: Error classification boundary reached
    raise LLMRetryLimitExceeded(f"Failed to receive valid JSON after {max_retries} attempts.")
