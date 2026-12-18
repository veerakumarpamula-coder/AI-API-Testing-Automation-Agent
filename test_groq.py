from config import get_ai_response

try:
    result = get_ai_response(
        "Explain API testing in three simple points."
    )

    print("Groq connection successful!")
    print(result)

except Exception as e:
    print("Error:", e)