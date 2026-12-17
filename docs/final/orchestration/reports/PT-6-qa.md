---
handoff_id: HO-PT-6-qa
task_id: PT-6
date: 2026-12-06 15:55 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/PLAYTEST-FINDINGS-2026-12-05.md@1258acf; docs/final/orchestration/tasks/PT-6-qa.md@1258acf
source_branch: gate/PT-6-qa
source_commit: see the branch head (tests and this report are one commit; sha in the final message)
reviewed_commit: 4568dbff5a10e0ce5e3db8bee5fe8a70dc24be36
verdict: ACCEPT WITH NOTES
---

# PT-6: qa report (investigation: standing or walking over spikes unharmed)

Status: done

## Work completed
Investigation only, no production change. Traced every route onto, across and off a spike cell frame by frame (both seats, seeded), then ran TR-2 and the scripted baseline in full arena duels with a spy on `Rival._enter` and a per-frame "alive on a spike cell" scan. Result: the AI's cases are explained by two routes. One is the careful step (legitimate under R-C13). The other is a lunge hit or block pushing a rival onto sprung spikes. That second route is not covered by any rule row, and it is the one finding. No engine or rendering defect was found on the routes R-C13 does cover.

## Paths
- `tests/test_pt6_spikes_qa.py` (new; 14 pass, 1 strict xfail)
- `docs/final/orchestration/reports/PT-6-qa.md`
- Scratch scripts (outside git): `/private/tmp/claude-501/s/244113509349/scratchpad/qa_probe.py`, `qa_ai2.py`, `qa_ai3.py`, `qa_vis.py`

## Classification
| Observed | Class | Basis |
| --- | --- | --- |
| Rival stands on spikes after a careful step; walks across spikes (STEP, then RUN off) | **legitimate under the existing rules** | R-C13 (`docs/RULE_SOURCE_MAP.md:60`): "standing and careful-step positions are not impaled". `pop/engine.py:_enter` (line 227) kills only for `how in ("run","jump")`; `_run`/`_jump` call it, `_step` passes `"step"`. Leaving a spike cell is never checked. |
| Rival flips over spikes | legitimate | R-V22: a flip clears holes and spikes; never "on" the cell during flight (test). |
| Rival pushed onto sprung spikes by a hit (R-V06) or by pushing the attacker back on a block (R-V05), alive | **gap in the rules, not a coding defect; design decision (PT6-F1)** | `pop/versus.py:975` `Duel._push` places the body on any `_free` cell (`_free` checks room, `blocks`, `supported`; no tile or spike check) and never calls `_enter`. No row in R-C13, R-C15, R-D19, R-V05, R-V06 mentions it. |
| Spike sprite vs. engine state | no rendering defect found | The standing figure and the sprung-spike index come from the same observation (`qa_vis.py`: spikes_sprung [[1,7]], rival at (1,7)). `render/draw_list.py:231` draws state 2 whenever the timer is above 0. |

## Evidence
Frame-by-frame, seed 0, TR-2 (A) vs scripted baseline (B), arena A, room 5 row 2 spikes col 3 (`qa_ai3.py 166 192 B`):
```
168 submit STEP_RIGHT   (5,2,2) standing
175 (5,2,2) mf 8
176 (5,2,3) standing hp 2 tile ^ spk 15      <- arrived by STEP: safe, spikes sprung
174 submit RIGHT, 176..179 run frames from the spike cell
180 (5,2,4) standing                          <- run off the spikes: not checked
```
Push route, seed 0 (the scripted baseline B, frame 86 to 89): `(5,2,2) hp3` then `(5,2,3) hp2 inv 12 tile ^ spk 15`, no plan, alive. Same in baseline vs baseline (seeds 0 to 2: B at 86 and 118, A at 134, all `inv 12`, i.e. just hit). Spy over 6 seeds each:
- ai vs baseline: 12 spike entries, all `step`, all survived; 252 frames spent alive on spikes.
- baseline vs ai: 0 `_enter` entries (alive-on-spikes frames came from the push route).
- baseline vs baseline: 0 `_enter` entries, 432 frames alive on spikes: every one is the push route.
- ai vs ai: 6 `step` entries, 72 frames.
- No spike entry by `run` or `jump` ever survived, for any controller.
Same code path for all: the two controllers go through `Rival`/`Duel` identically, and the seat letter plays no part (all route tests are parametrised over both seats).

PT-2 (R-V22a, `_flier_clears_lunge`, `pop/versus.py:1088`): no interaction with the spike rules. It only turns a hit into a miss for a flier from move frame 7, and a miss causes no push. A hit that does land before frame 7 cancels the flip and pushes from the origin cell, which is the PT6-F1 route. A flip's landing on spikes is still lethal (test).

