---
handoff_id: HO-RC4-INT-eval-fix
task_id: RC4-INT-eval-fix
date: 2026-12-09
from: evaluation-specialist
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/RC4-INT-tech-lead.md@56f6712
source_branch: gate/RC4-INT-eval-fix
source_commit: ac708a3
verdict: n/a (mechanical fix, no Gate 2 verdict)
---

# RC4-INT-eval-fix

## Change
`evaluation/rc4_throw/throw_grid.py`: `self._hearts` renamed to `self._start_hp` (two lines, 80 and 90). Only file touched. No test edited. The harness never reads `Guard._hearts`; the attribute was its own starting-hp list for the rivals. `grep '\._hearts' evaluation/ --include=*.py` is now empty.

## Checks
- `tests/test_pt7_p2_guard_hearts.py`, `tests/test_eval_rc4_throw_boundary.py`, `tests/test_eval_T08fix2_shipped_smoke.py`: 41 passed, 1 warning.
- Harness smoke `python -m evaluation.rc4_throw.throw_grid 4 /tmp/tg4.json 2` ran to completion (output to /tmp, not committed).
- Full suite on the clean committed tree (ac708a3, `git status` empty), `uv run --all-extras pytest -q -p no:cacheprovider`:
  - full run (my shard-3 file list came out empty through an awk off-by-one, so pytest ran all of `tests/`): `4370 passed, 71 skipped, 49 xfailed, 10 warnings in 648.39s (0:10:48)`
  - shards 0-2 of the intended split, run in parallel as a cross-check:
    - `1278 passed, 4 skipped, 4 xfailed, 2 warnings in 223.18s (0:03:43)`
    - `1075 passed, 20 skipped, 28 xfailed, 1 warning in 221.95s (0:03:41)`
    - `952 passed, 25 skipped, 11 xfailed, 2 warnings in 170.84s (0:02:50)`

The single full run is the authoritative line. Totals match the tech-lead's 4369 passed plus the one formerly failing test (4370, 71 skipped, 49 xfailed).

## Limitations
No visual check. No training, H7 or `--live`. `../sm-play-rc4` and servers untouched.
