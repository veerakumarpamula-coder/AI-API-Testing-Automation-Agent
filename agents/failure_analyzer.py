
import sys
import os
import json

sys.path.append(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

from config import get_ai_response


def analyze_failure(test_result):

    prompt = f"""
You are a senior API testing engineer.

Analyze this failed API test:

{json.dumps(test_result, indent=4)}

Explain:
1. Why did the test fail?
2. What is the possible root cause?
3. How can we fix it?
4. What should we test next?

Give a clear and simple technical explanation.
"""

    return get_ai_response(prompt)


if __name__ == "__main__":

    sample_failure = {
        "test_name": "Invalid login request",
        "expected_status": 200,
        "actual_status": 500,
        "response_time_ms": 245,
        "result": "FAIL",
        "error": "Internal Server Error"
    }

    print("AI Failure Analysis Started...")

    analysis = analyze_failure(sample_failure)

    print("\n===== AI FAILURE ANALYSIS =====\n")
    print(analysis)


