---
handoff_id: HO-M4-FA-c2-bug-fix
task_id: M4-FA
date: 2026-12-03 ET
from: bug-fix
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/M4-FA-eval.md@41c21fc; docs/final/orchestration/tasks/M4-FA-c2.md@origin/main
source_branch: fix/M4-FA-c2
source_commit: see git log
reviewed_commit: 41c21fc
verdict: n/a
scope: EVAL-M4FA-1 only; agents/rl/sampling.py plus a new test file
next_action: QA re-check
student_decision_required: no
---

# M4-FA c2 bug fix

Status: done. EVAL-M4FA-1 reproduced and fixed.

## Root cause
`agents/rl/sampling.py` `masked_probs`: `top = max(logit) / temperature` overflows to inf for finite logits and a tiny temperature (1e-320, 5e-324). Then `logit/T - top` is inf - inf = NaN, every probability is NaN, and `sample_index` falls through to `allowed[-1]` with no fallback recorded.

## Repair
After computing `top`, raise `ValueError` if it is not finite; also raise if the normaliser is not finite and positive. `act_safe` already turns any exception into the labelled per-seat WAIT fallback (`source: fallback`, counted). A lone -inf scaled logit stays a zero weight. Sane temperatures and the greedy path (`sampler=None`) are untouched.

## Tests
New `tests/test_M4FA_c2_regression.py` (8 cases). Before the fix: 4 failed, 4 passed (refusal and labelled-fallback cases failed; sane-temperature cases passed). After:
```
uv run --frozen --all-extras pytest -q tests/test_M4FA_c2_regression.py tests/test_M4FA_qa.py tests/test_M4FA_sampler.py tests/test_M4FA_c1_regression.py tests/test_rl_policy.py tests/test_rl_fix1_errors.py
69 passed in 3.17s
```
Full suite not run (brief: targeted only). No existing test edited; no training, no H7.

## Unresolved
None.
