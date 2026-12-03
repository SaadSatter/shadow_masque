---
handoff_id: HO-M4-evaluation-specialist
task_id: M4
date: 2026-12-03 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/M4-ml-agent.md@55dd346; docs/final/orchestration/proposals/M4-stalemate.md@55dd346; docs/final/orchestration/backlog/ML_BACKLOG.md@55dd346; docs/final/orchestration/tasks/M4.md@3c958b1
source_branch: gate/M4-eval
reviewed_commit: 55dd346 (ml/M4)
verdict: ACCEPT WITH NOTES
student_decision_required: yes
---

# M4: Evaluation Specialist report (Gate 2, read-only investigation)

Verdict: **ACCEPT WITH NOTES**. Reviewed `55dd346` on `ml/M4`. Read-only: no training, no weights change, nothing under `evaluation/heldout/**`, no H7, dev tuning scenarios only, no test suite run (no code changed, #190). Scratch scripts (uncommitted) are in the session scratchpad. I wrote my own harness rather than reusing the ML Agent's: greedy goes through the unmodified shipped `make_rl_rival`; sampling patches only `Net.act` with my own sampler and uses episode seeds 20000 to 20011, which the ML Agent did not use.

## 1. What I reproduced
| Claim | My result | Verdict |
| --- | --- | --- |
| Run-1 curve: updates 200-300 greedy 84 W / 716 D / 0 L, sampled 0.894; 100-200 366/404/30, 0.890; 300-400 502/298/0, 0.914 | Recomputed from `log.jsonl` (1568 rows, `eval_vs_baseline_tuning`, `train_win_rate_vs_baseline`, updates `a < u <= b`): identical, sampled 0.8903 / 0.8945 / 0.9139 | Reproduced |
| Final checkpoint 120 / 8 / 0 at `f08c1a8` (128 duels, seeds 10000-10003) | 120 / 8 / 0; the 8 draws are combos (2,A,second) and (2,B,second), 4 of 4 seeds each | Reproduced, equals `summary.json` |
| Inspected loop (pair 2, learner A second, seed 10000) | `draw:time_up` 3600 frames, 173 decisions, 39 distinct feature vectors, macros BLEND 138 / STRIKE 26 / SEARCH 4 / WAIT 3 / FOLLOW 2, last 12 decisions repeat the same 4 feature vectors. Added by me: the 4-cycle begins at decision 40 of 173, so about 77 % of the game is the loop | Reproduced; the loop starts early |
| Current line greedy 112 / 0 / 16 | 28 / 0 / 4 for one seed (x4 = 112/0/16; greedy does not depend on seed) | Reproduced |
| Greedy vs T=1.0 and T=0.5 (their seeds 10000-10011): 360/24/0, 373/6/5, 374/8/2 | My seeds 20000-20011, 384 games each: greedy (2 seeds) 60/4/0, **T=1.0 372 / 6 / 6**, **T=0.5 369 / 14 / 1** | Direction and size reproduced; T=0.5 differs (section 3) |

My sampled runs by combo: T=1.0 draws only in pair 2 (A second 4 of 12, B second 2 of 12), losses spread over pairs 0, 2, 5, 7. T=0.5 draws 7 of 12 in each pair-2 combo, one loss in pair 7. Greedy draws 12 of 12 in each pair-2 combo.

## 2. Is "demonstrated" demonstrated
- **2.1 Greedy loop on the final checkpoint: yes, demonstrated** (reproduced above). Labelling the mid-run stall as hypothesis is correct and honest.
- **2.2 Greedy versus sampled gap: demonstrated on the final weights; the curve-based version is weaker than stated.** The clean evidence is same-scenario, same-weights (greedy 24 draws versus sampled 6, 384 games). The run-1 curve comparison (greedy 84 of 800 wins against sampled 0.894) compares different things: the greedy evals are 8 fixed games on pairs 0 and 1 only (ML-D1), while the sampled rate is the training win rate over the full 16-pair mix against the baseline. The report notes the 8-game set but does not say the two numbers cover different scenario sets. The gap is real, but "0.89 versus 0.10" is not like-for-like.
- **2.3 reward, 2.4 exploration, 2.5 opponent mix: hypothesis labels are honest.** No ablation exists; the report says so.
- **2.6 pursuit/target: "partly demonstrated" is generous.** What is demonstrated is only that the macro set has no walk-to-last-seen macro and the target is the nearest figure. That this causes the stall is hypothesis, and the report says so.
- **2.7 scroll-line caveat: demonstrated** (my 28/0/4 check).
- **Factual slip in report section 1:** "In every fourth update from 157 to 289 the eval is wins 0, draws 8 except updates 169, 241 and 261." The log does not say that. In updates 157-292, 121 of 136 are 0/8/0; the 15 exceptions are 4/4/0 (163, 166, 167, 169, 184, 244, 252, 261, 272, 274, 292) and 2/6/0 (240-243). The headline (716 of 800, no losses) and the all-or-nothing description are right. Wins come in multiples of 2, consistent with combos stalling in pairs.

## 3. Stochastic-inference measurement: soundness
- **Design.** Sound as a feasibility probe: same weights, same 32 dev combos, deterministic baseline, 3,600 frames, per-episode seeded sampling. Greedy is seed-independent, so the greedy row is 32 scenarios repeated; correctly disclosed.
- **Non-independence.** The report says games are not independent and claims no confidence interval; right call. The draw effect is two scenarios (pair 2, second start, both seats); each sampled seed is a fresh trial only for those. Losses (5 and 6 of 384 in the two runs) are spread over 3 to 4 scenario pairs. T=0.5 moves from 8 to 14 draws and 2 to 1 losses between seed sets, so a 6-draw difference between two 384-game runs is noise. Read the table as ranges: T=1.0 draws 6, losses 5 to 6; T=0.5 draws 8 to 14, losses 1 to 2; greedy draws 24 (the same 2 scenarios), losses 0.
- **Net benefit.** Points (W + D/2): greedy 372; T=1.0 375 (mine) and 376 (theirs); T=0.5 376 (mine) and 378 (theirs); within noise. The refusal to read this as an improvement is correct. Sampling trades draws for losses; on the current line it is worse (their 91/1/36 versus 112/0/16; I did not rerun those sampled rows).
- **Tuning on dev scenarios.** No T is recommended and the report warns against choosing T from run-1 numbers. Agreed. The dev combos are also the trained-on tuning starts (ground pairs), so even a positive result would be in-sample.
- **Loop-breaker and epsilon rows (B, C).** Not re-run. The loop-breaker "sampled 10 % of decisions and drew the same 8" is odd: a 4-cycle should trigger the boost, and at top-action probability 0.87 sampling should leave it often. It may be a detector keyed on position only. I cannot confirm it works as intended, so treat B and C as untested, not as "no effect".
- **Replay determinism impact.** The proposal names the seeding risk (option A) but did not test it, and neither did I. Any adoption needs RNG state derived only from the episode seed and decision index (not wall time, not shared across seats or runs), a same-seed identical-trace test, and a check that recorded traces replay without rerunning the policy or record the sampled macro. Unmeasured, so it stays a risk.
- **Scroll-line weights caveat.** Handled correctly and prominently. The shipped weights are flagged invalid for the current encoder, so run-1-line numbers describe an obsolete line. Proposal step 2 (re-measure on a scroll-line checkpoint) and "do not ship A as a default" follow from the evidence.

## Gate 2 headings
Leak findings: none. No code, encoder or observation path changed (documents only); no new observation or action boundary.
Baseline fairness: unchanged. The stall depends on the deterministic baseline also not engaging and it is not penalised for the stall, so "greedy draws" partly describes the pair, not only the policy.
Runtime bounds: not applicable to the documents. Sampled inference adds negligible cost over the simulation (my 384-game runs took a few minutes each on a loaded machine).
Evaluation validity / confounds: dev tuning starts only (trained-on, 32 scenarios, ground pairs, one opponent, one checkpoint); the curve comparison mixes eval sets (2.2); no held-out or H7 data touched; no strength claim made.
Live-run readiness: not applicable (no `--live`, cost 0).
Replay fidelity and labelled fallback: not tested by this task. Sampling would change the determinism story (AGENTS.md); no fallback labelling is affected. Flagged as a prerequisite (section 3, E5).
Honest reporting of failed trials: the ML Agent reports the added losses, the worse current-line result and the unhelpful B and C rows.

## Findings
| ID | Severity | Finding |
| --- | --- | --- |
| E1 | minor (wording) | M4 report section 1 misstates the exceptions to the all-draw updates ("every fourth update"; only 169, 241, 261 listed). Actual: 121 of 136 all-draw in 157-292, 15 mixed (section 2). Headline numbers are right. |
| E2 | minor (wording) | ML-D11 and report 2.2 compare 8 greedy games on pairs 0 and 1 with a sampled win rate on the full 16-pair mix as if like-for-like; say so and cite the same-scenario final-weights result as the clean evidence. |
| E3 | note | The 4-cycle starts at decision 40 of 173 (about 77 % of the game); supports "loop, not a late stall"; worth adding. |
| E4 | note | T=0.5 draws move 8 to 14 across seed sets; quote ranges. Options B and C are untested, not "no effect". |
| E5 | note | Replay determinism of sampled inference is untested; require a seed-derivation spec and a same-seed trace test before any approval of option A. |

No blocking defect and no Bug Fix handoff (E1 and E2 are wording in the ML Agent's own documents; I did not edit them).

## Tests run
No pytest (no code change, #190). Scratch runs only, pure-Python path, deterministic baseline, dev tuning starts only: curve recompute from `log.jsonl`; 128 greedy duels at `f08c1a8` (120/8/0, about 90 s); one-game loop trace; 2 x 384 sampled duels (seeds 20000-20011) and 64 greedy duels; 32 greedy duels on the current line (28/0/4).

## Requested next action
Orchestrator: take proposal section 4 to Saad with E1 to E5 attached. The recommended order (M3 logging first, do not ship A, re-measure on a scroll-line checkpoint) is supported by the evidence. The ML Agent may correct E1 and E2 in its own documents.

## Student decision required
Yes, unchanged from the ML Agent's report: any change to the deployed policy, reward or training, or the observation or macro contract needs Saad. Not answered here.
