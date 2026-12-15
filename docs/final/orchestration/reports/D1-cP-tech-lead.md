---
handoff_id: HO-D1-cP-tech-lead
task_id: D1-cP
date: 2026-12-03 (ET)
from: tech-lead
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/D1-cP.md@a5892be ; docs/final/orchestration/reports/T44-eval.md@c4d56d6 ; docs/final/orchestration/reports/T44-c1-bug-fix.md@3c2d7c2 ; docs/final/orchestration/reports/T44-c1-eval.md@f04df58 ; docs/final/orchestration/DECISIONS-2026-11-28.md@a5892be (row 202 item 7)
source_branch: task/D1-cP
source_commit: 852d1d7 (base; the proposal and this report are committed on top)
reviewed_commit: n/a
verdict: n/a
---

# D1-cP: tech-lead report

Status: done (proposal only; optional, does not block training readiness).

## Work completed
Read the three T44 reports at their commits and the brief, then reproduced the D1-c case and ran
eight throw-rule candidates as scratch subclasses of `WeaponExecutor` over the 94 dev conditions
(tuning, tuning_ledge, validation_b; seed 0). Wrote `proposals/D1-c-throw-rule.md`. No production
change, no heldout, no H7, no training, no paid call, no image file.

Main findings:
1. **D1-c is not a throw-caused loss.** Baseline-4 loses D1-c and D1-c-B too (0 to 3). The
   throw-caused regressions are B2-a, its mirror B2-a-B, and F5La (all against baseline-4, draw
   to loss). This corrects the framing in T44-c1.
2. **Proposed rule R-W1 (flank throw):** add one condition to the existing throw gates: the
   target must not be facing the thrower. Hearts of other figures are not observable, so no
   hearts rule is possible.
3. **Measured on dev:** throw runs 17 to 7 of 94; throw-caused losses 3 to 0; W/D/L 37/30/27 to
   37/33/24 (baseline-4: 35/34/25, which equals the throw-never counterfactual). Divergence from
   baseline-4 falls from 17 to 7 of 94 conditions, so the specialist becomes thinner; three
   other candidates (hearts, other armed figure, armed-only) are tabulated, armed-only (4 throw
   runs) being the safe alternative.

## Paths
- Created: `docs/final/orchestration/proposals/D1-c-throw-rule.md`
- Created: `docs/final/orchestration/proposals/d1c/` (`var.py`, `ana.py`, `cmp.py`, `det.py`,
  `thr.py`, `ev.py`, `chk.py`, `rows.json`, `summary.txt`): scratch measurements, text and JSON only
- Created: this report

## Acceptance criteria -> evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Proposed rule | Met | Proposal section 3 |
| 2 | Evidence, dev scenarios only | Met | Section 2; `d1c/summary.txt`, `d1c/rows.json` |
| 3 | Acceptance criteria for an implementation | Met | Section 4 (nine criteria) |
| 4 | Expected effect on specialist divergence | Met | Section 6 |
| 5 | No change to `agents/` or production code; no H7; no training | Met | scope check below |

## Tests run
Scratch: `PYTHONPATH=. python3 docs/final/orchestration/proposals/d1c/var.py ...` (eight variants,
752 runs, dev only; V0 reproduced all 94 committed weapon trace hashes, `d1c/chk.py`).

Full suite (see the note on the environment):
```
PYTHONPATH=. uv run pytest -q --continue-on-collection-errors
9 failed, 2243 passed, 89 skipped, 4 xfailed, 16 warnings, 25 errors in 202.75s (0:03:22)

Plain `uv run pytest -q` stops at collection: "25 errors during collection" (ModuleNotFoundError:
numpy). This worktree's environment lacks numpy (the RL extra), and apparently pygame and the
server dependencies. The 25 errors are the RL and training test modules; the 9 failures are
numpy-string tests (2), heldout/training-start probes (2), online boundary and server wiring
(2), and pygame rig-key tests (3). They are environment gaps, not caused by this task, which
changes no code, but I did not run them in a full environment, so the suite is NOT shown green.
```

## Findings
- [minor, framing] T44-c1 and T44-eval describe D1-c as "a loss where baseline-4 drew". Baseline-4's
  own result on D1-c is a loss (0 to 3); the draw was the rival drawing its sword. Corrected in the
  proposal.
- Not verified: effect of R-W1 on the existing tests and the committed T44 evidence episodes. The
  proposal names the ones expected to break (`test_it_throws_the_sword_at_an_unarmed_rival_and_then_fetches_it`,
  the validation-start throw count, the committed episodes); I did not run a patched controller
  against them because no production edit was allowed.

## Known limitations
Dev set only, seed 0, no held-out check; the rule was chosen after seeing the three regressions, so
the improvement is in-sample. Three regressions (two are one start and its mirror) is a small
sample. The candidate set is small and my own; others may exist (for example distance, the
rival's motion, or terrain).

## Unresolved findings
None for QA. For Saad: adopt R-W1, keep the current throw, or the safer armed-only rule (proposal
section 7). Adoption edits protected existing tests and needs his approval.

## Requested next action
Orchestrator: Gate 3 of the proposal; if Saad approves R-W1 (or an alternative), dispatch a Tech
Lead implementation task with the proposal's acceptance criteria, then QA and Evaluation Specialist
Gate 2. The proposal can be ignored without affecting training readiness.

## Student decision required
None. (Design call for Saad: whether to change the weapon specialist's throw rule at all.)
