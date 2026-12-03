---
handoff_id: HO-M4-FA-c1-qa
task_id: M4-FA
date: 2026-12-03 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/M4-FA-c1-bug-fix.md@ac53813; docs/final/orchestration/reports/M4-FA-qa.md@242ad54; docs/final/orchestration/tasks/M4-FA-c1-qa.md@a44bd53
source_branch: gate/M4-FA-c1-qa
source_commit: see branch head (test edit + this report)
reviewed_commit: ac53813ea56681039ba7f9fe4fa14be0d944c9a0
verdict: ACCEPT
---

# M4-FA-c1 Gate 1 re-check

Verdict: **ACCEPT**. QA-M4FA-1 is fixed. No new finding. Gate 2 (Evaluation Specialist) is still due for M4-FA.

## Acceptance criteria -> evidence
| Criterion | Met? | Evidence |
| --- | --- | --- |
| Non-finite allowed logits -> labelled per-seat WAIT fallback | yes | `masked_probs` raises `ValueError` on NaN, +inf, or all-allowed -inf; `act_safe` turns it into a counted `source: fallback` event. My test `test_non_finite_logits_are_a_labelled_fallback_not_a_silent_pick` (NaN, inf) now passes with the xfail marker removed. |
| Masked-out NaN and a lone -inf tolerated | yes | Bug Fix tests plus my new `test_c1_recheck_non_finite_edges`: masked-out NaN/inf gives `[0,0,1]`; lone -inf gives weight 0, sum 1; -inf-only support raises; -inf with NaN raises. Operator precedence in the `v == -inf and all(...)` clause read and confirmed. |
| xfail marker removed | yes | Strict xfail line deleted from `tests/test_M4FA_qa.py` (the only existing-test edit, which the brief assigns to QA). |
| Greedy golden unchanged | yes | Golden-hash tests in `test_rl_policy.py` / `test_M4FA_sampler.py` pass; `policy.py` has no diff between 1ff9277 and ac53813. |
| Only `agents/rl/sampling.py` plus tests/report changed | yes | `git diff --name-only 1ff9277 ac53813`: `agents/rl/sampling.py`, `tests/test_M4FA_c1_regression.py`, `tests/test_M4FA_qa.py`, two report files. |
| No training, no H7 | yes | None run. |

## Result
```
uv run --all-extras pytest -q tests/test_M4FA_qa.py tests/test_M4FA_sampler.py tests/test_M4FA_c1_regression.py tests/test_rl_policy.py tests/test_rl_fix1_errors.py tests/test_M3_diagnostics.py tests/test_M3F_followups.py tests/test_rl_run1_shipped.py
87 passed, 2 warnings in 20.10s
```

## Notes
- Carried over: after a failed decision the index does not advance, so the next decision reuses the same derived seed. Deterministic and harmless.
- Not examined: logits that are finite but overflow when divided by a tiny temperature (covered only by the earlier tiny-temperature test).

## Not checked
Full suite (orchestrator holds the slot), cross-platform float reproducibility, web path, sampled-vs-greedy performance.
