
import sys
import os
import json

sys.path.append(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

from config import get_ai_response


def generate_test_cases(api_method, endpoint, description):

    api_method = api_method.upper()

    prompt = f"""
You are an expert API testing engineer.

Generate exactly 3 API test cases.

HTTP METHOD: {api_method}
ENDPOINT: {endpoint}
DESCRIPTION: {description}

Rules:
Rules:
1. Use only the specified HTTP method.
2. Use exactly the provided endpoint.
3. POST and PUT must include JSON request bodies.
4. GET and DELETE must use null request bodies.
5. Include positive and negative test cases.
6. Use realistic expected HTTP status codes.
7. Return JSON only. No markdown or explanations.
8. All body values must be valid JSON.
9. Never use programming expressions such as .repeat(), variables, or functions.
10. For long strings, write the actual string directly.

Required JSON format:

{{
  "test_cases": [
    {{
      "test_name": "Valid request",
      "category": "Positive",
      "method": "{api_method}",
      "endpoint": "{endpoint}",
      "expected_status": 201,
      "description": "Test a valid request",
      "body": {{
        "title": "Test Post",
        "body": "Testing API",
        "userId": 1
      }}
    }},
    {{
      "test_name": "Invalid request",
      "category": "Negative",
      "method": "{api_method}",
      "endpoint": "{endpoint}",
      "expected_status": 400,
      "description": "Test invalid input",
      "body": null
    }},
    {{
      "test_name": "Boundary test",
      "category": "Negative",
      "method": "{api_method}",
      "endpoint": "{endpoint}",
      "expected_status": 400,
      "description": "Test boundary conditions",
      "body": null
    }}
  ]
}}

Make sure the JSON is complete and valid.
"""

    try:

        response = get_ai_response(prompt)

        if not response:
            raise ValueError("LLM returned an empty response.")

        response = response.strip()

        # Remove Markdown code fences if present
        if response.startswith("```"):

            lines = response.splitlines()

            if lines and lines[0].startswith("```"):
                lines = lines[1:]

            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]

            response = "\n".join(lines).strip()

        # Extract JSON even if the LLM adds extra text
        start = response.find("{")

        if start == -1:
            raise ValueError("No JSON object found in LLM response.")
            print("\nRAW AI RESPONSE:\n", response) 
        data, _ = json.JSONDecoder().raw_decode(response[start:])

        test_cases = data.get("test_cases")

        if not isinstance(test_cases, list) or len(test_cases) != 3:
            raise ValueError("LLM must generate exactly 3 test cases.")

        for test in test_cases:

            test["method"] = api_method
            test["endpoint"] = endpoint

            if method_requires_body(api_method):
                if not isinstance(test.get("body"), dict):
                    raise ValueError(
                        "POST/PUT test case is missing a JSON body."
                    )
            else:
                test["body"] = None

            if not isinstance(test.get("expected_status"), int):
                raise ValueError("Invalid expected HTTP status.")

        return data

    except Exception as error:

        print("Test generation error:", error)

        if "response" in locals():
            print("LLM response:", response)

        raise


def method_requires_body(method):
    return method in ["POST", "PUT"]


if __name__ == "__main__":

    result = generate_test_cases(
        "POST",
        "https://jsonplaceholder.typicode.com/posts",
        "Create a new post with title, body and userId"
    )

    print(json.dumps(result, indent=4))

