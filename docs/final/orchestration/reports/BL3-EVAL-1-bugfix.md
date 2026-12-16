---
task: BL3
defect: BL3-EVAL-1 (with BL3-QA-4)
cycle: 1
to: qa
status: fixed
consumed: docs/final/orchestration/reports/BL3-eval.md@e5ef082 (origin/gate/BL3-eval), reports/BL3-qa.md (QA-2, QA-4)
branch: task/TUT-1 (from a3753e3)
---

# BL3-EVAL-1 bug fix, cycle 1

Files changed: `server/baseline_trio.py`, `tests/test_bl3_baselines.py` (new tests appended; no existing assertion edited).

## Root cause
1. `SkirmisherBaseline.choose`: `if False and disarmed(...)` switched the flee branch off (also BL3-QA-4). A disarmed seat with an armed figure within reach never ran; it fetched into the figure.
2. `SkirmisherExecutor._do_strike`, `dist < KEEP_MIN`: it stepped back one cell (`_back_away`), the closer followed and hit it. Step-and-follow cost hearts (seen in a seed 20 trace as repeated STEP_RIGHT/LEFT while an armed rival stayed at one cell).

## Repair
- Flee branch live (`THREAT` 2 to 3 cells: a disarmed seat runs from an armed figure within three cells, then fetches).
- At one cell from the target the Skirmisher fights as spk4 does; the unused `_back_away` is removed. The throw band, the stance change before a blocked throw and the fetch after a throw are unchanged, so the style (throw, keep clear, fetch) is kept.
- QA-4: dead branch gone; docstring now says two to four cells (the code band; the window shows four columns) and describes the flee branch.

## Measurements (arena starts, both seats, 1800 frames; no H6/H7, no training)
Wins/losses, seat A then seat B, Skirmisher vs opponent.

| range | vs baseline | vs baseline-weapon-spk4 |
| --- | --- | --- |
| before, seeds 20-39 | A 11/9, B 5/15 (16/40) | A 2/18, B 9/11 (11/40) |
| after, seeds 20-39 (fix seeds) | A 18/2, B 12/8 (30/40) | A 16/4, B 9/11 (25/40) |
| after, seeds 40-59 (not used for the fix) | A 18/2, B 14/6 (32/40) | A 14/6, B 8/12 (22/40) |

Tuning scenarios (seeds 1, 2, both seats, 92 duels): vs baseline 54/29/9 draws; vs spk4 41/43/8 (parity). Seat B against spk4 is still under half (8/20 on fresh seeds) but both seats together are above half; Hunter and Disarmer stay stronger (17-19 of 20). Throws still rarely occur in the arena starts (opponents arrive within one or two cells); the Gatehouse test with a four-cell gap still throws. Capability here comes mostly from the live flee and from not dancing at one cell, not from throwing.

## Tests added
- `test_skirmisher_wins_at_least_half_the_arena_duels_in_both_seats[baseline|baseline-weapon-spk4]`: seeds 40-59, both seats (40 duels), at least half wins. Not the fix seeds.
- `test_skirmisher_flee_branch_is_live_and_no_dead_branch_remains`: AST check for constant conditions, and FLEE is chosen in arena duels on seeds 20-29.

## Suite
`uv run --all-extras pytest -q` on a clean tree (waited for completion): `4846 passed, 71 skipped, 49 xfailed, 30 warnings in 843.36s (0:14:03)`.
(`uv run pytest -q` without extras fails collection on missing numpy and websockets, unrelated to this change.)

## Not done
No browser or Pyodide run; seat B vs spk4 not above half; the four-cell standoff (QA-1) untouched.
