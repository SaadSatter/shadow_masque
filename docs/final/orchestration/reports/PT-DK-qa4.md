---
handoff_id: HO-PT-DK-qa4
task_id: PT-DK-qa4
from: qa
to: orchestrator
consumed: docs/final/orchestration/reports/PT-DK-fix4.md@c2fa34a
reviewed_commit: c2fa34a
source_commit: see gate/PT-DK-qa4 head
verdict: ACCEPT WITH NOTES
status: done
---

# PT-DK-qa4

Branch `gate/PT-DK-qa4` from c2fa34a. Tree clean and committed before the full run.

## Acceptance criteria to evidence

| Criterion | Met | Evidence |
| --- | --- | --- |
| DK-5: refusal log mirrors latch-suppressed attacks | met | `server/match.py` `_note_refused` now calls `self._rec.refused(seat, act)` before the `continue` when `act` is set, matching `WebGame.tick`, which drops the input. `tests/test_t20_qa_refused_mirror.py` passes. |
| DK-6: visible helper call kept in play.py (#256) | NOT met literally; behaviour met | See judgement below. |
| #255 items re-checked | met | `test_pt_dk_qa.py`, `qa2`, `qa3`, `test_pt_dk_fix.py` all pass (73 passed, 2 xfailed in the targeted run). |
| QA test files match b274ca2 | met | `git diff b274ca2 c2fa34a` on the three QA test files is empty. |
| Scope | met | Changed since 4ec8484: `play.py` (one comment), `server/match.py` (two lines), the three QA test copies, the fix4 report. No existing test edited. |
| Full suite with extras | met | `uv run --all-extras pytest -q`: `3863 passed, 34 skipped, 13 xfailed, 10 warnings in 549.30s`. Load average 3.2. The 13th xfail is my DK-6 test below; the other 12 match fix4's count. |

## DK-6 judgement

The behaviour is right. `play.py:335` calls `kick_latch.apply(seat, act, legal, held)`, and `KickLatch.apply` (`web/bridge.py:112`) calls `air_attack`. So desktop input does reach the helper.

The approved repair was not delivered. #256 approved keeping a visible `air_attack(...)` call in `play.py`. fix4 added only a comment containing the text `air_attack(`. `test_three_input_sites_use_the_helper` checks `"air_attack(" in Path(...).read_text()`, so a comment satisfies it. The test passes without the call it was written to find. I judge this a test satisfied without the thing it checks. It is a minor finding: nothing is wrong at runtime, and the test is weak. It is not a defect in play behaviour.

Evidence: `tests/test_pt_dk_qa4.py::test_play_py_has_a_real_air_attack_call` parses `play.py` with `ast` and looks for an executable `air_attack` call. It is `xfail(strict=True, reason="DK-6 ...")`, and it xfails as expected. The companion test `test_play_py_routes_through_kicklatch_apply` passes and shows the real path.

## Findings

- DK-6 (minor, reproduced): `play.py:335` — comment names `air_attack(` but no call exists — run `uv run pytest tests/test_pt_dk_qa4.py` — expected an executable call per #256, got a comment. Orchestrator options: (a) accept `KickLatch.apply` as the visible call and amend #256, or (b) have the Bug Fix Agent add a real call, or strengthen `test_three_input_sites_use_the_helper` to use `ast`. Bug Fix cannot edit that existing test without approval.

No blockers or majors. DK-5 is closed.

## Not checked

No manual desktop or browser play-through; no Playwright smoke. This repair touched an input mapping and a log line, covered by unit tests.
