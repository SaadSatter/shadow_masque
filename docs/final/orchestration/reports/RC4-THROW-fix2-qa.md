---
handoff_id: HO-RC4-THROW-fix2-qa
task_id: RC4-THROW-fix2-qa
date: 2026-12-09
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/RC4-THROW-fix2.md@98274fd
reviewed_commit: 98274fd
source_branch: gate/RC4-THROW-fix2-qa
source_commit: the commit that adds this file
verdict: ACCEPT
status: done
---

# RC4-THROW-fix2-qa

## Verdict: ACCEPT (no findings)

## Acceptance criteria -> evidence
| Criterion | Met | Evidence |
| --- | --- | --- |
| Codeless lobby usable after a double drop in the epilogue | met | `test_rc4_throw_fix_qa.py::test_both_dropped_in_epilogue_does_not_strand_the_room` passes (xfail removed); fresh join gets seat A, state waiting, one token (c2 test) |
| Engine result recorded once and unchanged | met | `_finish` untouched; c2 test asserts one `_on_finish` call, `forfeit None`, state "ended" before the fresh join |
| Lazy reset cannot discard a live or reconnectable match | met | `server/match.py:194-197` resets only on a fresh join (token None path, after the held-token reconnect branch returns) with state "ended" and no seat connected. My new tests: reconnect with held token before a fresh join keeps tokens and state; one seat connected -> fresh join `full`, no reset; both connected after end -> `full`; rematch pending with one seat connected survives a fresh join. Paused/playing/waiting states never match the condition |
| Coded rooms, room reaper | met | `server/rooms.py` unchanged; `Room.expired` still reaps coded rooms; codeless `code None` never expires, which was the stranded case |
| QA-THROW-1 behaviour kept | met | `tests/test_rc4_throw_fix_c1.py` and `test_rc4_throw_fix_qa.py` pass; early return in `connection_lost` unchanged (state stays "ended" after both drop) |
| Only server/match.py changed | met | `git diff --name-only f5be954..98274fd`: server/match.py, the report, tests/test_rc4_throw_fix_c2.py, and the marker-only edit to tests/test_rc4_throw_fix_qa.py |
| Nothing weakened | met | test diff is only removal of the strict xfail marker, which now passes; no assertion changed |

## Tests added
`tests/test_rc4_throw_fix2_qa.py` (4 tests). Targeted: 4 rc4_throw files, 15 passed.

## Full suite (clean committed tree at my gate branch, 4 shards by file index mod 4, `uv run --all-extras pytest -q -p no:cacheprovider`)
```
shard0 1210 passed, 24 skipped, 28 xfailed, 3 warnings in 212.79s
shard1 1016 passed, 11 skipped, 12 xfailed, 2 warnings in 184.37s
shard2  962 passed, 18 skipped,  6 xfailed, 3 warnings in 172.47s
shard3 1127 passed, 18 skipped,  3 xfailed, 2 warnings in 233.40s
sum: 4315 passed, 71 skipped, 49 xfailed, 0 failed
```
Matches the Bug Fix Agent's 4311 + my 4 new tests; skipped and xfailed counts equal theirs.

## Minor note (not a defect)
A fresh join after a double drop discards the old tokens, so a client holding an old token cannot reconnect after someone else joins. This equals the ordinary ended-and-everyone-left path.

## Not checked
play.py, browser, live servers (`../sm-play-rc4` untouched), RC4-DK merge, VERSUS_REPIN.

## Student decision required
None.
