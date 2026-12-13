---
handoff_id: HO-ML-SD1-6-qa
task_id: ML-SD1-6
date: 2026-12-04 ET
from: qa
to: evaluation-specialist
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/ML-SD1-6-ml-agent.md@a3a9dc0; docs/final/orchestration/tasks/ML-SD1-6-qa.md@origin/main
source_branch: gate/ML-SD1-6-qa
source_commit: see the commit that adds this report (tests/test_ML_SD1_6_qa_independent.py)
reviewed_commit: a3a9dc0f825252f33e64dc163156c7a06679b592
verdict: ACCEPT WITH NOTES
---

# ML-SD1-6: qa report (Gate 1)

Status: done

## Work completed
Read the diff d0c6b86..a3a9dc0 (env.py +4, train.py +33, new provenance.py and replay.py, one new test file; no existing test edited, confirmed with `git diff --name-only`). Built my own bounded harness (seed 29, 6 updates x 4 games, max_frames 500, snapshot_every 1, snapshot_prob 0.7, different weight-perturbation stub from the worker's, no optimiser step, workers=1) and tested equivalence, replay, tamper probes and overhead. No training, no H7.

## Paths
`tests/test_ML_SD1_6_qa_independent.py` (new, 16 tests: 15 pass, 1 strict xfail for QA-1).

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | On vs off: same RNG/draw order, opponent sampling, log rows, updates, weights bytes; sealed default unchanged; no existing test edited | yes | My `test_on_off_identical_rows_and_weights`: log rows (minus elapsed_s) and `weights.json` bytes identical, no games.jsonl/snapshots when off. Code review: every hook is read-only (`actor_dict` copy, hashing, file writes); no `rng` call added in `train`; `_plan` untouched. Worker's RNG-state and 1,120-draw tests pass. Diff vs d0c6b86 modifies only env.py and train.py |
| 2a | `play_episode` always returns `trace_sha256`, `seat_decisions`: consumers affected? | yes, none | grep of all callers (train, m5_measure, replay, tests M3/M3F/T07/fix1): all read named keys, none iterates or hashes the whole result. M3 golden hash is over task dicts (unchanged). 79 targeted tests pass (M2, M3 equivalence/metrics, fix1, replay). Cost: trace hash is run on every game incl. eval, about 0.2 ms |
| 2b | `provenance` plain class attribute | yes, note | Not in `fields()` or `asdict` (my test), toggled per instance without leaking to new instances. Default ON, so a plain `TrainConfig` run now writes about 0.42 MB per update; opt-out is Python only (no CLI flag), and it is not recorded in `config.json`, so a run directory does not say whether it was meant to log. See N-1 |
| 3 | Own harness: at least 10 of 10 logged games replay incl. snapshot games; tamper probes detected | yes | 24 of 24 games replay (all snapshot games included); CLI `python -m tools.rl.replay <dir> --n 10`: "10 of 10 replayed"; `--only-snapshot --n 10` exit 0. Tamper: edited opponent snapshot and appended byte to learner file -> `snapshot_file_sha256`; deleted snapshot -> `snapshot_file_missing`, CLI exit non-zero; edited games row fields rng_seed, learner_first, trace_sha256, frames, outcome, final_snapshot_sha256, seat_decisions, swapped opponent sha -> not ok. Edited `seed` is NOT detected (QA-1) |
| 4 | Overhead and storage reproduce; project 5,100 s | yes | Below |

## Overhead and storage (my run: seed 41, 5 updates x 16 games, 1200 frames, stub update, in-process)
- Wall time, on vs off, two runs each: off 4.80 s and 4.75 s; on 4.84 s and 4.84 s (about 1 to 2 percent, near noise). Matches the worker's "within noise".
- Storage: 6 snapshot files (5 learner states plus the initial; pool entries are dedupe hits) = 2,546,534 bytes, 424 KB each; `games.jsonl` 55,618 bytes for 80 games (695 B/game). Reproduces the worker's 430 KB and 700 B.
- Projection for a 5,100 s run: about 0.42 MB x U + 11 KB x U, U = number of updates. The update count depends on real per-update time, which I did not measure (no training). Examples: U = 300 gives about 130 MB, U = 500 about 215 MB, U = 1,000 about 430 MB. Snapshot weights dominate (about 97 percent). Cost is linear in U and not capped; the report does not name a disk budget.

## Tests run
```
uv run --frozen --all-extras pytest -q tests/test_ML_SD1_6_qa_independent.py
15 passed, 1 xfailed
uv run --frozen --all-extras pytest -q tests/test_ML_SD1_6_replay_logging.py tests/test_M2_qa_independent.py tests/test_M3_qa_equivalence.py tests/test_M3_qa_metrics.py tests/test_rl_fix1_errors.py tests/test_M2_opponent_sampling.py
79 passed in 15.41s
```
Full suite not rerun (worker's line: 3384 passed, 33 skipped, 6 xfailed at 981e357).

## Findings
Reproduced:
- [minor] QA-1 `tools/rl/replay.py:62-66` and `tools/rl/env.py:273`: the logged engine `seed` is not tamper-evident. `replay_game(dir, dict(g, seed=g["seed"]+1))` still reports ok for all 24 games of my harness, because the arena run is not sensitive to the engine seed here (the policy `rng_seed` is detected). Expected: an edited seed fails, or the log states that seed does not affect play. Test: `test_tamper_edited_seed_detected` (strict xfail, reason QA-1). It does not threaten replayability (the correct seed is replayed), only the claim that a games row is fully checked.

Notes (not defects):
- N-1 `train.py` `TrainConfig.provenance`: default on and invisible to `config.json`/CLI. Suggest the Evaluation Specialist or orchestrator decide whether `summary.json` should record `provenance: true` and the snapshot byte total. A class attribute can also be shadowed by an instance without any type check; acceptable given the M2 test constraint.
- N-2 Storage is uncapped (above).
- N-3 `game_record` docstring mentions a `provenance=True` flag that no longer exists (`provenance.py:87`), cosmetic.

Unverified: replay bit-exactness after real `ppo.update` steps and across machines/BLAS (the worker states the same limit; not testable without training).

## Known limitations
Greedy eval games are not logged (worker states it). Replay uses a zero critic, which cannot affect actions.

## Not checked
Real optimiser steps, multi-worker (workers>1) logging order, full-suite rerun, CI files (no change in diff), cross-platform replay.

## Requested next action
Evaluation Specialist Gate 2 (training logging). QA-1 may be fixed or recorded as a known limit; it does not block.

## Student decision required
none
