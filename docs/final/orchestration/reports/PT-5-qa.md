---
handoff_id: HO-PT-5-qa
task_id: PT-5
date: 2026-12-06 (ET)
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/PLAYTEST-FINDINGS-2026-12-05.md@1258acf (main); tasks/PT-5-qa.md@1258acf
source_branch: gate/PT-5-qa
source_commit: see the commit that holds this file (git log gate/PT-5-qa -1)
reviewed_commit: 4568dbf
verdict: REJECT
---

# PT-5: QA report (investigation, issue #64)

Status: done. Verdict REJECT only because an engine defect was reproduced (a major). No production change was made.

## Work completed
Reproduced Saad's "flips through a closed gate" deterministically in the headless engine, frame by frame, on arena A room 2 (plate col 3, gate col 5, plate col 7). Classified it as an **engine defect** (move validation happens once, at planning time). Rendering is faithful to the engine. PT-2 (f1b3c13) is not involved. Reproduction tests are on the branch; the defect handoff is `reports/PT-5-qa-defects.md`.

## Paths
- `tests/test_qa_pt5_gate_crossing.py` (4 strict xfail, 4 passing control tests)
- `docs/final/orchestration/reports/PT-5-qa.md`, `reports/PT-5-qa-defects.md`
- Scratch (outside git): `/private/tmp/claude-501/s/244113509349/scratchpad/pt5probe.py` (frame traces)

## Root cause (reproduced)
`pop/engine.py` `Game._jump`, `_run`, `_step` evaluate `self.blocks(cell)` (walls and `mech.gate_bars`, R-C28) only when the move is planned. The rival then keeps its cell for the whole move (12 frames standing flip, 4 + 8 running flip, 4 run) and `_enter(target, ...)` places it at the target with no test of the cells passed over or of the target. `_phase` watches only posture, cell and hang changes, not gate state. `Duel.claims` guards only against the other rival's landing, not gates. A drop plate slams its gate at 63 per frame (`GATE_FAST`): 188, 125 (already barred, below 136), 62, 0. So any move planned on the frame before the slam is carried through or into the closed gate.

The trained AI "avoiding traps" hits it naturally: the arena's gate sits between two drop plates, and a running flip from col 2 plans its flight in the same frame it steps onto the plate at col 3, before the mechanics tick presses it.

## Frame-by-frame evidence (seed 0, `RUN_JUMP_RIGHT`, A at (2,1,2), B idle)
```
frame cell(A)   gate pos/state   A motion
1-4   (2,1,2)   188 idle         moved 1-4 -> (2,1,3)    (run-up)
5     (2,1,3)   188 idle         flipped 1 -> (2,1,7)    plan made; gate open, plate not yet pressed
6     (2,1,3)   125 fast  BARS   flipped 2              plate pressed this tick
7     (2,1,3)    62 fast  BARS   flipped 3
8-12  (2,1,3)     0 idle  BARS   flipped 4-8             gate fully closed
13    (2,1,7)     0 idle  BARS   standing                 landed beyond the closed gate
```
The engine never has the rival in cells 4, 5, 6: the cell goes 3 to 7 across a barred gate. Seat B mirror (`RUN_JUMP_LEFT` from (2,1,8)) lands at col 3: same.

Second case (F2), a plain run: B runs 6 to 7 (plate), A starts `RIGHT` from col 4 two frames after B. Frame 6 gate 125 (barred); frame 7 A is placed at (2,1,5), the gate cell; gate pos 0 from frame 8. A stands inside a closed gate.

Third case (F3), no plate: gate set lowering at pos 140; a standing flip from col 4 planned over it lands at col 7 although the gate bars 5 frames into the flight. This is the natural timer closing (hold 50 frames, then 1 per frame, R-C08), so no second player is needed.

## Rendering
`render/versus_view.py` draws a move from the engine's plan (`motion.to`, `frame`, `frames`) and `render/draw.py:interp_gates` blends gate openings. Figure position comes from the engine's from/to cells. Rendering shows a crossing only because the engine did one; by reading, no crossing the engine did not do was found. No pygame or browser capture was taken (see Not checked).

## Classification
**Engine defect.** Not legitimate under the existing rules: R-C28 (`Source/COLL.S:1371-1381`) says a gate bars a character while it is down; no `docs/RULE_SOURCE_MAP.md` row allows a flip to cross a gate that closes in flight, and R-V22 says "walls and closed gates stop it" (a jump into a gate is a bump). R-V22 is evaluated at planning time only, so the code leaves a gap against the rule text. What the fix should do (a: stop the move at the last open cell, b: return the rival to its start, c: hurt or kill a rival caught in a slammed gate, as the original does) is a design choice for Saad; QA does not pick.

