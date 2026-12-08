---
handoff_id: HO-M4-T-evaluation-specialist
task_id: M4-T
date: 2026-12-03 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/M4-T-ml-agent.md@2ab4081; docs/final/orchestration/proposals/M4-decision-table.md@2ab4081; docs/final/orchestration/tasks/M4-T-eval.md@85b5455; reports/M4-ml-agent.md@55dd346; reports/M4-eval.md@8e1e447; proposals/E1-revised.md@f05a7ab; DECISIONS-2026-11-28.md@45367f5 (#202)
source_branch: gate/M4-T-eval
reviewed_commit: 2ab4081 (ml/M4-T)
verdict: ACCEPT WITH NOTES
student_decision_required: yes
---

# M4-T: Evaluation Specialist report (Gate 2, decision-table proposal)

Verdict: **ACCEPT WITH NOTES**. Reviewed `2ab4081` (documents only). No games, no training, no test suite (no code changed, #190), nothing under `evaluation/heldout/**` (H7 or ledger) opened. Every check below is a document comparison plus a read of public repo files (`tools/rl/train.py`, `evaluation/suite.py`, `docs/final/evaluation/PROTOCOL.md`).

## 1. Quoted numbers against their sources
All figures in the proposal match the source at the named sha. Checked: 360/24/0, 373/6/5, 374/8/2, epsilon 0.1 362/22/0, epsilon 0.25 and T=0.25 on 128 games, loop-breaker 120/8/0 (M4-R section 3 @55dd346); current line 112/0/16, 91/1/36, 90/0/38 (M4-R 3); curve 84/716/0 against 0.894 (M4-R 1); top-action probability 0.87 (draw games) and 0.98 (won games), 138 of 173 BLEND, entropy 0.26 then 0.10 to 0.14 (M4-R 2.1, 2.4); cycle from decision 40 of 173, about 77 % (133/173 = 76.9 %), T=1.0 372/6/6, T=0.5 369/14/1 on seeds 20000 to 20011, 28/0/4 for one seed (M4-E @8e1e447 sections 1 and 3); 5 of 8 V7 starts, 62 %, M-A (E1-R @f05a7ab sections 3 and 6; #202 "measured on V7"). "Draws 24 to 6 to 14 for 1 to 6 added losses" is the union of both seed sets and is correct. Seeds already spent: 10000 to 10011 (M4), 20000 to 20011 (M4-E), noise seeds 0 to 7 (E1-R M-E), trainer 900000 and 901000+ (`tools/rl/train.py` lines 147 and 293). No transcription error found.

## 2. Demonstrated versus hypothesis labels
Correct for every row in section 1 of the proposal. M4-E E2 (curve not like-for-like) and E3 (cycle starts at decision 40) are carried in; the mid-run stall, reward, entropy, memory, pursuit and the scroll-line behaviour are labelled hypothesis or caveat as they should be.

| ID | Severity | Finding |
| --- | --- | --- |
| T1 | minor (wording) | Row B says "Measured no effect". M4-E E4 said B and C are "untested, not no effect" (one seed set, one parameterisation, not re-run). Better: "no measurable difference at e = 0.1 and 0.25 in M4's single run; not reproduced". Rank 7 is unaffected. |
| T2 | minor (wording) | Row A: "sampling leaves the loop with probability about 0.13 per decision at top-probability 0.87". 0.87 is the mean over all decisions of the draw games (M4-R 2.1), not the probability at the four cycle states. It is arithmetic on a mean, a hypothesis, not a demonstrated escape rate. The measured 24 to 6 draws is the demonstrated part. |
| T3 | note | M4-E E1 (the "every fourth update" slip in M4-R section 1) is not repeated; the proposal quotes only totals. No defect. |

## 3. Ranking logic
Stated rule: directness to a demonstrated weakness, then how little it commits. It is applied consistently, with one caveat.
- F first is right: it removes a demonstrated blind spot (ML-D2, ML-D11) and changes nothing shipped.
- A second is right: only A has measured effects on the demonstrated cycle, reported as mixed.
- C third, above G, is the debatable step. C has no trustworthy evidence (detector unconfirmed, E4); G has partly demonstrated limits (sight, no pursue macro, nearest target) but needs a retrain and CQ-1. The order follows "commits less", not "better evidenced". The proposal says C's evidence is none, so the reader is not misled (T4: do not read the ranking as an evidence ordering).
- D, E, G are hypotheses ranked by cost; B last is consistent with T1.
The two proposal cautions (obsolete line; a draw is half a win at H7, #185) are correct.

## 4. Stochastic-inference experiment spec against #202 and E1-R
| Requirement | Spec | Met |
| --- | --- | --- |
| #202 D5: greedy primary, sampled not deployable; no H7 role | section 3 intro, 3.4 wording, 3.7, section 4 ("do not ship A, B or C") | Yes |
| Matched dev conditions | 3.1: same scenarios, opponent, 3,600-frame limit for every arm; greedy on the same conditions | Yes |
| Pre-fixed seeds, not extended | 3.3: 30000 to 30015 committed before any run, no extension or sub-selection, aborts stay in denominator | Yes |
| Separate reporting | 3.4: separate tables, no pooled or best-of row | Yes |
| E1-R E1-1 (unit = condition, interval over starts, none below 8 starts) | 3.3, 3.4 | Yes |
| E1-R E1-2 (at least 8 replicates per condition; RNG from episode seed and decision index only) | 16 seeds; stateless hash over seed, seat and decision index | Yes (seat is a harmless addition) |
| #202 D7 / E1-3 (stalemate = `draw:time_up`, aborts separate) | 3.4 | Yes |
| Deterministic replay | 3.6, seven items, a gate before any row is read | Yes, with T6 and T7 |
| Never tune T on results; two temperatures only | 3.2 | Yes |

Notes on the spec (for the implementing brief; none blocks a proposal):
- **T5 (seed disjointness).** Disjoint from every dev seed recorded in public docs and code (section 1). A scan of `.py` and `.md` files outside `evaluation/heldout` finds 30000 to 30015 only in the two M4-T documents. The sealed H7 trial seeds derive from a secret 32-byte key (`evaluation/suite.py`: `seed_key_id`, `load_seed_key`), so their integers are not public and I did not look for them. Labelled: disjoint from public dev seeds **verified**; from sealed seeds **not checkable by design, assessed negligible**, and immaterial because this experiment never touches H7.
- **T6 (sampler key).** `sha256(b"..." + episode_seed + seat + decision_index)` joins variable-length fields without separators or fixed width, so distinct triples can give the same bytes (seed 1, index 23 versus seed 12, index 3). The implementing brief must fix an encoding (fixed-width big-endian or delimiters) and add a collision test before any code.
- **T7 (gap).** 3.6 should also require that a sampler or policy error yields the labelled `WAIT` fallback (`"source": "fallback"`), counted per seat, and that aborted games are reported. Add a per-decision latency measurement for the sampled path, labelled measured.
- **T8 (gap).** Report the greedy arm's own `draw:time_up` share on the same dev conditions next to the sampled arms as the like-for-like stalemate reference (E1-R section 6: the stalemate belongs to the pair). The 62 % figure is V7 and is not the dev reference.
- **T9 (small).** The dev set has 8 ground pairs and the whole draw effect sits in one pair (two starts). A start-level interval would rest on 8 clusters of which 7 carry no effect; print the table and name the count of conditions carrying the effect, as 3.4 already says.
- The experiment is gated on a scroll-line checkpoint, which does not exist ("training is still not authorized", #202). The spec correctly refuses run-1 weights as evidence and labels the retrospective arm "mechanism only".

## 5. Gate 2 headings
Leak findings: none found. The proposal changes no code, encoder, observation, macro or mask. I probed the sampler spec text only (it reads only the seat's own logits and decision index, 3.6 item 7); no implementation exists. Trap ownership stays masked (#191).
Baseline fairness: unchanged. The proposal states that stalemates belong to the pair and that baseline-4 against itself stalemates in 5 of 8 V7 starts (E1-R M-A).
Reward and training method: no training or reward change. Options D, E, G need Saad (#189, CQ-1). The spec forbids choosing T from results; last-weights export is unchanged.
Checkpoint reproducibility: not applicable to a proposal. The spec requires the weights SHA-256 in the header and a scroll-line checkpoint; run-1 weights are flagged `INVALID_FOR_ENCODER`.
Train / held-out separation: honoured. Nothing under `evaluation/heldout/**` was read by the ML Agent or by me. Tuning combos are trained-on, so a positive tuning result is in-sample (the spec says so). H7 is never an inference-mode selector (#202 D5; E1-R sections 5 and 8; #192).
Evaluation validity and confounds: the measured table rests on one obsolete checkpoint, two scenarios and one scripted opponent; the proposal says so and makes no strength claim. T1 to T9 are the remaining points.
Local inference performance: not measured (no code, no run); nothing is claimed. The spec lacks a latency item (T7).
Replay and fallback: determinism of sampled inference remains untested (M4-E E5); the spec's seven-item verification is the right gate, with T6 and T7 added.
Training-run readiness: not ready and not requested. No scroll-line checkpoint exists and training is not authorized (#202). The sampler experiment needs an implementing brief and Saad's approval (#196).

## 6. Defects
None blocking; no Bug Fix handoff. T1 and T2 are wording in the ML Agent's own proposal (not edited by me); T5 to T9 are items for the implementing brief.

## Tests run
None (documents only, #190). No games.

## Requested next action
Orchestrator: Gate 3 on `2ab4081` with T1, T2, T6, T7, T8 attached; carry T6 to T9 into the implementing brief if Saad approves option A as an experiment. The recommended order (F first; experiment only after a scroll-line checkpoint; do not ship A to C; D, E, G only after per-opponent logging) is supported.

## Student decision required
Yes, unchanged: any inference change or reversal of #202 D5, retraining or reward change, the observation or macro contract, and the sampler implementing brief. Not answered here.
