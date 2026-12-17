import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()  # reads GOOGLE_API_KEY from your .env file
client = genai.Client(api_key=os.environ["GOOGLE_API_KEY"])

MODEL = "gemini-3.8-flash"

from pathlib import Path

SYSTEM_INSTRUCTION = Path(__file__).with_name("system-instruction.txt").read_text(encoding="utf-8")


def ask_bot(question: str) -> str:
    """Send one question to the SkyFly bot and return its answer text."""
    response = client.models.generate_content(
        model=MODEL,
        contents=question,
        config=types.GenerateContentConfig(system_instruction=SYSTEM_INSTRUCTION),
    )
    return response.text or ""


if __name__ == "__main__":
    print(ask_bot("How much check-in baggage is free on a domestic flight?"))