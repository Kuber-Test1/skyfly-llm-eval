import pytest
from skyfly_bot import ask_bot
from golden_dataset import CASES

RUNS = 3  # keep small: each call takes ~25 s on the free tier


def normalize(text: str) -> str:
    return text.replace("\u2019", "'")


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_pass_rate(case):
    passes = 0
    failures = []

    for run in range(1, RUNS + 1):
        answer = normalize(ask_bot(case["input"]))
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