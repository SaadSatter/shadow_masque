---
handoff_id: HO-M2-qa
task_id: M2
date: 2026-12-03
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/M2-ml-agent.md@a9ece55; docs/final/orchestration/tasks/M2.md@ea9b212
source_branch: gate/M2-qa
source_commit: see the commit that adds this file on gate/M2-qa
reviewed_commit: a9ece5538a04a267859ee75f2a5dc957fe98709c
verdict: ACCEPT WITH NOTES
scope: Gate 1 of M2 (opponent sampling in tools/rl/train.py, default = sealed)
next_action: evaluation-specialist (Gate 2), then orchestrator Gate 3 with the full suite (#190)
student_decision_required: no
---

# M2: QA report (Gate 1)

Verdict: **ACCEPT WITH NOTES**. No blocker or major finding. No training, no non-default run beyond zero-update planning, no H7/heldout, no production or existing-test edits. Targeted tests only.

## Independent proof (tests/test_M2_qa_independent.py, 34 tests)
The old code is run itself: `git show 4dc8609:tools/rl/train.py` is exec'd as a module, and its real `train()` loop runs next to the new one. `_run`/`_batch` are fakes and `ppo.update` is a deterministic stub that changes the weights each update (so every pool snapshot differs and a wrong pool index would show). No optimiser step, no episode.

| Check | Result |
| --- | --- |
| Old vs new `train()`, 210 updates x 16 episodes, seeds 0, 3, 11, plus snapshot_every=1/pool=3/prob=0.3, prob 0.0, prob 1.0 | all 3360 task dicts equal per config (opponent incl. snapshot weights, starts, seed, learner_seat, rng_seed, learner_first, max_frames, diagnostics), identical log rows (incl. per-update `opponent_mix`), identical summary |
| Pool-empty start, growth, eviction | first 16 (and first 80 at default cadence) are baseline; snapshots appear after the first pool append; pool cap exercised |
| RNG state | equal task sequence over 210 updates implies equal primary-stream state at every step; default config never builds the second RNG (only `init_params` and the primary `default_rng(0)` are created) |
| M3 goldens vs aa2c0dd | `tests/test_M3_qa_equivalence.py` passes unchanged |
| Non-default mix | spy on both streams: 0 calls and unchanged `bit_generator.state` on `rng`; all draws on `rng2`; non-draw plan fields equal the default plan; mix without `rng2` raises; empty pool gives all baseline |
| Unwired kinds | `baseline-disguise`, `baseline-weapon`, `""`, `Baseline`, `rl` raise in `validate_sampling`, `train()` and `plan_opponents` |
| CLI | old `main()` (run from 4dc8609) vs new `build_parser/config_from_args` build equal configs on 6 flag sets (all 8 old flags); no flag = `TrainConfig()`; the option set is the old 8 plus exactly 4 new; bad values (prob <0, >1, nan; pool 0; every 0/-3; negative or all-zero weights; malformed mix) are rejected |
| summary.json / config.json | summary keys equal old, 12 keys plus `wall_seconds` (author's test pins 13); config.json differs by exactly `opponent_mix: []` |

Results: `pytest -q tests/test_M2_qa_independent.py` 34 passed; `tests/test_M2_opponent_sampling.py tests/test_M3_qa_equivalence.py tests/test_t41_completion.py` 42 passed.

## Acceptance criteria -> evidence
| Criterion (brief) | Met | Evidence |
| --- | --- | --- |
| Fields and flags for snapshot prob, pool size, cadence, defaults = sealed | Yes | CLI equivalence tests, `TrainConfig()` identity |
| Named hook for other kinds, not wired | Yes | `opponent_mix`/`OPPONENT_KINDS`; unwired kinds raise |
| Planning factored out, function of (cfg, pool, rng, episodes) | Yes | `plan_opponents`; old/new loop equality |
| Extra randomness from a second stream, primary order untouched | Yes | spy test; default builds no rng2 |
| No-learning proof, >=200 updates, planned opponents/seeds/starts/RNG equal pre-M2 | Yes | 210-update old-vs-new above (real old code) |
| M3 equivalence still passes | Yes | goldens pass |
| summary.json keys pinned | Yes | both test files |
| No reward/draw/hyperparameter/inference/contract/eval-set change | Yes | diff is `tools/rl/train.py`, one test file, the report; train.py diff touches only planning, validation, CLI. Task dict still carries params, reward, max_frames, diagnostics |
| Failing tests first | Not re-verified | author states 19 failed before; not reproducible without editing the code |

## Findings
- [minor, unverified-as-defect] `tools/rl/train.py` `main()`: validation runs inside `train()` and only `TrainingError` is caught, so a bad CLI value (for example `--snapshot-prob 2`) ends in a ValueError traceback after `config.json`... actually before it: `validate_sampling` is the first line of `train()`, so no files are written. Exit is still a traceback, not a clean message. Cosmetic.
- [note] `config_from_args` does not validate; `--opponent-mix baseline-disguise=1` parses and fails at `train()`. Fine, but a pre-flight check would fail faster.
- [note] The `snapshot_prob` rule is ignored when `opponent_mix` is set (mix replaces it). Documented by the author; Gate 2 should keep it in mind.
- [note] `nan` for `--snapshot-prob` is rejected by the range check (tested).
- [note] The author's `config.json` addition is not pinned by their tests; my test pins it.

## Not checked
Full suite (orchestrator, Gate 3, #190). Non-default behaviour beyond planning statistics (out of scope, #196 to #198). Mutation of production code to prove my tests fail on a regression (not allowed to edit production); the old-code comparison would fail on any change in draw order or pool handling by construction.
