
import requests
import time
from urllib.parse import urlparse


ALLOWED_HOST = "jsonplaceholder.typicode.com"


def execute_test_cases(test_data):

    results = []

    for test in test_data["test_cases"]:

        method = test.get("method", "GET").upper()
        endpoint = test.get("endpoint", "")
        expected_status = test.get("expected_status", 200)

        # Validate API URL
        parsed_url = urlparse(endpoint)

        if (
            parsed_url.scheme != "https"
            or parsed_url.hostname != ALLOWED_HOST
            or parsed_url.port not in (None, 443)
            or parsed_url.username is not None
            or parsed_url.password is not None
        ):
            results.append({
                "test_name": test.get("test_name", "Unknown"),
                "result": "ERROR",
                "error": "Only the approved JSONPlaceholder HTTPS API is allowed."
            })
            continue

        # Validate HTTP method
        if method not in ["GET", "POST", "PUT", "DELETE"]:
            results.append({
                "test_name": test.get("test_name", "Unknown"),
                "result": "ERROR",
                "error": "Unsupported HTTP method."
            })
            continue

        try:

            start_time = time.time()

            response = requests.request(
                method=method,
                url=endpoint,
                json=test.get("body"),
                headers={"Content-Type": "application/json"},
                timeout=10
            )

            end_time = time.time()

            response_time = round(
                (end_time - start_time) * 1000, 2
            )

            actual_status = response.status_code

            result_status = (
                "PASS"
                if actual_status == expected_status
                else "FAIL"
            )

            results.append({
                "test_name": test.get("test_name", "Unknown"),
                "method": method,
                "endpoint": endpoint,
                "expected_status": expected_status,
                "actual_status": actual_status,
                "response_time_ms": response_time,
                "result": result_status,
                "response_body": response.text[:1000]
            })

        except requests.RequestException as error:

            results.append({
                "test_name": test.get("test_name", "Unknown"),
                "method": method,
                "result": "ERROR",
                "error": str(error)
            })

    return results


if __name__ == "__main__":

    sample_data = {
        "test_cases": [
            {
                "test_name": "Create a new post",
                "method": "POST",
                "endpoint": "https://jsonplaceholder.typicode.com/posts",
                "expected_status": 201,
                "body": {
                    "title": "My Test Post",
                    "body": "Testing API using Python",
                    "userId": 1
                }
            },
            {
                "test_name": "Retrieve a post",
                "method": "GET",
                "endpoint": "https://jsonplaceholder.typicode.com/posts/1",
                "expected_status": 200,
                "body": None
            },
            {
                "test_name": "Update a post",
                "method": "PUT",
                "endpoint": "https://jsonplaceholder.typicode.com/posts/1",
                "expected_status": 200,
                "body": {
                    "id": 1,
                    "title": "Updated Post",
                    "body": "Updated API test",
                    "userId": 1
                }
            },
            {
                "test_name": "Delete a post",
                "method": "DELETE",
                "endpoint": "https://jsonplaceholder.typicode.com/posts/1",
                "expected_status": 200,
                "body": None
            }
        ]
    }

    results = execute_test_cases(sample_data)

    for result in results:
        print(result)

