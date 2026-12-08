---
task: INT-76
role: qa
to: orchestrator
status: done
consumed: docs/final/orchestration/reports/INT-76-fix-bug-fix.md@19e85ed
reviewed_commit: 19e85ed5b92f5567a51084ee7376129426addd47
verdict: ACCEPT
---
# INT-76-qa report (Gate 1)

Verdict: **ACCEPT** (no findings). No new tests added; checks were git-level plus one probe.

## Result lines
Full suite, `uv run --all-extras pytest -q`, clean tree at 19e85ed, run once:
`4159 passed, 67 skipped, 41 xfailed, 10 warnings in 732.99s (0:12:12)`.
Counts separated: failed 0; passed 4159; skipped 67; xfailed 41.
Named tests alone (test_pt7_p1_qa2, test_pt7_p1_disguised_drawn, test_eval_pt7_p1_eval): 18 passed.

## Acceptance criteria -> evidence
| Criterion | Met | Evidence |
| --- | --- | --- |
| Only tests/test_pt7_p1_qa2.py changed beyond the clean merge | met | `git diff --name-only ead2959 19e85ed` = that test + the bug-fix report only (d3c699c touches only the test). |
| Assertion 1 follows #277, not weakened | met | Diff d3c699c: `("drawn", True)` -> `("drawn", False)` and `obs["disguised"] is True` -> `is False`; `obs["armed"] is True` and `a.sword == "drawn"` kept. It is a flip to the specified value, not a removal. pop/versus.py `_pickup` sets `self.disguised = False` (#277). Test name kept (now misleading, "stays_disguised"; cosmetic). |
| Assertion 2 compares 3c6ebcd..dab7c21, same path list, empty check | met | Diff shows only `HEAD` -> `dab7c21`; path list and empty-output assert unchanged. `git diff --name-only 3c6ebcd dab7c21 -- <paths>` is empty. |
| Assertion 2 still fails if r2 touched an engine file (probe) | met | Probe: detached at dab7c21, appended a line to pop/versus.py, committed (5f26f9d, discarded, never on the branch); the same diff command against it printed `pop/versus.py` (non-empty, so the assert would fail). Real `3c6ebcd..HEAD` also prints pop/versus.py, which is why HEAD was wrong. |
| Merge ead2959 conflict-free, adds only #76 + #77 + experiment/scroll | met | `git merge-tree --write-tree 57498b5 8babd41` returns a tree with no conflicts. Parent1 diff (what scroll adds): 3 PT-7 p1 reports/results docs, evaluation/pt7_p1_{eval,loops,probe}.py, tests/test_eval_pt7_p1_eval.py, tests/test_pt7_p1_qa2.py. Parent2 diff (what T14 side adds): RULE_SOURCE_MAP, pop/versus.py, T14/PT-7 pickup reports and tests. No other files. |
| PT-7 p1, pickup, T14 behaviours present | met | pop/versus.py `_pickup` (R-V09, #277); tests test_pt7_p1_*, test_gate_t14_qa_bridge, test_t44*; all in the full green run. |
| Full suite once, clean tree, counts separated | met | above. Bug-fix's own count (4159/67/41, 0 failed) matches. |

## Findings
None. Cosmetic: test_pt7_p1_qa2 function name `..._and_stays_disguised` now contradicts its assertion (documented in a comment; renaming would be an edit to an existing test).

## Not checked
Gate 2 (eval) behaviours beyond what the suite covers; CI workflow files unchanged by this diff. Another agent's suite ran concurrently on the machine for part of my run (timing only).
