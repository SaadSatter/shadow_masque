# scroll-run-2 preflight (orchestrator, #206)

- Time (UTC): 2026-12-03T23:01:14Z
- Worktree: `../sm-run-03ead03`; `git rev-parse HEAD` = 03ead03f4a9d267d2037b72a09c7d9b6f2982d4a; `git status --short` empty
- Output folder `tools/rl/logs/scroll-run-2`: did not exist
- Command: `uv run --frozen --extra play --extra train python -m tools.rl.train --out tools/rl/logs/scroll-run-2 --seed 0 --seconds 5100 --workers 2 --opponent-mix baseline=25,baseline-disguise=15,baseline-weapon=10,snapshot=50 --broad-eval-every 25 --broad-eval-seeds 1`
- Environment: macOS (Darwin 25.5.0, arm64, 10 CPUs), uv 0.12.15, system Python 3.13.5 (uv selects the project interpreter)
- Conflicting project workloads: none (no pytest, trainer or experiment runner process). Machine load average 16.9–18.7 from non-project applications (browser, system services); recorded as a run condition that may lower throughput.
- Stdout/stderr: `tools/rl/logs/scroll-run-2.stdout.log` (untracked)
