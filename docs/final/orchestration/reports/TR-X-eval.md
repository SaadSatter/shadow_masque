---
handoff_id: HO-TR-X-eval
task_id: TR-X
date: 2026-12-03 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: reports/TR-X-review.md@d7061a5 (r1); docs/final/orchestration/tasks/TR-X.md@origin/main (1ddc619); proposals/M4-decision-table.md@2ab4081; reports/M4-T-eval.md@608d4cd; reports/M4-FA-eval.md@41c21fc; reports/M4-FA-c2-qa.md@e09a88b; docs/final/evaluation/PROTOCOL-E1-revised.md@dfdfa23; DECISIONS-2026-11-28.md #202-#204
source_branch: eval/TR-X
source_commit: dfdfa23 (base experiment/scroll)
reviewed_commit: n/a
verdict: n/a (author of a protocol; nothing to accept or reject)
scope: documents only; pre-registered protocol for the first trained checkpoint, greedy vs seeded sampled
next_action: Orchestrator Gate 3 on the protocol; commit it before any checkpoint is evaluated
student_decision_required: no (protocol only; any inference change, training, or the runner is Saad's)
---

# TR-X: Evaluation Specialist report

Status: done. No games, no training, no tests, nothing under `evaluation/heldout/**`, no H7.

## Revision r1 (review notes N1 to N5)
- N1: section 8 rewritten with operational definitions (table-level shares, strict inequality) and an exhaustive table with a catch-all row.
- N2: replay set split by arm; greedy replays every game and its seed-30015 repeat; condition-id sort order stated.
- N3: headline 1 names its unit (table-level shares and a count of conditions with a non-draw replicate); allowed sentence reworded.
- N4: P6 requires a measured per-game time and total, Saad's approval if over 10 minutes, and a small-slice replay gate first.
- N5: V7 labelled "validation, previously read".
- Specialist cut not decided: section 4 lists option 1 (baseline-4 only, 1,584 games), option 2 (plus specialists on V7 only, 2,640), option 3 (full, 4,752), repeats and replay extra. Saad decides; the review recommends option 1.
- The "specialists as secondary tables" wording in the original summary below is superseded.

## Work completed
Wrote `docs/final/orchestration/proposals/TR-X-greedy-vs-sampled.md`, the pre-registered protocol for an exploratory greedy-versus-sampled comparison on the first trained scroll-line checkpoint.

## Pre-registered design (summary)
- Matched dev conditions: tuning table (`COMBOS` over `TUNING_STARTS`, 32 conditions, labelled in-sample), then V7 validation (8 starts x 2 seats = 16 conditions) as a separate table. baseline-4 primary; the two specialists as separate secondary tables. Nothing pooled.
- Arms fixed: G (greedy, `sampler=None`), S1 (T=1.0), S05 (T=0.5). No sweep, no third temperature.
- Seeds 30000 to 30015, committed before any run. Sampled arms: 16 replicates per condition. Greedy: one game per condition, plus a seed-30015 repeat that must hash-match. A dedicated paired evaluation pass; training rollouts and training logs are never data.
- Replay gate before any sampled row is read: same-process twice, fresh processes with different `PYTHONHASHSEED`, greedy golden, replay without the policy, liveness, stream independence. Python, platform, numpy, forward path and file hashes recorded. Claim limited to the recorded platform.
- Reporting: E1 unit = condition, cluster = start; interval over starts only (at least 8 starts; sign test at least 5 non-neutral); `draw:time_up` and aborts in separate columns; per-arm, per-opponent, per-table tables; fallback counts per arm and seat; latency measured and labelled; greedy's own `draw:time_up` share as like-for-like reference; effect-carrying conditions counted.
- Decision rule: exploratory and descriptive, no threshold. Every outcome leads to no deployment change; greedy stays default (#202 D5, #204). Fixed allowed and disallowed wording.

## Findings and caveats
- Preconditions not met today: no scroll-line checkpoint and training unauthorised (#204). The sampler (PR #42) and the EVAL-M4FA-1 fix are not on base `dfdfa23`; the protocol lists them as P2.
- I fixed the choice to include the specialists as secondary tables (about 4,750 games in all). That is a design choice for Saad; P6 allows cutting them in the implementing brief before any run, not after.
- Seed disjointness: `30000` to `30015` appear in no tracked file outside held-out on this base (grep). Sealed seeds not checkable by design; immaterial (no H7).
- The runner that executes the protocol is not written; it needs its own brief.

## Gate 2 headings
- **Environment:** not touched.
- **Observation and action boundary:** not touched; sampler reads only own features and mask (per M4-FA-eval).
- **Baseline fairness:** unchanged; same opponents and conditions for every arm.
- **Reward and training method:** not touched; last weights only, no checkpoint selection.
- **Checkpoint reproducibility:** SHA-256 required in header (P1).
- **Train and held-out separation:** held-out never opened; tuning table declared in-sample; V7 is dev.
- **Evaluation validity:** pre-registered arms, seeds, tables and wording; no pooling; no strength claim.
- **Local inference latency:** specified as a measured, labelled item; none measured now.
- **Replay fidelity:** section 5 gate; single-platform claim only.
- **Fallback:** counted per arm and seat, labelled, games retained.
- **Failed trials:** aborted and failed games stay in the denominator and are listed.

## Tests run
None (documents only).
