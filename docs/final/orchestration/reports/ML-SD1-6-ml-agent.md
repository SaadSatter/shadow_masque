---
handoff_id: HO-ML-SD1-6-ml-agent
task_id: ML-SD1-6
date: 2026-12-04 ET
from: ml-agent
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/ML-SD1-6.md@f71a4a4; backlog/ML_BACKLOG.md@ef65746; reports/SD-1-eval.md@70e60de; reports/SD-1-r1-ml-agent.md@ef65746
source_branch: ml/ML-SD1-6
source_commit: 981e3579b3efb6da374b7b058dc10cb629bd6c8c
reviewed_commit: n/a
verdict: n/a
scope: reproducible self-play logging (snapshot store, per-game provenance, replay tool); logging only, no training run, no H7
next_action: QA, then Evaluation Specialist Gate 2
student_decision_required: no
---

# ML-SD1-6: ml-agent report

Status: done

## Work completed
Failing tests first (fb89404), then the change (981e357). `tools/rl/provenance.py` (new): content-addressed snapshot store and per-game records. `tools/rl/replay.py` (new): re-creates a logged game from `games.jsonl` plus the store and compares hashes. `tools/rl/train.py` and `tools/rl/env.py`: small additive hooks. No sampled draw, reward, update or weights path was changed.

What a run now writes next to `log.jsonl` (default on; `log.jsonl`, `config.json`, `summary.json` keep their sealed content):
- `snapshots/<sha256>.json`: every pool snapshot when it enters the pool, and the learner's actor at the start of every update (the weights that played that update's games; a game needs both seats' weights to replay, so the learner's are stored too). The file name is the SHA-256 of its bytes, the same text `weights.json` uses. Written once (dedupe; a pool snapshot equals the next update's learner weights).
- `snapshots.jsonl`: update, sha256, pool_size per snapshot.
- `games.jsonl`: per training rollout game: update, episode, seed, rng_seed, pair_index and pair_id, starts, learner_first, learner_seat, opponent_kind, opponent_snapshot_sha256, learner_sha256, max_frames, time_limit, macro_decisions, seat_decisions, frames, outcome, status, final_snapshot_sha256, trace_sha256.
- `provenance.json`: seed derivation rules (seed = cfg.seed*100003+episode, rng_seed = cfg.seed*7919+episode, start = TRAIN_COMBOS[episode mod len]), code commit, replay command.

`python -m tools.rl.replay <run dir> [--n 10] [--update U --episode E] [--only-snapshot]` re-hashes each weights file it uses (a tampered file is reported, not played), replays the game from the logged seeds, and checks trace hash, final-state hash, frames, outcome and decision counts. Exit 0 only if all match.

Trace hash definition: SHA-256 of both seats' decision traces (frame, input, source, fallback_reason, obs_sha256, legal_sha256); latency and controller names are excluded.

Design notes for QA:
- `play_episode` now always returns two extra keys (`trace_sha256`, `seat_decisions`) for every game, eval games included. I first passed a `provenance=True` task flag, but the frozen M3 golden-hash test hashes the task dicts, so that flag changed the golden; extra result keys are invisible to it.
- `provenance` is a plain class attribute of `TrainConfig`, not a dataclass field, because `test_M2_qa_independent` requires `asdict(new_cfg)` to equal the pre-M2 config and checks the CLI option set. Disable per instance with `cfg.provenance = False`. No CLI flag was added for the same reason. I changed no existing test.
- Scope: the logged games are the training rollouts. The greedy eval games (vs baseline, seed 900000+, rng_seed 0) are not logged; they are determined by the weights and `_combo(k)`.
- Replay uses a zero critic: the critic only produces the recorded value, never an action.

## Paths
- `tools/rl/provenance.py` (new), `tools/rl/replay.py` (new), `tools/rl/train.py`, `tools/rl/env.py`
- `tests/test_ML_SD1_6_replay_logging.py` (new, 8 tests)
- Harness script (not committed): scratchpad `harness.py`, `micro.py`

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Each snapshot's weights stored, content-addressed SHA-256, equals re-hash | yes | `test_snapshot_store_is_content_addressed`; harness: 5 files, names match |
| 2 | Per-game provenance fields | yes | `test_every_training_game_has_a_complete_record` (16 of 16 games complete) |
| 3 | Replay tool checks hashes | yes | `tools/rl/replay.py`; `test_replay_reports_a_tampered_snapshot_and_a_wrong_hash` |
| 4 | Equivalence: identical updates and logged metrics, logging on vs off | yes | `test_logging_on_equals_sealed_behaviour`: log rows (minus elapsed_s), RNG state and plans after every `_plan`, weights.json bytes identical; `test_provenance_does_not_touch_the_sampling_stream_over_1000_draws` (1,120 draws, 0 differences). Existing M2/M3/M5 equivalence tests pass unchanged (150 passed) |
| 5 | Overhead measured | yes | below |
| 6 | 10 of 10 logged games replay to the same trace hash, snapshot games included | yes | Harness: 4 updates x 4 games, `max_frames` 1200, seed 7, snapshot_prob 0.6, update replaced by a seeded weight-perturbation stub (no optimiser step). `replay --n 10`: "10 of 10 replayed to the logged hashes"; `--only-snapshot --n 10`: "7 of 7". Test version: `test_10_of_10_logged_games_replay_to_the_same_trace_hash` (3 baseline plus 7 snapshot games) |

## Overhead (measured, this machine, single process)
- Harness, 16 games of 1200 frames, 4 updates, update stubbed: off 1.49 s and 1.39 s, on 1.50 s and 1.35 s (within noise; not a precise number).
- Micro (hidden 64x64, default size): `actor_dict` 0.8 ms; canonicalise + SHA-256 + write one snapshot 5.5 ms, so about 6 ms per update (the pool copy is a dedupe hit, except the hash of the in-memory net); trace hash 0.2 ms per game (about 200 decisions per seat). Per update at 16 games: about 10 ms. A full game cost 0.12 s in that sample (ended at frame 1201), so real per-update time is dominated by games and the optimiser.
- Storage: 430,058 bytes per distinct snapshot or learner weights (about 0.42 MB per update; a 5-update harness stored 2.1 MB), `games.jsonl` about 700 bytes per game (11 KB for 16 games). A run of N updates stores about 0.42 N MB (N = 500 gives about 210 MB). This is the main cost; if too large, store the learner weights only every k updates (not done, would break replay of the other games).

## Tests run
```
uv run --frozen --all-extras pytest -q tests/test_ML_SD1_6_replay_logging.py
8 passed
targeted (M2, M3, M4FA, M5, T07, rl_train, fix1, t17, t28prep, eval pool, plus the new file; 14 files)
150 passed in 118.93s
full suite (uv run --frozen --all-extras pytest -q -rfs, once, on the committed tree 981e357)
3384 passed, 33 skipped, 6 xfailed, 21 warnings in 529.86s (0:08:49)
```

## Findings
No findings. Limits: unverified that replay is bit-exact after real `ppo.update` steps (the harness used a perturbation stub; weights are plain float64 either way, and JSON round-trips floats exactly, but no real optimiser step was run, by rule). Replays ran on the same machine and library versions; cross-platform BLAS differences are not tested.

## Known limitations
Eval games not logged. Learner weights are stored every update. The logging does not diagnose the standoff by itself; it only makes the next run replayable.

## Unresolved findings
None.

## Requested next action
QA at `ml/ML-SD1-6` 981e357 (then the report commit): re-run the 10-of-10 replay on a fresh scratch dir, review the hooks for any RNG or reward effect. Evaluation Specialist Gate 2 (training logging).

## Student decision required
none
