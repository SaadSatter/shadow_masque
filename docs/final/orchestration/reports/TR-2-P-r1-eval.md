---
handoff_id: HO-TR-2-P-r1-eval
task_id: TR-2-P
date: 2026-12-04 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/TR-2-P-r1-eval.md@03b10c8; docs/final/orchestration/reports/TR-2-P-r1-qa.md@79fa872; docs/final/orchestration/reports/TR-2-P-eval.md@137868c; docs/final/orchestration/proposals/TR-2-intervention.md@c4c2a34
source_branch: gate/TR-2-P-r1-eval
source_commit: see final message (this file is the head commit)
reviewed_commit: c4c2a34
verdict: ACCEPT WITH NOTES
scope: Gate 2 re-review of the revised proposal (sections 6, 9, 12); read-only, no training, no H7, no code
next_action: orchestrator corrects F1 and notes N1 to N3 in the TR-2-I brief, then takes the decision list (proposal section 9) to Saad
student_decision_required: yes (proposal section 9)
---

# TR-2-P-r1: evaluation-specialist report (Gate 2, revised proposal)

Status: done

## Work completed
Read QA's r1 report first (ACCEPT WITH NOTES, F1 to F3), then my E1 to E7 and D1 to D8, then sections 6, 7 and 9 to 12 of the proposal at c4c2a34. I ran nothing: QA recomputed the counts and Wilson bounds and re-ran the timed slice, and the change is documentation only. Arithmetic and reasoning below is my own and labelled. No training, no H7, no held-out file, no code touched.

## Paths
This report only.

## Acceptance criteria -> evidence
| # | Question | Answer |
| --- | --- | --- |
| 1 | E1 to E7 satisfied in substance? | Yes, all seven (table below), with notes N1 to N3 |
| 2 | Initiation pass rule (30 of 40 starts vs WAIT-only probe) | Sound in design, not yet freezable: gaps N1 to N1d (section A) |
| 3 | V7 headroom rule | Right idea; two gaps N2a, N2b (section B) |
| 4 | Hearts lost per win, +25% limit | Not adequate as written, N3 (section C) |
| 5 | Ready to go to Saad for a decision? | Yes. Not training-ready (section D) |
| 6 | F1 for correction | Confirmed (section E) |

## E1 to E7 status
| Cond. | Status | Evidence in the proposal |
| --- | --- | --- |
| E1 paired table by start, Wilson | satisfied | intro to 6; bounds correct (QA recomputed) |
| E2 one-seed reading | satisfied | section 11: mix-associated, fail not retried |
| E3 (D1 to D3) | satisfied | sampled TR-1 control on same seeds; training and V7 rows separate; V7 requirement; greedy as a paired table, no rate from 2 games |
| E4 (D4, D5) | satisfied, with N1 | movement metric demoted; (a) to (d) added; lurker gate withdrawn, labelled diagnostic |
| E5 (D6, D8) | satisfied, with N3 | identical seeds, Wilson, at most 1 failing start with both intervals; hearts limit stated but see C |
| E6 (D7) | satisfied | gate is baseline-4; specialists on the greedy set; sampled-specialist option costed |
| E7 cost, slice, quoted approval | satisfied in the proposal; open before the quote | corrected costs (QA reproduced); quiet-machine slice still to do (QA F2); F1 error below |

My earlier request that risk 1 name the memoryless-mixture mechanism and the mix share as the dial is now in section 7 item 1. Rollback is section 10.

## A. Initiation rule: (b) first-sight rate above TR-1 on at least 30 of 40 starts and (a) learner-initiated share above TR-1 with non-overlapping Wilson intervals
Strengths: the WAIT-only seat removes the opponent-closes-distance confound that defeated the old metric. Baseline-4 draws 6 of 6 against it (SD-1), so a sighting is the learner's own act. It is out of training distribution, which fits D5. Requiring (c) to move as well, so pacing is not read as initiation, is right.

