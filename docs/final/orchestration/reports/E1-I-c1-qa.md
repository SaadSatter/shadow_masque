---
handoff_id: HO-E1-I-c1-qa
task_id: E1-I-c1
date: 2026-12-03 (ET)
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/E1-I-c1-bug-fix.md@0adcb50 ; docs/final/orchestration/reports/E1-I-eval.md@64dd109
reviewed_commit: 0adcb50
source_branch: gate/E1-I-c1-qa
source_commit: see the commit holding this file
verdict: ACCEPT WITH NOTES (F1 and N1 fixed; N4 fixed for the stated path, two residual bypasses of the "any combination" bar, minor, xfail-marked)
scope: re-check of F1, N1, N4 only
status: done
student_decision_required: no
---

# E1-I-c1: QA (Gate 1 re-check)

Never opened `evaluation/heldout/H7*` or any ledger; never ran `run_h7` on H7. Synthetic stand-ins only (`main` with `run_h7` stubbed and `DEFAULT_*` pointed at tmp files). Targeted tests only.

Scope: `git diff --name-only 64dd109 0adcb50` is the report, `evaluation/e1_reporting.py`, `tools/eval/run_h7.py`, `tests/test_e1_i_c1_fixes.py`. In scope.

## Acceptance criteria -> evidence
| Criterion | Met? | Evidence |
| --- | --- | --- |
| F1 fixed | Met | `not_net_negative = n - neg - aborted - flagged`; the exact interval keeps `n` as denominator. Former xfail test now passes and its marker is removed. `test_f1_*` pass |
| N1 fixed | Met | `summary_class` is `flagged` for a deterministic condition with several outcomes; flagged starts are in no positive, negative, neutral or "not net negative" count. A stochastic condition is still averaged. `class` stays the plain mean in the table |
| N4 not bypassable on the real sealed file by any `--test-paths`/`--ledger`/`--h7` combination | Partly | Met for real `--h7` with any `--ledger` and `--manifest` (parametrised test, 3 combinations). Not met for the two cases below |
| Gate 2 / QA test adjustments | Done | xfail removed; the "flagged but still averaged" test renamed to `..._flagged_in_the_summary_not_averaged` and now asserts `class == neutral` and `summary_class == flagged` (it described the table only). `test_a_different_policy_may_still_run` untouched |

## Findings
- QA-F1 [minor, reproduced by the stubbed `main`]: `tools/eval/run_h7.py` (`main`, `elif guard_frozen_path` in `run_h7`). With the real `--h7`, `--test-paths --frozen-commit-file <any file>` makes `frozen_path` the supplied file, so `guard_frozen_path` (an `elif`) is never used. The frozen check then runs against a caller-chosen commit (e.g. HEAD), not the sealed one. The ledger guard still holds, so a second claim is refused, but the first real claim could run on unfrozen code. Test `test_a_custom_frozen_file_cannot_replace_the_real_frozen_check_on_the_sealed_file` (strict xfail). Expected: the real `DEFAULT_FROZEN` is always checked when `--h7` is the real file.
- QA-F2 [minor, reproduced]: `real_sealed` compares the `--h7` path, not the file's hash. A byte copy of the sealed file at another path plus a copy of the manifest (both allowed by `--test-paths`) gets no guard and a fresh ledger. D6 itself keys on `h7_sha256`, so the fix is to decide on the verified hash (or to always read the real ledger). Test `test_a_byte_copy_of_the_sealed_file_gets_the_same_guards` (strict xfail; the stand-in is a tmp copy, the real file was not read).
Both would need deliberate misuse by someone with the repository and the seed key; they bear on the "cannot be bypassed" bar, not on the normal path. Fix before the new freeze if the orchestrator wants the bar literal.

## Tests run
```
uv run --all-extras pytest -q tests/test_e1_i_c1_qa.py tests/test_e1_i_c1_fixes.py tests/test_eval_e1_i_gate2.py tests/test_e1_i_h7.py tests/test_e1_i_reporting.py tests/test_e1_i_variants.py tests/test_e1_i_docs.py tests/test_e1_i_qa.py tests/test_t41_fix2_run_h7.py tests/test_t41_fix4.py tests/test_t41_fix4_qa.py tests/test_t41_fix5.py
1 failed, 183 passed, 2 xfailed
```
The one failure is the pre-existing `tests/test_t41_fix2_run_h7.py::test_a_different_policy_may_still_run`, superseded by D6, Saad's call, not touched. The 2 xfails are QA-F1 and QA-F2.

## Not checked
Full suite; `main()` on the real sealed file (would open it); N2, N3, M1 (out of scope).