## Acceptance criteria → evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Reproduce deterministically with frame-by-frame state | Met | the trace above; `tests/test_pt6_spikes_qa.py` (positions, move frames, spike timers, hp, terminal) |
| 2 | Both human seats, TR-2 and the scripted baseline; same rules | Met | route tests parametrised over seats A and B; AI runs for `ai`/`baseline` in all four pairings (6 seeds each); one code path |
| 3 | Visual evidence | Partly | draw-list level only: the observation that feeds `render/draw_list.py` shows the sprung spike under a standing rival. No pygame or browser capture taken (see Not checked) |
| 4 | Classify (engine / rendering / legitimate) with RULE_SOURCE_MAP rows and code | Met | table above |
| 5 | PT-2 / R-V22a interaction | Met | none on spikes (see above) |
| 6 | Reproduction tests, strict xfail for suspected defects | Met | `test_a_lunge_hit_does_push_the_defender_onto_the_spike_cell_today` (passes, pins the behaviour) and strict xfail `test_a_defender_pushed_onto_sprung_spikes_is_impaled` (PT6-F1) |
| 7 | Spike activation timing, grounded state, transitions, landings, damage | Met | run onto spikes dies on arrival frame 4 (not before); step/stand/run-off safe; flip over safe; flip landing, dive-kick landing and fall onto spikes kill; landing kills even if retracted at take-off |
| 8 | No weights, H7 or heldout change | Met | only a test and this report added |

## Tests run
```
uv run pytest tests/test_pt6_spikes_qa.py -q
14 passed, 1 xfailed in 0.07s
uv run pytest tests/test_rules.py -q -k spike
5 passed, 28 deselected in 0.07s
```
Load average 3.72 (15:53). Full suite not run (brief: targeted tests only).

## Findings
- **PT6-F1 [major if Saad wants spikes to punish a push; otherwise note] `pop/versus.py:975` (`Duel._push`), also `_push_back` at 1160: a hit or a block pushes a rival onto sprung spikes at no cost.** Reproduction: `pytest tests/test_pt6_spikes_qa.py -k lunge_hit` (A at (2,2,0) draws and lunges at B at (2,2,1); B ends on (2,2,2), spikes timer 15, hp 2, standing, inv 12). Expected (if the design is "spikes are lethal when you are put on them"): dead, `won:A`. Actual: only the heart of R-V06. This is the most likely thing Saad saw ("stand ... over spikes without the expected consequences"), because it is frequent in duels (432 frames in a 6-seed baseline-vs-baseline run) and happens to both seats. R-C13 itself does not call for impalement here (pushes are not runs or landings), so this is a rules gap, not a deviation: a design decision, not for QA or Bug Fix to choose. Reproduced.
- **PT6-F2 [minor, design note] careful steps make spikes a free crossing.** The scripted baseline and TR-2 both use `STEP_*` to cross or stand on spikes (12 entries over 6 seeds, none fatal). This is faithful to R-C13 and `test_careful_steps_across_spikes_are_safe`, so it is not a defect; it does mean spikes never constrain an AI that can step. Flag only if Saad expects them to.
- **PT6-F3 [cosmetic, documentation] `docs/final/VERSUS_SPEC.md` / R-C13 text say "while sprung"/"while lethal", but `pop/engine.py:_enter` and `_land` never read the spike timer.** In arena A the timer is always sprung when a rival arrives by step or run (it springs when within one block), but a jump or flip from three or more blocks away lands on spikes that were retracted at take-off, and still kills (test `..._even_when_they_were_retracted_at_take_off`). Reproduced, intended-looking, not harmful. Rendering shows them sprung by landing, so it is consistent from the player's view.
- Unverified: whether a human pushed by a guard stab onto spikes behaves the same (guard stabs use `_hit`, so by reading the code yes; no test).

## Known limitations
No pygame or browser frame capture was taken, so "does the sprite look as though it walks over the spikes" is judged from the draw-list inputs, not from pixels.

## Not checked
Full suite (brief: targeted only). Browser build and Playwright. Original Level 1 (`L1`) spikes, because `L1` needs the local original file. Online play.

## Unresolved findings
PT6-F1 (design), PT6-F2, PT6-F3.

## Requested next action
Orchestrator: take PT6-F1 to Saad as a design question (should a hit's or block's push-back onto sprung spikes impale? If yes, a failing test exists already: remove the `xfail` from `test_a_defender_pushed_onto_sprung_spikes_is_impaled` once the rule row and the engine change exist). Do not change weights or H7 for PT-6: nothing here involves the policy. Any rule change needs a row in `docs/RULE_SOURCE_MAP.md`, a failing test first, and Gate 2 (engine/AI-relevant).

## Student decision required
Should being pushed back by a sword hit or a block onto sprung spikes impale the pushed rival? (PT6-F1.) Optional: should careful steps stay a safe crossing for the AI (PT6-F2)?
