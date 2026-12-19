import hashlib
import json
import os
import re
import time
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()  # reads GOOGLE_API_KEY from your .env file
client = genai.Client(api_key=os.environ["GOOGLE_API_KEY"])

MODEL = "gemini-3.8-flash"
SYSTEM_INSTRUCTION = Path(__file__).with_name("system-instruction.txt").read_text(encoding="utf-8")
PROMPT_VERSION = hashlib.sha256(SYSTEM_INSTRUCTION.encode("utf-8")).hexdigest()[:12]
LOG_FILE = Path(__file__).with_name("logs") / "traces.jsonl"


def _mask(text: str) -> str:
    """Basic PII masking before anything is written to disk."""
    text = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "[email]", text)
    return re.sub(r"\+?\d[\d\s-]{8,}\d", "[phone]", text)


def _log(record: dict) -> None:
    LOG_FILE.parent.mkdir(exist_ok=True)
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def ask_bot(question: str) -> str:
    """Send one question to the SkyFly bot, log a trace, and return the answer text."""
    record = {
        "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "model": MODEL,
        "prompt_version": PROMPT_VERSION,
        "question": _mask(question),
    }
    start = time.perf_counter()
    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=question,
            config=types.GenerateContentConfig(system_instruction=SYSTEM_INSTRUCTION),
        )
    except Exception as e:
        record["latency_s"] = round(time.perf_counter() - start, 2)
        record["error"] = f"{type(e).__name__} {getattr(e, 'code', '')}".strip()
        _log(record)
        raise

    answer = response.text or ""
    usage = response.usage_metadata
    record.update(
        answer=_mask(answer),
        latency_s=round(time.perf_counter() - start, 2),
        empty_answer=not answer,
        tokens_in=getattr(usage, "prompt_token_count", None),
        tokens_out=getattr(usage, "candidates_token_count", None),
        tokens_thinking=getattr(usage, "thoughts_token_count", None),
    )
    _log(record)
    return answer


if __name__ == "__main__":
    print(ask_bot("How much check-in baggage is free on a domestic flight?"))
