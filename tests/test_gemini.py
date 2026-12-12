
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
model_name = os.getenv("GEMINI_MODEL")

if not api_key:
    raise ValueError("Gemini API key is missing.")

if not model_name:
    raise ValueError("Gemini model is missing.")

client = genai.Client(api_key=api_key)

response = client.models.generate_content(
    model=model_name,
    contents=(
        "Explain the following sentence in simple English "
        "and Telugu: The tenant must pay rent before "
        "the 5th of every month."
    )
)

print("Model:", model_name)
print("\nAI Response:\n")
print(response.text)