## Same rule for everyone
`Rival` is one class. Humans, TR-2, the scripted baseline and both seats go through the same `Duel.step` and `Game._jump`. The reproduction is seat-symmetric (A and B tests) and uses no policy. No code branch distinguishes human, TR-2 or baseline, so the defect is shared by reading. Not run through TR-2 weights or the scripted baseline (see Not checked).

## PT-2 effect
None. `git show --stat f1b3c13`: only `pop/versus.py`, 14 lines, `_flier_clears_lunge` and `_contacts` (lunge hit decisions). It touches neither movement planning nor gate checks. The defect reproduces on code PT-2 did not change.

## Acceptance criteria to evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Reproduce deterministically with frame-by-frame state | met | trace above; `tests/test_qa_pt5_gate_crossing.py` (seed 0, scripted inputs) |
| 2 | Both human seats | met | A: `test_running_flip_from_a_plate...`; B: `test_running_flip_seat_b_mirror` |
| 3 | TR-2 and scripted baseline, same rules | partly | same code path by reading; not run with TR-2 weights or the baseline |
| 4 | Classify engine/rendering/legitimate with rows and code | met | engine defect; R-C28, R-C08, R-V22; `pop/engine.py` `_jump/_run/_step/_enter/_phase`, `pop/mechanics.py` `Gate` |
| 5 | Check PT-2 | met | f1b3c13 touches only lunge resolution |
| 6 | Reproduction tests, strict xfail | met | 4 strict xfails fail on the stated assertion under `--runxfail` |
| 7 | Gate validation at intermediate positions and claims; open/closing/closed timing | met | endpoint-only at plan time; slam 188/125/62/0; lowering closes mid-flight (F3); claims ignore gates |
| 8 | Rendering interpolation vs engine | met by reading, no capture | draws engine plan; no extra crossing |
| 9 | No weights, H7, heldout or production edits | met | only a new test and two reports |

## Tests run
```
uv run pytest -q tests/test_qa_pt5_gate_crossing.py -rxX
4 passed, 4 xfailed in 0.09s     (load average 4.93 at start)
uv run pytest -q tests/test_qa_pt5_gate_crossing.py --runxfail
4 failed, 4 passed in 0.07s      (assertions: 7 <= 4, 3 >= 6, (2,1,5) != (2,1,5), 7 <= 4)
```
Targeted only; no full suite (brief).

## Findings
Reproduced:
- **[major] PT-5-F1** `pop/engine.py` `_jump` (plan only) and `_enter` (no re-check): a running flip planned over an open gate crosses it after a plate slams it. Repro: `VersusEpisode(arena.situation("A"), {"A": (2,1,2,+1), "B": (2,0,0,+1)}, 0)`, `step("A","RUN_JUMP_RIGHT")`, 13 ticks. Expected: never beyond a barred gate. Actual: lands (2,1,7). Seat B mirror lands (2,1,3).
- **[major] PT-5-F2** `pop/engine.py` `_run`/`_step`/`_enter`: a run planned just before a slam ends inside the barred gate cell. Test `test_a_run_planned_before_the_slam...`.
- **[minor, design] PT-5-F3** a flip planned over a gate that closes on its own lowering timer still crosses. Same root cause, no plate needed.

By reading only, not tested: `_climb`, hang climbs and knock-back (`_push`) also place a rival without re-testing a gate. Control: a standing flip from the plate itself is safe (plate pressed on tick 1, before planning); that test passes.

## Known limitations
Arena A room 2 only; the room 6 gate (col 4) shares the code and was not traced separately.

## Not checked
No TR-2 or baseline match was run (weights and H7 are off limits; no seeded policy run). No pygame, Playwright or draw-list captures were taken; rendering judged by reading. Full suite not run. How often TR-2 triggers it was not measured.

## Unresolved findings
F1, F2, F3.

## Requested next action
Orchestrator: bring the design choice to Saad, then route `reports/PT-5-qa-defects.md` to the Bug Fix Agent. QA re-checks at the fix sha.

## Student decision required
Yes: what happens to a rival whose move is crossed by a closing gate: (a) the move stops at the last open cell, (b) it returns to its start, (c) the gate hurts or kills it, as in the original. Saad decides; QA recommends none.
