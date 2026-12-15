---
handoff_id: HO-TUT-1-c1-tech-lead
task_id: TUT-1-c1 (Part B)
date: 2026-12-15 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/TUT-1-c1.md@bc8a736; docs/final/orchestration/reports/TUT-1-c1-bugfix.md@1ab30d7
source_branch: task/TUT-1
source_commit: 7e360f3
reviewed_commit: n/a
verdict: n/a
scope: Skip and Back buttons on the tutorial lesson panel (web page only)
next_action: QA Gate 1 on 7e360f3, then Evaluation Specialist
student_decision_required: no
---

# TUT-1-c1: tech-lead report (Part B)

Status: done

## Work completed
Added Back and Skip buttons to the lesson panel. They send `{"type":"tutorial","op":"back"|"skip"}`, the server ops that already existed. The page sends no step number, seat or completion. Back is greyed on lesson 1 and Skip on the recap (pure helper `SMKeys.lessonButtons`). Tests were written first and failed before the change. The server is unchanged except a stale docstring.

## Paths
web/online.html, web/online.js, web/keys.js, server/tutorial.py (docstring only), tests/test_tut1c1_buttons.py (new), tests/test_online_web.py and tests/test_t25_online_polish.py (one line each: the allow-list now includes `tutorial`; nothing else changed).

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Skip and Back buttons use existing ops | yes | test_tut1c1_buttons.py (3 test functions, 6 cases) |
| 2 | Allow-list amended, no other test change | yes | `git diff 1ab30d7..7e360f3 -- tests/test_online_web.py tests/test_t25_online_polish.py`: one line each |
| 3 | Server still rejects `complete` and client-chosen steps | yes | existing test_tut1_tutorial.py::test_a_client_cannot_complete_or_choose_a_step still passes, server code untouched |

## Tests run
```
uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider   (clean committed tree at 7e360f3)
4790 passed, 72 skipped, 49 xfailed, 13 warnings in 521.23s (0:08:41)
```
Also `node web/keys.test.js`: 9 passed. 4790 = 4784 + 6 new.

## Findings
No findings. The buttons were not exercised in a real browser (no browser run here); page behaviour is covered by source-level and node tests only.

## Known limitations
Skip/Back are not re-pressable faster than the server tick; a click during the "Done" celebration just moves a lesson (server behaviour, unchanged).

## Unresolved findings
None.

## Requested next action
Commit to review: 7e360f3 on task/TUT-1
What changed: lesson panel has Back and Skip; both only ask the server to move one lesson; ends clamp.
How to check it: run the suite; open web/online.html through the server, start the Tutorial, click Skip and Back.
What I am unsure about: no real-browser check; button look is the existing panel style.
Touches the knowledge boundary or AI seat: no

## Student decision required
none
