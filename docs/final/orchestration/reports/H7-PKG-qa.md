---
handoff_id: HO-H7-PKG-qa
task_id: H7-PKG
date: 2026-12-05
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/H7-PKG-ml-agent.md@f278035 (ml/H7-PKG)
source_branch: gate/H7-PKG-qa
source_commit: see git log of gate/H7-PKG-qa (head holds this report and tests/test_h7pkg_qa_facts.py)
reviewed_commit: f278035f2244c8f41464befb74974437804f3582 (facts checked at c604be6)
verdict: ACCEPT WITH NOTES
scope: H7 authorisation package facts; no held-out file opened, run_h7 not run
next_action: orchestrator to route Gate 2 (evaluation-specialist dry check) after C exists; notes N1-N3 to the package author
student_decision_required: yes (as in the ml-agent report; unchanged)
---

# H7-PKG: QA report

Status: done. Verdict: **ACCEPT WITH NOTES**. No blocker or major finding.

## Acceptance criteria -> evidence
| # | Criterion | Met | Evidence (run this session) |
| --- | --- | --- | --- |
| 1 | Line citations and quotes at c604be6 | yes | Checked each against `git show c604be6:<file>`: `h7_decision.py` 20, 21, 22-24, 55-58, 69-78, 80-81, 84, 92, 105; `run_h7.py` docstring line 8, 71-74, 116-117, 142-146, 173/181, 374-376, 396-399, 402-408, 518-520, `TIMEOUT_S` 82, `REFERENCE_CONFIG` 81; `controllers.py` 73-76; `suite.py` 50-51; PROTOCOL.md 3.3 ("divided by 16", claim wording); PROTOCOL-E1-revised.md item 4 label. All correct. The sealed-rule quote is verbatim from the `decide` docstring. |
| 2 | 32 = 16 candidate + 16 reference; only 16 scored; denominator unchanged | yes | Loop at `run_h7.py:402-408` plays policy (MvS/SvM, n=0) and reference (SvS, n=0/1) per start and seat. Score uses `wilson(t["score"], N_GAMES)` (84) and `/ N_GAMES` (105); `r` (reference) enters only `wins_minus_losses_ok` (92). `git diff aa2c0dd c604be6 -- evaluation/h7_decision.py evaluation/stats.py` is empty. SHA-256 equal at both: `h7_decision.py` a02144ae...d52b1, `stats.py` 9ac0fb37...d66d0. Reference rows differ from each other only by `row_id` (`Trial.row_id` includes the trial number; the seed is `t.seed`); the "same game from both sides" reading is code-based, determinism not run (stated by the author). |
| 3 | `run_h7.py` post-seal changes do not alter games played or rows to `decide` | yes (by full diff read) | `git log aa2c0dd..c604be6 -- tools/eval/run_h7.py`: six commits, +203 -15 as stated. I read the whole diff. Unchanged: the loop 402-408, `play`, `POLICY_CONFIG`, `REFERENCE_CONFIG`, `TIMEOUT_S`, `decide(policy_games, reference_games, strata)`. Changed: opponent check, token functions, ledger/guard ledger, frozen guard, `_game` gains a `reason` field (reporting only; `result` and `policy_errors` untouched), header/report extra keys, `supplement` computed after `decide`, summary line label. Hash of file at c604be6 ca5e9e83...e2c8f matches. |
| 4 | Weights byte identity and hash | yes | Repo blob at c604be6 and `sm-run-88e9978/tools/rl/logs/scroll-run-3/weights.json`: both SHA-256 254690a8...6ebab, 428,208 bytes, `cmp` identical. Run worktree HEAD is 88e997892c84.... `203cddb` added the repo copy. `policy.py` diff (20+/5-) is the optional `sampler` (default None) plus `RIVAL_*`; H7 passes none. |
| 5 | 14 elements complete or correctly pending | yes | Numbering and text match `H7-freeze-TR-2.md` section 7 at 38b042e (14 items). Pending items (C, F, 3, 4, 9, 13, key path) are marked as such and none claims a value that cannot exist yet. |
| 6 | Disclosures include the D2 cluster-aware qualifier | yes | Disclosure 3 carries "approximate sensitivity summary, not a formally valid cluster-adjusted binomial interval", says it travels with the number, and is exact against PROTOCOL-E1-revised.md section 3 item 4. |

## Tests
`uv run pytest -q tests/test_h7pkg_qa_facts.py` -> `4 passed` (git objects only, skips if the commits are absent; pins hashes, denominator, play loop and `decide` call, weights bytes). Full suite not run: the change is documents-only and a targeted check was requested.

## Findings
- N1 [minor] `proposals/H7-authorisation-package.md` section 3, disclosures: omits two constraints from freeze proposal section 5: nothing from a development-start result may be presented as H7 evidence, and only the worker Saad names may open H7 files. Item 4 mentions "development starts only" as a confound but not the presentation rule. Expected: list both, or say they are covered elsewhere.
- N2 [minor] Section 1 says the loop is at "402-408" and the reference `n` runs 0 and 1; correct. But the "8 distinct reference games" claim depends on baseline-4 determinism, unrun. Fine as written; Gate 2 should confirm on development starts.
- N3 [minor] Section 5 and the ml-agent report say the post-seal diff was not read line by line. I did read it fully (criterion 3); this closes that note for QA, but the Evaluation Specialist still owns the dry check.
- N4 [minor, unverified] Package section 3 says no claim exists and the key/ledger state is as at the seal; I did not open `evaluation/heldout/**` (forbidden), so the ledger contents (no prior claim) are not verified by QA. The one-claim guard (second claim needs the strict token) would refuse a run if a claim line already existed.

## Not checked
`h7_decision.decide` arithmetic beyond reading; `check_frozen` against a real C..F list (C, F do not exist); action mask on `RIG_TRAP`; ledger and sealed-file contents (off limits); the incident file; the full suite; any game run.
