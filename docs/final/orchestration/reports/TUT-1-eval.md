---
handoff_id: HO-TUT-1-eval
task_id: TUT-1
date: 2026-12-15 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/TUT-1-tech-lead.md@4748777; docs/final/orchestration/reports/TUT-1-qa.md@c735322 (brief docs/final/orchestration/tasks/TUT-1.md@11a1b52)
source_branch: gate/TUT-1-eval
reviewed_commit: ece217b10f8face5fe61baebbe5e919256072476
verdict: ACCEPT WITH NOTES
---

# TUT-1: Evaluation Specialist report (Gate 2)

Verdict: **ACCEPT WITH NOTES**. No training, no held-out run, no paid call. I ran targeted tests only.

## Run
`tests/test_tut1_tutorial.py`, QA's `tests/test_tut1_qa.py` (from c735322, not committed here), `test_online_web`, `test_t25_online_polish`, and the leak, T22 mode and TR3 wire tests: **416 passed, 15 skipped, 1 warning** (80.73 s), with `--extra online --extra train --extra play`. The warning is the shipped weights vs the scrolling encoder (decisions #156, #179), pre-existing and not touched by TUT-1. I did not repeat the full suite; QA and the Tech Lead both record 4783 passed on this commit.

## Gate 2 headings
- **Environment and duel behaviour.** The diff touches only `server/{app,match,modes,tutorial,tutorial_room}.py`, `web/*`, docs and one test file. The edits to shared code are: `app.py` checks `ROOM_MODE_IDS` (= `MODE_IDS` + `tutorial`) instead of `MODE_IDS`, and `Room(second_joined=... or match.solo)`; `match.py` adds a class flag `solo = False`; `modes.make_match` branches on `tutorial` before the existing path. For the three duel modes the branch is not taken and `solo` is False, so behaviour is identical. `pop/`, `agents/`, `tools/rl/`, `evaluation/` are untouched, and nothing in them imports `server`.
- **Observation and action boundary (AI seats).** No AI seat exists in a tutorial room (`rival=None`; `make_match` drops any `rival` keyword). The PPO encoder, baseline, macros, scenarios and fallback are not on this path and are unchanged. The existing encoder, leak and withhold tests pass.
- **Hidden information to the tutorial seat.** The seat gets `draw_list.seat_payload` for its own observation plus a fixed `tutorial` lesson view (`phase,index,total,row,tip,done`, built from `STEPS`, never from game state). Seat B sits idle in unlinked room 9, not in any view window. The HUD has no opponent hearts or clock. QA's 2500-tick scan found no seed, token, trap owner, guard, rng or opponent field, and I reran those tests. The client cannot choose or complete a step (hostile-message tests). One wire note: `skip`/`back` are accepted from a hand-written client; that moves lesson progress only.
- **Determinism.** The practice episode uses the engine's own seeded `random.Random` (`TutorialEpisode(..., seed)`). `server/tutorial*.py` has no clock or random source (grep found none). Same seed and keys give identical messages (QA test, passing). Lesson timing counts ticks (`CELEBRATE_TICKS = 18`), not wall time.
- **Never recorded, never in evaluation data.** `TutorialMatch.__init__` forces `on_finish` and `telemetry` to None; I confirmed `_on_finish is None` and `telemetry is None` on a fresh tutorial match from `make_match`. QA saw no trace or telemetry directory after a live room with `--trace-dir` and `--telemetry-dir`. Evaluation, scenarios and held-out data are read from files and `tools/`, none of which can see a server room. Not run: `--playtest` with a tutorial room (code path says nothing is written; telemetry is None).
- **Baseline fairness, reward and training, checkpoint, held-out separation, latency, replay.** Not affected; no change to any of them.
- **Labelled fallback.** Not affected. No model call, so no `"source": "fallback"` path is added.
- **Honest reporting.** The Tech Lead and QA both state that the page was never run in a browser. I did not either. That is a UI risk, not an evaluation one.

## The QA minor note (`seat_view.task`, `minutes_left`)
Reproduced: the wire `seat_view.task` is the duel sentence ("Duel: bring the other rival's hearts to 0 ...") and `minutes_left` is 30 (the practice episode's own limit). My judgement: **minor, not a leak and not an evaluation issue.**
- It is the seat's own observation text, and the other rival is named in public rules text, so no hidden information is exposed. The number 30 is the tutorial's own constant.
- The page does not render either field.
- It does not touch evaluation data: tutorial rooms are not recorded.
- It is a small honesty defect only: the wire says "duel" in a room with no duel. If anyone wants it clean, override `task` and drop `minutes_left` in `TutorialGame._seat_payload`, which already rewrites `hud` and `outcome`. I did not edit gameplay or server code.

## Findings
1. [minor] Duel text and `minutes_left: 30` in the tutorial `seat_view` (above). Defect handoff for the Bug Fix Agent only if Saad wants it: file `server/tutorial.py`, `TutorialGame._seat_payload`; expected practice wording or absent; actual duel sentence.
2. [note] A client that sends `{"type":"tutorial","op":"skip"}` by hand can move between lessons. Intended hook, unreachable from the page.

## Unverified
Browser rendering; `--playtest` with a tutorial room; Saad's two open items (Skip/Back message type, climb lesson).

## Requested next action
Orchestrator: Gate 3. Branch `gate/TUT-1-eval`. No defect blocks.
