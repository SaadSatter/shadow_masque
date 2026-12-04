---
handoff_id: HO-TR-1A-evaluation-specialist
task_id: TR-1A
date: 2026-12-03 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/TR-1A-eval.md@origin/main (6b95190); docs/final/orchestration/reports/TR-1A-training-report.md@d007e7ca8ab5d898e8f879c836214208645290c8; docs/final/orchestration/reports/TR-1A-qa.md@c156280fcfc983e6dc42388720e7ca721cb045dc
source_branch: gate/TR-1A-eval
source_commit: c156280fcfc983e6dc42388720e7ca721cb045dc
reviewed_commit: d007e7ca8ab5d898e8f879c836214208645290c8
verdict: ACCEPT WITH NOTES
scope: Gate 2 review of the performance interpretation of scroll-run-2 (read-only on artifacts; no training, no H7, no sampled inference; no dev games run)
next_action: Orchestrator takes the recommended next experiment (section 8) to Saad
student_decision_required: yes (which next experiment, section 8; sampled inference needs his approval)
---

# TR-1A: evaluation-specialist report (Gate 2)

Status: done

Verdict: **ACCEPT WITH NOTES.** The report states its numbers correctly (QA reproduced them; I re-checked the ones I rely on below), makes no superiority claim, and labels most hypotheses as hypotheses. Notes: the run-1 column supports almost nothing (section 2); two label refinements on the stalemate story (section 4); the "not net negative" start-level metric cannot see stalemates (section 2); the time-cap stop makes the run's end point wall-clock dependent (section 6). No leak, no held-out contact, no defect for the Bug Fix Agent.

## Work completed

I read the training report at d007e7c and the QA report at c156280, then checked the interpretation against the raw artifacts and the committed derived data. I did not re-run `dev_compare.py` (QA did, 41.8 s, outcome rows identical) and ran no game. What I re-derived myself (read-only, stdlib, Python `-I`):

- `log.jsonl` SHA-256 e9962095...662429b equals the run record (the file I read).
- The 13 slow updates and their start/end `elapsed_s` (section 6).
- From `reports/tr1a/dev_compare_results.json` (committed, QA-reproduced): per-condition transitions, game lengths, and whether seat-swapped rows are independent executions (section 2).
- From `tools/rl/env.py` and `config.json` at 03ead03 (read-only worktree): draw terminal reward, shaping terms, gamma, entropy coefficient (section 4).

## 1. Learning-signal caveat under the changing mix

The report's first-20 vs last-20 criterion (0.265 to 0.911) is a floor, and the report says so. My assessment:

- **Demonstrated, mix-free:** the fixed-opponent greedy series (same opponent baseline-4, same 64 combos, same seed, deterministic, 12 points) goes from 42/6/16 W/D/L at update 25 to 58/6/0 at update 300. This is the cleanest learning evidence in the report because opponent, starts and seed are held fixed. The pooled baseline-4-only training rates (28/133 to 60/66) point the same way and also hold the opponent fixed, although the later window is smaller and the learner's own state differs. Together they support: "the policy improved against baseline-4 on the training starts during this run."
- **What they do not support:** generalisation. The broad check, the per-update greedy-8 and the final in-trainer check all use the training/tuning starts (the same 16 pairs the learner trained on). They are train-set measurements. Only V7 (8 starts) is outside, and no number in the report is a held-out or out-of-distribution result.
- **Not separable:** how much of the gain is due to baseline-4 games, specialist games or self-play. The report does not claim to separate it, which is correct.

## 2. The run-1 comparison and what it supports under E1

What it supports: almost nothing about the shipped policy. Reasons:

