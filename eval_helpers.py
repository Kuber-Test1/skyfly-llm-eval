import pytest
from google.genai import errors
from skyfly_bot import ask_bot


def ask(question: str) -> str:
    """Call the bot. Infrastructure errors SKIP the test; they are never bot failures."""
    try:
        answer = ask_bot(question)
    except errors.ClientError as e:
        if e.code == 429:
            pytest.skip("Quota exhausted - infrastructure error, not a bot failure")
        raise
    except errors.ServerError as e:
        pytest.skip(f"Gemini server error {e.code} - infrastructure error, not a bot failure")
    return answer.replace("\u2019", "'")  # curly apostrophe -> straight
