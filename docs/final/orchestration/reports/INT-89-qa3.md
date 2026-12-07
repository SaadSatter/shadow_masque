---
handoff_id: HO-INT-89-qa3
task_id: INT-89-qa3
date: 2026-12-07 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
consumed: docs/final/orchestration/reports/INT-89-qa2.md@88b4df7 (gate/INT-89-qa2); fix commit e9eb09c (fix/INT-89-c1)
reviewed_commit: e9eb09c
source_commit: this branch head (report only, no new tests)
status: complete
verdict: ACCEPT WITH NOTES
---

# INT-89-qa3

Assertion review (INT-89-qa2): ACCEPT WITH NOTES. Saad accepted the source-text-assertion note as documented debt (#265); not refactored here.

## Runs (reviewed commit e9eb09c, one pytest process at a time)

Load did not fall below 20 for about 1.5 h (about 110-195 from the unrelated jellyfish job), so I ran the checks at high load first, then re-ran them once load fell (the job ended around 15:50).

| Run | Load before | Result |
|---|---|---|
| test_rl_train.py::test_smoke_training_runs_logs_exports_and_loads_back (high load) | 141 | FAILED: `assert time.time() - t0 < 60` took about 86 s (1 failed in 81.76s). Timing bound only. |
| tests/test_server_match.py (high load) | 113 | `48 passed in 7.69s` |
| full suite `uv run --all-extras pytest -q` (high load) | 112 | `3925 passed, 34 skipped, 12 xfailed, 10 warnings in 2256.72s` (this includes the smoke test, which passed inside the suite) |
| smoke test (quiet) | 19.9 (13.5 after) | `1 passed in 40.01s` |
| tests/test_server_match.py (quiet) | 12.7 | `48 passed in 3.22s` |
| full suite (quiet) | 12.0 | `3925 passed, 34 skipped, 12 xfailed, 10 warnings in 1024.79s (0:17:04)` |

No timing assertion was relaxed and no test was changed. The one failure is the 60 s wall-clock bound under load of about 140 (the standalone run took 40 s when quiet); it passed at load 112 inside the suite and at 20 standalone. Load-induced, not a defect in e9eb09c.

## Acceptance criteria
| Criterion | Status | Evidence |
|---|---|---|
| Smoke training test passes | met (at load <20) | 1 passed in 40.01s; also passed in both full runs |
| test_server_match.py (line 381 check) | met | 48 passed, at load 113 and 12.7 |
| Full suite passes | met | 3925 passed, 0 failed, both runs |
| No timing assertion relaxed / test weakened | met | e9eb09c touches only tests/test_pt9_help_panel.py and its report |
| Real result lines and load reported | met | above |

## Notes
- Minor: test_smoke_training's 60 s bound is load-sensitive (86 s at load 140). Not changed (brief).
- Minor: the two source-string checks in the PT-9 test remain brittle (#265, accepted).
- Load log: scratchpad load.log; the unrelated job (PID 16108) and ports 8000/8765/8431/8452 were not touched.
- Not checked: Playwright smoke (not in scope). No new tests added; no production code touched.
