---
handoff_id: HO-PT-4-qa
task_id: PT-4
date: 2026-12-06
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/PLAYTEST-FINDINGS-2026-12-05.md@1258acf; docs/final/orchestration/tasks/PT-4-qa.md@1258acf
source_branch: gate/PT-4-qa
source_commit: see the commit that adds this file (the receiver records it)
reviewed_commit: 4568dbf
verdict: ACCEPT WITH NOTES
scope: Investigation of "thrown sword drops directly in front" (issue #63); no production change
next_action: Orchestrator takes F1 and F2 to Saad as a design question; no Bug Fix dispatch needed unless he chooses a change
student_decision_required: yes
---

# PT-4: QA investigation report

Status: done

## Work completed
Reproduced the symptom deterministically (seeded engine, scripted THROW inputs, frame-by-frame
flying/resting swords, both seats) and read `Duel.release_sword`, `_fly_swords`, `_sword_meets`
and the observation and viewport builders. The engine follows R-V08 in every case tried. The
"drops in front" cases come from three legitimate stops (room edge, wall or closed gate, a
defender in the thrower's stance) plus a very short visible flight. Classification: **legitimate
under the existing rules, with a perceptual mismatch against the continuous viewport (R-V48)**.
Not an engine defect. No rendering bug found in the draw list itself.

## Paths
- `tests/test_pt4_throw_qa.py` (12 pass, 1 strict xfail `PT4-F1`)
- Exploration scripts in the session scratchpad only (not committed).

## Findings (reproduced)
- **F1 [minor, design question]** `pop/versus.py:1010-1019` (`release_sword`) and `:1048-1051`
  (`_fly_swords`): a sword stops at the room edge (`nxt[0] != sword["cell"][0]`). R-V08 says so,
  but since PT-1R the human screen is one continuous 11-column viewport, so a throw from col 7 of
  room 2 lands on col 9 in the release tick, 2 cells ahead, with room 3 drawn beyond it. From col
  9 facing right the sword rests in the thrower's own cell (`start[0] != room`, so it settles at
  `thrower.kid.cell`). Repro: `duel(a=(2,0,7,+1))`, `THROW`, tick 3: `swords == [(2,0,9)]`,
  `flying == []`. Also seat B mirrored (cols 0..2). Expected (viewport reading): keep flying; actual
  (R-V08): lands at the edge. Likely the commonest source of Saad's observation: the arena rooms
  are 10 columns, so a rival within 3 columns of either room edge in the throw direction always
  hits this. Pinned by strict xfail `test_a_throw_crossing_a_room_edge_the_screen_shows_keeps_flying`.
- **F2 [minor, observation/render]** The flight is visible for very few ticks (12 ticks per second,
  2 cells per tick, no interpolation). The human viewport (R-V48) shows a throw from col 1 on 2
  ticks (cols +3 and +5); the AI observation (R-V44, figure sight 4 columns) shows it on 1 tick.
  The sword then appears already resting. Tests: `test_the_human_viewport_shows_the_flight_...`,
  `test_the_ai_observation_shows_the_flight_for_one_tick_only`. Not a bug under R-V44/R-V48 (R-V44
  is a Saad decision, #160, hidden-information driven); a sword that is "never seen travelling"
  reads as "dropped".
- **Legitimate stops confirmed** (tests pass): wall or closed gate adjacent drops the sword at the
  thrower's feet (`test_a_closed_gate_adjacent_...`); a closed gate 3 ahead stops it in front of
  the gate; a defender in the thrower's stance deflects it and the sword lies on the defender's cell,
  adjacent when close (`test_a_deflected_throw_...`).

## Not defects (checked)
- Initial position: release on the 3rd tick (`THROW_RELEASE`), one cell ahead, then 2 cells per tick.
- Facing at release: a throw queued after a turn flies the way the rival now faces; after a run
  the throw starts from the cell reached (`RIGHT` then `THROW`: stood at col 2, flew right).
- Both seats symmetric (B throws left from col 7, mirror of A). Same seed twice identical.
- Player animation: `_plan("throw", 8)`; the sword leaves in the plan's frame 3 of 8.
- TR-2: its macro vocabulary (`agents/macros.py:35`, `agents/rl/encoder.py:26`) contains no throw,
  so TR-2 never throws; Saad's observation is human-seat. The scripted `weapon_baseline` throws
  only at 3 to 6 cells on the same row, through the same legal `THROW`, so it hits F1 only near an edge.
  All seats use the same `Duel.release_sword`; no seat-specific rule.
- PT-2 (`_flier_clears_lunge`, f1b3c13) only concerns lunge contacts in `_contacts`; thrown swords go
  through `_sword_meets`. No effect (and f1b3c13 is already in the base).
- Input handling: THROW is legal only standing with the sword drawn; a held key re-sends it (`play.py:129`
  / `web/bridge.py:95`), a released one lapses (`release`, #93), which gives no throw rather than a drop.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Reproduce deterministically with frame-by-frame state | Met | `flight()` traces in `tests/test_pt4_throw_qa.py` |
| 2 | Both seats, TR-2 and scripted baseline, same rules | Met | seat B test; TR-2 has no throw macro; one `release_sword` |
| 3 | Classify engine / rendering / legitimate, cite rows | Met | R-V08, R-V44, R-V48 (`docs/RULE_SOURCE_MAP.md:142,180,184`); `pop/versus.py:1008-1062` |
| 4 | PT-2 effect checked | Met | no effect (contacts vs `_sword_meets`) |
| 5 | Reproduction tests, strict xfail for suspected defect | Met | 12 pass, 1 strict xfail |
| 6 | Visual evidence (draw-list or capture) | Partly | visibility counted from `observe`/`display_observation`; no pygame or browser capture taken |
| 7 | No production, weight, H7, heldout change | Met | only `tests/test_pt4_throw_qa.py` and this report added |

## Tests run
```
uv run pytest tests/test_pt4_throw_qa.py -q
12 passed, 1 xfailed in 0.08s
uv run pytest tests/test_swordplay.py tests/test_t28_fix3.py -q -k "throw or flying or sword"
29 passed, 2 deselected in 0.14s
```
Load average at the time: 3.97 (targeted tests only; no full suite).

## Known limitations
No pygame or browser capture; unfalsifiable from the engine whether Saad hit F1 or F2 (or both). Not
checked: guards adjacent to the thrower, ledge cases (unsupported start cell), knocked-down thrower,
throw cancelled during wind-up by a hit (frames 1 to 2 of 8).

## Unresolved findings
F1, F2 (design, not defects).

## Requested next action
Orchestrator: put F1 and F2 to Saad. Options for him: (a) keep R-V08 and accept; (b) let a sword cross
a room edge into a linked room (rule change; needs a row in `RULE_SOURCE_MAP`, a failing test first,
and Gate 2 because it changes what the AI can see in R-V44); (c) render-only, such as a sword trail
or a longer flight display (no rule change). Then the strict xfail flips only for (b).

## Student decision required
Should a thrown sword cross a room edge that the continuous screen shows as open floor (F1), and
should the flight be drawn for longer than two ticks (F2)? Not answered here.