1. The run-1 weights are `INVALID_FOR_ENCODER` here. The run-1 column is "shipped weights through a mismatched feature meaning", so it is not a baseline for strength, and not a pre/post comparison of anything. The report's caveat 1 is right and should be the first sentence next to the table, not item 1 of 4.
2. **Observation the report does not draw (demonstrated, cause is hypothesis):** that mismatched policy still gets 50/2/12 on the 64 training conditions and 12/0/4 on V7 against baseline-4. Whatever it is doing, baseline-4 is beaten in about 78 % and 75 % of conditions by a policy that does not understand its inputs. So a win rate against baseline-4 has weak discriminating power and a low ceiling gap. This matters for how any later "the PPO rival beats the scripted baseline" claim is worded under E1. Whether the cause is a weak baseline or an arena feature that favours generic behaviour is untested.
3. The start-level "not net negative" interval (32/32, [0.891, 1.000]) is **blind to stalemates**: a start where both seats draw counts as neutral, so a policy that drew everything would score 32/32. The interval is not wrong, but quoted alone it hides the main weakness. It must be read with the stalemate table (4 and 2 time-up draws) and with D = 0.5 scoring: run 2 scores 62/64 = 0.969 on the training starts and 14/16 = 0.875 on V7 against 51/64 = 0.80 and 12/16 = 0.75 for the mismatched run-1 column. These are descriptive; no choice rests on them.
4. Independence: on all 32 training starts both seat orders gave the same result with different state hashes (so they are real, distinct executions that agree), and on V7 they disagree in 2 of 8 starts (run 1) and 3 of 8 (run 2). The effective unit is the start (32 and 8), as the report states. Intervals on 8 V7 starts are wide.
5. Run 2 changed more than outcomes: mean game length rose from 764 to 1,196 frames (training starts) and 556 to 1,031 (V7); wins-only means 760 to 1,035 and 452 to 661. The slower games are a second symptom of the same hiding/standoff behaviour as section 4. This is derived from the committed rows and is not in the report.
6. The four W-to-D conversions on the training starts are exactly two starts (pairs 4 and 11, each in both seat orders: 1,671 and 457 frames to a 3,600 frame time-up). On V7 the regressions are V7-1 seat B and V7-5 seat A (win to time-up) and V7-6 seat B (win to loss). So the stalemate behaviour **also appears on V7 starts the learner did not train on**, in addition to the two training pairs. The report ties it to "pairs 4 and 11"; I would say it is not limited to them.

Under E1 the run-1 comparison is a labelled development diagnostic with an invalid reference. It supports no claim of better or worse than the shipped game, and the report makes none. I confirm the "no superiority claim" requirement is met.

## 3. Training-time vs greedy performance

Different conditions, correctly kept apart in the report. Stochastic training win rate against baseline-4 is 0.917 (updates 301-324); greedy on the same combos is 0.979 (greedy-8), 0.906 (broad, 64), 0.9375 (final, 128) and 0.9375 (my section 2 table). Greedy is a few points above stochastic, which is expected when the entropy has fallen to 0.33 (a sampled policy at that entropy is near-greedy). I agree with the report not to interpret the differences between the greedy numbers (8, 64, 128, 64 games). What is unresolved is how much of the 0.917 vs 0.979 gap is sampling and how much is the opponent set and starts. That is the open question the greedy-vs-sampled experiment (section 8) answers.

## 4. Self-play stalemate: demonstrated vs hypothesis labels

Labels in the report are mostly right. Refinements:

**Demonstrated (agree):** snapshot-game time-up share rises 13 % to 74 % per window (37.5 % overall, 976 of 1,056 time-ups); baseline-4 time-up share stays 3.4 %; BLEND 28 % to 64 %; entropy 1.40 to 0.33; games longer (3,062 vs 1,043 frames); first sight later.

**Add to "demonstrated" (from code and config at 03ead03, I read them):** the reward structure does not penalise a draw. Terminal reward is +1 / -1 / 0 (`tools/rl/env.py` `terminal_reward`); shaping is symmetric +0.1 per heart dealt, -0.1 per heart taken, +0.05 for a uniform; gamma 0.995; no time or step penalty; entropy coefficient 0.01. In symmetric self-play, engaging has expected return near 0 with variance, and a standoff returns exactly 0. This is a fact about the objective, not about the cause.

**Hypothesis (agree, keep as hypothesis):** that this structure *causes* the rise. Not ablated. I add two competing explanations that the logs cannot separate:

1. **Entropy collapse in a mirror match.** Both seats share nearly the same deterministic-looking policy (the opponent is a lagged copy of the learner); low entropy makes symmetric standoffs stable regardless of reward.
2. **Standoff after contact rather than mutual non-encounter.** The report's wording ("both hide with BLEND and wait") suggests avoidance. But in 744 of 976 snapshot time-ups (76 %) the rivals had seen each other; only 232 (24 %) had not. The majority pattern is a standoff after sight, not a failure to meet.

**Caution for the stated remedy:** training scores a draw 0, the midpoint of +1 and -1, which matches the sealed evaluation scoring D = 0.5. A draw penalty would make the training objective differ from the evaluation metric. A cheaper first lever is the opponent mix (the 50 % snapshot weight, pool diversity), which does not touch the objective. Both are methodology changes for Saad, not for this gate.

