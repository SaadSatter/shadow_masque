---
handoff_id: HO-M4-FA-c2-qa
task_id: M4-FA
date: 2026-12-03 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/M4-FA-c2-bug-fix.md@ccee76a; docs/final/orchestration/reports/M4-FA-eval.md@41c21fc
source_branch: gate/M4-FA-c2-qa
source_commit: see git log
reviewed_commit: ccee76a
verdict: ACCEPT
scope: EVAL-M4FA-1 re-check, targeted tests only
next_action: Orchestrator Gate 3
student_decision_required: no
---

# M4-FA-c2 QA (Gate 1 re-check)

Verdict: **ACCEPT**. No findings.

## Acceptance criteria to evidence
| Criterion | Met | Evidence |
| --- | --- | --- |
| EVAL-M4FA-1 fixed: 1e-320 and 5e-324 refuse or give labelled WAIT fallback, never a silent pick | Met | `masked_probs` raises ValueError when scaled top is non-finite (sampling.py diff); `act_safe` turns that into the labelled fallback (worker's tests, which I ran). My own `tests/test_M4FA_c2_qa.py` checks both temperatures over positive, negative and all-zero logits: each raises or returns finite probabilities summing to 1. |
| Normal temperatures unaffected | Met | My test: T in 1e-3, 1e-300, 0.1, 1, 2 give a valid distribution with argmax slot 2. |
| Greedy golden unchanged | Met | `GREEDY_GOLDEN` test in test_M4FA_sampler.py passes in the targeted run; `sampler=None` path not touched. |
| Only sampling.py plus tests/report changed | Met | `git diff --name-only 41c21fc ccee76a`: agents/rl/sampling.py, the bug-fix report, tests/test_M4FA_c2_regression.py. |
| Regression test run by me | Met | see below |

## Results
```
uv run --frozen --all-extras pytest -q tests/test_M4FA_c2_regression.py tests/test_M4FA_qa.py tests/test_M4FA_sampler.py tests/test_M4FA_c1_regression.py tests/test_rl_policy.py tests/test_rl_fix1_errors.py
69 passed in 4.10s
uv run --frozen --all-extras pytest -q tests/test_M4FA_c2_qa.py <the six above> tests/test_rl_run1_shipped.py
86 passed, 2 warnings in 2.05s
```

## Notes
A very negative max logit with a tiny temperature also overflows (to -inf) and is refused; acceptable, since it is a labelled fallback rather than a silent pick. Carried limitations from the eval report (decision index after failure, single-platform floats) are unchanged.

## Not checked
Full suite, training, H7 (brief: targeted only). CI files untouched by the diff.
