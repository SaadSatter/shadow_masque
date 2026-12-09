---
handoff_id: HO-RC4-THROW-fix2
task_id: RC4-THROW-fix2
date: 2026-12-09
from: bug-fix
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/RC4-THROW-fix-qa.md@f5be954
source_branch: fix/RC4-THROW-c2
source_commit: the commit that adds this file (code commit ecc2b2a)
status: done
---

# RC4-THROW-fix2 (repair cycle 2)

## Defect QA-THROW-FIX-1: fixed
Reproduced first: `pytest tests/test_rc4_throw_fix_qa.py --runxfail -k both_dropped` failed (fresh join returned `full`).

Root cause: `server/match.py` `connection_lost`, early return added by QA-THROW-1 (the epilogue keeps running, no pause or forfeit). When both seats drop there, `_finish` later sets state "ended" with nobody connected, and nothing runs the `elif not any(connected)` -> `_reset_lobby()` branch, so tokens stay and `join(None)` returns `full`.

Repair (4 lines, `server/match.py` `join`): on a fresh join (no token), if state is "ended" and no seat is connected, call `_reset_lobby()` first. The result was already recorded by `_finish` and is untouched. I chose the lazy reset in `join` rather than resetting in `_finish` because the existing `tests/test_rc4_throw_fix_c1.py::test_decided_result_survives_any_disconnect_in_the_epilogue[dropping2]` asserts state stays "ended" after both drop, and I may not edit existing tests. Behaviour a client sees is the same as the ordinary path (fresh join gets seat A in a clean waiting lobby). Reconnect with a token still works until a fresh join resets.

Tests: removed the strict xfail marker on `test_both_dropped_in_epilogue_does_not_strand_the_room` (it now passes; nothing else in that file touched). New `tests/test_rc4_throw_fix_c2.py` (3 tests): result recorded exactly once, forfeit None, join ok; one seat staying connected does not reset; fresh join gets seat A, state waiting, one token.

Targeted: 5 rc4_throw files, 54 passed.

## Full suite (clean committed tree at ecc2b2a, 4 shards by file index mod 4, `uv run --all-extras pytest -q -p no:cacheprovider`)
```
shard0 1169 passed, 13 skipped, 29 xfailed, 1 warning in 220.78s
shard1  979 passed, 18 skipped, 11 xfailed, 2 warnings in 166.00s
shard2  914 passed, 25 skipped,  6 xfailed, 3 warnings in 184.13s
shard3 1249 passed, 15 skipped,  3 xfailed, 4 warnings in 181.58s
sum: 4311 passed, 71 skipped, 49 xfailed, 0 failed
```

## Scope
Changed: `server/match.py`, `tests/test_rc4_throw_fix_qa.py` (marker only), new `tests/test_rc4_throw_fix_c2.py`. Not touched: ../sm-play-rc4, servers, weights, heldout.

## Student decision required
None.
