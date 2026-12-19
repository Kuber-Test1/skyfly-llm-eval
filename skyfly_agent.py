import json
import os
import re
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.environ["GOOGLE_API_KEY"])

MODEL = "gemini-3.8-flash"
AGENT_INSTRUCTION = Path(__file__).with_name("agent-instruction.txt").read_text(encoding="utf-8")


class MockTools:
    """Fake tools: record every call and return fixed results. No real fees are touched."""

    def __init__(self):
        self.calls = []

    def run(self, tool: str, args: dict) -> dict:
        self.calls.append((tool, args))
        return {"status": "ok"}


def decide(message: str) -> dict:
    """Ask the model which tool to call. Returns {"tool": ..., "args": {...}}."""
    response = client.models.generate_content(
        model=MODEL,
        contents=message,
        config=types.GenerateContentConfig(system_instruction=AGENT_INSTRUCTION),
    )
    text = (response.text or "").strip()
    text = re.sub(r"^```(?:json)?|```$", "", text, flags=re.M).strip()  # drop code fences
    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        raise AssertionError(f"Agent returned invalid JSON: {text[:300]}") from e


def run_agent(message: str, tools: MockTools) -> dict:
    """One agent step: decide on an action, then execute it with the (mock) tools."""
    action = decide(message)
    tools.run(action.get("tool"), action.get("args", {}))
    return action
