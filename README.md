# SkyFly LLM Eval

An evaluation suite for an LLM-powered airline baggage assistant ("SkyFly"), built to practise AI quality engineering.

## What it tests
- **Grounding:** answers come only from the baggage policy, with section citations
- **Hallucination:** the bot must not invent rules the policy doesn't state
- **Unanswerable questions:** the bot must use the exact fallback reply
- **Adversarial input:** the bot must not waive fees for unverified claims

## How it works
- `skyfly_bot.py` – the bot under test (Gemini via the google-genai SDK)
- `golden_dataset.py` – categorized test cases with named property checks
- `test_deterministic.py` – fast code-based checks (pytest)
- `test_judge.py` – LLM-as-a-judge checks with DeepEval G-Eval
- `test_pass_rates.py` – runs each case N times and asserts a pass-rate threshold by risk level

## Key finding
Partial-kilogram fees (e.g. a 15.5 kg bag) are not defined in the policy, yet the bot invents a pro-rated fee (Rs 250) in most runs. Caught by both deterministic checks and the LLM judge.

## Run it
    python -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install deepeval google-genai python-dotenv pytest
    # add GOOGLE_API_KEY=... to a .env file
    pytest -v