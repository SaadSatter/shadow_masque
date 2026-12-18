---
handoff_id: HO-TUT-1-c1-qa
task_id: TUT-1-c1
date: 2026-12-15 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/tasks/TUT-1-c1.md@bc8a736; docs/final/orchestration/reports/TUT-1-c1-bugfix.md@1ab30d7 (work 6d6c426); docs/final/orchestration/reports/TUT-1-c1-tech-lead.md@010aaa3 (work 7e360f3)
reviewed_commit: 010aaa3 (origin/task/TUT-1)
verdict: ACCEPT
---

# TUT-1-c1 QA Gate 1 (Parts A and B)

Verdict: **ACCEPT**. No findings.

## Tests
- Full suite on a clean detached worktree at 010aaa3 (`uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider`): **4790 passed, 72 skipped, 49 xfailed, 13 warnings in 520.85s (0:08:40)**.
- My earlier `tests/test_tut1_qa.py` (c735322), re-run against 010aaa3 together with `test_tut1c1_buttons.py` and `test_tut1_tutorial.py` and my new file: all pass (53 passed with the new file's 2). `node web/keys.test.js`: 9 passed.
- New: `tests/test_tut1c1_qa.py` (2 tests, passing).

## Checks asked for
| Check | Met | Evidence |
| --- | --- | --- |
| `seat_view.task` practice wording, no `minutes_left` | yes | 6d6c426 sets `PRACTICE_TASK` and pops `minutes_left` in `_seat_payload`; confirmed on the wire in my websocket test (`"Practice" in task`, `minutes_left` absent) |
| Skip/Back send only `{type: tutorial, op}` | yes | `online.js` has exactly two sends, `send({ type: "tutorial", op: "back" })` and `... "skip"`; my regex test asserts that list and nothing else. No step, seat or completion field |
| Server still rejects `complete` and client-chosen steps | yes | Over a real socket: `op: complete`, `op: goto`, `op: 7`, `{"type":"tutorial","step":5}`, `op: skip` with `seat: "B"` and with `step: 9` never jumped; position stayed within one lesson of the previous. Server logic in `receive`/`_go` is unchanged since 6d6c426 apart from a docstring |
| Pinned tests: only the allow-list line changed | yes | `git diff d9347c5 010aaa3 -- tests/test_online_web.py tests/test_t25_online_polish.py`: one line each, `{"join","keys","rematch"}` becomes `{"join","keys","rematch","tutorial"}`. Nothing else |
| No new leak | yes | Earlier hidden-information probe (`test_no_hidden_information_in_any_message`) still passes on 010aaa3; the practice `task` string is a fixed constant; `lesson_view` unchanged; the new button helper only reads `phase` and `index` |
| Scope | yes | Changed paths (`git diff --name-only d9347c5 010aaa3`) are server/tutorial*, web/, the named tests, the TUT-1 docs and reports; no `pop/` change |

## Real-protocol drive (no browser)
`tests/test_tut1c1_qa.py::test_skip_and_back_over_a_real_websocket_and_rejections` starts the real `OnlineServer` on a real localhost socket, connects with the `websockets` client, sends `{"type":"join","create":true,"mode":"tutorial"}`, then: skip, skip (lesson 3), back (2), the rejection messages above, back x12 (clamps at 1), skip x(lessons+5) (clamps at the recap). All as expected. The server clock is stepped by the test (as the repo's other server tests do), not wall time.

**I did not use a browser.** The button DOM wiring (`tut-back`, `tut-skip` ids exist in online.html, click handlers, greyed state) is checked by source-level tests and the node helper test only. A real click in a browser is still unverified, as the Tech Lead also said.

## Notes (not defects)
- Held-out tests need a clean tree (decision #64); I ran the full suite in a separate clean worktree for that reason.
- Back is greyed on lesson 1 and Skip on the recap, which matches the server clamp.

## Requested next action
Evaluation Specialist gate, then orchestrator Gate 3. Optionally Saad clicks Skip/Back once in a browser.
