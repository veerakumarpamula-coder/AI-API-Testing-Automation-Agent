
from agents.bug_detector import detect_bugs

sample_results = [
    {
        "test_name": "Get Post",
        "method": "GET",
        "expected_status": 200,
        "actual_status": 200,
        "response_time_ms": 120,
        "result": "PASS",
        "response_body": '{"id": 1, "title": "Test Post"}'
    },
    {
        "test_name": "Create Post",
        "method": "POST",
        "expected_status": 201,
        "actual_status": 400,
        "response_time_ms": 250,
        "result": "FAIL",
        "response_body": '{"error": "Bad Request"}'
    }
]

report = detect_bugs(sample_results)

print("\n===== AI BUG DETECTION REPORT =====\n")
print(report)