Gaps (fixable in the TR-2-I brief; none blocks Saad's decision):
- **N1. "Exceeds on at least 30 of 40 starts" is undefined per start.** Greedy is deterministic, so a start has two games (two seats): first-sight "rate" per start is 0, 1 or 2 of 2. Greedy TR-1 may already sight the WAIT-only seat on many starts (FOLLOW, CLIMB and walking macros exist even though SEARCH argmax is rare). Define "exceeds" (more sighted seats? earlier median first-sight frame?) and measure TR-1 first. A start where TR-1 already sights both seats cannot exceed: it has no headroom, as in the V7 rule. Without a headroom rule, 30 of 40 may be unreachable or trivial.
- **N1b. 30 of 40 can be met on training starts alone** (32 training starts). Report the 32 and the 8 V7 starts separately, as 6.1 does, and require a stated V7 count with headroom.
- **N1c. Sighting frequency on 2 games per start is noisy** and one engine seed can flip a start. Add first-sight frame, and optionally a sampled WAIT-only probe (about 20 replicates; my estimate 3,200 games, roughly 16 to 23 minutes). Option, not requirement.
- **N1d. Metric (a)** needs its tie rule and cross-room distance definition frozen (QA F3). It applies to sighted games only, which selects on the outcome of initiation; report never-sighted games beside it (the proposal already says so). TR-1's value must be measured on the same games before freezing.

## B. V7 headroom rule (control draw rate under 20% is no headroom; at least 1 V7 start with headroom must pass)
Right in intent: it stops a pass on a start that sampling alone already solved.
- **N2a. At n 40 the 20% cut and "below half" are noisy.** 4 of 40 against 8 of 40 has overlapping Wilson intervals. Keep the rule, show the intervals, and call a pass with overlap a point estimate, not a separated result (consistent with the intro to 6).
- **N2b. Unsatisfiable case.** If neither V7-1 nor V7-5 has headroom on the TR-1 control, the criterion can never be met. State in advance that the V7 requirement is then "not testable" and the verdict rests on training starts, labelled in-distribution. Headroom must be computed from the TR-1 control and frozen before any TR-2 result is read. State whether it is per start or per seat condition. (TR-XP suggests V7-5 A has none.)

## C. Hearts lost per win, median not more than 25% above TR-1 (N3)
Not adequate as written.
- Hearts are small integers, so a median is coarse: if TR-1's median is 1, "25% above" means the TR-2 median must stay at 1 (any shift to 2 fails, nothing in between). If it is 0, any change fails. The TR-1 value is unmeasured, so the limit has no meaning yet.
- Proposed: mean hearts lost per win with a paired per-start table and a bootstrap or Wilson-style interval, or the share of wins with 2 or more hearts lost with Wilson intervals; freeze after measuring TR-1 on the same seeds; state the rule for starts with few wins.
- Wins are conditional on winning, so report loss and draw rates beside it (6.3 does). Apply the same fix to the 25% win-length limit: use the paired set of games both checkpoints win, and say so.
- This is a note, not a defect that blocks the decision.

## D. Ready to go to Saad?
Yes, as a decision paper. The recommendation, alternatives, evidence, interpretation rules (section 11), costs and rollback are honest and consistent, and every threshold is labelled a post-hoc proposal. Section 9 is well posed.

Not training-ready. Missing before any run:
1. TR-2-I implemented, gated (QA and Gate 2) and frozen on `ml/TR-2-I`.
2. Measured TR-1 values on the frozen seeds: metric (a), WAIT-only first-sight rate and frame, hearts lost per win, win length, headroom per V7 start.
3. Frozen thresholds with N1 to N3 applied; the WAIT-only seat and the lurker disclosed in `MACROS.md` and frozen before any table includes them.
4. A quiet-machine timed slice (QA F2) and Saad's quoted approvals for the training run and for evaluation over 10 minutes.
5. Orchestrator check of the 14-item count against the #210 directive (QA N1; the directive is not in the repo).
Estimated wall time when ready: 5,100 s training plus about 22 to 32 minutes of baseline-4 evaluation (51 to 73 with specialists), about 107 to 117 minutes in total. Projection from measured per-game times 0.28 to 0.43 s on a loaded machine.

## E. QA F1 (correction)
Confirmed by my arithmetic: the self-play-only control evaluation is 480 + 480 + 2,880 + 160 + 248 = 4,248 games, about 21 to 30 minutes at 0.30 to 0.43 s per game, and about 106 to 115 minutes with the 85-minute run. Section 9 item 5 says 3,768 games, 19 to 27 minutes and 105 to 112; replace with 4,248, 21 to 30 and 106 to 115 before any approval is quoted. The control's evaluation correctly excludes the lurker stratum.

## Findings
No blocker, no major finding. No leak, held-out or hidden-information issue: only documents changed (QA verified), the encoder and observation are untouched, H7 and `evaluation/heldout/` are not read.
- [minor] N1 to N1d, N2a, N2b, N3, F1: for the TR-2-I brief or a one-line edit. None for the Bug Fix Agent.
- [carried] QA N1 (directive absent), F2, F3.

## Gate 2 headings
Leak findings: none found. Probed: diff scope (documentation only, per QA), any held-out or H7 reference in sections 6 to 12 (none), and the WAIT-only and lurker seats (training or evaluation references only; neither reaches inference). No code change exists to leak through.
Baseline fairness: baseline-4 unchanged. The WAIT-only seat is a deliberately passive probe, not a baseline and not a strength claim; label and freeze it. The lurker is combat-competent with baseline-4's observation and macros.
Reward and training method: unchanged from TR-1; last weights only; no checkpoint chosen by score; mix and one-seed confounds stated (section 11).
Checkpoint reproducibility: TR-1 hash `a6fac3c8...eb45` verified by QA; the TR-2 run stops on time, so update count is not reproducible (as TR-1). I ran nothing.
Train / held-out separation: no H7 or `evaluation/heldout/` read. V7 is a development set the analysis has seen, so criteria informed by it are post-hoc and say so; H7 runs once for one frozen candidate (#192).
Evaluation validity and confounds: one seed; mix confound (lurker added, self-play 50 to 30); two tuning starts only; nearest-figure targeting; greedy n of 2 per start; post-hoc thresholds. All stated in the proposal; N1 to N3 tighten them before freezing.
Local inference performance: not measured; no inference change (lurker and WAIT-only seats are training or evaluation only). Evaluation times are estimates from measured per-game times.
Replay and fallback: the 10-game replay condition including snapshot games is a sound stop condition; no fallback path changes.
Training-run readiness: not ready (section D). Estimated wall time when ready: about 107 to 117 minutes including evaluation, projection only.

## Tests run
None. No code or test differs from the base; no suite run.

## Known limitations
No re-run of scripts; the diagnostics tool does not exist yet. The directive text is unavailable. N1 to N3 are my analysis; the TR-1 values they depend on are unmeasured.

## Unresolved findings
N1 to N3 and F1 for the TR-2-I brief. QA N1, F2, F3 carried.

## Student decision required
Proposal section 9 (Saad). None written by this role.
