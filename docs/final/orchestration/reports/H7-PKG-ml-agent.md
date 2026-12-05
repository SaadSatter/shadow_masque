---
handoff_id: HO-H7-PKG-ml-agent
task_id: H7-PKG
date: 2026-12-05
from: ml-agent
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/H7-PKG.md@c3b630e; docs/final/orchestration/proposals/H7-freeze-TR-2.md@38b042e
source_branch: ml/H7-PKG
source_commit: c604be68137cb625c309f7a2b06ff4922d6ba533 (base; work is the commit after it, see git log of ml/H7-PKG)
reviewed_commit: n/a
verdict: n/a
scope: H7 authorisation package facts (read-only; no run, no held-out data)
next_action: QA checks the package facts against code and git; then the Evaluation Specialist
student_decision_required: yes
---

# H7-PKG: ml-agent report

Status: done

## Work completed
Wrote `proposals/H7-authorisation-package.md`: (1) the 32 vs 16 reconciliation with line citations, (2) weights provenance, (3) exact configuration, command, sealed rule quote, allowed sentence and disclosures, (4) the 14 authorisation elements with facts filled and pending items marked. No held-out file was opened; no H7, no training, no tests beyond git and hash commands.

## Paths
- `docs/final/orchestration/proposals/H7-authorisation-package.md`
- `docs/final/orchestration/reports/H7-PKG-ml-agent.md`

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | 32 vs 16 reconciled; denominator unchanged since seal | yes | 32 = 16 candidate games + 16 symmetry-reference rows; score is out of 16 (`h7_decision.py:84,105`); `git diff aa2c0dd c604be6` of `h7_decision.py` and `stats.py` is empty, SHA-256 equal at both |
| 2 | Weights provenance | yes | both files `254690a8...6ebab`, 428,208 bytes, `cmp` identical; run commit 88e9978; no serialization change |
| 3 | Configuration, command, rule, sentence, disclosures | yes | package section 3; key path pending |
| 4 | 14 elements filled except C, F, dry check, Saad's wording | yes | package section 4; ledger exemption approved by #225, `H7.frozen_commit` exemption still needs Saad's explicit approval |

## Tests run
None. Documents-only change; checks were `git diff`, `git show`, `shasum -a 256`, `cmp`.

## Findings
- [minor] The freeze proposal section 6 says the harness "plays 32 duels". Accurate as a count of games played, but only 16 are scored; the 16 reference rows are 8 distinct games read from both seats if baseline-4 is deterministic (same `seed` 0, different trial number `n`, `run_h7.py:405-408`). Determinism is read from code, not run.
- [minor] The post-seal change set of `run_h7.py` (+203 -15) was characterised from commit subjects and a read of the current file, not a full line-by-line diff review. Evaluation Specialist should confirm that the games played and rows passed to `decide` are as sealed.
- No other findings.

## Known limitations
C and F do not exist; the seed key, key id, runner, cap and Saad's wording are pending. The action mask on `RIG_TRAP` and `decide` arithmetic were not re-verified.

## Unresolved findings
None beyond the two minor notes above.

## Requested next action
QA: verify the line citations and hashes in the package at `c604be6`. Evaluation Specialist: do the dry check and confirm the `run_h7.py` characterisation.

## Student decision required
Saad: explicit approval or rejection of the `H7.frozen_commit` exemption in `tests/test_e1_i_docs.py` (plan 3.2; #225 covered the ledger exemption only); the candidate commit C and freeze F; the cap, runner and key path; whether H7 is held until after the first human playtests (element 13).
