---
handoff_id: HO-G4-CI-c1-bug-fix
task_id: G4-CI-c1
date: 2026-12-13
from: bug-fix
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/G4-CI-c1.md@5a77181 (decisions #329, #330)
source_branch: fix/G4-CI-c1
source_commit: 4a6bfdb
reviewed_commit: n/a
verdict: n/a
scope: add --lan to one sm.main call in tests/test_tr3_default.py
next_action: QA reviews the one-line diff; orchestrator weighs the one full-suite failure noted below
student_decision_required: no
---

# G4-CI-c1: bug-fix report

Status: done for the authorized change; full suite shows 1 failure (unrelated test, see below).

## Exact diff (tests/test_tr3_default.py:83)
```
-    sm.main(["--rival", "ai", "--port", "0"])
+    sm.main(["--rival", "ai", "--port", "0", "--lan"])
```
All assertions in the test are unchanged; no other file or test was edited. Not skipped, mocked or weakened.

## Root cause
`server/__main__.py:159-161` exits with status 2 ("cloudflared is required for public play") when `--lan` is absent and `shutil.which("cloudflared")` is None. The test called main without `--lan`, so it passed only on machines with cloudflared installed. Production code is correct and unchanged.

## Before / after, PATH=/usr/bin:/bin (cloudflared excluded)
Confirmed in that environment: `shutil.which("cloudflared")` -> `None`.
- Before (5c1480f): `pytest -q tests/test_tr3_default.py` -> `1 failed, 13 passed in 31.76s`; failing test `test_the_server_entry_point_loads_tr3_by_default`, error "python -m server: error: cloudflared is required for public play". Defect reproduced.
- After (4a6bfdb), same PATH: `14 passed in 11.71s`.
- After, normal PATH (cloudflared present): `14 passed in 12.43s`.

## Full suite (one run, 4a6bfdb, normal PATH, `uv run --extra online --extra train --extra play pytest -q`, fresh worktree venv)
`1 failed, 4744 passed, 72 skipped, 49 xfailed, 13 warnings in 1003.97s (0:16:43)`

The one failure (from .pytest_cache lastfailed): `tests/test_eval_suite.py::test_a_real_heldout_run_is_claimed_once_per_frozen_policy`. It is not the test fixed here and is not in the authorized scope. I did not rerun, investigate or touch it (it exercises the held-out claim ledger) and did not start a second full run (#330). The CI run 49087132956 had 1 failed, 4744 passed for the cloudflared test; this local run has the same counts but a different failing test, so the cloudflared fix is confirmed by the targeted runs above and the heldout failure needs a separate look (could be local/environmental or a real CI-masked defect; unknown).

## Not fixed: tests/test_t22_server.py:148
It calls `main(["--rival", "ai", "--port", "0"])` without `--lan`. It expects a non-zero SystemExit (`assert e.value.code not in (0, None)`) after `verify_shipped` is forced to fail, so it passes whether the exit is from the cloudflared check or the weights check. It is not the same defect (no failure without cloudflared), is outside decision #329's one-test authorization, and was left untouched. Note it only weakly tests the weights-failure path on machines without cloudflared.
