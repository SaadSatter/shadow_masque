---
handoff_id: HO-M4-FA-c1-bug-fix
task_id: M4-FA
date: 2026-12-03 ET
from: bug-fix
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/M4-FA-qa.md@242ad54; docs/final/orchestration/tasks/M4-FA-c1.md@28c6932
source_branch: fix/M4-FA-c1
source_commit: see branch head
status: done
---

# M4-FA c1: fix for QA-M4FA-1

## Reproduction
`tests/test_M4FA_qa.py::test_non_finite_logits_are_a_labelled_fallback_not_a_silent_pick` (strict xfail) reproduced as described: NaN/inf logits gave NaN probabilities, `u < acc` never true, `sample_index` returned `allowed[-1]`.

## Root cause
`agents/rl/sampling.py` `masked_probs`: no finiteness check on allowed logits; `max`/`exp` propagate NaN/inf into every probability.

## Repair (only `agents/rl/sampling.py`)
`masked_probs` (hence `sample_index`) raises `ValueError` if an allowed logit is NaN, +inf, or all allowed logits are -inf. `act_safe` already turns any exception into a counted, labelled WAIT fallback (`source: fallback`, seat, reason `ValueError`), and the decision index does not advance. A lone -inf among finite logits is a legitimate zero weight and still works. Non-finite values in masked-out slots are ignored. Greedy path (`sampler=None`) is not touched; `policy.py` unchanged.

## Tests
New `tests/test_M4FA_c1_regression.py` (3 tests: NaN/inf/-inf counted per seat and labelled; masked-out NaN and lone -inf; direct raise).
Targeted: `tests/test_M4FA_qa.py tests/test_M4FA_sampler.py tests/test_M4FA_c1_regression.py tests/test_rl_policy.py tests/test_rl_fix1_errors.py tests/test_M3_diagnostics.py tests/test_M3F_followups.py tests/test_rl_run1_shipped.py`
`2 failed, 84 passed, 2 warnings in 15.86s`. The 2 "failures" are the strict xfail now XPASSing (strict), i.e. the defect is fixed; QA must remove the xfail marker (I did not edit QA's file). Golden greedy hash test passes (in test_rl_policy / sampler files).

## Not run
Full suite, training, H7.
