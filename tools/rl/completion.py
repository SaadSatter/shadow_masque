"""What counts as a finished training run (decision #183; T28-prep-final.md section 5).

Read-only: it reads `summary.json`, `log.jsonl` and `config.json` of a finished run and says whether the run
completed successfully. It changes nothing and never starts a run.

  python -m tools.rl.completion tools/rl/logs/scroll-run-1

Three different things:
  * the wall-clock cap (WALL_CAP_SECONDS) is a ceiling, not a target. A run that ends earlier
    for a normal reason (`max_iters`) is not a failure;
  * minimum useful progress is the floor below, fixed before the run;
  * successful completion = the integrity checks pass AND the floor is met, whether the run
    stopped at the cap or ended normally before it.
The stop reason is the trainer's existing `stopped` field in `summary.json` (`time_cap`,
`max_iters`, `policy_error`, `final_check_policy_error`); the cap is `total_seconds` in `config.json`.
The floor is about progress, not about strength: no win-rate threshold, no checkpoint picked by
score. Whether the weights are good is the validation and H7 question, not this one.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

WALL_CAP_SECONDS = 5100.0       # #183: the ceiling (85 minutes), recorded in the summary
MIN_UPDATES = 100               # PPO updates (16 episodes each): at least 1,600 episodes
MIN_STEPS = 50_000              # macro decisions; about a tenth of the 0.5 to 1.5 million estimate
SIGNAL_WINDOW = 20              # learning signal: mean win rate vs baseline, last 20 updates
#                                 against the first 20 (rows with a rate only)
OK_STOPS = ("time_cap", "max_iters")        # the two ways a run may end without an error


def _finite(v) -> bool:
    if isinstance(v, dict):
        return all(_finite(x) for x in v.values())
    if isinstance(v, (list, tuple)):
        return all(_finite(x) for x in v)
    return not (isinstance(v, float) and not math.isfinite(v))


def _window_mean(rows: list[dict]) -> float | None:
    rates = [r["train_win_rate_vs_baseline"] for r in rows
             if r.get("train_win_rate_vs_baseline") is not None]
    return sum(rates) / len(rates) if rates else None


def assess(summary: dict, log: list[dict], config: dict | None = None) -> dict:
    stop = summary.get("stopped")      # the trainer's own record: time_cap, max_iters, policy_error,
    #                                     or final_check_policy_error (a failed final check overwrites it)
    final = summary.get("final_check_vs_baseline_tuning_pure_python")
    checks = {
        "stopped_without_error": stop in OK_STOPS,
        "no_policy_errors": summary.get("policy_errors") == 0
                            and all(r.get("policy_errors", 0) == 0 for r in log),
        "weights_exported": bool(summary.get("weights_sha256")) and not summary.get("weights_failed"),
        "final_check_passed": final is not None and not final.get("failed", True),
        "log_finite": all(_finite(r) for r in log),
    }
    first = _window_mean(log[:SIGNAL_WINDOW])
    last = _window_mean(log[-SIGNAL_WINDOW:]) if len(log) >= 2 * SIGNAL_WINDOW else None
    signal = first is not None and last is not None and last > first
    progress = {"updates_ok": summary.get("updates", 0) >= MIN_UPDATES,
                "steps_ok": summary.get("steps", 0) >= MIN_STEPS, "learning_signal": signal}
    integrity_ok, floor_met = all(checks.values()), all(progress.values())
    cap = (config or {}).get("total_seconds")
    return {"stop_reason": stop, "cap_reached": stop == "time_cap",
            "wall_seconds": summary.get("wall_seconds"), "wall_cap_seconds": cap,
            "updates": summary.get("updates"), "steps": summary.get("steps"),
            "integrity": checks, "integrity_ok": integrity_ok, "progress": progress,
            "floor_met": floor_met, "learning_signal": signal,
            "first_window_win_rate": first, "last_window_win_rate": last,
            "successful": integrity_ok and floor_met,
            "floor": {"min_updates": MIN_UPDATES, "min_steps": MIN_STEPS,
                      "signal_window": SIGNAL_WINDOW}}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1:
        print("usage: python -m tools.rl.completion <run folder>", file=sys.stderr)
        return 2
    run = Path(args[0])
    summary = json.loads((run / "summary.json").read_text())
    log = [json.loads(l) for l in (run / "log.jsonl").read_text().splitlines() if l.strip()]
    cfg = run / "config.json"
    result = assess(summary, log, json.loads(cfg.read_text()) if cfg.exists() else None)
    print(json.dumps(result, indent=1))
    return 0 if result["successful"] else 1


if __name__ == "__main__":
    sys.exit(main())
