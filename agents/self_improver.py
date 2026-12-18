
import json
import re
from config import get_ai_response


def improve_test_cases(results, existing_test_cases, method, endpoint, description):

    prompt = f"""
You are an expert self-improving API testing AI agent.

Original API description:
{description}

HTTP method: {method}
Endpoint: {endpoint}

Previous test results:
{json.dumps(results, indent=2)}

Previously generated test cases:
{json.dumps(existing_test_cases, indent=2)}

Your task:
1. Analyze previous test results.
2. Identify scenarios that were not tested properly.
3. Generate exactly 2 NEW test cases.
4. Avoid repeating existing test cases.
5. Focus on weaknesses and edge cases.

Return ONLY valid JSON in this format:

{{
    "test_cases": [
        {{
            "test_name": "Test name",
            "category": "Positive or Negative",
            "method": "{method}",
            "endpoint": "{endpoint}",
            "expected_status": 200,
            "description": "Test explanation",
            "body": null
        }}
    ]
}}

Use a JSON object for body in POST and PUT tests.
Use null for body in GET and DELETE tests.
Do not invent previous test results.
"""

    try:
        response = get_ai_response(prompt)

        response = re.sub(
            r"```(?:json)?|```",
            "",
            response
        ).strip()

        start = response.find("{")
        end = response.rfind("}") + 1

        if start == -1 or end == 0:
            raise ValueError("No valid JSON found.")

        data = json.loads(response[start:end])

        test_cases = data.get("test_cases", [])

        if not isinstance(test_cases, list):
            raise ValueError("Invalid test case format.")

        improved_cases = []

        for test in test_cases:
            if not isinstance(test, dict):
                continue

            test["method"] = method
            test["endpoint"] = endpoint

            if method in ["GET", "DELETE"]:
                test["body"] = None
            elif not isinstance(test.get("body"), dict):
                continue

            if not isinstance(test.get("expected_status"), int):
                continue

            if not test.get("test_name") or not test.get("description"):
                continue

            improved_cases.append(test)

        if not improved_cases:
            raise ValueError("No valid new test cases generated.")

        return {"test_cases": improved_cases[:2]}

    except Exception as error:
        print("Self-improvement error:", error)
        return {"test_cases": []}
    
