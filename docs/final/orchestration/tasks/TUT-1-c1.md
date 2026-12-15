# TUT-1-c1: Skip/Back buttons and tutorial seat_view wording

Branch: task/TUT-1 (Saad, 2026-12-15: all course development stays on this branch; he merges later).
Gates: QA, Evaluation Specialist, orchestrator.

Saad's decisions (2026-12-15, in the orchestrator session, quoted):
"1. Yes skip and back buttons are allowed. 2. No need for climb specifically.
3. Have the Bug fix agent fix it up."

Part A (Bug Fix): defect from reports/TUT-1-eval.md@ad6f628, finding 1 (also QA minor 1, reports/TUT-1-qa.md@c735322).
In a tutorial room, `seat_view.task` carries the duel sentence and `minutes_left` is present.
Expected: practice wording in `task`, and no duel clock (`minutes_left` absent or neutral). Fix it in
`TutorialGame._seat_payload` (server/tutorial.py). Add a regression test first.

Part B (Tech Lead): add Skip and Back buttons to the tutorial lesson panel, using the server ops that
already exist. Saad approves amending the `join`/`keys`/`rematch` allow-list in tests/test_online_web.py
and tests/test_t25_online_polish.py to also allow a `tutorial` message type. Make no other change to
those tests. The server must still reject a client that sends `complete` or picks a step.

No climb lesson.
