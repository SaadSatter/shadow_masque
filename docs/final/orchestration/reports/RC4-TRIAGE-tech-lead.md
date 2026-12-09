---
handoff_id: HO-RC4-TRIAGE-tech-lead
task_id: RC4-TRIAGE
date: 2026-12-08
from: tech-lead
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/RC4-TRIAGE.md@0cb4942, docs/final/orchestration/PLAYTEST-RC4-2026-12-08.md@0cb4942
source_branch: task/RC4-TRIAGE
source_commit: 25f7f068d7137f6ef22757a4fc60ebed5f9d15c3
reviewed_commit: n/a
verdict: n/a
---

# RC4-TRIAGE: tech-lead report

Status: done. Investigation only: no production or test file touched; experiments ran from scratch scripts outside git. No server was started or contacted.

## Work completed
Traced a killing sword throw and a flip-then-KICK tick by tick on the RC4 engine (`25f7f06`), through the server and the draw list that the client paints, and read the dive-kick art strip. Both issues are mostly display and presentation, with one small engine-timing contributor for each.

Two corrections to the brief's inputs: "decision #261" is the PT-9 two-player scaling decision (DECISIONS-2026-11-28 row 261), not a dive-kick record. The dive-kick records are #250, #251, #252, #253, #255, #260 (kick input, hint, flips-only) and the `PT-DK-*` reports. None of them specifies the dive kick's look beyond "the `rival/dive_kick` strip is drawn" (PT-DK-qa criterion 7), and VERSUS_SPEC §3 R-V10 gives only "drops diagonally forward, lands 1 cell ahead, 4 frames, active on the last 2". So there is no approved look to regress against; the visual below is a defect against the plain meaning of "dive kick", not against a recorded spec.

## Issue 1 and 1a: killing sword throw freezes at the wind-up

### Evidence (engine trace; script in scratchpad, not committed)
Setup: seat A drawn at room 2 row 0 col 1, seat B at distance d, B at 1 heart, A sends THROW. Tick numbers count from the tick after the THROW input.

| d (cells) | tick of release | tick of hit and heart loss and `terminal` | thrower's throw frame when ticking stops | sword ever drawn in flight |
| --- | --- | --- | --- | --- |
| 3 | 3 | 3 (same tick) | 3 of 8 | no (hits inside the release tick) |
| 6 | 3 | 5 (flying cell 4 at tick 3, cell 6 at tick 4, hit tick 5) | 5 of 8 | yes, two ticks |

(a) Hit and heart loss versus release and flight:
- The sword is created on thrower frame `THROW_RELEASE = 3` (`pop/versus.py:72`, `Rival._throw` `pop/versus.py:396-404` calls `Duel.release_sword`, `pop/versus.py:1080-1091`). It starts one cell ahead and is tested for a hit at once (`_sword_meets`, `1093-1112`). If not hit it flies `THROW_SPEED = 2` cells per tick (`71`, `_fly_swords` `1116-1139`, called at `826` in the same `Duel.tick`).
- The heart is lost in `_hit` -> `Rival._hurt` (`1141-1148`, `267`) on the very tick the sword enters the rival's cell, then `_check_end` (`1270-1277`, called at `830`) sets `terminal = "won:A"` in that same tick. So hit, heart loss and duel end are one tick. A target within 3 cells (release cell plus one 2-cell step) is hit on the release tick, before any flight frame exists.
- The release frame is a mismatch with the art. `assets/generated/rival/throw.png` has 8 frames; frames 0 to 3 are the wind-up (blade raised behind the head), the arm actually swings on frames 4 and 5, follow-through 6 and 7. The strip index is `frame - 1` (`render/versus_view.py:85`, `_strip_index` with n = frames = 8), so the blade leaves the engine's hand while the picture is still at index 2, the wind-up. This is true for every throw, lethal or not.

