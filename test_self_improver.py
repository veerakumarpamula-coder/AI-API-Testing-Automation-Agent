
from agents.self_improver import improve_test_cases

previous_results = [
    {
        "test_name": "Create Post",
        "method": "POST",
        "expected_status": 201,
        "actual_status": 400,
        "result": "FAIL",
        "response_body": '{"error": "Bad Request"}'
    },
    {
        "test_name": "Get Post",
        "method": "POST",
        "expected_status": 201,
        "actual_status": 201,
        "result": "PASS",
        "response_body": '{"id": 101}'
    }
]

existing_test_cases = [
    {
        "test_name": "Create Post",
        "category": "Positive",
        "method": "POST",
        "endpoint": "https://jsonplaceholder.typicode.com/posts",
        "expected_status": 201,
        "description": "Create a post",
        "body": {
            "title": "Test",
            "body": "Sample",
            "userId": 1
        }
    }
]

improved = improve_test_cases(
    previous_results,
    existing_test_cases,
    "POST",
    "https://jsonplaceholder.typicode.com/posts",
    "Test post creation with valid and invalid inputs"
)

print("\n===== SELF-IMPROVING AI RESULTS =====\n")
print(improved)
