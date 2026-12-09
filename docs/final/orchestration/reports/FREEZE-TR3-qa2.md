---
handoff_id: HO-FREEZE-TR3-qa2
task_id: FREEZE-TR3-qa2
date: 2026-12-08 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/FREEZE-TR3-fix-bug-fix.md@dd54d63 (fix/FREEZE-TR3); docs/final/orchestration/reports/FREEZE-TR3-qa.md@c621b0c
reviewed_commit: dd54d63
source_branch: gate/FREEZE-TR3-qa2
verdict: ACCEPT
---

# FREEZE-TR3-qa2: re-gate of the F1 fix

## Acceptance criteria to evidence
| Criterion | Met | Evidence |
| --- | --- | --- |
| Only `evaluation/pt6_eval.py`, `evaluation/tr3_criteria.py` and tests changed vs c621b0c | met | `git diff --stat c621b0c dd54d63`: those two modules, `tests/test_FREEZE_TR3_fix.py` (new), `tests/test_FREEZE_TR3_qa.py` (marker and unused import removed), plus the fix report. No `pop/`, `agents/`, `tr2_eval.py`. |
| Both captures fill in both import orders, fresh processes | met | My script (6 games, conditions 0..3, opponents b4/dis/wpn, seeds GREEDY_SEED+i, `max_frames=500`), one process per order. After fix: `P._LAST["snap"]`, `C._CUR["snap"]` and `C._CUR["det"]` filled for all 6 games in both orders. Before (c621b0c) the same script: pt6-first filled only tr3's dict, tr3-first only pt6's (bug reproduced). |
| No double wrap on reload | met | Diff: wrap skipped if a `_pt6_capture` / `_tr3_capture` class is already in `T.VersusRunner.__mro__`; `test_FREEZE_TR3_fix.py` reload test passes (suite). |
| Game results unchanged | met | Six `state_hash` values identical across all four runs (old/new x both orders): 97def167..., 8a93b97d..., 7b09a8dd..., 1a16dba5..., dd23b3da..., 7b09a8dd... |
| xfail removal justified | met | The strict xfail asserted exactly the now-fixed condition; the test passes, and it still fails against c621b0c behaviour (bug reproduced above), so it is not vacuous. |
| Full suite once, clean tree, 0 failed | met | `uv run --frozen --all-extras pytest -q -p no:cacheprovider` on clean tree at dd54d63: `4358 passed, 71 skipped, 49 xfailed, 11 warnings in 760.77s`. Counts match the Bug Fix Agent's run. The earlier xfail count is unchanged at 49 because the Bug Fix Agent reports the same totals; the removed F1 xfail now counts as a pass. |

## Findings
None. No blocker, major or minor.

## Notes
- Evaluation code and two test files changed, so the frozen manifest checksum 12478b09...6790 must be redone (Evaluation Specialist), as the fix report says.
- The suite ran while other games ran in parallel; no effect seen.

## Not checked
No new tests added (the fix's three tests plus my earlier test cover the criteria). No training, held-out, `--live` or browser checks (out of scope).
