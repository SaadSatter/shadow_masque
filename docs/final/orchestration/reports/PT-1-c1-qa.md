---
handoff_id: HO-PT-1-c1-qa
task_id: PT-1-c1
from: qa
to: orchestrator
consumed: docs/final/orchestration/reports/PT-1-c1-bug-fix.md@2e4d6b4
reviewed_commit: 2e4d6b45cf3c091e36af270dac8b6a25c27f437a
source_commit: this branch head (gate/PT-1-c1-qa; report only, no new tests)
verdict: ACCEPT
---
# PT-1-c1: QA report (Gate 1)

## Acceptance criteria to evidence
| Criterion | Met | Evidence |
| --- | --- | --- |
| main.js changes limited to alpha(), two-arg setFillStyle, colour() slice(1,7) | met | `git diff 909645e..2e4d6b4 -- web/main.js`: 9 lines, exactly those three hunks. |
| slice(1,7) justified; other colour() callers do not regress | met | Needed because `slice(1)` on `#rrggbbaa` gives a 32-bit value. Other callers (main.js:175 tint, :187 stroke) get `hexc()` output from render/draw_list.py; 6-digit input is unchanged (`#ff8040` -> 0xff8040, `#FFFFFF` -> 0xffffff), and 8-digit input now yields the RGB part instead of a wrong value. Node check on both files below. |
| test_online_web.py changed only at the #237 fragment | met | Diff is one line (110), the fragment text. |
| New test sound | met | tests/test_pt1_c1_main_alpha.py compares main.js and draw.js helper source, requires the two-arg call in main.js, and runs the helpers in node. It would fail on the base main.js (helpers differ, no alpha). |
| No other existing test edited | met | Changed files: report, test_online_web.py, new test, web/main.js. |
| Hosted page band at 0.45, solid unchanged (node) | met | main.js: `#00000073` -> colour 0, alpha 0.451; `#000000` -> 0, 1.000; `#ff8040ff` -> 0xff8040, 1.000. Identical output from draw.js. |
| Targeted tests | met | test_pt1_c1_main_alpha, test_online_web, test_qa_pt1_fix, test_gate_t14_qa_main_contract: `43 passed in 1.62s` (load 2.95). |

## Findings
None.

## Not checked
Full suite (brief says targeted only; Bug Fix reported 3527 passed, 34 skipped, 9 xfailed, not re-run by me). No browser/Playwright render of the hosted page.
