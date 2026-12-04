---
handoff_id: HO-ML-SD1-6-evaluation-specialist
task_id: ML-SD1-6
date: 2026-12-04 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/ML-SD1-6-eval.md@origin/main; docs/final/orchestration/reports/ML-SD1-6-ml-agent.md@a3a9dc0; docs/final/orchestration/reports/ML-SD1-6-qa.md@9c3451b
source_branch: gate/ML-SD1-6-eval
source_commit: 9c3451b
reviewed_commit: 9c3451b
verdict: ACCEPT WITH NOTES
scope: Gate 2 review of the ML-SD1-6 training provenance logging and replay tool (no training, no H7)
next_action: orchestrator Gate 3; Saad decides the storage rule (N-2) before any approved training run
student_decision_required: no
---

# ML-SD1-6: evaluation-specialist report (Gate 2)

Status: done

## Work completed
Read the ML Agent and QA reports at the stated commits, then the code (`tools/rl/provenance.py`, `replay.py`, the `train.py` and `env.py` hooks). Added three bounded, non-learning tests (`tests/test_eval_ML_SD1_6.py`): the optimiser step is replaced by a seeded perturbation (as QA did), 3 updates x 4 games, `max_frames` 600, `snapshot_prob` 0.7, diagnostics on. I ran no training, no H7, no paid call, and read no held-out file.

## Paths
`tests/test_eval_ML_SD1_6.py` (new), this report.

## Acceptance criteria -> evidence
| # | Question in the brief | Ruling | Evidence |
| --- | --- | --- | --- |
| 1 | Does the record suffice to re-create the SD-1 blind spot (logged self-play standoffs after sighting)? | Yes, with one stated step | The logged standoffs came from sampled play against lagged snapshots that were not saved (SD-1 eval, 4.6). Each game row now carries both seats' weight hashes (`learner_sha256`, `opponent_snapshot_sha256`, files stored), `rng_seed`, `seed`, `starts`, `learner_first`, `learner_seat`, `max_frames`, and the trace and final-state hashes. Sampling is replayed from `rng_seed`, so the sampled (non-greedy) standoff is re-created. The row does not store sighting or stay-put data: that comes from replaying with `diagnostics=True`. `test_replay_with_diagnostics_keeps_the_trace_and_exposes_sighting`: the trace hash is unchanged with the probe on and `first_rival_sight_decision`, `max_same_position_run` and `rival_in_view_decisions` are returned. The CLI replays with diagnostics off, so a diagnosis uses `env.play_episode(..., diagnostics=True)` (a few lines; a `--diag` flag is a suggestion, not a requirement) |
| 2 | Replay after real `ppo.update` and with `workers>1`: blocker or stated limit? | workers>1: verified here. Real `ppo.update`: acceptable stated limit, not a blocker | `test_workers_2_games_replay_and_match_workers_1`: a `workers=2` run (fork pool, `pool.map` keeps task order) logs 12 games; all 12 replay to their hashes; the `(update, episode, trace, final-state, learner hash)` list is identical to a `workers=1` run. Per-game seeds and `rng_seed` are in the task dict and the logging runs in the parent, so worker count cannot change a game. Real `ppo.update`: the stored object is the plain float64 actor dict, `json` round-trips floats exactly, and the update only changes values, not types or the sampling path. The risk is limited to a surprise (NaN, a different dtype). Not tested, by rule. Condition: the first approved run must check it cheaply after the fact: `python -m tools.rl.replay <run dir> --n 10 --only-snapshot` on the run's own output within the first minutes (no extra training). Failure then is a defect for the Bug Fix Agent; it would not invalidate the run's results, only the replay claim |
| 3 | QA-1 (engine `seed` not tamper-evident) | Known limit, not a blocker, no fix needed | QA showed an edited `seed` still replays ok because the arena run does not consume the engine seed. A row is therefore fully checked for the policy stream, the starts and the outcome, not for the engine seed. The correct seed is stored and replayed, so replayability is intact. Request (non-blocking, ML Agent, any later touch): one sentence in `provenance.json` `derivation` saying the engine seed is recorded but does not affect arena play, so it becomes load-bearing only if arena randomness is added. Keep the strict xfail as the tripwire |
| 4 | N-1 (provenance default on, absent from `config.json`) | Accept; mitigated | I confirmed `config.json` has no `provenance` key (test). The run directory still says whether logging was on: `provenance.json`, `games.jsonl`, `snapshots/` exist only when on. Do not change `config.json` or `summary.json`: they are sealed content and M2 tests pin `asdict`. If a recorded flag is wanted, put it in `provenance.json`, which is new |
| 5 | N-2 (uncapped storage, 130 to 430 MB) | Acceptable for one local run; propose a rule to Saad, no code cap | Cost is about 0.42 MB per update, linear, 97 percent snapshot weights (QA reproduced the worker). Proposal for Saad: (a) confirm at least 1 GB free before the approved run; (b) budget 500 MB for the run directory, so U up to about 1,100 updates is fine; (c) no code cap now, because skipping learner snapshots breaks replay of the other games, which is the point of the task; (d) after the run, the directory may be gzipped (JSON of floats compresses) but never pruned, since every stored file is referenced by a game row. If Saad wants a hard guard, it is a separate Tech Lead or ML task (stop logging, with a loud warning, at a byte limit), not part of this gate |
| 6 | Do unlogged greedy eval games matter? | No for this purpose | The greedy eval games are against baseline-4, at seed 900000+, `rng_seed` 0, and are fixed by the weights plus `_combo(k)`. The learner weights of every update are stored, so each eval game can be re-created on demand. They are not self-play, so they cannot hold the SD-1 standoff. Do not describe them as logged |

