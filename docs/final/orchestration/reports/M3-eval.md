---
handoff_id: HO-M3-evaluation-specialist
task_id: M3
date: 2026-12-03
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/M3-qa.md@fb05385; docs/final/orchestration/reports/M3-ml-agent.md@7dac1b0 (code 11831e9); docs/final/orchestration/tasks/M3.md@3c958b1; docs/final/orchestration/reports/M4-ml-agent.md@55dd346; docs/final/orchestration/reports/M4-eval.md@8e1e447
source_branch: gate/M3-eval
source_commit: see the commit that adds this file (git log -1 gate/M3-eval)
reviewed_commit: fb05385 (gate/M3-qa; code 11831e9 on ml/M3)
verdict: ACCEPT WITH NOTES
scope: Gate 2 for M3 training diagnostics: can they explain greedy stalemates; pool and final_check paths; evaluation integrity; broad_eval_every recommendation
next_action: orchestrator Gate 3; Saad decides the broad_eval_every value for the next run
student_decision_required: no
---

# M3: Evaluation Specialist report (Gate 2)

Verdict: **ACCEPT WITH NOTES**. No leak, no change to evaluation meaning, no defect in the logging. The diagnostics can show the run-1 stalemate, but only in the optional broad greedy block, and one headline probe (`no_rival_sight_time_up`) misses it. Notes N1 to N5 should be read before the logs are used to claim anything. No training, no optimiser run (`ppo.update` replaced by a no-op in my tests), no weights change, nothing read from `evaluation/heldout/**`, no H7, dev tuning scenarios only, targeted tests only (no full suite, #190). Scratch scripts are uncommitted in the session scratchpad; the committed test is `tests/test_eval_M3_pool.py`.

## 1. Can the diagnostics explain the run-1 greedy stalemate?

Method. I took `f08c1a8` (the line run-1 was made on, as M4 did), applied the M3 hunks of `tools/rl/env.py` and `tools/rl/train.py` and the unmodified `tools/rl/diagnostics.py` on top in scratch (one shim: the old line has only the 8 ground pairs, so `TRAIN_COMBOS`=`COMBOS`, all `ground-ground`), loaded the shipped `ppo-run-1.json` (sha `80e4a110...ba4c`, checked), and played the 32 dev tuning combos greedy (seed 901000) and 4 sampled seeds (901000 to 901003, 128 games) against the scripted baseline, with the real `play_episode(..., diagnostics=True)` and `episode_record`/`aggregate`.

| Result | Value |
| --- | --- |
| Greedy, 32 combos | **30 W / 2 D / 0 L**; both draws are pair 2 (starts `(1,2,8,-1),(4,2,4,+1)`), learner starting second, seat A and seat B. Same two scenarios as in M4 |
| Sampled (training-style), 128 games | 124 W / 2 D / 2 L; the 2 draws are the same pair-2 second-start combos (seed 901000); losses: pair 2 (seed 901002) and pair 5 |
| Matches M4 | Per-game record of the draw: 173 macro choices, 3,600 frames, BLEND 138, STRIKE 26, SEARCH 4, WAIT 3, FOLLOW 2, identical to M4's decision-by-decision inspection |

What the M3 fields show for the two greedy stalemates, against the 30 greedy wins:

| Probe | Greedy wins (mean) | Pair-2 stalemates |
| --- | --- | --- |
| macro choices (`steps`) | 22.3 | 173 |
| frames | 676.5 | 3,600 (`ends.time_up`) |
| `max_same_macro_run` | 9.2 | **134** (BLEND) |
| `same_position_decisions` (of 600 runner decisions) | 55.4 | **379** |
| `max_same_position_run` | 22.7 | 68 |
| `mean_entropy` | 0.06 | 0.29 |
| `distinct_positions` | 12.6 | 11 |

Reading.
- **The loop shows in `ends`, the macro run length and the same-position counters.** `ends.time_up` plus `max_same_macro_run` of 134 and 379 of 600 decisions without moving separates the stall from every greedy win with no threshold needed. `distinct_positions` does not separate them (11 against 12.6); do not use it as a stall signal.
- **The greedy-versus-stochastic split shows the gap**, but only if both are measured on the same scenarios: in my reproduction greedy draws 2 of 32 (pair 2) and sampled draws 2 of 128 (the same combos). The M3 blocks do not give that like-for-like comparison by default (N1).
- **Seat.** `by_seat` is A/B. The stall is "learner starts second" in both seats, so `by_seat` splits it 1/1 and says nothing about turn order. Starting order is not a logged dimension (N2).
- **Pair.** `by_pair` exists only in `broad_greedy_eval` (16 keys). In my run it isolates pair 2: `{wins 2, draws 2, ends {time_up 2, win 2}}`, every other pair 4 wins. The per-update `greedy_eval` is the old 8 games (the first 8 combos, pairs 0 and 1), so **pair 2 never appears in the per-update greedy block**, and `stochastic_train` has `by_group` only (pair 2 sits inside `ground-ground` with the other ground pairs). Without broad eval switched on, M3 logs cannot locate this loop (N1).
- **`no_rival_sight_time_up` is 0 for the real stall (N3).** The learner saw the rival at frame 12 (the first decision) and then lost it; the "never saw an undisguised rival" signature is therefore blind to exactly the stall M4 documented. Time-up draws with `seen_rival` true are not counted by any dedicated field.

Does this explain the mid-run stall (updates 157 to 290)? No log from that period exists, so it stays a hypothesis; M3 gives the instrument for the next run, not an explanation of run-1.

## 2. Findings

| ID | Severity | Finding | Reproduction or evidence |
| --- | --- | --- | --- |
| N1 | note | The stall is visible only in `broad_greedy_eval.by_pair`, which is off by default (`broad_eval_every=0`). Per-update `greedy_eval` never plays pair 2 and `stochastic_train` has no `by_pair`. A run without `--broad-eval-every` produces diagnostics that cannot localise a pair-level greedy loop. | section 1; `train.py` eval loop uses `_combo(k)` for `k < eval_episodes` (first 8 combos) |
| N2 | note | `by_seat` is A/B; "learner starts second" (the stalled dimension) is not logged, nor is it in `ends`. Both pair-2 stalls are start-second, in both seats. A two-line addition (`first` in the record, `by_order` cell) would remove the ambiguity; request for the ML Agent, not done here (no trainer edits). | section 1, `an.py` output: seat A 15/1/0, seat B 15/1/0; first=False 14/2/0 |
| N3 | **medium** (blind probe) | `no_rival_sight_time_up` = 0 on the known stall because the rival was in view at frame 12. A stall can start after a first sighting. Suggested replacement signal (request): time-up with frames since last rival sight, or `max_same_macro_run` above a reported (not tuned) value. Until then read `ends.time_up` together with `max_same_macro_run`. | section 1 |
| N4 | note | `broad_eval_seeds=2` doubles identical games. A greedy policy against the scripted baseline is deterministic and the dev seed does not change it: 32 of 32 combos identical between seeds 901000 and 901001 on the run-1 line (real weights, full games), and 32 of 32 combos (every third of the 96 entries) identical on the current line (random-init actor, 900 frames). The default (2 seeds, 128 duels) costs twice what it tells. Use `--broad-eval-seeds 1` (64 duels) unless the opponent set becomes stochastic. | `seedcheck.py` (scratch) |
| N5 | note | Units differ between probe fields: `steps`/`max_same_macro_run` count macro choices (one per macro, 173 in a stall) while `same_position_decisions`/`max_same_position_run` count runner decisions (every 6 frames, 600 in a stall). Document when interpreting; QA already noted `max_same_position_run` counts repeats. | section 1 (379 against 173 steps) |
| N6 | minor | `aborted` counts as a draw in W/D/L (QA finding 2). Separation by `ends` is correct: with `max_frames=60` the record is `result draw, end aborted`; with the 3,600-frame limit it is `draw, time_up`; `max_frames=None` (the default) gives no aborts. Adequate for stalemate counting provided stalemate = `ends.time_up` only. Anyone summing `draws` while `max_frames` is set will mix the two. | `abort.py` (scratch) |

No Bug Fix handoff: nothing here is a defect in the delivered scope (N3 is a gap in the probe design, requested as a follow-up, not a regression).

## 3. What QA did not cover

**workers>1 pool path for `diag`.** `tests/test_eval_M3_pool.py` (5 tests, all pass, 114 s): the same run (`seed 5`, 2 updates, 4 rollouts per update, 3 greedy evals, broad eval at update 2 with 64 duels, `ppo.update` replaced so there is no learning) with `workers` 1, 2 and 3 gives log rows identical in every key, `diag` included, identical weights hash, summary keys and per-update optimiser seeds. The aggregation is in the main process from ordered `pool.map` results; the per-episode `diag` is a plain dict and pickles. With `diagnostics=False` and workers=2 the rows equal the diagnostics-on rows minus `diag`. Zero-update: the optimiser is never called; weights stay the seeded initial weights in all three runs.

**`final_check` path.** The function contains no reference to `diag`, `diagnostics` or `play_episode` (AST test). With `final_eval_seeds=1` (at least 32 pure-Python shipped-path games), workers=2 with diagnostics on and workers=1 with diagnostics off give the identical `final_check_vs_baseline_tuning_pure_python` dict, weights hash and `stopped`. The final check is untouched by M3 and independent of the switch.

## 4. Evaluation integrity

- **Eval-set meaning unchanged.** `eval_vs_baseline_tuning` still plays the first `eval_episodes` combos, seed 900000, `max_frames` as configured; QA's golden-digest harness (digests taken on `aa2c0dd`) matches for default, diagnostics off and broad eval on. I re-ran the pool path above against the same expectations. The training RNG stream is unaffected by the broad eval (it uses fixed `rng_seed=0`, greedy, separate seeds 901000+).
- **No held-out or H7 contact.** `grep heldout` in `tools/rl/*.py` finds one comment in `completion.py` (pre-existing); the diff touches `tools/rl/{env,train,diagnostics}.py` and tests only. The broad eval uses `TRAIN_STARTS` (the trainer's own distribution) and seed range 901000+, a range different from the per-update eval (900000). Selecting a checkpoint from the broad eval remains forbidden (the last weights are exported); the broad eval is a log, not a selector. The T07 probe tests (`test_gate_w3_eval_T07_probes.py`) pass in my targeted run (25 passed with the two M3 test files); I did not run the dedicated held-out hash tests.
- **Training-dev contamination.** The broad eval covers pairs the trainer trains on; it measures the policy on its own training scenarios, not generalisation. Label it "tuning scenarios" in any report. This is also true of the per-update eval.
- **Honest reporting.** All 6 N-items are reported as found; sampled losses and the draw counts above are reported in full, including the two sampled losses.

## 5. Recommendation: `--broad-eval-every` (Saad decides)

Recommendation only. **`--broad-eval-every 25 --broad-eval-seeds 1`.**
- Cost (measured on the run-1 line, shipped weights, one process, load average about 15 to 25, so read as an upper-ish bound): 32 greedy duels took **4.8 s CPU** (27,496 frames, mean 859 frames per duel, about 0.15 s CPU per duel). A broad pass of 64 duels is therefore about 10 s CPU when the policy wins fast; a stalled game is 3,600 frames, 4 times the mean, so a policy with several stalled combos costs up to about 40 s CPU per pass. With 2 workers, roughly 5 to 20 s wall per pass (**estimated**, not measured on the new line).
- Over a run of about 700 updates (M3 report estimate), every 25 updates is 28 passes: about **2.5 to 9 minutes**, i.e. about **3 to 10 % of an 85-minute run** (estimated). With `broad_eval_seeds=2` (the default) double that, for no extra information (N4). The run is wall-time capped, so this time comes out of training updates; it does not alter the RNG stream.
- Why 25: the run-1 stall appeared as all-or-nothing blocks lasting dozens of updates (updates 157 to 290), so a 25-update cadence gives about 5 samples across such a block; every 50 would give 2 to 3, every 10 would cost about 3 times as much for little extra resolution.
- Condition: pair this with N2/N3 (follow-up request) if Saad wants the logs to name the stall without post-hoc analysis; otherwise the stall is identified by `by_pair` plus `ends.time_up` plus `max_same_macro_run`.

## Gate 2 headings
Leak findings: none found. Probed: the probe reads only `obs["me"]`, `obs["figures"]`, `obs["view"]` (QA spy test; I read the diff of `TrainPolicy._choose` and the diagnostics module); rival detection uses `kind == "rival"` so a disguised rival (rendered `guard`) is not revealed; pair group and seat are trainer-side labels not given to the seat; nothing reaches inference.
Baseline fairness: unchanged (no code in `agents/` or `pop/` touched). The stall depends on the deterministic baseline also not engaging (M4); the diagnostics do not log baseline behaviour, so they cannot separate "policy loops" from "opponent never comes".
Reward and training method: unchanged; shaping totals are counts alongside the unchanged `credit`; no weights exported by this task; last weights remain the checkpoint (no checkpoint selection).
Checkpoint reproducibility: unchanged; with zero updates the weights hash is identical for workers 1, 2, 3.
Train / held-out separation: no contact; broad eval seeds 901000+ and the trainer's own start pairs; see section 4.
Evaluation validity and confounds: dev tuning scenarios only, trained-on starts, one scripted opponent; greedy games are seed-independent (N4); the broad eval is a log, not a selector.
Local inference performance: not applicable (inference unchanged); diagnostics overhead per QA about 0 to 8 % CPU in training rollouts; broad pass cost in section 5 (measured CPU for 32 duels, wall estimated).
Replay and fallback: not touched. Diagnostics read the observation only; no new fallback path; a probe fault disables diagnostics for that episode and is not a policy error (QA).
Training-run readiness: ready for Saad's approval of the flags (section 5). Not a statement about the strength of any policy.

## Tests run
```
uv run --frozen --all-extras pytest -q tests/test_eval_M3_pool.py        -> 5 passed in 114.02s
uv run --frozen --all-extras pytest -q tests/test_M3_diagnostics.py tests/test_M3_qa_metrics.py tests/test_gate_w3_eval_T07_probes.py -k "not smoke"  -> 25 passed in 28.46s
```
Scratch (not committed): `probe_run1.py` (160 games on the `f08c1a8` line with M3 hunks applied), `an.py`, `seedcheck.py`, `abort.py`, `cost.py`. The known `tests/test_rl_train.py` smoke wall-time failure (load) was not run. No full suite (#190).

## Requested next action
Orchestrator: Gate 3, and ask Saad for `--broad-eval-every` and `--broad-eval-seeds` (recommendation 25 and 1). ML Agent (optional follow-up, needs Saad's approval for scope): log learner start order, and add a "time-up after first sight" signal (N2, N3); neither changes training.

## Student decision required
No.
