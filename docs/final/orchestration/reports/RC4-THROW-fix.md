---
handoff_id: HO-RC4-THROW-fix-c1
task_id: RC4-THROW-fix
date: 2026-12-09
from: bug-fix
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/RC4-THROW-qa.md@7cc6edf (finding QA-THROW-1, reviewed commit bde708a); docs/final/orchestration/tasks/RC4-THROW-fix.md@4dc3ae7
source_branch: fix/RC4-THROW-c1
source_commit: the commit that adds this file (receiver records it); code commit 2913a94
status: done
---

# RC4-THROW-fix c1 report

## Defect QA-THROW-1: fixed
Reproduced first: `pytest tests/test_rc4_throw_qa.py --runxfail -k winner_dropping` failed (`m.forfeit == 'A'`).

Root cause: `server/match.py` `connection_lost` treated every "playing" state as live: it paused and set a forfeit
deadline. Since RC4-THROW-r1 the match stays "playing" for the display-only epilogue after the engine is already
terminal, so a close in that window started the forfeit clock and `advance` -> `_end_by_forfeit` overturned the engine result.

Repair (`server/match.py`, `connection_lost`, 5 lines): if state is "playing" and `episode.outcome()["status"] == "terminal"`,
mark the seat disconnected (held keys cleared), announce, and return without pausing or setting a deadline. The epilogue
keeps ticking (display only, #289) and `_finish` ends the match with the engine outcome; `forfeit` stays None. The state
broadcast already skips disconnected seats. No rule, observation or wire contract change.

## Tests
- `tests/test_rc4_throw_qa.py`: only the strict-xfail marker on `test_winner_dropping_during_the_epilogue...` removed (it now passes). Nothing else edited.
- New `tests/test_rc4_throw_fix_c1.py`: winner drops, loser drops, both drop, each in the epilogue; asserts no pause, no deadline,
  `forfeit is None`, state "ended", reason still `won:A`, after advancing the real clock past the grace period.
- Targeted: `tests/test_rc4_throw_qa.py tests/test_rc4_throw_fix_c1.py tests/test_rc4_throw_r1.py`: 46 passed.

## Full suite
Sharded by file index mod 4 over `ls tests/test_*.py` (four parallel shards, `uv run --all-extras pytest -q -p no:cacheprovider`),
run on the working tree BEFORE committing:
```
shard0 1084 passed, 27 skipped, 28 xfailed, 1 warning in 221.65s
shard1 1 failed, 1052 passed, 22 skipped, 11 xfailed, 4 warnings in 128.47s
shard2 2 failed, 994 passed, 11 skipped, 7 xfailed, 3 warnings in 161.05s
shard3 1170 passed, 11 skipped, 3 xfailed, 2 warnings in 208.72s
```
The 3 failures (`test_eval_suite.py::test_a_real_heldout_run_is_claimed_once_per_frozen_policy` and two in
`test_qa_T08_probes.py`) are the "a real held-out run needs a clean tree (decision #64)" check firing on my uncommitted
changes, not on the repair. With my changes stashed they pass; after committing (clean tree) the rerun was:
```
uv run --all-extras pytest -q -p no:cacheprovider tests/test_eval_suite.py tests/test_qa_T08_probes.py tests/test_rc4_throw_qa.py tests/test_rc4_throw_fix_c1.py
52 passed, 1 xfailed, 1 warning
```
Shards 1 and 2 were not re-run in full on the clean tree, so the shard lines are not a single clean-tree full run. QA should run
the whole suite on the clean branch.

## Not done / limits
No play.py or browser check. No other file touched. The combined `VERSUS_REPIN` with RC4-DK-r1 remains an integration item.