## Tests run
```
uv run --frozen --all-extras pytest -q tests/test_eval_ML_SD1_6.py
3 passed in 3.69s
```
I did not rerun the full suite (worker's line at 981e357: 3384 passed, 33 skipped, 6 xfailed; QA: 15 passed and 1 xfailed on their file).

## Findings
No blocker or major finding. Notes:
- [minor] QA-1 as above (known limit).
- [minor] The per-game sighting and stay-put figures are not in `games.jsonl`; they need a replay with the probe on. The aggregate `diag` is already in `log.jsonl`. Consider (non-blocking) a `--diag` option for the replay CLI.
- [cosmetic] QA N-3 (stale docstring, `provenance.py:87`) stands.

Leak findings: none found. Probed: `play_episode` return keys (`trace_sha256`, `seat_decisions`) are produced after the run, never fed to a policy; the trace hash covers `obs_sha256` and `legal_sha256` digests only, so no new observation field is exposed; `provenance` changes no draw, reward or opponent path (QA's on/off equality and the worker's 1,120-draw test); replay uses a zero critic that cannot affect actions; the held-out set is not read (no test or run here touched `evaluation/heldout/`).
Baseline fairness: not changed.
Reward and training method: not changed; replay replays with `shaping=False`, and the trace hash matches the shaped training games, which shows shaping does not alter decisions.
Checkpoint reproducibility: stronger. Every weights state that played a game is stored under its own SHA-256 and re-hashed before replay. Cross-machine and BLAS exactness is untested (stated by the ML Agent and QA).
Train / held-out separation: unchanged.
Evaluation validity and confounds: logging only; no evidence about strength is produced. A replay is not new evidence.
Local inference performance: not measured; not in scope. Logging overhead from QA: about 1 to 2 percent (measured, their machine, stubbed update).
Replay and fallback: the trace includes `source` and `fallback_reason`, so labelled fallbacks are part of the compared hash. A `workers=2` replay is verified (above).
Training-run readiness: not changed by this gate. Logging is ready; Saad's storage rule (N-2) and the post-hoc replay check on the first approved run's own output are the only conditions.

## Known limitations
Real optimiser step and cross-platform replay unverified. Engine seed not tamper-evident. Eval games not logged. Sighting data needs a replay.

## Unresolved findings
None blocking.

## Requested next action
Orchestrator: Gate 3. Ask Saad to accept or change the N-2 rule above. ML Agent (optional, later): the `provenance.json` seed sentence and a `--diag` flag.

## Student decision required
none
