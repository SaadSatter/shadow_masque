---
handoff_id: HO-TUT-1-tech-lead
task_id: TUT-1
date: 2026-12-15 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/TUT-1.md@11a1b52
source_branch: task/TUT-1
source_commit: ece217b10f8face5fe61baebbe5e919256072476
reviewed_commit: n/a
verdict: n/a
scope: web tutorial, a solo guided practice room on the online server (menu button, Controls link, one step per CONTROLS row, rules recap)
next_action: QA Gate 1 on ece217b, then Evaluation Specialist Gate 2 (new room mode a seat plays in)
student_decision_required: yes (two items, see the last section)
---

# TUT-1: tech-lead report

Status: partial (everything in the brief is built and tested except per-step Skip and Back buttons on the page, which need a pinned test amended; see Known limitations)

## Work completed
Built a fourth room mode, `tutorial`, on the online server: a private solo room on the same engine (`engine.step`, `Match._tick`, `WebGame.tick`, `web/bridge.py` KEY_MAP and `seat_input`). The page has a **Tutorial** button on the main menu and a "Try the tutorial" button inside the Controls panel. Seventeen lesson steps, one per `CONTROLS` row (taught in a dependency order: flip before dive kick, draw before lunge), then a rules recap built from the `RULES` table. Each step starts from a stage built fresh (sword drawn or none, a dropped sword, a downed guard). Completion is detected on the server from the engine's `started_move("A")` and the seat's own `observe("A")`; the client only presses keys. Tests were committed first (6ac6f9e, failing), then the code.

## Paths
- New: `server/tutorial.py` (STEPS, detectors, `TutorialMatch`, `TutorialGame`), `server/tutorial_room.py` (our own two-hall layout, stages, `TutorialEpisode`), `tests/test_tut1_tutorial.py`.
- Changed: `server/modes.py` (`TUTORIAL`, `ROOM_MODE_IDS`, `make_match`), `server/app.py` (accepts `tutorial`; a solo room never expires waiting), `server/match.py` (`solo = False` class flag), `web/keys.js` (`lessonPrompt`, `recapHtml`, `lobbyView("tutorial")`), `web/online.html`, `web/online.js`, `docs/RULE_SOURCE_MAP.md` (row R-T01, label `design`), `docs/final/ONLINE_PLAY.md` (a "The tutorial" section).
- Not touched: `pop/**` (see Findings, the frozen TR-3 protocol pins it), `play.py`, `web/index.html`, `web/main.js`, `agents/**`, existing tests, `pyproject.toml`, `uv.lock`, `README.md`, `agents/modes.py` (the three menu modes stay three).
- Locators: `server/tutorial.py:STEPS`, `TutorialMatch._after_tick` (detection), `TutorialMatch.receive` (the only client ops), `TutorialMatch.lesson_view` (the only lesson data sent), `TutorialGame._seat_payload` (no opponent hearts, no clock), `server/tutorial_room.py:ROOMS`, `Stage`, `TutorialEpisode`; `web/keys.js:lessonPrompt`; `web/online.js:renderTutorial`, `startTutorial`.

## Acceptance criteria → evidence
| # | Criterion (from the brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Web only, no play.py change | yes | `play.py`, `web/index.html`, `web/main.js` untouched; `test_the_hosted_static_page_and_play_py_are_untouched_by_the_tutorial` |
| 2 | Guided solo practice room, advance only when the move is performed | yes | `test_each_step_is_completed_by_the_keys_of_its_controls_row` (17 steps x both key sets x mirror), `test_a_step_is_not_completed_by_doing_nothing`, `..._by_a_different_control` |
| 3 | Every `CONTROLS` row has a step, read from the table | yes | `test_every_controls_row_has_exactly_one_lesson_step` (parses keys.js; a new row without a step fails), `test_the_steps_are_read_from_the_same_table_the_help_panel_uses`, `test_lesson_prompts_come_from_controls_and_show_both_key_sets`. Keys on the page come from `lessonPrompt`, not hard-coded twice. |
| 4 | Short rules recap (hearts, suspicion, how to win) | yes | `recapHtml` reuses the `hearts` and `disguise` RULES text (suspicion is in the disguise text) plus one win line; `test_recap_text_is_built_from_the_rules_table` |
| 5 | Tutorial button on the main menu and a link in the Controls panel | yes | `online.html` ids `tutorial-button`, `controls-tutorial`; `test_the_page_has_a_tutorial_button_and_a_controls_panel_link`; not exercised in a real browser (see Known limitations) |
| 6 | Optional and skippable | partly | The button is optional and "Exit tutorial" leaves at any step. Per-step Skip/Back are implemented on the server and tested, but not wired to the page (see Known limitations) |
| 7 | Same engine, same `step`, same KEY_MAP, no tutorial physics | yes | `TutorialMatch` extends `Match`; moves come from `WebGame.tick`; the tests drive real keys through `Match.receive` and `advance` |
| 8 | Server owns the only GameState; completion detected server-side | yes | `TutorialMatch._after_tick`; `test_a_client_cannot_complete_or_choose_a_step` (9 hostile messages) |
| 9 | Client gets only its own seat's observation | yes | `test_state_messages_carry_only_the_seat_payload_and_a_fixed_lesson_view`, `test_no_rival_is_shown_or_sent`, `test_lesson_text_is_fixed_and_never_built_from_game_state` |
| 10 | Our own layout; rule-relevant additions get a `design` row, failing test first | yes | `ROOMS` (no spikes, gates, loose tiles, no S or k tiles); R-T01; tests committed first at 6ac6f9e |
| 11 | No rule, tuning or balance change | yes | `pop/` untouched; the 5-minute duel limit (`DUEL_FRAMES == 3600`) asserted unchanged; the practice episode has its own length constant |
| 12 | Existing test assertions, README, pyproject, uv.lock untouched | yes | `git diff --name-only d9347c5..HEAD` lists only the paths above |

