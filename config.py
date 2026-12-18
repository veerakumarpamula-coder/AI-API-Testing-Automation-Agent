
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

import streamlit as st

api_key = os.getenv("GROQ_API_KEY") or st.secrets.get("GROQ_API_KEY")

if not api_key:
    raise ValueError("Groq API key not found. Check your .env file.")

client = Groq(api_key=api_key)

MODEL = "openai/gpt-oss-120b"


def get_ai_response(prompt):

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "user", "content": prompt}
        ],
        temperature=0.2,
        max_completion_tokens=3000,
        reasoning_effort="low",
        reasoning_format="hidden"
    )

    choice = response.choices[0]
    content = choice.message.content

    if not content or not content.strip():
        raise ValueError(
            f"Groq returned empty content. "
            f"Finish reason: {choice.finish_reason}"
        )

    return content.strip()