**The self-play share also costs learning signal.** 74 % draws in half of all games means that late in the run roughly 37 % of games carry little outcome signal. The report states this as a hypothesis; the arithmetic from its own tables supports it as an accounting fact (games with no terminal signal), while "it explains the flat win rate after update 175" stays a hypothesis.

## 5. Recurrent weak pairs 4 and 11

Demonstrated: the two starts account for 22 and 20 of 96 greedy broad-check draws (about 44 %), and they are the same two starts that turn win to time-up in the deterministic dev run, in both seat orders. They are ground-ground and ground-ledge pairs, with one start order each. Not demonstrated: why. The next step is replay inspection, which costs nothing (section 8). Per section 2.6, V7-1 and V7-5 show the pattern is not confined to these two pairs, so "start-specific" is not established either.

## 6. Slow-update anomaly

Re-derived: 13 updates over 40 s, 3,060.9 s of 5,101 s. My additions:

- **Not the broad check.** Only two of the 13 (updates 125 and 250) are broad-check updates; the other ten broad-check updates (25, 50, 75, 100, 150, 175, 200, 225, 275, 300) were not slow. Snapshot pool size was 6 throughout the slow updates, so pool growth is excluded too.
- **Clustered early:** 6 of the 13 fall in updates 32 to 95 (three of them 604.6, 402.7 and 759.9 s). The report's hypothesis (stall outside the training loop: machine contention or worker start-up) stays a hypothesis; the cluster is consistent with a transient external load but the artifacts cannot show it.
- **Consequence the report does not state:** the run stopped on `time_cap`. With a wall-clock stop, the number of updates, and therefore the exported "last weights", depend on stalls. Same seed does not reproduce the same stopping update on another machine or another day. The weights are reproducible only as "this file, this hash". The time-cap choice is a trainer parameter (not mine to change); it is a reproducibility note for Saad. `max_iters` was null in `config.json`.

## 7. Process and honesty checks

- Failed or weak trials: reported (6 and 12 draws, 1 V7 loss, the 4 W-to-D conversions, 13 stalled updates). Good.
- No checkpoint chosen by score (`checkpoint_chosen_by_score` false, last weights).
- Held-out set not read; no H7. The report's comparison set is the training starts and V7 (tuning split).
- Leak, baseline fairness, latency, replay and fallback were not re-audited at this gate. No code changed since the previous gates (QA: `git diff` of `agents tools pop evaluation tests` vs `origin/experiment/scroll` is empty), so earlier gate findings stand. Fallbacks and policy errors in this run: 0 and 0 (log sums, QA-verified).

## 8. Recommended next experiment (for Saad)

My recommendation is a **two-step, zero-training sequence**, in this order. Cheap evidence first, then the experiment that needs approval.

