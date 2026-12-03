---
handoff_id: HO-TR-X-review-evaluation-specialist
task_id: TR-X-review
date: 2026-12-03 ET
from: evaluation-specialist (separate instance from the TR-X author)
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id)
consumed: proposals/TR-X-greedy-vs-sampled.md@869f913; reports/TR-X-eval.md@869f913; tasks/TR-X-review.md@origin/main (f424454); PROTOCOL-E1-revised.md; reports/M4-FA-eval.md@41c21fc (as cited); DECISIONS #202-#204 (as cited by the protocol)
source_branch: gate/TR-X-review
source_commit: 869f913
reviewed_commit: 869f913
verdict: ACCEPT WITH NOTES
scope: document review only; no games, no training, no tests, no H7, nothing under evaluation/heldout/**
next_action: Orchestrator Gate 3; apply notes N1 to N5 before the implementing brief; decide the specialist cut
student_decision_required: yes, only the specialist-table cut and the later checkpoint/run approval (not decided here)
---

# TR-X review

Verdict: **ACCEPT WITH NOTES.** The protocol is sound, honestly scoped (exploratory, greedy stays default, no threshold) and pre-registers the items I was asked to check. The notes are gaps to close in the text or the implementing brief; none requires redoing the design.

## What I checked directly
- The files the protocol names exist at 869f913: `tools/rl/env.py` (`TUNING_STARTS` is the first 8 of `TRAIN_STARTS`, asserted at line 68, so "in-sample" is correct), `evaluation/e1_reporting.py`, `evaluation/scenarios/validation_b.json` (scenario V7, starts V7-1 to V7-8).
- Seeds 30000 to 30015 appear in no tracked file outside held-out at 869f913 (git grep excluding `evaluation/heldout`). Matches P4.
- Game budget recomputed: per opponent, tuning 32 + 2x32x16 = 1,056; validation 16 + 2x16x16 = 528; total 1,584; x3 = 4,752. Matches "about 4,750". It excludes greedy seed-30015 repeats (+48 per opponent, 144) and replay re-plays ("plus replay checks"); see N4.
- I ran nothing, so I make no claim about the sampler, the c2 fix or tests (P2); the protocol correctly leaves these as unmet preconditions.

## Findings by review item
- **Pre-registration completeness (#202 D5, #203 item 5, #204 item 5): complete.** Arms, temperatures, seeds, conditions, tables, replay set, reporting quantities, allowed and forbidden wording, decision rule and stop conditions are fixed before any checkpoint. P3 and P5 enforce commit order. Greedy-default and no-H7 are explicit (sections 0, 8, 9).
- **Matched conditions: good.** One checkpoint SHA; same conditions, opponent, limit, runner and cadence for every arm; no loop-breaker or epsilon. Tuning table labelled in-sample.
- **Seeds: good.** Fixed list, no extension or sub-selection. Replicates are the only seed trials; greedy duplicates counted once (E1-1 items 3, 4).
- **No pooling: good.** Separate table per arm, opponent and table; paired view side by side; no best-of row; points printed, not used to rank.
- **Replay gate: good.** Six items must pass before any sampled row is read; platform-limited claim stated (M4-FA note 3).
- **Cluster rules: good.** Start is the cluster; intervals over starts only; thresholds (at least 8 starts, at least 5 non-neutral) respected; Wald banned; cluster Wilson labelled approximate. With 8 starts per table intervals are wide and the protocol says so.
- **Failed trials, aborts, fallbacks:** aborts a separate column, stay in the denominator; fallbacks counted and replayed (#202 D7, T7). Good.

## Notes (fix before the implementing brief)
- **N1. Decision-rule table is not exhaustive (section 8).** Rows cover "no greedy draws", "sampled draw fewer and lose more or equal", "sampled do not draw fewer". Missing: sampled draw fewer and lose fewer; mixed results across arms (S1 vs S05), tables (tuning vs validation) or opponents. Add a catch-all row ("any other pattern is reported as observed per table; no recommendation") so no outcome can be framed after the fact. Define "draw fewer" and "lose more" operationally (share over the table and count of conditions), because greedy is 1 game per condition and sampled is 16.
- **N2. Replay-set wording (section 5).** "All games with seeds 30000 and 30001" does not fit the greedy arm, which has seed 30000 plus a 30015 repeat. State the greedy replay set explicitly. "Lowest condition id first" needs a stated id ordering.
- **N3. Greedy versus sampled asymmetry.** Greedy is one game per condition, sampled 16, so "N fewer draws" compares a count with a rate. Headline quantity 1 and the allowed sentence should name the unit (per-condition draw status for greedy against the sampled share and the count of conditions with at least one non-draw replicate), so it cannot be read as a like-for-like count.
- **N4. Run budget (P6).** About 4,750 games, about 150 repeats, replay re-plays and six gate items, with no per-game time given. The implementing brief must state a measured per-game time and total, and quote Saad's approval if over 10 minutes. Run the replay gate on a small slice first so an early failure wastes nothing.
- **N5. V7 provenance.** V7 is headed "selection rule PROTOCOL.md 3.2" and "FROZEN once sealed": a validation batch that earlier work (for example the 62 % baseline-against-baseline figure) has already read. Calling it a dev file is acceptable, but the protocol should say earlier V7 results may be known and nothing is chosen by outcome. Labelling note only; V7 is not under `evaluation/heldout/**`.

## Game budget and specialist tables: recommendation
**Cut the specialist tables (baseline-disguise, baseline-weapon) from the first run; run baseline-4 only (1,584 games plus repeats).** The question is the trained policy's stalemate against baseline-4 (where V7 draws were observed). The specialists are accepted unchanged and are not what the draw question is about. They triple the cost, add two more tables to read, reuse the same 8 starts (no new independent starts) and add places to over-read noise. If the baseline-4 result motivates it, extend later with a new protocol and fresh seeds. If Saad wants some specialist coverage, run V7 validation only (528 games each, about 1,056 extra), not the tuning table. P6 lets the cut be made in the brief before any run, never after results. Saad decides; this is my recommendation.

## Gate 2 headings
- **Environment:** not touched.
- **Observation and action boundary:** not touched; no code reviewed.
- **Baseline fairness:** same opponents and conditions for every arm. Adequate.
- **Reward and training method:** not touched. Last weights only, no checkpoint choice by score (P1). Adequate.
- **Checkpoint reproducibility:** SHA-256 and file hashes required in the header. Adequate.
- **Train and held-out separation:** tuning declared in-sample; V7 dev (see N5); held-out never opened, including by this review.
- **Evaluation validity:** adequate subject to N1 and N3.
- **Local inference latency:** specified as measured and labelled; none measured here.
- **Replay fidelity:** section 5 gate adequate subject to N2; single-platform claim.
- **Fallback:** counted per arm and seat, labelled, games retained.
- **Failed trials:** aborts and failures stay in the denominator and are listed.

## Tests run
None (document review). Only git object reads and a grep for seed numbers.
