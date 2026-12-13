---
task: FB-COUNT-c1
role: bug-fix
to: qa
status: done
consumed: docs/final/orchestration/tasks/FB-COUNT-c1.md@41919b6; docs/final/orchestration/reports/TR3-DEFAULT-tech-lead.md@0de32d6
branch: fix/FB-COUNT-c1 (from task/TR3-DEFAULT @ 0de32d6)
---
# FB-COUNT-c1

## Root cause
Three places counted fallback LOG ENTRIES, and one failed decision writes two entries with the same call (`agents/modes.py` `ModeRival.__call__` logs `controller_failed_no_input` and `policy_error`; `server/match.py` `_note_fallbacks` does the same per frame): `play.py` exit message, `server/__main__.py` duel summary, `server/match.py` `trace()`.

## Fix
- New `web/fallback_count.py::count_failed_decisions(entries, match=None)`: unique `(match, seat, call or frame)`. Seats and matches never merge. The log entries (both reasons) are unchanged.
- `play.py` exit message and `server/__main__.py` duel summary use the unique count. `Match.trace()` keeps `fallbacks` (both reasons) and adds `failed_decisions`.
- Why `web/` and not `agents/`: my first attempt put the helper in `agents/modes.py`; `tests/test_TR3_FINAL.py::test_the_committed_manifest_is_the_regeneration_of_the_committed_tree` failed because the frozen TR-3 protocol manifest hashes every file under `agents/` (and `pop/`, `evaluation/`, `tools/rl`). Moved it, `agents/modes.py` is byte-identical to 0de32d6. No frozen manifest was touched.
- Untouched: decision/fallback execution, `sm_playtest._tr3_rival`, tr3.py, weights, evaluation, engine, existing tests.

## Tests added
`tests/test_fb_count.py` (7): zero; one failure two reasons; distinct failures; same call on different seats; same call in different matches; server frame entries; real ModeRival with one injected error (log 2, unique decisions 1, fallbacks 1).
Note: tests and the fix were written in one step; I did not run the tests against the pre-fix code (they import the new helper, so they cannot pass without it).

## Full suite
Clean committed tree, `uv run --extra online --extra train --extra play pytest -q`:
`4658 passed, 72 skipped, 49 xfailed, 11 warnings in 1194.46s (0:19:54)`
(An earlier run with uncommitted changes showed 4 failures: 3 held-out-ledger tests refuse a dirty tree (decision #64), 1 was the manifest hash above. Both causes removed.)
