---
handoff_id: HO-E1-AMD-r2-c1-qa
task_id: E1-AMD-r2-c1
date: 2026-12-05 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/E1-AMD-r2-c1-bug-fix.md@e0f1b44
source_branch: gate/E1-AMD-r2-c1-qa
source_commit: see git log of this branch (tests + report)
reviewed_commit: e0f1b4495095d588a00aa1780b35a85ad55d30aa
verdict: ACCEPT
scope: Gate 1 re-check of the CRLF repair (QA-1) in frozen_commit_exempt
next_action: orchestrator Gate 3
student_decision_required: no
---

# E1-AMD-r2-c1: QA report

Status: done

## Work completed
Diffed 4affe52..e0f1b44 (3 files: bug-fix report, tests/test_e1_i_docs.py, tests/test_e1_amd_r2_qa.py). Added a byte-exact test of the exemption. No evaluation/heldout contents opened.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Bytes-mode read | Met | `subprocess.run([... "git","show"...], capture_output=True)` with no `text=True`; `raw.stdout` is bytes. |
| 2 | Regex | Met | `rb"[0-9a-f]{40}\n?"` via `fullmatch`: 40 lowercase hex, at most one LF. Rest of function unchanged (only the decode of `sha` differs). |
| 3 | Only the CRLF xfail marker removed | Met | Diff of tests/test_e1_amd_r2_qa.py is one line: the `pytest.param(..., xfail)` became the plain `"{c}\r\n"`. Other params and tests untouched. |
| 4 | Nothing else changed | Met | Diff touches only the three files above; no production code. |
| 5 | QA-2 residual documented as accepted | Met | See below. |

## QA-2 residual (accepted by Saad, #236)
The ledger check is numstat-only. A pure insertion before the sealed lines is not detected, and run_h7 is append-only by construction. The blame helper test (`prefix_untouched`) stays as synthetic evidence. Not a finding.

## Tests run
```
uv run pytest -q tests/test_e1_amd_r2_c1_qa.py tests/test_e1_amd_r2_qa.py tests/test_e1_amd_ledger.py tests/test_e1_i_docs.py tests/test_e1_i_t2.py tests/test_t41_fix2_run_h7.py
108 passed in 13.84s   (load average 5.74)
```
New tests/test_e1_amd_r2_c1_qa.py (9 cases): LF, no newline accepted; double LF, CRLF, bare CR, uppercase, leading LF, NUL, trailing comment refused. All pass. The CRLF case would fail with the old text-mode read (QA-1).

## Findings
None.

## Not checked
Full suite (targeted only, per prompt). CI files not inspected beyond the diff, which touches none.
