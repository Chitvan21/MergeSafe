import re
from typing import List
from app.schemas.review import FileDiff

def parse_unified_diff(diff_text: str) -> List[FileDiff]:
    """
    Parses a unified diff string and extracts the file paths and added line numbers.
    Strictly constrained to parsing only, no LLM calls or JSON manipulation.
    """
    files: List[FileDiff] = []
    
    current_file = None
    current_added_lines = []
    current_line_num = 0
    
    # Matches the header for a new file in a diff, e.g., "+++ b/filepath"
    file_header_pattern = re.compile(r"^\+\+\+\s+b/(.+)$")
    # Matches chunk headers like "@@ -1,4 +1,5 @@"
    chunk_header_pattern = re.compile(r"^@@\s+-\d+(?:,\d+)?\s+\+(\d+)(?:,\d+)?\s+@@")

    lines = diff_text.splitlines()
    for line in lines:
        file_match = file_header_pattern.match(line)
        if file_match:
            if current_file:
                files.append(FileDiff(file_path=current_file, added_lines=current_added_lines, diff_content=""))
            
            current_file = file_match.group(1)
            current_added_lines = []
            continue
            
        chunk_match = chunk_header_pattern.match(line)
        if chunk_match and current_file:
            current_line_num = int(chunk_match.group(1))
            continue
            
        if current_file and line.startswith('+') and not line.startswith('+++'):
            current_added_lines.append(current_line_num)
            current_line_num += 1
        elif current_file and not line.startswith('-') and not line.startswith('\\'):
            current_line_num += 1

    if current_file:
         files.append(FileDiff(file_path=current_file, added_lines=current_added_lines, diff_content=""))

    return files

def add_diff_content_to_files(diff_text: str, parsed_files: List[FileDiff]) -> List[FileDiff]:
    """
    Helper to reconstruct the diff content per file to pass to LLM, 
    but diff.py makes no external calls.
    We just split the diff text per file block.
    """
    blocks = re.split(r"(?=^diff --git)", diff_text, flags=re.MULTILINE)
    
    for block in blocks:
        for file in parsed_files:
            if f"b/{file.file_path}" in block:
                file.diff_content = block.strip()
                break
                
    return parsed_files
