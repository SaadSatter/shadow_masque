---
handoff_id: HO-RC4-THROW-fix-qa
task_id: RC4-THROW-fix-qa
date: 2026-12-09
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/RC4-THROW-fix.md@461ee94; docs/final/orchestration/reports/RC4-THROW-qa.md@7cc6edf; docs/final/orchestration/tasks/RC4-THROW-fix-qa.md@884bc74
source_branch: gate/RC4-THROW-fix-qa
source_commit: the commit that adds this file
reviewed_commit: 461ee9420391a4308c921734c5a5733235e60f2e
verdict: ACCEPT WITH NOTES
---

# RC4-THROW-fix-qa report

## Criteria
| Check | Met? | Evidence |
| --- | --- | --- |
| Result final once terminal (winner, loser, both drop in epilogue) | Met | `server/match.py:223-227`; `test_rc4_throw_fix_c1.py` x3 and the formerly xfail test pass: no pause, no deadline, `forfeit None`, state ended, reason `won:A`, real clock past 15 s grace |
| Mid-play disconnect still pauses and forfeits | Met | my `test_mid_play_disconnect_still_pauses_and_forfeits` (paused, deadline, forfeit A after grace) and `test_mid_play_reconnect_resumes` pass |
| Reconnect after drop in epilogue | Met | `test_reconnect_during_epilogue_keeps_result_and_connects` |
| Rematch after epilogue | Met | `test_rematch_after_epilogue_drop_of_one_seat_waits_for_reconnect`: no restart while B is gone; after B rejoins and presses, a new playing duel starts, forfeit None |
| Only server/match.py changed | Met | `git diff --name-only 7cc6edf..461ee94`: match.py, report, `tests/test_rc4_throw_fix_c1.py`, `tests/test_rc4_throw_qa.py` (5 lines in match.py) |
| xfail removal justified | Met | one-line marker removal, test now passes; diff shows nothing else touched |
| Nothing weakened | Met | no assertion edited or deleted |
| Full suite, clean committed tree | Met | below |

## Full suite (461ee94, tree clean at start; shards by file index mod 4, `uv run --all-extras pytest -q -p no:cacheprovider`)
```
shard0 1084 passed, 27 skipped, 28 xfailed, 1 warning in 265.83s
shard1 1053 passed, 22 skipped, 11 xfailed, 4 warnings in 158.10s
shard2  996 passed, 11 skipped,  7 xfailed, 3 warnings in 178.42s
shard3 1170 passed, 11 skipped,  3 xfailed, 2 warnings in 230.90s
sum: 4303 passed, 71 skipped, 49 xfailed, 0 failed
```
(The three decision-#64 clean-tree failures the implementer saw do not occur. My new test file was created while shards ran but was not in any shard's file list.) My four-file run: `tests/test_rc4_throw_fix_qa.py tests/test_rc4_throw_fix_c1.py tests/test_rc4_throw_qa.py tests/test_rc4_throw_r1.py`: 50 passed, 1 xfailed.

## Findings
- [minor] QA-THROW-FIX-1 `server/match.py:223-227` — if both humans drop inside the epilogue, the match finishes as "ended" with nobody connected and never reaches the `elif not any(connected)` -> `_reset_lobby()` branch (that branch is skipped by the early return). Reproduction: `uv run --all-extras pytest -q tests/test_rc4_throw_fix_qa.py --runxfail -k both_dropped` — a fresh `join(None)` returns `{'ok': False, 'code': 'full'}`. Expected: lobby reset like the ordinary ended-and-everyone-left path. Impact: coded rooms are reaped by the empty timer (`server/rooms.py` `Room.expired`), so only the codeless single lobby (`code None`, never expires) is stuck, and only for a double drop inside ~0.83 s. Suggested: in the early-return branch, also reset the lobby when no seat is still connected after the match ends (or call the same check in `_finish`). Marked strict xfail.

## Not checked
play.py, browser, concurrent RC4-DK merge; `VERSUS_REPIN` integration still open.

## Student decision required
None.
