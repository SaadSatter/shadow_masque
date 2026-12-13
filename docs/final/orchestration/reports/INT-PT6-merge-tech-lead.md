---
handoff_id: HO-INT-PT6-merge-tech-lead
task_id: INT-PT6-merge
date: 2026-12-07
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/INT-PT6-merge.md@9d893d1
source_branch: int/PT-6-on-scroll
source_commit: d00e27160805051c6005a13d78da49df7c1ed067
reviewed_commit: n/a
verdict: n/a
scope: merge task/PT-6-impl @ 83e8821 onto experiment/scroll @ 8f8072b; mechanical re-pin only
next_action: QA / orchestrator review of the merge
student_decision_required: no
---

# INT-PT6-merge: tech-lead report

Status: done

## Work completed
Branched int/PT-6-on-scroll from origin/experiment/scroll (8f8072b) and merged origin/task/PT-6-impl (83e8821) with --no-ff, no rewrite (merge commit f6d20e6). Only two conflicts, both the expected VERSUS_REPIN lines in tests/test_t44_qa.py and tests/test_t44c1_qa.py (HEAD 614b9b1 vs PT-6 66c3624). Resolved mechanically: kept the HEAD side in the merge commit, then a follow-up commit d00e271 re-pinned to f6d20e6 (the merge commit, whose pop/versus.py is the combined file), history comment extended (f1b3c13, 9f13b87, 2bcd1a4, 614b9b1). pop/versus.py auto-merged with no conflict. No M3 digest or outcome-hash regeneration was needed (suite green without it).

## Paths
Diff vs experiment/scroll: agents/model_player.py, agents/modes.py, agents/spike_aware.py, docs/RULE_SOURCE_MAP.md, PT-6-impl report, evaluate.py, evaluation/controllers.py, evaluation/e1_variants.py, play.py, pop/versus.py, tests/* from PT-6, plus the two re-pinned t44 tests and this report. All come from PT-6-impl except the two re-pin lines.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Merge --no-ff on int/PT-6-on-scroll, no rewrite | yes | f6d20e6 |
| 2 | pop/versus.py has PT-5 cut, PT-4 throw, PT-6 spike check | yes | `_cut`/R-V-PT5 (versus.py:145-255), `_throw`/THROW_* and `release_sword` (:396, :1079), `_spike_check` and `_guard_near_cells` R-V-PT6a/c (:798, :844) |
| 3 | baseline.py, macros.py, versus_baseline.py, agents/rl/**, TR-2 weights identical to 9b551c8 | yes | `git diff --name-only 9b551c8 HEAD` over those paths is empty. Blobs: agents/baseline.py 7b47628e, agents/macros.py 06a1a053, agents/versus_baseline.py 33cea96a, agents/rl/weights/ppo-run-1.json 38b203ce, agents/rl/weights/ppo-scroll-run-3.json 8963f03b (same at HEAD and 9b551c8) |
| 4 | tests/run_pre_pt6_history.py re-run | yes | 26 passed in 15.77s (at 254aab7 worktree) |
| 5 | Full suite once on clean committed tree | yes | below |

## Tests run
```
uv run --all-extras pytest -q -p no:cacheprovider    (committed tree at d00e271, clean; no deselects)
4050 passed, 61 skipped, 38 xfailed, 10 warnings in 740.48s (0:12:20)
```
passed 4050, skipped 61, xfailed 38, excluded 0, failed 0, errors 0. Plain `uv run pytest -q` without --all-extras fails at collection (numpy missing: environment, not the code), so extras were required.

## Findings
No findings. Warnings are pre-existing (weights-encoder UserWarning, fork DeprecationWarning).

## Known limitations
The pin f6d20e6 is the merge commit; it must stay reachable in history (do not squash or rebase this branch).

## Unresolved findings
None.

## Requested next action
Orchestrator/QA: review int/PT-6-on-scroll at d00e271 (plus this report commit).
Commit to review: d00e271 on int/PT-6-on-scroll
What changed: PT-6 spike rules and spike-aware bots combined with PT-4 throw and PT-5 gate cut; two re-pin lines.
How to check it: `git diff 9b551c8 HEAD -- agents/rl agents/baseline.py agents/macros.py agents/versus_baseline.py` (empty); the suite command above.
What I am unsure about: nothing beyond the pin-to-merge-commit dependency.
Touches the knowledge boundary or AI seat: no (merge of already-reviewed work; AI seat files unchanged)

## Student decision required
none
