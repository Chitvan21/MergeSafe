from pydantic import BaseModel, Field
from typing import Literal

class ReviewComment(BaseModel):
    file: str = Field(..., description="The exact filepath as it appears in the diff")
    line: int = Field(..., description="The specific line number that was modified and relates to this comment")
    severity: Literal["low", "medium", "high"] = Field(..., description="Severity level of the issue found")
    comment: str = Field(..., description="The code review comment text")

class FileDiff(BaseModel):
    file_path: str
    added_lines: list[int]
    diff_content: str
