from typing import List
from app.core.logger import logger
from app.schemas.review import ReviewComment
from app.services.diff import parse_unified_diff, add_diff_content_to_files
from app.services.llm import get_pr_review

async def orchestrate_review(raw_diff: str) -> List[ReviewComment]:
    """
    Core orchestrator for MergeSafe Phase 1.
    Given a raw unified diff payload:
    1. Parse diff cleanly
    2. Submit to LLM for review with retries and strict JSON checking
    3. Return validated Pydantic comment models
    """
    logger.info("Starting PR review orchestration", extra={"diff_length": len(raw_diff)})
    
    # 1. Parse and extract diff contents strictly
    parsed_files = parse_unified_diff(raw_diff)
    files_with_content = add_diff_content_to_files(raw_diff, parsed_files)
    
    if not files_with_content:
        logger.warning("No parseable added files found in diff.")
        return []
        
    logger.debug("Successfully parsed files from diff", extra={"file_count": len(files_with_content)})
    
    # 2. Reconstruct concise diff text for review context
    # Usually we pass the entire raw text, or just the structured pieces if the diff is long.
    # We will pass the raw diff to the LLM so it has full context.
    
    # 3. Call LLM for Review
    try:
        comments = await get_pr_review(raw_diff)
        logger.info("Completed PR review successfully", extra={"comment_count": len(comments)})
        return comments
    except Exception as e:
        logger.error("Failed to generate PR review comments.", exc_info=True)
        return []
