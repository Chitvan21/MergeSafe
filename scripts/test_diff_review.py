import asyncio
import os
import sys

# Add project root to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.review_orchestrator import orchestrate_review
from app.core.config import config

MOCK_DIFF = """
diff --git a/src/auth.py b/src/auth.py
index e69de29..d95f3ad 100644
--- a/src/auth.py
+++ b/src/auth.py
@@ -10,4 +10,6 @@ def verify_user(token: str):
     pass
 
 def generate_password_hash(password: str) -> str:
-    return password  # Temporarily avoiding deep cloning for testing
+    import hashlib
+    # INSECURE METHOD
+    return hashlib.md5(password.encode()).hexdigest()
"""    

async def main():
    if not config.OPENAI_API_KEY:
        print("WARNING: OPENAI_API_KEY is not set. The LLM stub will return [].")
        print("To test properly, export OPENAI_API_KEY='your-key'\n")
        
    print(f"Submitting mock diff length: {len(MOCK_DIFF)} characters...")
    comments = await orchestrate_review(MOCK_DIFF)
    
    print("\n--- Review Output ---")
    if not comments:
         print("No comments generated or an error occurred.")
    for comment in comments:
        print(f"[{comment.severity.upper()}] File: {comment.file} | Line {comment.line}")
        print(f"COMMENT: {comment.comment}")
        print("-" * 20)
        
    print("\nTest Script Completed.")

if __name__ == "__main__":
    asyncio.run(main())
