---
handoff_id: HO-TR-XF-res-eval
task_id: TR-XF-res-eval
date: 2026-12-04
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: reports/TR-XF-res-qa.md@d757a3d ; docs/final/orchestration/RUN-TR-XF-record.md@origin/main ; docs/final/orchestration/tasks/TR-XF-res-eval.md@origin/main ; read-only output /Users/saadsatter/Classes/AI_Pract_Building_Games/sm-xp-runs/TR-XF-5ad4b04 (report.txt, header.json)
source_branch: gate/TR-XF-res-eval
source_commit: d757a3d
reviewed_commit: d757a3d (results of eval/TR-XF 5ad4b04)
verdict: ACCEPT WITH NOTES
scope: Gate 2 interpretation of the TR-XF follow-up results (#210, #211); no games run, no H7
next_action: orchestrator Gate 3; Saad's closure of sampled inference under #211 is his to confirm
student_decision_required: no
---

# TR-XF-results: evaluation-specialist report

Status: done

**Label: post-hoc.** "These criteria are post-hoc: they were written after Option 1 (TR-XP) was read, frozen before this follow-up, and apply to development conditions and one checkpoint only." (report.txt). Greedy stays the shipped default. Not evidence of strength; not evidence for H7. No games were run here and the harness was not re-audited.

## 1. Work completed
Consumed QA's recompute (all figures reproduce from `rows.jsonl`, three SHA-256s match) and read `report.txt` and `header.json` in the output directory. I interpret the figures, add Wilson intervals where QA gave none (pass counts, newly-failing counts, collateral losses), and read the mechanism. I rely on QA for arithmetic; I did not recompute rows.

## 2. Setup facts that bound every claim
- One checkpoint (a6fac3c8...89eb45), baseline-4 opponent, development starts only, one platform (macOS-26.5.2-arm64, Python 3.13.5), 3,000 games, 0 aborts (E1: the abort rule never triggered, so no reading choice exists).
- Draw starts (p04f, p11l, V7-1, V7-5): sampled arms n=32 per seat; **greedy n=4 per seat**. Collateral (36 starts): sampled n=16 per seat; **greedy n=1 per seat**.
- Greedy is deterministic, so its repeats are not independent replicates. The greedy "rate" at a start is essentially one or two trajectories. Wilson intervals on greedy cells (4 of 4 draws: .51-1.00; 0 of 4: .00-.49) are wide, and if anything flatter the greedy reference.
- The unit of analysis is the start (4 draw starts, 35 or 36 collateral starts). The 32 seeds are replicates inside a start, not independent evidence about starts.

## 3. Per-start tables (draw starts, seat-equal draw rate)
| Start | Greedy | S1 (T=1.0) | S05 (T=0.5) | (a) pass S1 / S05 (rate < half of greedy) |
| --- | --- | --- | --- | --- |
| p04f | 1.000 | 0.859 | 1.000 | no / no |
| p11l | 1.000 | 0.594 | 0.875 | no / no |
| V7-1 | 0.500 | 0.203 | 0.297 | yes / no (S05 misses 0.25 by 0.047) |
| V7-5 | 0.500 | 0.078 | 0.359 | yes / no |

Per seat, sampled arms (W/D/L, draw rate, Wilson 95 % on the draw rate):

| Start seat | S1 | S05 |
| --- | --- | --- |
| p04f A | 4/28/0, .875 (.719-.950) | 0/32/0, 1.00 (.893-1.00) |
| p04f B | 5/27/0, .844 (.682-.931) | 0/32/0, 1.00 (.893-1.00) |
| p11l A | 13/18/1, .562 (.393-.718) | 3/29/0, .906 (.758-.968) |
| p11l B | 12/20/0, .625 (.453-.771) | 4/27/1, .844 (.682-.931) |
| V7-1 A | 25/1/6, .031 (.006-.157) | 30/0/2, .000 (.000-.107) |
| V7-1 B | 20/12/0, .375 (.229-.547) | 12/19/1, .594 (.423-.745) |
| V7-5 A | 26/5/1, .156 (.069-.318) | 8/23/1, .719 (.546-.844) |
| V7-5 B | 32/0/0, .000 (.000-.107) | 31/0/1, .000 (.000-.107) |

Greedy per seat: p04f 0/4/0 both seats; p11l 0/4/0 both; V7-1 A 4/0/0, B 0/4/0; V7-5 A 0/4/0, B 4/0/0.

Seat structure matters. At V7-1 and V7-5 greedy wins one seat outright and draws the other, so greedy's seat-equal 0.5 is an average of 0 and 1. S1 removes the draw in V7-5 B (32 of 32 wins) and nearly in V7-1 A, and cuts it in the drawing seats; but V7-1 B (.375) and V7-5 A (.156) still draw often.

## 4. Criterion (a): not met, either arm
S1 (primary) passes 2 of 4 starts (Wilson 95 % on 2 of 4: .15-.85, which says only that four starts cannot separate "half" from "all but one"); S05 passes 0 of 4. Need 3 of 4. Verdict: NOT MET for S1 and for S05. The two S1 passes are the two V7 starts where greedy already wins one seat; both starts where greedy draws in both seats (p04f, p11l) fail. S1 p04f stays at 0.859 and both seat intervals' upper bounds (.950, .931) sit well above half of greedy's rate. S05 equals greedy on p04f (32 of 32 draws per seat) and is weaker than S1 on every draw start, so lowering temperature to 0.5 is dominated.

## 5. Criterion (b): newly failing (combined draw+loss up at least 10 pp over greedy)
| Arm | Newly failing (of 35 qualifying) | Wilson 95 % on the count rate | Detail |
| --- | --- | --- | --- |
| S1 | p07f, p08l, p10l (3) | 3/35 = .086 (.030-.224) | p07f 26W/6D; p08l 26W/2D/4L; p10l 27W/1D/4L |
| S05 | V7-3, p07f (2) | 2/35 = .057 (.016-.186) | V7-3 27W/5L; p07f 23W/9D |

Notes:
- E5: V7-6 is excluded from (b) because greedy lost its single seat-B game there (seat-equal bad rate 0.5), so 35 of 36 non-draw starts qualify. The run record did not name V7-6; this report does.
- "Previously successful" rests on one game per seat. A start greedy won once can show a 10 pp rise for a sampled arm by chance (10 pp is 1.6 games of 16). Part of (b) is therefore expected noise, not a localised harm. p07f recurs in both arms and is concentrated in seat B (S1 10W/6D, S05 8W/8D), so it looks like a real start/seat effect. V7-3 (S05, seat B only, 5 losses), p08l and p10l (3 losses in seat A each) are one-seat effects with no repeat across arms; observed, cause unknown.
- (a) already fails, so (b) bears on cost, not on the closure question.

## 6. Competitive cost (collateral only)
| | Greedy | S1 | S05 |
| --- | --- | --- | --- |
| Seat-equal collateral win rate | 0.9861 | 0.9592 | 0.9705 |
| Losses, collateral only | 1 of 72 | 30 of 1,152 (2.6 %, Wilson .018-.037) | 19 of 1,152 (1.6 %, .011-.026) |
| Draws, collateral only | 0 | 17 | 15 |

Per QA, the record's "(38 sampled losses)" and "(25)" count every main row including the draw starts; collateral-only is 30 and 19. The cost is real but small (2.7 pp and 1.6 pp of win rate). Greedy's collateral figure is 71 of 72 games and carries almost no precision; I do not claim the loss increase is statistically separated from greedy, only that sampled arms lose on starts greedy won once. Mean frames fell for both arms (983 greedy, 866 S1, 870 S05); I draw no conclusion from that.

## 7. Mechanism measures (QA's tables; macro = input in every case)
- **WAIT-lock (100 % WAIT in last 600 frames):** greedy 12 of 32 draw-start games (p11l A and B, V7-5 A, 4 of 4 each); sampled 0 of 256 per arm. Collateral: greedy 2 of 72, S1 0 of 1,152, S05 0 of 1,152.
- **SEARCH share of no-figure picks:** 0.4 % to 4.3 % where the draw persists (p04f, p11l, both arms); 10 % to 29 % where S1/S05 win decisively (V7-1 A, V7-5 B). Aggregate collateral: greedy 0.004, S1 0.060, S05 0.042.
- **First sight:** p04f S05 0.00 (same as greedy); p04f S1 0.28-0.34; p11l S1 0.50-0.56, S05 0.16-0.22; V7-1 B and V7-5 A between 0.28 and 0.94; V7-1 A and V7-5 B about 1.00 in all arms including greedy.
- **Caveat ("first sight" = any figure):** the measure counts any figure in view, not the rival. On V7 starts it is about 1.00 for every arm because guards or the rival are visible early, so it cannot separate seeing the rival from seeing a guard. Treat every first-sight figure as a caveat-bearing observation, not as opponent discovery. Frames-to-first-sight was not read.
- SEARCH share is a share of no-figure picks; early-ending games have fewer of them, so its higher value in decisive games may partly reflect shorter denominators. An association, not a cause.

## 8. Mechanism reading
Observed: sampling eliminates the WAIT lock (12 of 32 greedy draw-start games locked; 0 of 512 sampled). Observed: the draws mostly do not go away. p04f is 86 % to 100 % drawn, p11l 59 % to 88 %, and S05 at p04f draws 64 of 64 with first-sight 0.00. The data support **"sampling breaks the WAIT lock but does not reliably resolve the exploration weakness"** (#211's wording) as an observation.

Not resolved: why. Two readings fit:
1. The probability of leaving the area and searching is too small at T=1.0 (smaller still at 0.5, where S05 behaves almost like greedy on p04f and p11l), so sampling helps only where a useful action is already near the argmax.
2. Draws without a WAIT lock come from wandering or standoff that the logged measures do not describe. Not examined; no per-game trajectories were inspected here.
I do not claim a cause. S1's SEARCH shares of about 2 % to 4 % at p04f/p11l show sampling does search, rarely, and mostly fails to find the rival. S05 being worse than S1 on every draw start is the only dose-response in the data and points toward more randomness, not less; #211 has already closed further temperature work, which is a scope decision.

## 9. Does the evidence support closing sampled inference as an unsuccessful standalone intervention for ML-SD1-1 (#211)?
**Yes, with the scope kept narrow.** Basis: (1) frozen criterion (a) fails for both arms (S1 2 of 4, S05 0 of 4); (2) on the two starts where greedy draws in both seats, S1 gives no clean resolution (p04f 0.859, p11l 0.594) and S05 none; (3) a measurable collateral cost (win rate -2.7 pp S1, -1.6 pp S05; 30 and 19 collateral losses) accompanies a partial draw reduction; (4) the one clear mechanistic gain (WAIT lock gone) does not become decisive outcomes on p04f and p11l.

What the evidence does not support, and the closure wording should not say:
- That sampling is useless. S1 clearly reduces draws on V7-1 and V7-5 (V7-5 seat B 32 of 32 wins; seat-equal rate .5 to .2 on V7-1). It is partial.
- That temperature never matters. Only T=1.0 and 0.5 were run.
- Anything beyond four draw starts, one checkpoint, baseline-4 and development conditions. Criteria are post-hoc and greedy is n=4 per seat.
- Anything about strength or H7.
Closure is Saad's act; #211 accepts provisionally "pending independent QA and Evaluation Specialist review". This review finds no reason to withhold acceptance.

## 10. Acceptance criteria to evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Per-start tables | Met | section 3 |
| 2 | (a)/(b) with Wilson intervals | Met | sections 3 to 5 |
| 3 | Cost, collateral-only 30/19 | Met | section 6 |
| 4 | E1/E5 notes, V7-6 excluded | Met | sections 2 and 5 |
| 5 | "First sight" = any figure caveat | Met | section 7 |
| 6 | Mechanism reading | Met | section 8 |
| 7 | Closure support for ML-SD1-1 | Met | section 9 |
| 8 | Post-hoc label; F3 verbatim | Met | header and section 11 |
| 9 | No games, no H7 | Met | none run |

## 11. F3 (verbatim from report.txt)
"Outcomes of non-replayed rows were not independently re-derived; only replay-set rows had result, reason, status and fallback counts checked." Replay passed on 849 of 3,000 rows, so figures for the other 2,151 rows are recorded outcomes, not re-derived ones.

## Tests run
None. Interpretation review of recorded results; no pytest, no games. Wilson intervals (z=1.96) computed with a short script from counts in `report.txt` and QA's table.

## Findings
- [minor] `RUN-TR-XF-record.md` cost line: "(38 sampled losses)" and "(25)" are all-start totals; collateral-only is 30 and 19 (confirms QA). Correct the wording when recording Gate 3.
- [minor] Greedy reference is n=4 per seat (draw starts) and n=1 per seat (collateral); (a) thresholds and (b) rest on it.
- [minor] First sight is any-figure and saturates near 1.00 on V7 starts; do not cite it as opponent discovery.
- [minor] The run record does not name V7-6 as excluded from (b).
- No blocker or major.

## Known limitations
One checkpoint, one platform, development starts only, post-hoc criteria, replay covered 849 of 3,000 rows, no trajectory-level inspection beyond QA's tables and `report.txt`.

## Unresolved findings
None blocking. The cause of the surviving draws (section 8) is open.

## Requested next action
Orchestrator Gate 3 on this report and `reports/TR-XF-res-qa.md@d757a3d`; if accepted, record the #211 closure of sampled inference for ML-SD1-1 with the narrow scope of section 9.

## Student decision required
None. Confirming the closure is Saad's, already stated in #211.

## Not checked
No games, no H7, no trajectory inspection of surviving draws, no harness re-audit, no row recompute beyond QA's.
