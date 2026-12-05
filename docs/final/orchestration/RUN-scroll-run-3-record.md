# TR-2 run record: scroll-run-3 (orchestrator, session cb3e2471; authorised #212)

## Preflight (2026-12-04 ~23:53 local)
- Worktree ../sm-run-88e9978 detached at 88e997892c84c115f67f1aa3f7e8a492e594d3c9; `git status --short` empty.
- Output tools/rl/logs/scroll-run-3 did not exist.
- TR-1 checkpoint SHA-256 a6fac3c8596ffc8031bcb8a313953685cbcd9d5bba3fe4b438e8f2ee4b89eb45 (verified on file).
- Disk free 567 GiB (N-2: ≥1 GB; budget 500 MB). Replay logging (ML-SD1-6) on by default at this commit.
- No orchestration workload running; machine sleep prevented with `caffeinate -dimsu`; load average 6.4 (user applications only; none stopped).
- Frozen criteria and evaluation configuration: `evaluation/tr2_eval.py` constants at 88e9978; proposal r2 §6 at ml/TR-2-I d046f33 (QA 5db3d28, Gate 2 ebb5c3b with C1–C5); verdict rule PASS/MARGINAL/FAIL per #212.
- Command (exact): `uv run --frozen --extra play --extra train python -m tools.rl.train --out tools/rl/logs/scroll-run-3 --seed 0 --seconds 5100 --workers 2 --opponent-mix baseline=25,baseline-disguise=15,baseline-weapon=10,baseline-lurk=20,snapshot=30 --broad-eval-every 25 --broad-eval-seeds 1`
- Driver: <scratchpad>/tr2_train.sh (caffeinate; course-limit kill at 5,390 s; no retry).