**Step 1 (no approval beyond the orchestrator's, evaluation only): stalemate diagnosis by deterministic replay.** Replay the four known draw conditions (pairs 4 and 11, V7-1 seat B, V7-5 seat A) and a sample of 5 self-play time-up games from the log's diag, and record per macro the position, mutual distance, sight flag, hearts and the action chosen by the learner and by the opponent for the last 600 frames. Cost: minutes of CPU, a few games at about 0.25 s each, no training, no sampled inference, no H7. Evidence it produces: whether the draws are (a) learner hiding while baseline-4 fails to search, (b) a face-to-face standoff, or (c) a loop of two macros. This decides which of the three candidate fixes (draw handling, opponent mix, snapshot diversity) is even relevant, and it tests my sections 4 alternatives 1 and 2.

**Step 2 (needs Saad's approval; sampled inference): greedy-vs-sampled Option 1 on this checkpoint.** Run the same 64 + 16 dev conditions with sampled actions, N replicates per condition under E1 rules, one worker, fixed seeds, no H7. Cost: the 160-game greedy run took 39.7 s, so 20 replicates per condition (1,600 games) is about 7 to 8 minutes, inside the 10 minute dev limit; split in two if the machine is slower. Evidence it produces: whether the stalemates and the greedy-over-stochastic gap are brittle (a stalemate that vanishes in most replicates) or stable fixed points, and whether the 0.917 training figure and the 0.979 greedy figure are consistent. It makes the starts a statistical unit rather than a single deterministic game. It is only meaningful after Step 1, because a stalemate in 1 of 20 replicates and one in 20 of 20 mean different things only once we know what the stalemate is.

**Not recommended yet:**

- **Specialist-divergence re-measure.** Worth doing, and cheap (same cost class), but it answers a different question (how the policy behaves against baseline-disguise and baseline-weapon), and the report already has training-time results against them (about 82 % and 80 % wins). Bundle it into Step 2's replicate runs if Saad wants it, as extra conditions, not as a separate decision.
- **A reward or opponent-mix change and a new training run.** Not before Step 1. The same configuration would spend about 60 % of its wall time on stalls and about half its games on a self-play distribution that reached 74 % draws. Also before any retrain: investigate the stall with a zero-update trainer call (the report's item 3), and prefer `max_iters` for a reproducible stop. All are Saad's methodology decisions.

Cost summary: Step 1 about 15 minutes of agent work and no approval; Step 2 about 8 minutes of CPU plus one approval; no paid calls (decision #8 not touched).

## Acceptance criteria → evidence

| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Learning-signal caveat under changing mix | yes | section 1 |
| 2 | Training-time vs greedy | yes | section 3 |
| 3 | Run-1 comparison under E1 (INVALID_FOR_ENCODER, in-distribution, 8 V7 starts) | yes | section 2 |
| 4 | Stalemate and demonstrated vs hypothesis labels | yes, with refinements | section 4 |
| 5 | Pairs 4 and 11 | yes | section 5 |
| 6 | Slow-update anomaly | yes | section 6 |
| 7 | No superiority claim | confirmed | section 2, last paragraph |
| 8 | Next experiment with cost and evidence | yes | section 8 |
| 9 | Artifacts read-only, no training/H7/sampled, dev games < 10 min | yes | read-only reads only; no game run by me |

## Tests run

```
No test suite run; this gate adds a report only. Read-only checks: shasum -a 256 on log.jsonl (e9962095a5939879f56145efeaccc765084201a6904204ac4eace30d0662429b, equals the record); stdlib scripts over log.jsonl and reports/tr1a/dev_compare_results.json (outputs quoted above).
```

## Findings

- [minor, wording] Training report section 3: lead with the `INVALID_FOR_ENCODER` caveat beside the table, and add that the mismatched run-1 column beats baseline-4 in about 75-78 % of conditions (section 2.2).
- [minor, wording] The start-level "not net negative" interval is blind to draws; always quote it with the stalemate table or D = 0.5 score (section 2.3).
- [minor, label] Stalemate: add the code-demonstrated reward-structure fact and two alternative explanations (entropy collapse in a mirror match; standoff after sight in 76 % of snapshot time-ups) (section 4).
- [minor, scope] The draw regressions are not limited to pairs 4 and 11: V7-1 and V7-5 also regress to time-up (section 2.6).
- [minor, method] The `time_cap` stop makes the final update count wall-clock dependent (section 6).

No blocker or major finding. No defect for the Bug Fix Agent.

## Known limitations

- I ran no games and re-derived only the items above; the section 5 window tables and macro statistics were not re-derived by me (QA also did not).
- The alternative explanations in section 4 are hypotheses; none is tested.
- Latency, replay fidelity, leaks and baseline fairness were not re-audited at this gate (section 7).

Leak findings: none found; not re-audited, no code changed since earlier gates
Baseline fairness: not re-audited; observation in section 2.2 (mismatched policy beats baseline-4 in about 75-78 %) bears on its discriminating power, not its fairness
Reward and training method: terminal +1/-1/0, symmetric heart shaping +/-0.1, uniform +0.05, gamma 0.995, entropy coefficient 0.01, last weights, time-cap stop (section 4, 6)
Checkpoint reproducibility: weights hash a6fac3c8... verified by QA; stopping update is wall-clock dependent (section 6)
Train / held-out separation: no held-out or H7 use; every reported run-2 number is on training/tuning starts or the 8 V7 starts
Evaluation validity and confounds: in-distribution evaluation, mismatched run-1 reference, draw-blind start-level metric, deterministic single games, 8-start V7 (sections 1, 2)
Local inference performance: not measured here; the 160-game dev run took 39.7 s (training report, QA 41.8 s)
Replay and fallback: no fallbacks or policy errors in the run (0 and 0); replay not run here
Training-run readiness: not ready for another run: diagnose the stalemate and the stall first (section 8); no estimate of wall time given

## Unresolved findings

The five minor items above, plus the training report's own open items (stall cause, stalemate cause, specialist re-measure).

## Requested next action

Orchestrator: bring section 8 to Saad. Step 1 may be assigned to the Evaluation Specialist as an evaluation-only brief (reads `weights.json` by hash, dev games only). Step 2 needs Saad's approval before sampled inference.

## Student decision required

Which of the section 8 steps to authorise, and whether sampled inference (Step 2) is approved. I do not answer it here.
