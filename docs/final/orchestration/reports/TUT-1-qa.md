---
handoff_id: HO-TUT-1-qa
task_id: TUT-1
date: 2026-12-15 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/TUT-1-tech-lead.md@4748777 (brief docs/final/orchestration/tasks/TUT-1.md@11a1b52)
source_branch: gate/TUT-1-qa
reviewed_commit: ece217b10f8face5fe61baebbe5e919256072476
verdict: ACCEPT WITH NOTES
---

# TUT-1: QA report (Gate 1)

Verdict: **ACCEPT WITH NOTES**. No blocker or major finding. Two items are Saad's (no Skip/Back, no climb lesson), as you said; I did not count them.

## Run
Clean worktree, `git rev-parse HEAD` = ece217b. Scope: `git diff --name-only d9347c5..ece217b` lists only server/{app,match,modes,tutorial,tutorial_room}.py, web/{keys.js,online.html,online.js}, tests/test_tut1_tutorial.py, docs/RULE_SOURCE_MAP.md, docs/final/ONLINE_PLAY.md. No `pop/`, `play.py`, `agents/`, `.github/`, existing test, pyproject or uv.lock change.

```
uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider
4783 passed, 72 skipped, 49 xfailed, 13 warnings in 521.71s (0:08:41)
```
Same counts as the Tech Lead's. My added file `tests/test_tut1_qa.py` (run afterwards): `7 passed in 10.68s`.

## Your five points
| Point | Result | Evidence |
| --- | --- | --- |
| Steps completed server-side only | met | `TutorialMatch._after_tick` reads `episode.started_move("A")` and `observe("A")`. The only client message the match accepts besides keys/rematch is `type: tutorial` with ops `skip`/`back` (page never sends it). Reproduced: `test_client_cannot_complete_choose_or_read_a_step` (10 hostile messages incl. `op: complete`, `step`, `completed`, seat B, a fake `state`) leaves index 1, `completed == []`. Live server over a real websocket: pressing `right` completed lesson 1 (index went 1 done, then 2); sending `{"type":"tutorial","op":"complete"}` did nothing. `test_idle_time_never_completes_a_step_and_run_does`: 600 idle ticks complete nothing. Note: a client that speaks the protocol by hand can still `skip`/`back` (that is the designed, pinned-off hook), which is progress choice, not completion. |
| No hidden info to the client | met | Live and in-process messages carry only `type, seat, seat_view, draw, hud, outcome, tutorial` (plus the usual `hello`/`status`). `tutorial` is exactly `{phase,index,total,row,tip,done}`. Scanned 2500 ticks of random keys (`test_no_hidden_information_in_any_message`): no seed, token, rng, owner/trap_owner, guards, opponent hp, trace/fallback key anywhere; no seat-B figure; no "Far room"; no numeric room ids; hud has no opponent. Idle rival sits in unlinked room 9. `hello` carries the room code and `rival: null`, as in every room. Same seed and same keys give identical messages (determinism test). |
| Every CONTROLS row has a step | met | keys.js CONTROLS has 17 rows (read with node); `STEPS` has 17 with unique `row` names equal to those names. Tech Lead's `test_every_controls_row_has_exactly_one_lesson_step` parses the source (does not skip without node). |
| Tutorial rooms never recorded | met | `TutorialMatch.__init__` forces `on_finish` and `telemetry` to None even when the factory passes them (I passed both: `m._on_finish is None`, `m.telemetry is None`). `test_tutorial_room_is_never_recorded`: 3000 random ticks plus a disconnect and forfeit, no callback. Live: server started with `--trace-dir` and `--telemetry-dir` (and no `--playtest`); after a room, a client disconnect and 20 s (past the 15 s grace), neither directory exists; no errors in the server log. I did not run it with `--playtest`; the code path (telemetry forced to None, `_tele` no-ops) says it would not record. |
| No rule or tuning number changed | met | `pop/` untouched. New numbers are tutorial-only: `CELEBRATE_TICKS = 18`, `TUTORIAL_FRAMES` (30 min, the practice episode's own limit; duel limit untouched). Stages set sword/guard/floor sword through existing engine fields; trap count in the tip ("four") matches `TRAPS_PER_RIVAL = 4` (pop/versus.py:90). R-T01 row is label `design`. |

CONTROLS-to-step, the step detectors and the key mapping were also covered by the Tech Lead's 37 tests, which pass in the full run.

## Browser: not done
I did **not** open the tutorial in a browser. This machine has no Playwright or headless Chrome, and the page needs Phaser from a CDN. What I did instead: started the real server (`python -m server --lan --rival baseline --port 8791`), fetched `/` (has `tutorial-button`) and `/online.js` (has `renderTutorial`), ran the real websocket protocol exactly as the page does (`join` with `create:true, mode:"tutorial"`, then `keys`), and ran `node --check` on `online.js` and `keys.js` (both OK). Layout, the stone-button look, the Done pause and the teleport feel are therefore **unverified**. No screenshot was taken, so no evidence image or `evidence-artifacts.tsv` line. The server I started was stopped by its pid.

## Findings
1. [minor] `seat_view.task` is the duel text ("Duel: bring the other rival's hearts to 0. Both rivals act at the same time; the duel ends on a death...") and `minutes_left` reads 29 inside the tutorial. The page does not display either field (`renderTutorial` uses only the lesson view and hud), so it is not a leak and not seen by a player; it is wrong text in the wire message. Reproduce: join with mode `tutorial`, print the first `state` message's `seat_view.task`. Expected: practice wording or absent; actual: duel text. Suggest only if someone wants the wire clean.
2. [minor, unverified] A step completes when the move starts, so a lesson such as dive kick or pick up depends on the player discovering it from a text tip alone (Tech Lead flagged this). With no Skip/Back (Saad's item) a player who cannot perform one move is stuck. Not tested with a human.
3. [cosmetic, not reproduced] Lesson panel look and Done pause never seen (see Browser above).

## Not verified
- Browser rendering and the Controls-panel "Try the tutorial" confirm/reload flow (needs a browser).
- `--playtest` telemetry mode with a tutorial room (reasoned from code only).
- Gate 2 matters (new room mode a seat plays in) are left to the Evaluation Specialist.

## Files
- `tests/test_tut1_qa.py` (new, 7 tests, all pass). No production code or existing tests edited.

## Requested next action
Orchestrator: Gate 2 (Evaluation Specialist), then Gate 3. Saad's open decisions stand as listed in the Tech Lead's handoff.
