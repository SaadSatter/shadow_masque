---
handoff_id: HO-E1-P-evaluation-specialist
task_id: E1-P
date: 2026-12-03 (ET)
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/E1-P.md@a20e9b0 ; docs/final/orchestration/reports/T44-eval.md@c4d56d6 (gate/T44-eval) ; docs/final/orchestration/reports/M4-eval.md@8e1e447 ; docs/final/orchestration/reports/M3-eval.md@4dc8609 ; docs/final/orchestration/reports/M2-eval.md@df61fc8 ; docs/final/evaluation/PROTOCOL.md, evaluation/h7_decision.py, tools/eval/run_h7.py, evaluation/stats.py @ origin/experiment/scroll (aa2c0dd, read only)
source_branch: eval/E1-P
source_commit: see the commit that adds this file (git log -1 eval/E1-P)
reviewed_commit: a20e9b0 (base main); measurements on a detached checkout of c4d56d6
verdict: n/a (proposal; no gate verdict)
scope: proposal for the revised E1 evaluation protocol; read-only measurements on dev starts
next_action: orchestrator takes proposals/E1-revised.md section 10 (E1-D1 to E1-D7) to Saad
student_decision_required: yes
---

# E1-P: evaluation-specialist report (proposal)

Status: done. Proposal only. No engine, evaluation-code, held-out, test or training change. No H7 or `evaluation/heldout/**` access, no training, no full suite (#190), no paid call. The seal `aa2c0dd` and the H7 file were read as text from `origin/experiment/scroll` and not modified.

## Work completed
Wrote `docs/final/orchestration/proposals/E1-revised.md`: unit of independence, interval method, opponent set, greedy versus sampled reporting, stalemate counting, how H7 is read once, and six options for real variation each with cost, risk and approval. Ran 150 or so cheap dev-start games (scratch, uncommitted) to support the claims.

## Paths
Created: `docs/final/orchestration/proposals/E1-revised.md`, this report. Nothing else.

## Acceptance criteria -> evidence
| # | Criterion (brief) | Met? | Where |
| --- | --- | --- | --- |
| 1 | Independent trial definition (starts x seats; seeds only for sampling or disarming rivals) | Met | proposal 1 |
| 2 | Correct interval method | Met | proposal 3 |
| 3 | Opponent set: baseline-4, disguise, weapon, snapshots | Met | proposal 4 |
| 4 | Greedy versus sampled (M3/M4) | Met | proposal 5 |
| 5 | Stalemate counting via `ends.time_up` | Met | proposal 6 |
| 6 | H7 read once per frozen candidate | Met | proposal 8 |
| 7 | Options for real variation with cost, risk, approval | Met | proposal 7 |
| 8 | No engine / evaluation-code / held-out change, no H7, no training | Met | not touched |

## Findings that matter (all measured here, dev starts, V7, seed 0)
1. **The sealed H7 reference is symmetric.** `run_h7` plays baseline-4 against itself twice per start and reads seat A then seat B. The game is deterministic (8 of 8 pairs identical), so a win from seat A is a loss from seat B: reference wins minus losses is 0 by construction and the ACCEPT clause "W minus L at least the baseline's own" means "W at least L". The sealed bar is still a sensible "not collapsing" bar; the name "matched reference" over-describes it.
2. **Scripted seed sweeps are one trial** (1 distinct final hash on each of 8 starts over seeds 0 to 3), confirming T44 Arena on the validation file.
3. **5 of the 8 baseline-4 V7 games are stalemates** (`draw:time_up`, 10 of 16 seat-readings). A draw-heavy policy result must be read against that rate.
4. **baseline-disguise is indistinguishable from baseline-4 on V7 duel starts** (0 of 16 differ); baseline-weapon differs in 4 of 16 by final state and 1 of 16 by outcome. Opponent counts overstate independent information; the disguise result is conditional on a scripted subject and should be re-measured with the policy.
5. **Variation exists, at a price.** Start jitter changes the final state in 25 of 32 variants (outcome class in 17); a decision-noise wrapper makes 63 or 64 of 64 games distinct but also turns the stalemates into decisive games, so it is a different opponent, not baseline-4.

## Tests run
No pytest (no code change, #190). Scratch scripts only, deterministic, about 5 minutes total. Nothing in them is committed; the proposal appendix describes them.

## Known limitations
Scripted subjects only; no policy or weights run. Jitter variants not checked against the keep-out rule. The noise wrapper has had no fairness review. One seed. Section 9 of the proposal lists the rest. The pool-size remark in option R1 is read from the decision record, not recomputed.

## Unresolved findings
None gated. Requests for the Tech Lead (not done): BL-4 (`evaluation/controllers.py` lacks `baseline-disguise`), a one-claim guard in `run_h7` (needs a seal line), and the "symmetry reference" wording in PROTOCOL 3.3.

## Requested next action
Orchestrator: put proposal section 10 to Saad (E1-D1 to E1-D7). If R2 or R3 is approved, brief an evaluation-owned implementation task (validation file and wrapper, with a leak and fairness review) before any training authorisation (#198 checklist item "revised E1 protocol").

## Student decision required
Yes: E1-D3, E1-D4 and E1-D6 change the evaluation set, the opponent set and the held-out discipline, which #197 reserves for Saad. E1-D1, D2, D5 and D7 are reporting rules and also need his word because they alter what is reported as evidence.

Leak findings: none found. No code or observation path was changed; the noise wrapper and jitter were scratch-only, read the seat's own observation and legal list only (the wrapper sees only `decide(obs, legal)`).
Baseline fairness: unchanged. Findings 1 and 4 concern what baseline pairs can show, not their fairness.
Reward and training method: n/a (no training). The proposal restates that the last weights are exported and no checkpoint is chosen by score or by H7.
Checkpoint reproducibility: n/a.
Train / held-out separation: no contact with `evaluation/heldout/**` or H7; `validation_b.json` (dev) was read; `tools/rl/` not touched.
Evaluation validity and confounds: the proposal itself; measured on scripted subjects, one seed, 8 dev starts, deterministic baselines.
Local inference performance: n/a (no inference).
Replay and fallback: not exercised; sampled inference replay is named as a prerequisite (M4 E5) in the proposal.
Training-run readiness: not ready to be marked ready by this task: the revised E1 protocol exists as a proposal and awaits Saad's decisions E1-D1 to E1-D7; it is one item of the #198 checklist.