(b) When the duel ends and what the client draws:
- `Duel.tick` returns at once once `terminal` is set (`pop/versus.py:787-788`). Every move generator stops advancing, so the thrower's throw never plays its remaining frames (frames 4 to 8 at d <= 3, frames 6 to 8 at d = 6) and the throw's own recovery.
- Server: `Match._tick` (`server/match.py:310-335`) runs `game.tick()`, queues one last `state` message with that tick's draw list, then `_finish()` (state `ended`); `advance` ticks no more. The client (`web/online.js:155-169`, `show()`) paints the last message and stops. There is no client-side lag or dropped message: the last frame is the terminal tick's frame, by construction.
- That terminal frame, measured through `WebGame._seat_payload` (draw-list entries): thrower on the `throw` strip at index 2 (d = 3) or index 4 (d = 6), the loser already on the last dead frame (src x offset 288 = `death` frame 6), the sword either not drawn (d = 3: it is a resting sword cell) or gone. That is exactly Saad's "the animation stops at winding the sword".
- Local `play.py` is the same: `ep.tick()` stops when terminal (`pop/versus.py:787`), `play.py:393-396` only adds the end message. Same freeze.

(c) Classification: both, with the larger part display-side presentation.
- Engine timing (rule): `THROW_RELEASE = 3` is a self-declared "implementation choice" (comment at `72`), not a source-mapped value (R-V08 says only "flies 2 cells per frame, hits the first rival"). It lets a hit land before the picture has thrown, and `terminal` on the hit tick stops the clock.
- Display/presentation: nothing is drawn after `terminal`. Even with a perfect release frame, a throw whose last blow lands mid-animation freezes mid-animation, and the loser is shown dead on the same tick the sword touches.
- Non-lethal throws are close to what Saad wants already: the heart drops on the tick the sword reaches the cell (within one 2-cell step, at most one tick, 83 ms). The freeze is a terminal-only effect. This also means 1a's requirement "health drops when the sword visibly hits" holds only if the sword is drawn arriving before the terminal tick, which needs the changes below.

