---
handoff_id: HO-TR-XR-c1-bug-fix
task_id: TR-XR
date: 2026-12-03 ET
from: bug-fix
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/TR-XR-qa.md@890aeea; docs/final/orchestration/tasks/TR-XR-c1.md@origin/main; proposals/TR-X-greedy-vs-sampled.md@769e06c
source_branch: fix/TR-XR-c1
source_commit: see the final message (the commit that adds this file)
reviewed_commit: 890aeea
status: done
---

# TR-XR c1: bug-fix report

Files changed: `evaluation/greedy_vs_sampled.py`, new `tests/test_TRXR_c1.py`, this report. No existing test or QA file edited.

## F2 (major): full replay set never replayed. Fixed.
Root cause: `replay_set(rows)` was defined but no command called it, and `build_report` read sampled arms on the slice gate alone.
- New `verify` sub-command (`--weights --sha256 --out [--max-frames] [--no-fresh-process]`). It reads `rows-tuning.jsonl` and `rows-validation.jsonl`, takes `replay_set(rows)`, and checks each member against its recorded `state_hash` and `trace_sha`: in this process, in two fresh processes (PYTHONHASHSEED 1 and 2, via `digest --gids`), and without the policy (`runner_replay`). It also requires every member to carry this weights SHA and to be a planned game. It writes `replay-full.json` with `weights_sha256` and `verified_game_ids`. A skipped item (`--no-fresh-process`) is not a pass.
- `report` now calls `build_report(..., require_full=True)`. Sampled arms are unreadable ("replay not verified: ...") unless `replay-full.json` passed, has the same weights SHA as the rows and the gate, and covers every member of the current `replay_set(rows)`.
- `build_report` keeps its old default (`require_full=False`) so smoke and existing tests are unchanged.
- `digest` gained `--gids`; `--cids` and `--seeds` are now optional (old use unchanged).

## F1 (minor): rows carry no weights SHA. Fixed.
Root cause: `play_game` rows had no checkpoint field and `run_games` resumed by `game_id` only. Rows now carry `weights_sha256`; `run_games` raises `RefusedError` on resume if any existing row has a different or missing SHA; `build_report` marks sampled arms unreadable if rows differ from the gate's SHA. QA's strict xfail `tests/test_TRXR_qa.py::test_rows_record_checkpoint_identity` now XPASSes (strict, so it shows as FAILED): **QA must remove the marker.**

## N2 (minor): capped gate understates cost. Fixed.
`run` refuses (rc 2) a gate whose `slice.max_frames` is set below `LIMIT_FRAMES` (3600).

## Not touched
N1, N3, N4 (out of scope).

## Tests
```
uv run --all-extras pytest -q tests/test_TRXR_c1.py tests/test_TRXR_qa.py tests/test_TRXR_runner.py tests/test_M4FA_sampler.py
1 failed, 97 passed in 14.15s
```
The one failure is the strict XPASS of F1 above, expected until QA un-xfails it. New tests (9, all pass): row SHA and resume refusal, rows without SHA refused, verify pass/skip semantics, report requires verify, wrong weights or partial coverage refused, tampered row detected, bounded fresh-process verify (two hash seeds), stray row refused, capped gate refused, report CLI.

## Smoke
`smoke --conditions 1` on a random-init net: gate ran and smoke completed in 47 s. Not an experiment result. The full `verify` over a real 1,584-game table was not run (no trained checkpoint, no full experiment); only the synthetic 6-row fixture was verified, including real fresh processes.

## Known limitations
Verification is for this platform and Python build only. Full suite not run (targeted only, per brief).

## Requested next action
QA: un-xfail `test_rows_record_checkpoint_identity`, re-review F1, F2, N2.
