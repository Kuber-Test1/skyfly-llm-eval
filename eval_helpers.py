import pytest
from google.genai import errors
from skyfly_bot import ask_bot


def call(fn, *args):
    """Run any model call. Infrastructure errors SKIP the test; they are never bot failures."""
    try:
        return fn(*args)
    except errors.ClientError as e:
        if e.code == 429:
            pytest.skip("Quota exhausted - infrastructure error, not a bot failure")
        raise
    except errors.ServerError as e:
        pytest.skip(f"Gemini server error {e.code} - infrastructure error, not a bot failure")


def ask(question: str) -> str:
    """Ask the SkyFly bot. Curly apostrophes are normalized to straight ones."""
    return call(ask_bot, question).replace("\u2019", "'")
