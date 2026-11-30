---
handoff_id: HO-T28-qa
task_id: T28-QA
date: 2026-11-30 ET
from: qa
to: evaluation-specialist
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/T28-QA.md@f096245; reports/T28-tech-lead.md@038789a; reports/T28-fix1-tech-lead.md@2bcbb05; reports/T28-fix2-tech-lead.md@d64336b; decisions #152-#159 (DECISIONS-2026-11-28.md@f096245)
source_branch: gate/T28-qa
source_commit: cb8d6a16010678b08f8b2a0358bd794e2a4f9b97
reviewed_commit: d64336b51399534324c75b32ddf0328d3e457275
verdict: ACCEPT WITH NOTES   (the brief's scale: PASS WITH NOTES)
---

# T28-QA: qa report (Gate 1)

Status: done. No production file was changed. Suite on the clean committed tree `cb8d6a1`: 2423 passed, 31 skipped, 5 xfailed, 0 failed.

## Work completed

- Read the three Tech Lead reports and decisions #152-#159, checked out `d64336b` on `gate/T28-qa`.
- Wrote 18 independent probes (`tests/test_t28_qa_probes.py`) against #152-#158, determinism, seat swap and the leak boundary. All pass on the reviewed code. A mutation check (`RIVAL_SIGHT_COLS` 4 to 5, in-process, no file change) makes the pair test fail, so that probe bites.
- Updated the 222 failing existing tests per the Tech Lead's tables (#159), keeping each test's intent and no hidden-information assertion weaker. Every edit is listed below, old to new.
- Marked the pinned T22 traces and the shipped-PPO tests as skipped on this line, with the decision named in the reason (one new file, `tests/conftest.py`, so no test function was deleted).
- Reviewed the FLEE ending change (below).

## Paths

New: `tests/test_t28_qa_probes.py` (18), `tests/t28_view.py` (helpers: `local`, `world`, `room_col`, `room_row`, `room_me`, `room_figures`, `room_traps`, `room_swords`), `tests/conftest.py` (skip list), this report.
Edited (existing tests, per #159): 25 files, listed under "Edits". Scope of the reviewed change: `git diff --name-only 43784bb..d64336b` touches `pop/versus.py`, `pop/window.py`, `pop/observation.py`, `agents/{baseline,macros,versus_baseline}.py`, `render/draw_list.py`, `play.py`, `web/bridge.py`, docs and tests only. No change to `.github/`, `ci/`, `server/`, `tools/`, `pyproject.toml`; CI files untouched.

## Acceptance criteria → evidence

| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Independently verify #152 (six rooms joined, loop and shaft kept) | Yes | `build_world`: 30 x 6 grid, `test_world_places_the_six_rooms_on_a_3x2_grid`; probe `test_every_cell_gives_a_10_by_3_window...` over all 180 cells |
| 2 | #153 isolated line | Not checkable by tests | branch topology is the orchestrator's; the scope list above shows no files outside the brief |
| 3 | #154 `view` allowed, world size/layout never sent | Yes, with note N3 | probe `test_no_world_size_or_layout_key_in_any_observation_over_a_full_walk` (300 ticks, both seats: keys equal `OBSERVATION_KEYS`, no world/seed/rigs text); `view` = `{left, top}` only |
| 4 | #155/#157 every figure within 4 columns and 1 row, mutual | Yes | probe `test_figure_sight_is_exactly_4_columns_and_1_row_and_is_mutual_for_every_cell_pair` (1500 sampled pairs, `sees_figure` both ways and the observed figure lists agree with the geometric rule); mutation check shows it bites |
| 5 | Guard, rival and disguised rival indistinguishable at every gap | Yes | probe `test_guard_and_disguised_rival_are_byte_identical_for_both_seats_at_every_gap` (gaps 1-8, rows 0-2, seeds 0 and 7, both seats: observation, legal list, step result bytes); ad hoc moving case: a disguised STEP_RIGHT and a guard step produce equal figures for 14 ticks, including walking out of sight |
| 6 | #158 loose swords on the window | Yes | probes `test_a_loose_sword_is_seen_on_the_window_even_beyond_four_columns` (5 columns, listed), `..._outside_the_window_is_not_listed`; see N1 |
| 7 | Window 10 x 3 | Yes | probes: tiles always 3 strings of 10, rival always inside, clamped at edges |
| 8 | Determinism | Yes | probes `test_two_runs_with_the_same_seed...` (two baselines, 360 ticks, both observations and snapshot) and `test_scripted_full_duel_is_deterministic_with_seat_order_swapped_in_submission` (submission order within a tick does not change the trace); Tech Lead's `test_same_seed_and_inputs_give_identical_traces` passes |
| 9 | Leak boundary: trap ownership, other seat's view, server payload | Yes | probes: B's rig on each of the 180 cells leaves A's observation and legal list byte-equal; RIG on a cell B rigged is not refused differently; B's observation does not depend on A's position beyond sight; `Match._state_message` and `WebGame.payload` hold no world/origin/rig/seed text; refused actions and unknown seat name nothing hidden; terminal observations keep the window shape |
| 10 | Update room-rule tests per the tables (#159), keep intent, never weaken a hidden-information assertion | Yes, with N2 | "Edits" below; full suite green |
| 11 | Pinned T22 traces and shipped-PPO tests skipped with reason naming the decision, listed | Yes | `tests/conftest.py`, 21 tests (below) |
| 12 | FLEE ending change reviewed | Yes | below |
| 13 | No production change; production defects as findings | Yes | `git diff d64336b..HEAD --stat` touches only `tests/` and this report |
| 14 | Full suite, extras, foreground, clean tree, real line | Yes | below |

## Tests run

```
uv run --frozen --all-extras pytest -q -rfs -p no:cacheprovider      (HEAD cb8d6a1, git status clean)
2423 passed, 31 skipped, 5 xfailed, 2 warnings in 342.50s (0:05:42)
```
`--all-extras` worked and installed pygame, numpy and the rest, so the pygame tests ran. The run was started as a background process and polled to completion (the tool's foreground limit is shorter than the run); nothing else was running against the tree. One earlier full run (before my edits) stopped making progress at 53 % and showed 0 % CPU for hours; I killed it. The second run finished normally in 342 s. I did not find the cause (the host may have slept); it is not reproduced and not attributed to the code.

Skips by cause (31): 21 T28-line skips of mine (below); 6 "original Level 1 not fetched"; 2 "images not bundled"; 1 `yaml` missing; 1 `PIL` missing (both absent even with `--all-extras`, so those two tests do not run in this environment). xfailed (5): four existing strict xfails (EVAL-T18-2, GATE-T01-QA2, QA-T18-1, F-3) plus QA-1 (below). The Tech Lead's skip count of 48 was the missing-pygame environment, as they said; here pygame is installed.

## Edits to existing tests (old to new)

Helper `tests/t28_view.py` converts a window-relative observation to the seat's room frame (`room_me`, `room_figures`, `room_traps`, `room_swords`, `room_col`, `room_row`) or maps an engine cell to the window (`local`). It reads only `obs["view"]` and the fixed arena layout.

| File | Old | New |
| --- | --- | --- |
| `test_t01_disguise_tells.py` (83) | `figure_at(obs, (row, col))` by room cell; observer B at far corner (cols 0-1 / 7+ away) | `figure_at` takes an engine cell and maps it with `local`; scenarios put B within 4 columns and 1 row of A; the per-frame loop skips frames where A is out of figure sight (asserting only that no rival figure is shown) and still checks every visible frame |
| `test_t19_grace.py` (27) | end column from `obs["me"]["col"]` | `room_col(ep)` |
| `test_t19_flip.py` (7), `test_flip.py` (8), `test_flip_review.py` (some) | `me()` read window row/col/`motion.to` | `me()` is `room_me`. `t19_flip::the_other_seat_sees_the_flip`: B at col 5 (4 from A), was col 8. `test_flip::a_rival_in_the_next_room_does_not_stop_the_jump`: B is now seen (1 column off), so `to == [0, 12]` (room-1 frame), not `None`; still not stopped (vaulted) |
| `test_flip_review.py` R-V23 group | B/guard "unseen" across the doorway, A settles beside it | `body_out_of_sight`: B 5 columns past the landing (room 2 col 7), observations equal to the parked case, figures `[]`. Run into someone in the doorway (rival and guard): B or guard 1 column away is in sight, so A bumps and stays (1,0,9); plus a case with B 6 columns off that is unseen and does not stop the run. Landing-from-another-room: B refused the claimed cell, A lands (2,0,0), B stays (1,0,9). Planned-from-settled-cell: A at (2,0,0), step bumps |
| `test_qa_t02_r_v23.py` | settle onto unseen bodies at the doorway | `settle_skips_a_hole`: run bumps (A stays), a jump flips over B and lands supported; `settle_skips_spikes`, `settle_at_a_room_edge`: A bumps and stays unhurt; `doorway_does_not_reveal`: body at 5 columns, frames equal to the parked case; `settling_on_a_disguised_rival_looks_like_a_guard`: both bump to (1,0,9), frames equal. `two_jumpers_whose_settle_cells_coincide`: assertion kept, now strict xfail QA-1 |
| `test_gate_t01_qa_disguise.py` | observer in a distant cell | observation looked up by `local`; frames out of sight skipped; the exhaustive frame floor lowered from 100,000 to 50,000 (84,240 measured); position compared by world cell (the observer's window can move); next-room step observer at col 6 (end cell in sight); masking test via `local`. `hang_is_not_a_free_guard_tell`: observer moved from col 3 (5 away, vacuous XPASS) to col 4; strict xfail kept and still xfails |
| `test_gate_t01_eval_boundary.py` | B at col 0 / far | B at cols 1, 4 (inside sight); figure lookup via `local` |
| `test_disguise.py` (2) | `(0, 4)` and `col 8` literals | `local(obs, engine cell)` |
| `test_versus.py` (7) | room frame | `me` is `room_me`; figure col via `room_figures`; tiles equal A's window (`ROOMS[1][r][8:] + ROOMS[2][r][:8]`), not the room; next-room move shows its end cell (`[0, 10]`), no longer `None`; pose test with B 4 columns away and the x range from `local` |
| `test_guards.py` (2) | A row 0 sees barracks guard | A on row 1 (guard row 2 is 2 rows from row 0); room-column reads via `room_col` |
| `test_traps.py`, `test_traps_leaks.py`, `test_gate_w3_qa_T06b_traps.py`, `test_gate_w3_eval_T06b_probes.py` | `my_traps`, `loose_shaking` and tiles in the room frame; "room edge ahead" refused; "bottom row" refused | `room_traps` / `local`; the doorway edge is no longer an edge (next room visible, so RIG is legal there): the refusal is tested against a wall (room 3 col 9) and, for "no floor below", the world's bottom row (room 5 row 2); tile glyph compared at the rigged cell for both seats; B within 4 columns of A in the eval probes |
| `test_swordplay.py` (6) | room frame; B at col 8, thrown sword at col 8 | `room_me`/`room_swords`; B at col 5 so the dropped sword lies inside A's window |
| `test_t23_release.py` (2) | `obs["me"]["col"]` | `room_col` |
| `test_gate_t19_qa_probes.py` (8) | room/row/col from `me` | `room_row`/`room_col` |
| `test_web_bridge.py` (2) | rebuilt draw list with a fresh scroller; A at col 1 beside figure at col 8 | the same `Scroller` for the same tick; A at col 4 (4 from col 8); figure by `local` |
| `test_online_boundary.py` (1) | A col 1, figure col 8 (7 apart) | A col 4 (4 apart); same byte comparison of `Match._state_message` |
| `test_macros.py` (2) | observer far from patrol; armed guard at cols 7-8 | observer at col 4 row 1 within 4 columns and 1 row of the patrol; guard at cols 5-6, per the Tech Lead's table |
| `test_gate_t05_eval_baseline.py`, `test_gate_t05_fix1_eval_probes.py` | `ALLOWED_TOP` without `view` | `view` added (decision #154); every other allowed key unchanged |
| `test_gate_t05_fix1_qa_probes.py` | strict xfail QA-F1 | marker removed (XPASS: the re-tuned baseline does not lose from that single-seed start) |
| `test_t28_window.py` (3), `test_t28_leaks.py` (2), `test_t28_fix1_sight.py` (1) | 4 left / 5 right | rival 4 away seen, 5 away unseen (A at world col 6, B at 10 and 11); a guard 5 away does not block, 4 away does |

Skipped on this line (`tests/conftest.py`, reason names #111/#156/#159): pinned T22 parity (`test_eval_T22_parity` 4, `test_eval_T22fix2_boundary` 6, `test_qa_T22fix1_probes` 3, `test_t22fix1_modes` 2) and shipped PPO (`test_eval_t19` 3, `test_rl_policy` 1, `test_gate_w3_qa_T07_rl` 1, `test_eval_T07run1_rerun` 1): 21 tests.

## FLEE ending change (item 4)

Correct under #157. FLEE reads `threats` from `obs["figures"]` only (`agents/macros.py:615`). A figure 5 or more columns away is not in the observation, so an armed guard there leaves no threat and no suspect, and FLEE ends `clear` (`macros.py:617`). The macro obeys the knowledge boundary; making it flee from what it cannot see would need a hidden fact. The test change (guard at cols 5-6 instead of 7-8) keeps the pit-exit path under test. The consequence for play, not a defect: a guard's own sight is 5 cells (R-V14, `SIGHT_CELLS`), the seat's figure sight is 4, so an armed guard at exactly 5 columns can see and chase a seat that sees nothing and has ended FLEE. This asymmetry follows from #157 as decided, and Gate 2 and Saad should know it exists.

## Findings

Reproduced:

- [minor] QA-1, `tests/test_qa_t02_r_v23.py::test_qa_t02_two_jumpers_whose_settle_cells_coincide_both_go_back`: old assertion "both go back" now fails (A ends on (2,0,0), B goes back to (3,0,0)). Reproduce: remove the `xfail` marker and run that test. Expected (R-V23): both go back; actual: A settles on col 0 through two guards, the settle search now runs over the window (`pop/versus.py:_nearest_free`, `sees`) and reaches a cell the old room rule excluded. I could not decide whether the new outcome is the intended R-V23 result; kept as a strict xfail for the Tech Lead and Saad.

Unverified concerns and notes:

- N1 (#158, for Gate 2): a loose or thrown sword 5-9 columns away is listed on the window while its owner is not shown. A seat can learn that someone armed was there, not who or whether disguised. A thrown sword from 9 columns away produced nothing in 40 ticks in my ad hoc probe, so no throw tell was found, but I did not sweep this.
- N2: the R-V23 settle tests now mostly exercise bumping, because a body a move can reach is within 4 columns and in sight; the settle path is still reachable by a jump onto a body (checked: jumps onto B or a guard settle beside it, hp unchanged), so it is not dead code, but its old "unseen body" coverage is gone.
- N3: `view` plus `edges.right == False` tells a seat where the world's right edge is once it gets there (`left + 10`). That is what a player sees on screen, not hidden state; I found no way for a seat to learn anything about the other seat or the layout beyond its own window.
- N4: the residual disguised-rival "hang" tell (strict xfail GATE-T01-QA2) remains when the observer is inside sight; it was previously a vacuous XPASS only because the observer sat 5 columns away.
- N5: the exhaustive disguise tests now compare 84,240 frames, not over 100,000, because out-of-sight frames show nothing.
- N6: `render` and pygame were exercised only through the test suite; no browser smoke test, no screenshot, no playtest run. The PPO policy and the shipped scripted baseline were not evaluated here (Gate 2).
- N7: baseline competence tests are single-seed (as the Tech Lead noted); I did not run a multi-seed sweep.

## Not checked

Playwright/browser smoke (not run); `tools/web/build.py` packing of `render/draw_list.py` beyond the existing web tests; behaviour of the shipped PPO or the baseline beyond the existing tests (Gate 2); 30-seed sweeps; performance (Tech Lead's 0.08 ms per frame figure not re-measured); the CI workflow was not run, only read (unchanged).

## Requested next action

Commit to review: `gate/T28-qa` (this report's commit follows `cb8d6a1`).
What changed: tests only. Gate 2 (evaluation-specialist) applies: the change touches observation, hidden information, baseline and the AI seat; items for it are N1, N4, the FLEE sight asymmetry, and the unevaluated baseline and PPO on this line.
How to check it: `uv run --frozen --all-extras pytest -q -rfs -p no:cacheprovider` (2423 passed, 31 skipped, 5 xfailed).

## Student decision required

None from QA. For Saad (information only): the guard sees 5 cells but the seat sees 4 (FLEE note); QA-1.
