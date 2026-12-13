---
handoff_id: HO-INT-P2-tech-lead
task_id: INT-P2
date: 2026-12-08 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/INT-P2.md@783d886
source_branch: int/P2-on-scroll
source_commit: 966e8ba
reviewed_commit: n/a
verdict: n/a
scope: merge gate/PT-7-p2-qa2 (c86474b) into experiment/scroll (a7f34ff), no rewrite
next_action: orchestrator decides on the two stale base-diff tests (see Findings)
student_decision_required: no
---

# INT-P2: tech-lead report

Status: partial (merge done and pushed; 2 failed in the full suite, both stale base-diff tests, not touched)

## Work completed
Branch int/P2-on-scroll from origin/experiment/scroll a7f34ff; `git merge --no-ff origin/gate/PT-7-p2-qa2` gave merge commit 5b7b54b. Three conflicts, all mechanical:
- docs/RULE_SOURCE_MAP.md: kept HEAD's amended R-V-PT7d (pickup, #277) and added the gate branch's R-V-PT7e, R-V-PT7f, R-V-PT7g.
- tests/test_t44_qa.py, tests/test_t44c1_qa.py: VERSUS_REPIN conflict (e38c39c vs 2d1eed5). Merged pop/versus.py matches neither, so the merge commit was made first, then 966e8ba re-pinned to 5b7b54b (history comment kept).
No M3 golden or outcome hash needed regenerating (M3 tests pass unchanged).

## Paths
docs/RULE_SOURCE_MAP.md, tests/test_t44_qa.py, tests/test_t44c1_qa.py, plus the merged gate-branch files; this report.

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Guard combat, pickup-breaks-disguise, PT-7 p1, PT-6, PT-5, PT-4 present | yes | tests/test_pt7_p2_guard_hearts.py, pop/versus.py `_pickup` clears `disguised` (R-V21), test_pt7_p1_*, test_pt6_*, test_qa_pt5_*, test_pt4_* all present and passing |
| 2 | Locked files and agents/rl/** identical to 9b551c8 | yes | `git diff --stat 9b551c8 HEAD` over agents/rl and the eight locked files is empty (pop/versus.py is not in that set; it is the repinned file) |
| 3 | Full suite, 0 failed expected | NO | 2 failed, see Findings |

## Tests run
```
uv run --all-extras pytest -q   (clean tree, HEAD 966e8ba)
2 failed, 4252 passed, 71 skipped, 49 xfailed, 10 warnings in 897.05s (0:14:57)
```
Counts: failed 2, passed 4252, skipped 71, xfailed 49.

## Findings
Both reproduced; both are "diff since base 09ba565" tests that were true on the gate branch and cannot hold on the combined history:
- [minor] tests/test_pt7_p2_qa2.py:93 test_the_only_existing_test_changed_since_09ba565_is_the_spk5_token: `git diff 09ba565 HEAD -- tests` now also lists test_pt7_pickup_qa, test_t44_qa, test_t44c1_qa, test_pt7_p1_disguised_drawn, test_pt7_p1_qa2, test_gate_t14_qa_bridge (scroll-side PT-7-pickup and INT-76-fix edits, plus my repin).
- [minor] tests/test_spk4_bot.py:75 test_nothing_older_imports_the_new_bot_and_rl_and_pop_are_untouched: `git diff --name-only 09ba565 HEAD -- ... pop` now lists pop/versus.py (the PT-7-pickup engine change on scroll).
Fixing them means editing existing tests (re-basing BASE/PRIOR), which the brief does not permit, so I stopped there. Same shape as INT-76-fix; needs an orchestrator decision.

## Known limitations
Not rewritten: history is merge-only. No push-time CI seen.

## Unresolved findings
The two above.

## Requested next action
Orchestrator: authorise a re-base of the two tests (BASE/PRIOR to the merge-parent a7f34ff or similar, or an allowlist add) as a follow-up task, then QA.

## Student decision required
none
