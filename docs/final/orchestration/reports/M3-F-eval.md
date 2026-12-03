---
handoff_id: HO-M3-F-eval
task_id: M3-F
date: 2026-12-03
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/M3-F-ml-agent.md@0ab6f2c; docs/final/orchestration/reports/M3-F-qa.md@a7eb1b1; docs/final/orchestration/tasks/M3-F-eval.md@6bfe81d
source_branch: gate/M3-F-eval
source_commit: a7eb1b1
reviewed_commit: a7eb1b1
verdict: ACCEPT WITH NOTES
scope: Gate 2 for M3-F diagnostic follow-ups (#202 item 4): validity of the new diagnostics, comparability, duplicate labelling, stalemate/abort identities, cost of the default 25/1 broad check
next_action: orchestrator Gate 3; Saad rules on the three existing-test edits and on the 25/1 default
student_decision_required: no
---

# M3-F: evaluation-specialist report (Gate 2)

Verdict: **ACCEPT WITH NOTES**. No leak, no held-out contact, no change to the observation, action mask, reward, optimiser inputs or weights. I do not rule on the three existing-test edits (Saad).

## Work completed
Read the ML Agent and QA reports, the diff `852d1d7..a7eb1b1` for `tools/rl/{diagnostics,env,train}.py`, and checked each claim against the real engine with a new test file. Timed a real 64-duel broad pass and a 16-episode rollout batch. No training, no optimiser step, no H7, nothing under `evaluation/heldout/**` read.

## Paths
- New: `tests/test_eval_M3F_gate2.py` (3 tests). Report: this file. Scratch timing script in the session scratchpad (not committed).

## Acceptance criteria -> evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Start order measures what it claims | yes, with a naming note | `learner_first` is "which start of the pair the learner gets" (`env.py:244`, `mine, theirs = (a, b) if learner_first else (b, a)`), not who moves first (the runner steps both seats on the same frame). Test spies `VersusEpisode` `place` for both seats and both values: first -> `a`, second -> `b`, and the record label follows. Note N1 |
| 2 | Frames since rival seen and its approximation | yes | Decisions are exactly one per 6 frames, first at frame 0: `decisions == ceil(frames/6)` holds on two real games (test). So `frames - (last-1)*6` is the true frame distance to the start of the last decision with the rival in view, exact to within one 6-frame decision window; `<= 6` when seen at the last decision; `None` if never seen |
| 3 | `time_up_after_sight` | yes, one definition caveat | `end == "time_up" and seen_rival`, where `seen_rival` means "seen at any point". Partition `stalemates = time_up_after_sight + no_rival_sight_time_up`, aborts excluded, verified on synthetic records (test) and by QA. It does not say the rival was in view during the stall; read with `max_unseen_gap_frames` and `frames_since_rival_seen`. Note N2 |
| 4 | Historical comparability | yes | QA extracted the 852d1d7 module and showed every old key and value is present and equal on 300 identical episodes; new keys additive only. I re-ran QA's and ML's tests (below) |
| 5 | E1-1 duplicate labelling | yes, with an honest limit | `duplicate_label` counts distinct `(pair, seat, order)`. Greedy play against the deterministic baseline with `rng_seed=0` repeats exactly, so the label is correct for those blocks and absent from the sampled training block. Limit: the label does not detect that the same 64 combos recur at the same dev seed 901000 on every pass, so across the ~28 passes of a run the blocks are repeated measurements of one fixed test set under a changing policy, not independent samples. The note text covers "re-evaluations at a fixed dev seed" but `repeated_games` will read 0 in each block. Note N3 |
| 6 | Stalemate = `draw:time_up`, aborts separate | yes | `stalemates` counts `end == "time_up"` only; `end == "aborted"` is assigned first from `status`, so an aborted game with outcome `draw:time_up` is an abort. W/D/L still folds both into draws (M3-eval N6), now separable by `aborts` |
| 7 | 25/1 broad check as a development signal | yes, with limits | See cost and soundness below |
| 8 | No training, no H7, no held-out | yes | None run. `grep heldout tools/rl` finds no read of the held-out set |

## Soundness of the 25/1 broad check (development signal)
- It is the same fixed 64 combos (16 pairs x 2 seats x 2 start orders, each once), greedy, vs the scripted baseline, dev seed 901000, run in the main loop with `rng_seed=0` and no trainer RNG. QA's digest equivalence shows it does not alter training. One seed per combo is right: greedy play is deterministic, so a second seed only repeats games (M3-eval N4).
- It is in-sample for the starts: the 16 pairs are `TRAIN_STARTS`, the same starts the policy trains on. It tells you whether training progress holds across starts, seats, orders and stalls. It does not measure generalisation and must not be used to choose a checkpoint; `train.py` exports the last weights unconditionally, so it cannot be, in code.
- 64 games per pass, so any win-rate change is coarse (a Wilson 95% interval at 32/64 is about 0.38 to 0.62). Use it as a trend and a stall detector, never as a strength claim.

## Wall-clock cost per update in a time-capped run
Measured on this machine (one process, `time.process_time`, random-init 64x64 actor, baseline opponent, no learning; `uptime` not controlled):
- Broad pass, 64 full greedy duels: **10.0 s CPU, 10.3 s wall**, mean 1,679 frames, outcomes mixed (this is a timing fixture, not evidence about strength). Matches ML Agent's 10.8 s.
- 16 sampled rollout games (the per-update rollout batch, random init): 1.4 s CPU, 13,147 frames. Not a full update (no optimiser, no 8-game greedy eval).
- Amortised over 25 updates the pass adds about 0.4 s CPU per update. Against a real update of roughly 7 s (M3 report estimate, about 700 updates in 85 min, **estimated**), that is about 3 to 6 % of CPU, or about 3 % of wall with 2 workers (**estimated**, 5 s per pass). A policy that stalls many combos plays 3,600-frame games (2 to 4 times longer), so the pass can reach about 20 to 40 s CPU and cost up to about 10 % (**estimated** from the 4.8 s per 32 duels in M3-eval, not re-measured). This agrees with M3-eval's 3 to 10 % band. Under a fixed time cap the run therefore completes about 3 to 10 % fewer updates; per-update trajectories are unchanged. The per-episode diagnostics overhead is in the noise (QA +3 to +5 %, ML about +1 %).

## Tests run
```
uv run --all-extras pytest -q tests/test_eval_M3F_gate2.py tests/test_M3F_followups.py tests/test_M3F_qa_independent.py
21 passed in 12.94s
```
I did not re-run the 73-test M3 set (QA and ML Agent report it passing; the code is unchanged since a7eb1b1). Full suite not run (brief).

## Findings
- [minor] N1 `tools/rl/env.py:244`, `diagnostics.py:115`: the label `order: first/second` is easily misread as move order. It is the learner's start position within the pair (`a` or `b`). Documentation fix when the next report quotes `by_order` (call it "start slot"). No code change needed.
- [minor] N2 `time_up_after_sight` means "sighted at any time before a time-up", which includes games where the rival was last seen near the start. Analysts should split by `frames_since_rival_seen` and `max_unseen_gap_frames`. No rule is implied.
- [minor] N3 Broad blocks across updates reuse the same 64 combos and dev seed; they are not independent samples. `duplicates.repeated_games` will be 0 and does not capture this. Reports must call the series a repeated fixed test set.
- [minor] N4 The broad check is in-sample for starts. It cannot replace H7, tuning-pair comparisons by the analyst, or the frozen candidate evaluation.
- [minor] N5 Default change affects wall clock only; `config.json` of new runs records 25/1, old runs 0/2 (ML Agent finding); compare runs with that in mind.
- Not ruled: the three existing-test edits (QA flagged; Saad decides). The alternative of an opt-in default remains valid and has no analytical drawback, since the pass can be enabled by flag.

## Leak findings
none found. Probed: the diff touches no encoder, observation, mask, reward or optimiser path (`git diff --name-only 852d1d7..a7eb1b1` lists only `tools/rl/{diagnostics,env,train}.py` and tests). The probe reads the learner's own observation (`figures`, `me`) and the runner decision count; `learner_first` is written to the log only after the episode, not to the policy. No inference path reads `diag`.

## Baseline fairness
Unchanged by M3-F (no change to `agents/`). Note carried from M3-eval: baseline behaviour (does it approach?) is still not logged.

## Reward and training method
Unchanged: reward, shaping, opponent mix and optimiser inputs are bit-identical per QA's digest test; last weights exported as before.

## Checkpoint reproducibility
Unchanged; no weights produced. The broad pass draws nothing from trainer RNGs (equivalence tests).

## Train / held-out separation
No new read of `evaluation/heldout/**`; `tools/rl` has no reference to it. The broad check uses `TRAIN_STARTS` pairs at dev seed 901000, disjoint from the per-update eval seed 900000 and from H6/H7.

## Evaluation validity and confounds
Diagnostics are descriptive, not comparative. Confounds to name when used: start order vs seat (confounded within a pair unless `by_pair_order` is used, which exists only in the broad block), 8-combo per-update eval vs 64-combo broad block, in-sample starts, fixed-seed repeated measurement (N3), cadence-grained frame values.

## Local inference performance
Not applicable (inference unchanged). Training-side costs are in the section above (measured CPU on this machine; wall under 2 workers estimated).

## Replay and fallback
Unchanged. The aborted/time-up separation now makes runner aborts visible instead of folded into draws; aborts remain reported, not dropped.

## Training-run readiness
ready for Saad's approval as far as M3-F is concerned (logging only, equivalence proven). Expect about 3 to 10 % fewer updates in a time-capped run with the 25/1 default (estimated). Estimated added wall time of the passes for an 85-minute run: about 2.5 to 9 minutes (28 passes). The 25/1 default and the three test edits await Saad.

## Not checked
Full suite; a real broad pass end to end inside `train()` with a trained (stalling) policy; the 73-test M3 set re-run; learning behaviour.

## Student decision required
None.
