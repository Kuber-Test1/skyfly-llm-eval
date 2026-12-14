import pytest
from google.genai import errors
from skyfly_bot import ask_bot
from golden_dataset import CASES

RUNS = 3  # keep small: free tier allows ~20 calls per day per model


def normalize(text: str) -> str:
    return text.replace("\u2019", "'")


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_pass_rate(case):
    passes = 0
    failures = []

    for run in range(1, RUNS + 1):
        try:
            answer = normalize(ask_bot(case["input"]))
        except errors.ClientError as e:
            if e.code == 429:
                pytest.skip("Quota exhausted - infrastructure error, not a bot failure")
            raise

        failed = [name for name, check in case["checks"].items() if not check(answer)]
        if failed:
            failures.append(f"Run {run} failed {failed}: {answer[:300]}")
        else:
            passes += 1

    rate = passes / RUNS
    print(f"\n{case['id']} ({case['category']}): {passes}/{RUNS} passed ({rate:.0%})")

    assert rate >= case["threshold"], (
        f"{case['id']} pass rate {passes}/{RUNS} is below {case['threshold']:.0%}\n"
        + "\n".join(failures)
    )