## Tests run
```
uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider      (CI's extras; plain `uv run pytest -q` cannot import numpy, a base-branch fact)
4783 passed, 72 skipped, 49 xfailed, 13 warnings in 512.20s (0:08:32)
```
New file alone: `tests/test_tut1_tutorial.py` 37 passed. Run on a clean tree: `tests/test_qa_T08_probes.py` needs a clean tree and fails on a dirty one (a base-branch property). Node was installed, so the node-backed tests ran.

## Findings
- [major, resolved] `pop/` is frozen by the TR-3 evaluation protocol. My first commit added `pop/tutorial.py` and `tests/test_TR3_WIRE.py::test_the_engine_in_the_protocol_is_the_last_commit_that_changed_pop` plus `tests/test_TR3_FINAL.py` (manifest of the tree) failed. I moved the room to `server/tutorial_room.py` and rewrote my own unpushed history, so `git log -1 -- pop` is still 888172a. Anyone adding to `pop/` later will hit the same two tests.
- [major, open, needs Saad] Two existing tests allow the page exactly three message types: `tests/test_online_web.py::test_the_page_sends_only_keys_a_join_and_a_rematch_request` and `tests/test_t25_online_polish.py::test_the_page_still_sends_only_join_keys_and_rematch` (`types == {"join", "keys", "rematch"}`), and `test_the_page_cannot_choose_or_learn_the_rival_kind` bars `location.search` (E1). Per-step Skip and Back buttons would add a fourth type (`{"type":"tutorial","op":"skip"|"back"}`), so I did not wire them and did not edit those tests. I also replaced the `?tutorial=1` query trick (the Controls link while inside a match) with a sessionStorage flag, so the page still reads no query option. I did not evade the regex by building the message another way.
- Not reproduced, unverified: the page was not run in a browser (Phaser comes from a CDN and there is no headless browser step in this task). JS was checked with `node --check`, every `getElementById` id exists in the HTML, and the pure helpers are tested under node. QA should open it once.

## Known limitations
- No per-step Skip or Back on the page (above). The server side exists, is tested (`test_skip_and_back_are_the_only_ways_to_change_step_without_playing`), and is the exact hook to wire once the two tests are amended. The only way out of a lesson is Exit tutorial, then Tutorial again starts from step 1. A player who cannot perform a move (for example a keyboard without a key) is stuck on that lesson.
- No "climb a ledge" lesson: CONTROLS has no climb row (the hop row's note says it also climbs a ledge), and the brief says one step per row. A climb lesson would need a new row or an extra non-row step; I did not choose.
- Dive kick and "Pick up" are the two hardest steps to discover; their tips say what to do but the page has no visual cue.
- A step completes when the move starts, not when it ends; there is an 18-tick (1.5 s) "Done" pause, then the next stage is built with keys released, so a key still held must be pressed again. The player is moved to a fresh stage between steps (a deliberate teleport).
- Both seats' key sets work (decision #55 path), and the lesson shows both sets. The Controls panel link asks for confirmation when a match is running and reloads into the tutorial.
- The practice room shows the engine's second rival nowhere: it sits in an unlinked room 9, never in a view window. HUD shows hearts and sword only (no clock, no opponent hearts).
- Trace and telemetry are dropped for tutorial rooms; a room still uses one of the 50 room slots and the 15 s disconnect grace applies (a forfeit just ends the room).

## Unresolved findings
The two items under Findings marked open, for Saad.

## Requested next action
Commit to review: ece217b10f8face5fe61baebbe5e919256072476 on task/TUT-1
What changed: a solo `tutorial` room mode on the online server (17 CONTROLS-driven lessons plus a recap, completed server-side), a Tutorial menu button and a Controls-panel link, our own practice-room layout in `server/`, docs row R-T01.
How to check it: `uv run --extra train --extra online --extra play pytest -q` on a clean tree; `uv run pytest tests/test_tut1_tutorial.py -q --extra online`. By hand: `uv run --extra online python -m server --lan --rival baseline` (needs the shipped weights), open the page, click Tutorial; do each move; then hold keys for a lesson you have not done and confirm nothing advances; open Controls, click "Try the tutorial" mid-match; Exit tutorial returns to the menu.
What I am unsure about: how the stage teleport between lessons feels; whether the two-storey hall looks right with the dungeon art (not eyeballed); the lesson tips' wording (fixed strings in `STEPS`); whether a 1.5 s Done pause is right; leaving a player stuck without Skip.
Touches the knowledge boundary or AI seat: yes (a new room mode a seat plays in and a new message to the client; no AI seat, no hidden-information change). Gate 2 applies.

## Student decision required
1. May the two pinned page-message tests (`tests/test_online_web.py`, `tests/test_t25_online_polish.py`) be amended to allow a fourth page message type `tutorial` (ops `skip` and `back`, the server ignores anything else), so the page can offer per-step Skip and Back? Until then the tutorial ships with Exit only.
2. Should the tutorial teach climbing a ledge as its own step? The brief's coverage list names "climb", but CONTROLS has no climb row, so I added none.
