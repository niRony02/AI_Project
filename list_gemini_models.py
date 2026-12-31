import os
from google import genai

try:
    client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
    print("Available Gemini models for your API key:")
    for m in client.models.list():
        print(m.name)
except Exception as e:
    print(f"Error: {e}")
