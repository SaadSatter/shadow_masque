---
handoff_id: HO-INT-89-qa
task_id: INT-89-qa
date: 2026-12-07 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
consumed: docs/final/orchestration/reports/PT-9-qa2.md@3dc27d1 ; docs/final/orchestration/reports/PT-DK-qa5.md@420b70d ; tasks/INT-89-qa.md@3bb3c0b
source_branch: gate/INT-89-qa
source_commit: head of gate/INT-89-qa (this report's commit)
reviewed_commit: 9b551c86cb6e8c0ff8c57ce8ce6a5beffb9495c2
verdict: ACCEPT WITH NOTES
scope: combined PT-8 + PT-9 page (panel, in-page hint, dive kick, layout)
next_action: orchestrator routes F1 (stale PT-9 test) to bug-fix before merge; decide on full-suite and #263 re-check at lower load
student_decision_required: no
---

# INT-89-qa: qa report

Status: done, with the full suite and the #263 re-check NOT completed (machine load 140 to 250).

Note: the prompt names 9b551c8 as the experiment/scroll head; the local `experiment/scroll` ref is c604be6 (an INT-I line) and 9b551c8 is not its ancestor. I reviewed 9b551c8 as instructed.

## Paths
- `tests/test_int89_qa.py` (new, 9 tests with parametrisation)
- `tests/test_pt9_qa_probes.py`: removed my own `test_panel_tells_the_player_to_release_the_jump_keys` strict xfail (see F2)
- Scratch only: Playwright probe and screenshots in the QA scratchpad (not committed)

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Remove PT9-QA-2 strict xfail | met, with a wrinkle | The marker (named PT9-QA-1 in the file) was still XFAIL, not XPASS: its assertion, "the panel says release", is false and now should be. PT-DK made releasing Up unnecessary (`web/bridge.py:87 air_attack`). I deleted the test rather than flipping it and added `test_no_wording_asks_the_player_to_release_the_jump_keys` (passes). |
| 2 | Panel hint wording vs in-game hint | met | `web/keys.js:115,117` (in-page hint) and `keys.js:241` (panel) give the same sentence, "During a flip, press F/. to dive kick."; the panel adds "Vertical hops do not support dive kicks." Browser: the sentence appears 3 times on the single-seat page, 4 on two-seat. Test `test_hint_and_panel_use_the_same_dive_kick_sentence`. The desktop window has no text hint. |
| 3 | Held-key dive kick through bridge / online / desktop | met | New tests: WebGame with W, W+S, arrows held; online Match both key sets; desktop `play.py` loop via scripted keys; hop never kicks. All pass. The consumed qa/qa2/qa3/qa4/qa5/hop files also pass (129 passed). I did not drive a flip by keyboard in the browser; the page runs the same `web/bridge.py` code. |
| 4 | Panel layout at 1920/1440/900/480 | met | Chrome via Playwright, viewport h 1000, 12 runs (baseline, human 2-seat, online.html), 0 page errors. Table inside the panel, no horizontal overflow, no canvas/panel overlap in all 12. Single seat: 1056x600 at 1920/1440 with the panel beside (hl 1096 >= canvas right 1072), 868x493 at 900, 448x255 at 480, panel below. Two seat: 1888x533, 1408x398, 868x245, 448x127, panel below. Online lobby the same as single seat. Matches PT-9-qa2. |
| 5 | Full suite with extras; #263 re-check | NOT met | See Tests. |
| 6 | PR with the marker change, not merged | not done | I may not push, and no PR tool is available here. The branch is ready for the orchestrator to push. |

## Tests run
```
uv run --all-extras pytest -q tests/test_int89_qa.py tests/test_pt9_qa_probes.py tests/test_pt9_help_panel.py tests/test_pt9_qa2_css.py tests/test_pt_dk_qa*.py tests/test_pt_dk_fix.py
1 failed, 129 passed, 1 xfailed in 119.47s      (load about 160)

uv run --all-extras pytest -q -k "web or online or page or build or pt9 or pt_dk or int89 or help or keys or bridge or match"
2 failed, 689 passed, 10 skipped, 3269 deselected, 1 xfailed in 1116.36s (0:18:36)   (load 250 at the end)
```
Full suite: started (3970 collected) and killed after about 80 tests in about 15 minutes at load 138 to 160 (above the ~20 limit); it would take hours. Not claimed. The #263 smoke test (`test_rl_train.py::test_smoke_training_runs_logs_exports_and_loads_back`) was not run; the load never dropped. The one remaining xfail is the old DK-2 (hops should kick), by design.

## Findings
Reproduced:
- **F1 [major for merge, test-only] `tests/test_pt9_help_panel.py:96`**: `test_dive_kick_wording_and_air_conversion` asserts the bridge source contains `'act == "LUNGE" and "KICK" in legal'`. PT-DK-fix5 replaced that line with the `air_attack` helper (`web/bridge.py:87`), so the test fails on 9b551c8. Behaviour is correct; the assertion is stale, and the combination of PT-9 and PT-DK-qa5 is red. Reproduce: `uv run --all-extras pytest -q tests/test_pt9_help_panel.py::test_dive_kick_wording_and_air_conversion`. Expected pass, actual AssertionError. Fix: assert `air_attack` is called at the input sites (the PT-DK ast test already does) or drop the source-string line. It is an existing test, so I did not edit it. Severity is major only because the merged suite is red; no gameplay defect. I did not issue a REJECT defect handoff because no product defect exists; the orchestrator can route F1 to bug-fix.
- **F3 [unconfirmed, likely load] `tests/test_server_match.py:381`** `test_a_slow_ai_rival_never_stalls_the_tick_loop_and_is_labelled` failed at load 150 to 250. A timing test; not re-run at low load. Same class as the PT-9 Gate 3 timing failure (#263).

Notes:
- F2: the marker named PT9-QA-2 in the brief is PT9-QA-1 in the code, and it could not be "removed to XPASS" because the premise changed (see criterion 1).
- F4 (cosmetic, carried from PT-9-qa2): the two-seat canvas scales to a non-integer 2.667x at 1920; the stale `web/index.html` "never shrinks" comment (PT-9-qa2 F3) was not re-checked.
- Port 8317 server stopped; ports 8000/8765/8431/8452 untouched.

## Not checked
Full suite; the #263 re-check; live browser keyboard dive kick (Python bridge covers the same code); Firefox/Safari; touch; a real two-browser online match; heights other than 1000; CI files.

## Requested next action
Orchestrator: route F1 to bug-fix; when load is below about 20, run the full suite and the #263 smoke test once, and `test_server_match.py:381`. Then push `gate/INT-89-qa` and open the PR (I could not).

## Student decision required
no