### Fix options
1. Option A, display-only epilogue (recommended first): after `terminal`, keep producing frames for a short fixed count (suggest 8 ticks, one throw's length) so the throw, the flight, the contact and the loser's fall play out; no effect on `outcome()`, `frames`, hearts, hashes or traces. Cleanest implementation is an engine-owned, explicit post-terminal state advance (`Duel.tick_epilogue()` that advances only move generators, flying swords and the dead rival's animation, and cannot change `terminal`, `frames`, `hp`, `traces` or `snapshot()`), called by `Match._tick` and `play.py` for N ticks after the terminal tick, with `Match` only ending (`_finish`, rematch, record) after the epilogue. The hit tick shown during the epilogue would be the engine's, so the heart bar and the dead pose still show on the terminal tick; to satisfy 1a literally the epilogue should also hold the loser's last-hurt heart and death pose until the sword frame reaches them, which means the display layer defers the heart and death pose by the flight (see option C). Risk: touches `pop/versus.py` (pinned by `tests/test_t44_qa.py`, needs a re-pin) and generators cannot be deep-copied, so the epilogue cannot be a cloned duel. Do not do it from the server by clearing `terminal` and calling `tick()`: that lets `_check_end` and the rules run past the end and could change the outcome.
2. Option B, retime the release (rule, one constant): `THROW_RELEASE` 3 -> 5 (or 4) so the blade leaves when the art's arm swings (index 4 to 5), with `THROW_FRAMES` unchanged. Effects: close hits land on tick 5, the picture is mid-throw when it lands; every throw flies two ticks later. Needs Saad (a timing number; R-V08 row update).
3. Option C, display-delayed hit (display only, no rule change): draw the loser's heart loss, flash and dead pose when the drawn sword reaches the drawn target, not on the engine tick. Needs the display layer to remember the contact for a few ticks; it hides a real engine tick difference from the human but the seat's own observation and the AI are unaffected. It is only workable together with option A (something has to keep drawing after `terminal`).
4. Option D, stretch the engine's own flight (rule): slow `THROW_SPEED` to 1 cell per tick or defer the hit by a few ticks. Changes R-V08, balance, AI observation timing of `flying` swords (R-V44), and every throw trace. Not recommended.

Recommended minimum for 1/1a: A + B together (the epilogue shows the follow-through; the later release fixes the early-sword look), C only if Saad still sees the heart drop before the sword. A alone would still show the sword leave in the wind-up and the loser dead before it lands.

### Files and tests affected
- A: `pop/versus.py` (new epilogue method), `server/match.py` (`_tick`, `_finish`, state `ended` timing, rematch), `play.py` (terminal branch), `web/bridge.py`, `render/draw_list.py` (dead-pose timing if C). Tests: new engine tests (outcome, frames, snapshot and hash unchanged by the epilogue), `tests/test_server_ws.py`, `tests/test_gate_t13_qa_online.py`, `tests/test_t44_qa.py` pin, the web build test.
- B: `pop/versus.py:72`. Tests that use `V.THROW_RELEASE` follow the constant (`tests/test_swordplay.py`, `test_guards.py`, `test_pt7_p1_protected_body.py`, `test_pt7_p2_guard_hearts.py`, `test_t19_kneel.py`); tests pinning ticks or digests need re-pinning: `tests/test_pt4_throw_qa.py` (release on tick 3, cell lists), `tests/test_pt4_impl_qa.py`, `tests/test_t44_*` frozen digests, the baseline/bot trace pins, anything replaying a throw.
- RULE_SOURCE_MAP: B needs R-V08 amended (add the release frame, label `design`, locator `THROW_RELEASE`) with a failing test first (AGENTS.md rule). A needs a new row (R-V-PT-EP or similar, `design`: "post-terminal presentation epilogue, N ticks, never changes the outcome").

### Observation, action set, TR-2, spk4, TR-3
- A (epilogue) changes nothing a seat observes or can do: the seats see no state after `terminal`, `outcome()` is unchanged. TR-2, spk4 and TR-3 are unaffected. It may land after TR-3.
- B changes when a thrown sword appears in `obs["swords"]` (`flying`, R-V44) and when a throw can hit, so the throw's timing differs for the AI seat, the scripted baselines that throw (`agents/lunge_aware.py` spk4, `agents/versus_baseline.py`) and any trace digest. The observation schema, macro vocabulary and action set are unchanged (so no CQ-1 change), but TR-2's `ppo-scroll-run-3` weights were trained on the old release timing, and TR-3 data would be collected on whichever timing exists at the time. If Saad wants B, it must land before TR-3 starts, or TR-3 trains on a dynamic he then changes. Evaluate with Gate 2 (the Evaluation Specialist) as it changes observation timing and a throwing baseline.
- C: display only, no impact.

### Effort
A: medium (about 1 day: engine epilogue, server/play.py plumbing, re-pin, tests). B: small code (one constant), medium to large test and pin churn. C: small to medium.

### Decisions that need Saad
- Option B (retime the throw's release) is a timing number: needs his approval.
- Whether the loser may show the dead pose on the hit tick (today) or only after the sword lands visibly (C). His words ("health drops once the sword hits the rival") are satisfied by A with the existing engine tick if the sword is drawn arriving, so he should say whether the dead pose and the final heart bar are also meant to wait.
- Whether the end-of-duel message and rematch button wait for the epilogue (suggested yes, 8 ticks, 0.67 s at 12 Hz).

## Issue 2: "dive kick is not a dive kick" (flip, stops midway, roundhouse)

### Evidence (engine trace plus the real pose functions)
Seat A at room 2 row 0 col 2, sword drawn, `JUMP_RIGHT` (a standing flip, R-V22), `KICK` queued on the first tick it is legal:

| tick | engine state | `motion` the draw reads |
| --- | --- | --- |
| 1 to 6 | flip, `_airborne` False, KICK not legal | `flipped` frame 1 to 6 of 12 |
| 7 | flip, `_airborne` True, KICK legal (accepted) | `flipped` frame 7 of 12 |
| 8 | flip generator cancelled, `dive_kick` starts, move frame 1 | `dive_kick` frame 1 of 4, `to` = take-off cell + 1 |
| 9 to 11 | `dive_kick` frames 2 to 4 (active on 3 and 4) | frames 2 to 4 |
| 12 | landed on take-off + 1 (`_enter(land, "jump")`) | none |

Drawn positions at the hand-off (`render/versus_view.pose` and `sprite` called with the engine's real motion values; the 32-px column unit):
- tick 7, flip frame 7: x = 232.6, y = 36.9, spin 212 degrees (upside down, mid-somersault).
- tick 8, kick frame 1: strip index 0, x = 184.0, y = 50.5. Then 192/53, 200/55.5, 208/58 (index 1, 3, 4).
- So at the hand-off the figure snaps back 48.6 px (about 1.5 cells) toward the take-off, drops 13.6 px, and its rotation resets to 0. Then it slides 24 px forward to land one cell ahead of the take-off.

### Root cause
1. State sequence (rule, as approved): the kick is a separate move that replaces the rest of the flip. `Duel._advance` (`pop/versus.py:865-871`) sees `KICK` while `airborne_jump`, calls `cancel(seat)` (closes the flip generator), and starts `Rival._kick` (`406-424`). So the flip really is stopped midway (at move frame 7 of 12 when KICK is pressed on the first legal tick, even later if pressed later), then a 4-frame kick runs. This is R-V10 ("the kick replaces the rest of the jump"), PT-DK-qa and the #253/#255/#260 decisions; the engine is doing what was approved.
2. Landing and anchor (rule geometry): the kick is anchored to the engine cell. A flier keeps its take-off cell until it lands (R-V22), so `Rival._kick` lands on `ahead()` of the take-off, one cell (`pop/versus.py:408-411`, `plan "dive_kick"`, `land`). By tick 7 the flip's drawn body is already about 1.75 cells ahead of take-off, so the kick's landing is behind the figure's drawn position.
3. Frames drawn (art/render): `render/versus_view.py:36,85-89` maps a 4-tick kick onto the 6-frame `dive_kick.png` strip with `_strip_index = (frame-1)*6//4`, which gives indices 0, 1, 3, 4 and skips index 2 (the outstretched kick) and index 5 (landing). The strip itself: indices 0 and 1 are a tuck, 2 and 3 a horizontal leg out (the "roundhouse" look), 4 a recoil, 5 a standing finish. So the visible leg-out is a single frame (index 3, tick 3), the figure is near the floor already, and there is no downward diagonal in the picture (the `-10 * (1 - t)` term at `versus_view.py:88` is a 7.5 px drop, not a dive).
4. Continuity (render): `render/versus_view.py:86-89` computes the kick's x and y from `stand_point` of the engine cell, with no knowledge of the flip pose it replaces. That is the 48 px snap.

### Classification
Both. The sequence (flip cut off, then kick) is the approved rule. The look Saad reports comes from display choices on top of it: an upside-down mid-flip pose cut to a floor-level horizontal kick with a position snap and two skipped art frames. No engine bug; no wrong-state-frame bug in the engine.

### Fix options
1. Display only (recommended, small): make the drawn kick continue from the flip. The per-seat pose cache (`WebGame._caches`, keyed by a figure key) is already stateful; remember the last flip pose (x, y) per figure and tween the 4 kick frames from that point to the landing point, descending to the floor along the diagonal. Remap the 4 ticks onto the strip indices 2, 3, 3/4, 4 (or 1, 2, 3, 4) so the outstretched leg shows on the active ticks (3 and 4) and the tuck index is not the first thing seen. This needs no engine, schema or hash change. Needs a Saad look check (art/animation, OQ-4/OQ-8 territory) but no rule decision.
2. Display plus rule: also anchor the kick's landing to the flip's current position (e.g. land at the cell the flip has reached) so the kick no longer drives backward. That changes where a kick can hit (R-V10 "lands 1 cell ahead" is of the take-off), R-V10's row, the pinned versus tests (`tests/test_swordplay.py`, `test_pt_dk_*`, `test_pt7_p1_protected_body.py`) and AI/baseline outcomes (spk4 does not kick, but TR-2 kicks). Needs Saad.
3. New art for a true dive (PixelLab strip from the flip's end pose): optional, needs Saad (art decision, credits).

### Files and tests affected
- Option 1: `render/versus_view.py` (`sprite`, `_strip_index` mapping or a dive-kick table), `render/draw_list.py` / `web/bridge.py` (the per-figure memory), `render/anim.py` only if the spin needs unwinding. Tests: new pose tests beside `tests/test_t19_flip.py` and `tests/test_pt_dk_*.py` (no x snap, strip indices on active ticks, continuity from the last flip pose); existing render tests may pin `dive_kick` indices.
- Option 2: also `pop/versus.py:Rival._kick` and R-V10, with a failing test first.
- RULE_SOURCE_MAP: option 1 none for a rule (display); add a note under R-V10 or R-V48's display text. Option 2 amends R-V10 (`design`).

### Observation, action set, TR-2, spk4, TR-3
- Option 1: none. The observation, `motion` fields, legal actions and the encoder are untouched; no hash changes. May land after TR-3.
- Option 2: changes where a kick lands and who it hits, so it changes the game TR-2 and TR-3 learn (kick effectiveness). Must land before TR-3 if wanted; needs Gate 2.

### Effort
Option 1: small to medium (a day with tests). Option 2: medium plus re-pin plus Gate 2.

### Decisions that need Saad
- Whether option 1 (display-only continuity and strip remap) satisfies him, or whether he wants option 2 (the kick follows the flip's real position) or new art.
- If option 2: whether a kick from later in the flip may land beyond take-off + 1.

## Cross-cutting
- Both issues are in the human-visible layer; both reproduce in local `play.py` and online, because they share the same `render/` code and the same `Duel.tick` early return.
- Order if done: A (epilogue) and the issue-2 display fix can land after TR-3. B (throw release) and issue-2 option 2 change dynamics and must land before TR-3 if they are wanted at all.
- Both changes under `pop/` need the T44 pin re-pinned (`tests/test_t44_qa.py`); a display-only fix confined to `render/`, `web/` and `play.py` does not.

## Acceptance criteria -> evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Issue 1(a): hit and heart-loss tick versus release and flight | Met | table above; `pop/versus.py:72,396-404,1080-1148,826,830` |
| 2 | Issue 1(b): duel end and what the client draws after the final state | Met | `pop/versus.py:787`; `server/match.py:310-335`; `web/online.js:155-169`; draw-list capture at the terminal tick |
| 3 | Issue 1(c): classification and local play.py | Met | both, mostly display; local identical (`play.py:393-396`) |
| 4 | Issue 2: states and frames in sequence, rule versus art | Met | tick table; `pop/versus.py:865-871,406-424`; `render/versus_view.py:36,85-89`; strip viewed |
| 5 | Per issue: root cause, classification, options, files, tests, map rows, observation impact, TR-3 ordering, effort, Saad decisions | Met | sections above |
| 6 | No production or test edits; ports and `../sm-play-rc4` untouched | Met | `git status` clean apart from this report; no server run |

## Tests run
None. Investigation only; no code or test changed, so the full suite was not run (the brief requires none). Scratch scripts (`t1.py` to `t4.py` in the session scratchpad, not committed) drove `VersusEpisode`, `WebGame._seat_payload` and `render.versus_view` directly; their printed numbers are quoted above.

## Findings
- [major] `pop/versus.py:72`, release frame 3 sends the blade away while `throw.png` is still in its wind-up (index 2; the arm swings at index 4 to 5). Reproduced above.
- [major] `pop/versus.py:787-788` and `server/match.py:310-335`: nothing is drawn after `terminal`, so a lethal throw's last picture is its wind-up with the loser already dead. Reproduced above (d = 3: ends at throw frame 3 of 8; d = 6: at frame 5 of 8).
- [major] `render/versus_view.py:81-89`: kick drawn at the take-off cell, 48.6 px behind and 13.6 px below the last flip pose, rotation reset from 212 degrees to 0. Reproduced above.
- [minor] `render/versus_view.py:85`: `_strip_index` skips frames 2 and 5 of the 6-frame `dive_kick` strip for a 4-tick kick; the extended leg shows for one tick.
- Not checked: lethal lunge and sweep show the same freeze, by the same early return (not traced, same mechanism); macOS cocoa rendering; a live two-browser session.

## Known limitations
Measured through `WebGame` and the pose functions, not a browser frame capture. The terminal-tick pixel check is by draw-list entries (strip, index, position), not by looking at a rendered image.

## Unresolved findings
None beyond the findings above, which are the deliverable.

## Requested next action
Orchestrator: take Saad's decision on option A and B (issue 1), and option 1 versus 2 (issue 2), then brief a Tech Lead task per issue. The display-only items (A, C, issue 2 option 1) can be briefed now; B and issue 2 option 2 must be decided before TR-3. Read this report at the commit that holds it on `task/RC4-TRIAGE`.

## Student decision required
Yes, for Saad: (1) whether to retime the throw's release to match the art (changes a timing number, must precede TR-3); (2) whether the loser's dead pose and final heart wait for the sword to land on screen; (3) whether issue 2 is display continuity only, a changed landing rule (before TR-3), or new art.
