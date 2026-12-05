---
handoff_id: HO-E1-AMD-qa
task_id: E1-AMD
date: 2026-12-05 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/E1-AMD-tech-lead.md@9fe56c5
source_branch: gate/E1-AMD-qa
source_commit: see the commit that adds this file (no tests added by QA)
reviewed_commit: 9fe56c5df7b9aff16c51fb6e4a8d3d7930eacfd8
verdict: ACCEPT WITH NOTES
scope: Gate 1 for E1-AMD (#225), targeted tests only; Gate 2 (evaluation-specialist) follows
next_action: Evaluation Specialist Gate 2, then Gate 3
student_decision_required: no
---

# E1-AMD: QA report

Verdict: **ACCEPT WITH NOTES**. No blocker or major finding. QA added no tests (the Tech Lead's are sufficient; mutations below prove them non-vacuous).

## Run
`uv run --frozen --all-extras pytest -q tests/test_e1_amd_ledger.py tests/test_e1_i_docs.py tests/test_e1_i_t2.py tests/test_t41_fix2_run_h7.py` -> `76 passed in 1.80s` (load average 4.51). Full suite not run (brief: targeted only).

## Saad #225 conditions
| Condition | Met? | Evidence |
| --- | --- | --- |
| Exempt only the designated append-only ledger files | yes | `git diff c604be6..9fe56c5 -- tests/test_e1_i_docs.py` is 14 added lines: a comment, the 4-literal tuple `LEDGER_EXEMPT` (`ledger.jsonl`, `refusals.jsonl`, `h7_ledger.jsonl`, `h7_ledger.refusals.jsonl`) and `if p in LEDGER_EXEMPT: continue`. No deletions; the loop assertion is untouched. Exact-path membership, no glob or directory. |
| All other seal checks preserved | yes | Mutation M1: adding `evaluation/heldout/H7.frozen_commit` to the tuple makes 3 tests fail (`test_the_exemption_is_exactly_the_four_named_ledger_files`, `test_nothing_else_is_exempt`, `test_sealed_h7_data_and_protocol_are_still_compared`). `H7.frozen_commit`, H7.json, manifest, PROTOCOL.md remain compared. |
| H7 scenarios, scoring, acceptance criteria preserved | yes | `git diff --name-only c604be6..9fe56c5` = the report, `tests/test_e1_amd_ledger.py`, `tests/test_e1_i_docs.py`. `run_h7.py`, `h7_decision.py`, `stats.py`, scenarios, `evaluation/`, `tools/`, `.github/`, `ci/` unchanged. |
| Ledger integrity and one-claim enforcement preserved | yes | Mutation M2 (append-only check no longer rejects deletions or edits) makes 6 of the truncation, edit, insertion and empty tests fail. Mutation M3 (a scratchpad plugin making `run_h7._lines` return no ledger lines) makes all 3 one-claim tests fail (second claim, same weights, pure-append). Production code was not edited; the plugin is outside the repo. |
| No broad directory exemptions or unrelated test weakening | yes | See row 1; the only existing-test change is the exact one above. |
| TL's blocked ledger command did not run; nothing reads held-out content | yes (with a note) | The report says the command was denied; the branch diff has no such command. The new tests read no `evaluation/heldout/` file: one real-repo test asks git for `--numstat` counts and `@@` hunk headers only; the rest use a temp repo and synthetic sealed file. I opened no held-out file. |

## Findings
- [note] `tests/test_e1_amd_ledger.py:30-36,92-97` — the real-repo append-only test takes a line count of `evaluation/heldout/ledger.jsonl` through `git diff --numstat` (no content). Within the TL's reading of the rule, but it is a count of a heldout-directory file; Evaluation Specialist to confirm that is acceptable. Not reproduced as a defect.
- [note] That test is trivially true while HEAD equals the seal, so it bites only after the run (TL says so). Its logic is proven by the synthetic-repo tests and M2.
- [note] `git hash-object -t tree -w` writes the empty tree object into the object store; no tracked change.
- [note] Three of the four exempt paths do not exist at the seal; the old test never compared them, so the exemption there is a no-op. It matches `suite.LEDGER_FILES`, so it is harmless.
- [open for Saad] The `H7.frozen_commit` question the TL raises is not settled here; it stays compared.

## Not checked
Full suite, other tests, Playwright (no browser change). The H7 run itself and any held-out content (forbidden).
