
import json
from config import get_ai_response


def detect_bugs(results):

    prompt = f"""
You are an expert API debugging engineer.

Analyze these API testing results:

{json.dumps(results, indent=2)}

Identify:

1. Failed API tests
2. Unexpected HTTP status codes
3. Possible bugs
4. Root causes
5. Recommended fixes

Do not invent bugs.
Distinguish confirmed failures from possible issues.
Explain everything in simple language.

Generate a clear Bug Detection Report.
"""

    try:
        response = get_ai_response(prompt)
        return response

    except Exception as error:
        return f"Bug detection failed: {error}"