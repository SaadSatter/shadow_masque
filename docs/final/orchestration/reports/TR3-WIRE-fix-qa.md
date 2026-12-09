---
handoff_id: HO-TR3-WIRE-fix-qa
task_id: TR3-WIRE-fix-qa
date: 2026-12-09 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
consumed: docs/final/orchestration/reports/TR3-WIRE-fix.md@045545c; reports/TR3-WIRE-qa.md@94692fc (F1, F2)
reviewed_commit: 045545c (code bf52259)
status: done
verdict: ACCEPT
---

# TR3-WIRE-fix QA re-check

No training, H7, --live or stash. Temp dirs only; the stale `tr2_control.jsonl` stayed byte-identical.

| Check | Result | Evidence |
| --- | --- | --- |
| D6 refuses existing --out before any write | Met | `train_tr3.main` tests `Path(a.out).exists()` before `train.train`; my subprocess test (`python -m tools.rl.train_tr3 --out <existing dir / file>`) exits 2 with REFUSED and the tree is unchanged |
| D6 command goes through the guard | Met | the entry point is `tools.rl.train_tr3`; `train.train` is only called after the check (order test). `tools.rl.train` run directly still reuses a dir (TR-2 path, `train.py` not in the diff) |
| run/control refuse the stale file in any spelling | Met | absolute, `..`, relative and symlink all refuse; `main` returns 2 for both `run` and `control` |
| Rows of another engine/weights/label, or missing fields, refused, never half-resumed | Met | bad second row refused; missing `engine` refused; `_guard_out` runs first in `run()`, before checkpoint load and any write |
| Fresh output and legitimate resume work | Met | absent path, empty/blank-line file, same-identity rows (also upper-case SHA) pass |
| TR-2 paths unchanged | Met | diff 94692fc..045545c touches only criteria, train_tr3, manifest, tests, report |
| Manifest 4b923791... | Met | regenerated with the committed provisional note: byte-identical to the committed JSON, SHA 4b923791caecbcc422e98f8dc59f008cd2a969cd67a3f84ce5890681d78b2a27 |
| Full suite | Met | below |

Tests: `tests/test_TR3_WIRE_fix_qa.py` (8 tests, all pass) with the maintainer's `test_TR3_WIRE_fix.py` (11): 20 passed.

```
uv run --frozen --all-extras pytest -q -rfs -p no:cacheprovider   (76b0a61 = 045545c plus my test file)
1 failed, 4619 passed, 71 skipped, 49 xfailed, 11 warnings in 842.96s (0:14:02)
```
The one failure is `tests/test_online_rooms.py::test_two_rooms_play_independent_duels_and_a_stalled_client_stalls_nobody`: `ConnectionClosedError 1011 keepalive ping timeout`, a websocket timing flake while the machine ran the full suite. The file is untouched by this change. Rerun alone: `20 passed in 38.88s`. The fix author's run was 4611 passed with no failure; 4611 + my 8 = 4619.

## Findings
None blocking. Minor note N6: a truncated or corrupt JSON line in an existing output file makes `_guard_out` raise `JSONDecodeError` (a crash with no write, not a silent resume), not a `refused:` message with exit 2. Acceptable.

Open items carried over, unchanged: the manifest must be regenerated after the RC4 control; N1 to N5 of the earlier report.
