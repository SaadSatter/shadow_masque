---
handoff_id: HO-E1-AMD-r2-qa
task_id: E1-AMD-r2
date: 2026-12-05 ET
from: qa
to: evaluation-specialist
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/E1-AMD-r2-tech-lead.md@b322db0
source_branch: gate/E1-AMD-r2-qa
source_commit: see git log (head of gate/E1-AMD-r2-qa)
reviewed_commit: b322db0
verdict: ACCEPT WITH NOTES
---

# E1-AMD-r2: QA report

Status: done. Targeted tests only (full suite not run, per prompt). Load average 3.98 6.03 6.48 at the run.

```
uv run --frozen --all-extras pytest -q tests/test_e1_amd_r2_qa.py tests/test_e1_amd_ledger.py tests/test_e1_i_docs.py tests/test_e1_i_t2.py tests/test_t41_fix2_run_h7.py
98 passed, 1 xfailed  (first run, before the xfail mark: 98 passed, 1 failed = QA-1)
```
No evaluation/heldout content opened; my tests use synthetic repositories only.

## Acceptance criteria -> evidence
| Criterion | Met | Evidence |
| --- | --- | --- |
| Real-repo check runs only `git diff --numstat` | yes | `no_deletions` (test_e1_i_docs.py:96) runs one numstat call; spy test asserts every call has `--numstat` and no `-U0/-p/show/cat-file`. My `test_no_deletions_output_carries_no_ledger_text` confirms stdout holds no ledger text |
| Synthetic tests keep full append-only logic | yes | `only_appended`, `line_count`, truncation/edit/insertion tests unchanged (diff shows only the real-repo call swapped) |
| Exemption only H7.frozen_commit, only strict 40-hex descendant of aa2c0dd | yes, one nit | TL's ten mutations pass; mine: abbreviated, leading space, trailing comment refused. CRLF accepted (QA-1). Path gate: the real call requires `p == FROZEN`; other sealed files still compared (`test_the_exemption_is_only_for_the_frozen_commit_file`, seal test unchanged otherwise) |
| Reworded assertion within #235 | yes | only comment/constant changed (`FROZEN in compared`); file still compared |
| Scenarios, scoring, criteria, run_h7, single-claim untouched | yes | `git diff --name-only 9fe56c5..b322db0` = two test files + TL report |
| Scope | yes | as above |
| CI | n/a | no workflow touched |

Note: the real exemption calls `git show HEAD:evaluation/heldout/H7.frozen_commit`, which reads one SHA. This is the only content read, and the pointer is not a ledger. Flagging it so the orchestrator confirms #235 covers it.

## Findings
- QA-1 (minor, reproduced): tests/test_e1_i_docs.py:79-95 — `frozen_commit_exempt` runs git with `text=True`, which folds CRLF to LF, so a pointer `<sha>\r\n` is exempt although the strict-40-hex rule says refuse. Repro: `tests/test_e1_amd_r2_qa.py::test_frozen_exemption_refuses_abbreviated_padded_or_crlf[{c}\r\n]` (strict xfail). Expected refuse; actual exempt. Harmless in effect (still a descendant SHA); fix by reading bytes.
- QA-2 (note, reproduced residual): numstat passes a pure insertion before sealed lines. Repro: `test_residual_is_real_numstat_passes_a_pure_insertion_before_sealed_lines` (passes, i.e. the hole is open).

## Residual mitigation (proposal, content-free)
Reject "Gate 3 reads the committed ledger": agreed, not acceptable. Proposed instead: add a positional check to the real-repo test using `git blame --incremental HEAD -- <ledger>`. Its output is commit ids and line ranges only (plus commit summary headers), never ledger lines. Take the seal line count from `git diff --numstat <empty-tree> <seal>`; require every blame range whose final line is <= that count to be attributed to the seal or an ancestor. A pure insertion pushes sealed lines down and attributes the new first line to a later commit, so it fails. Proven on synthetic repos by `test_blame_mitigation_catches_insertion_and_passes_append_and_unchanged` (helper `prefix_untouched` in my test file; unchanged and append pass, insertion fails). Caveat: git blame reads the blob internally, never emitting it; I did not run it on the real heldout ledgers, so whether that is acceptable under the access rule is the orchestrator's/Saad's call. Fallback if not: accept the residual as documented, since run_h7 itself only appends.

## Not checked
Full suite; blame on the real heldout ledgers; the real-repo seal test beyond the targeted files.

## Requested next action
Orchestrator: ACCEPT WITH NOTES. Decide on QA-1 (minor, optional) and whether to adopt the blame mitigation.
