# INT-89-qa3 — complete Gate 1 on the INT-89 fix (QA)

Consume: reports/INT-89-qa2.md on gate/INT-89-qa2 @ 88b4df7 and INT-89-fix @ e9eb09c.
Verify commit e9eb09c (fix/INT-89-c1). The assertion review is done (ACCEPT WITH NOTES);
Saad accepts the source-text-assertion note as documented technical debt (#265) — do not refactor.

Run, in this order, one pytest process at a time:
1. `uv run --all-extras pytest -q tests/test_rl_train.py::test_smoke_training_runs_logs_exports_and_loads_back`
2. `uv run --all-extras pytest -q tests/test_server_match.py` (the check at line 381)
3. `uv run --all-extras pytest -q` (full suite)

Load: an unrelated job (not ours, do not touch it) may still load the machine. Record `uptime`
before each run. Prefer load < 20; wait up to 6 h, then run anyway and report the load alongside
results. Do not relax timing assertions or weaken any test. Report real result lines and a verdict.
Never use `pgrep -f` patterns that match your own wait loop.
