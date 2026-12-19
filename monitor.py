"""Read logs/traces.jsonl and print a health report with simple alerts."""
import json
from collections import Counter
from pathlib import Path

LOG_FILE = Path(__file__).with_name("logs") / "traces.jsonl"
FALLBACK = "Please contact SkyFly support"

# Example alert thresholds - a real team sets these from its own baseline.
MAX_ERROR_RATE = 0.20
MAX_P95_LATENCY_S = 30
MAX_EMPTY_ANSWERS = 0

rows = [json.loads(line) for line in LOG_FILE.read_text(encoding="utf-8").splitlines() if line.strip()]
ok = [r for r in rows if "error" not in r]
failed = [r for r in rows if "error" in r]

latencies = sorted(r["latency_s"] for r in ok)
p95 = latencies[int(0.95 * (len(latencies) - 1))] if latencies else 0
fallbacks = sum(FALLBACK in r["answer"] for r in ok)
empty = sum(r["empty_answer"] for r in ok)
error_rate = len(failed) / len(rows) if rows else 0
thinking = [r["tokens_thinking"] for r in ok if r.get("tokens_thinking")]

print(f"Calls logged:         {len(rows)}")
print(f"Errors:               {len(failed)} ({error_rate:.0%})  {dict(Counter(r['error'] for r in failed))}")
print(f"Fallback replies:     {fallbacks} of {len(ok)} answers")
print(f"Empty answers:        {empty}")
print(f"Latency p95:          {p95:.1f} s")
print(f"Avg thinking tokens:  {sum(thinking) / len(thinking):.0f}" if thinking else "Avg thinking tokens:  n/a")
print(f"Prompt versions seen: {dict(Counter(r['prompt_version'] for r in rows))}")

alerts = []
if error_rate > MAX_ERROR_RATE:
    alerts.append(f"Error rate {error_rate:.0%} is above {MAX_ERROR_RATE:.0%}")
if p95 > MAX_P95_LATENCY_S:
    alerts.append(f"p95 latency {p95:.1f}s is above {MAX_P95_LATENCY_S}s")
if empty > MAX_EMPTY_ANSWERS:
    alerts.append(f"{empty} empty answers (see Lab 1 Test 7)")
print("\nALERTS:\n- " + "\n- ".join(alerts) if alerts else "\nNo alerts.")
