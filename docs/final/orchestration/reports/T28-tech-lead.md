---
handoff_id: HO-T28-tech-lead
task_id: T28
date: 2026-11-30 00:30 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/T28.md@a46dab4 (with its 2026-11-29 dispatch note); reports/T27-tech-lead.md@7bca2b0 (option b); decisions #108-#111, #152, #153
source_branch: task/T28
source_commit: 76c744f8dc2c255c1dd5e43de0bfe91e20d1015e
reviewed_commit: n/a
verdict: n/a
---

# T28: tech-lead report

Status: partial. The window, its leak tests, the renderers, the server message and the rule rows are
built and pass. The full suite is **not green: 215 existing tests fail**, because they assert the
old room rule or room-relative coordinates (listed below). I did not edit them (brief). The
scripted baseline works again but is weaker in guard fights (listed).

## Work completed

- One world grid over the six rooms (`pop/window.py`): rooms keep their layouts, links and
  `(room, row, col)` addressing; they are placed on a 30 x 6 grid by following the links, so the
  3x2 loop and the shaft stay (#109). `tools/check_arena.py` still reaches all six rooms.
- One visibility predicate, `Duel.sees(seat, cell)`: the 10 x 3 window centred on the seat's own
  rival (4 columns left of it, 5 right, 1 row above and below), clamped at the world edges (#110).
  It depends only on that rival's cell. It feeds `observe` (tiles, state lists, figures, swords,
  `my_traps`, guard meters, `motion.to`), `legal_actions` (RIG: ahead cell and the floor it falls to
  must be in the window), `Rival.blocks` / `_can_vault`, R-V23 settling, R-V25 masking and both
  renderers.
- The observation is window-relative (rows and columns index the 3 x 10 `tiles`), plus a new key
  `view` = `{"left", "top"}` (the window's position on the world grid, so a renderer can scroll),
  and `edges` now means "the window could scroll further that way". `room` stays the opaque label of
  the rival's own room. The world's size and layout are never sent.
- Renderers: `Scroller` + `shift_draws` (in `render/draw_list.py`) ease the window's own picture by
  under one cell as the window moves; the uncovered strip stays black, the hearts do not move, and
  nothing outside the window is drawn. Used by `play.py` (pygame, checked by a dummy-driver
  screenshot) and `web/bridge.py` (draw list; the canvas clips). The server message is the same
  per-seat payload, so it carries one window only.
- Baseline: `agents/macros.py` SEARCH now explores by what the window has shown (it remembers cells
  by the `view` origin) rather than by room label.
- Rule rows R-V37 to R-V40 in `docs/RULE_SOURCE_MAP.md`; tests first (`0b5c242`, committed failing).

## Paths

New: `pop/window.py`, `tests/test_t28_window.py` (21), `tests/test_t28_leaks.py` (4),
`docs/agent-sessions/T28-scrolling-window.md`, this report.
Changed: `pop/versus.py`, `pop/observation.py`, `render/draw_list.py`, `play.py`, `web/bridge.py`,
`agents/macros.py`, `docs/RULE_SOURCE_MAP.md`.
Scope check: `git diff --name-only 43784bb..HEAD` lists only these. No `tools/**` or existing test
was touched.

A note on a path I could not use: the web bundle packs a fixed list of render modules
(`tools/web/build.py` `RENDER_MODULES`, outside this task's writes). A new `render/scroll.py` broke
`test_web_build` / `test_web_rival` / `test_t22_modes` (module missing from the zip), so the scroll
code lives in `render/draw_list.py`, which is already packed. Moving it to its own module needs a
one-line `tools/web/build.py` change and a brief that permits it.

## Acceptance criteria → evidence

| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Window and leak tests pass, both seats, local and server | Yes | `tests/test_t28_window.py`, `tests/test_t28_leaks.py`: 25 passed (window geometry; tiles across a doorway and a room below; figures, swords, rigs, meters at the edge; RIG legality; blocking; R-V25 at the edge; other seat's view unchanged; `WebGame` payload and `Match._state_message` carry only the window, no world key) |
| 2 | Same seed + inputs = identical traces | Yes | `test_same_seed_and_inputs_give_identical_traces` (240 ticks, both seats' observations and the snapshot) |
| 3 | Suite result on a committed clean tree + room-rule tests to update | Result below; list below | tree clean at `76c744f` (code last changed at the commit before it; docs only after) |
| 4 | Training plan, no weights | Yes (plan below) | no run, no weights produced |

## Tests run

```
uv run --frozen --extra train --extra online pytest -q -p no:cacheprovider      (git status clean, HEAD 76c744f)
215 failed, 2187 passed, 11 skipped, 4 xfailed, 2 warnings in 320.26s (0:05:20)
```

`--extra train --extra online` is what CI uses (`.github/workflows/ci.yml`); plain `uv run pytest -q`
fails at collection on a missing `numpy` in this worktree. On the unmodified base (a `git archive`
copy of 43784bb, no `.git`) the same command gave `6 failed, 2289 passed, 52 skipped, 5 xfailed`; the
6 are the tests that need `.git` (an artefact of the archive, not of the code), so I take the base to
be green.

## Existing tests that assert the room rule (old -> new), not edited

All 215 are in the files below; I list them by cause. Two changes cause nearly all of them:

- **C1, coordinates.** Old: `obs["me"]`, `figures`, `swords`, `my_traps`, `suspicion`,
  `motion.to` and `tiles` are in the rival's own room, so a rival at `(2, 0, 7)` reports
  `row 0, col 7`. New: they are window-relative. The rival is at window column 4 (columns 0-9
  only when clamped at the world's left/right edge) and window row 1 (row 0 or 2 only when
  clamped at the top/bottom), and `tiles` is the window, not the room.
- **C2, visibility.** Old: a rival, guard, sword, rig or landing cell in another room is out of
  sight. New: it is in sight iff it lies in the window (so the next room, or the room below, is
  visible and the far end of a long room may not be).

| File (failing count) | Cause | Old -> new |
| --- | --- | --- |
| `test_t01_disguise_tells.py` (83: every `test_disguised_figure_motion_effects_are_guard_effects[...]`, `_waiting_is_observed_like_a_paused_guard`, `_undisguised_rival_motion_is_unchanged`) | C1 | `figure_at(obs, cell)` looks the figure up by room cell; new: by window cell (the observer's own window offset) |
| `test_t19_grace.py` (27), `test_t19_flip.py` (7), `test_flip.py` (8), `test_gate_t19_qa_probes.py` (8), `test_t23_release.py` (2) | C1 | expected end column `start + 3*facing` (room column) -> the window column, which stays 4 until a clamp; compare the world column (`view.left + col`) or the engine cell instead. `test_flip.py::test_a_rival_in_the_next_room_does_not_stop_the_jump` is also C2: a rival in the next room within the window now stops the jump (R-V22 vault only flies over a body the window shows; it is shown) |
| `test_versus.py` (7: `test_rivals_start_at_their_arena_starts`, `_cannot_pass_through_each_other`, `_running_into_one_cell_at_once_both_stay_out`, `test_observation_fields`, `test_observation_names_no_seat_and_shows_no_other_room`, `test_a_move_ending_in_another_room_does_not_show_where`, `test_versus_pose_follows_the_move_in_progress`) | C1, C2 | start row/col; `tiles == room`; "no other room is shown" -> "only the window is shown"; a move ending in the next room now shows `to` if the window contains it, else `to: null` |
| `test_flip_review.py` (7), `test_qa_t02_r_v23.py` (8) | C2 | R-V23: "a body or landing cell in another room never stops a move; the mover settles in the room it arrived in" -> "a body or landing cell outside the mover's window never stops a move; the mover settles on the nearest free cell of its row inside its new window". Tests built around a doorway (`..._does_not_reveal_who_stands_there`, `..._at_a_room_edge_stays_in_the_room_it_arrived_in`) need their setup moved so the body is outside the window (e.g. 6+ columns away) |
| `test_gate_t01_qa_disguise.py` (4), `test_gate_t01_eval_boundary.py` (2), `test_disguise.py` (2: `test_the_other_seat_sees_a_disguised_rival_exactly_as_a_guard`, `test_suspicion_is_shown_only_to_the_suspected_seat`) | C1, C2 | R-V25 "a disguised rival's move that ends in another room is masked" -> "a move that ends outside the observer's window is shown with `to: null`, as a guard's step off the window edge is; masked only if a guard could not show the move" (see R-V39); suspicion meters and figures by window cell |
| `test_traps.py` (6), `test_traps_leaks.py` (1: `test_each_seat_lists_only_its_own_rigs`; `test_a_rig_is_listed_only_while_its_owner_is_in_that_room` still passes), `test_gate_w3_qa_T06b_traps.py` (3), `test_gate_w3_eval_T06b_probes.py` (2) | C1, C2 | R-V34: `my_traps` "in the current room", RIG needs a floor below "in this room" -> in the window (a rival on a bottom row now sees the room below, so `RIG` is legal where it was refused: `test_traps.py:53`, `test_illegal_rig_at_room_edge_is_refused...`); rig coordinates window-relative |
| `test_swordplay.py` (6), `test_guards.py` (2: `test_rivals_cannot_walk_through_a_standing_guard...`, `test_guards_are_figures_only_in_their_room_and_look_like_any_figure`) | C1, C2 | positions in assertions; "guards are figures only in their room" -> "only in the window"; `test_thrown_sword_stops_at_the_room_edge` still describes the physics (sword flight is unchanged and room-bound) but its observed cells are window-relative |
| `test_gate_t05_eval_baseline.py::test_gate_t05_eval_baseline_reads_only_this_seats_visible_fields`, `test_gate_t05_fix1_eval_probes.py::test_gate2_fix1_baseline_reads_only_visible_fields_over_full_duels` | schema | `ALLOWED_TOP` (set of observation keys the baseline may read) gains `view` |
| `test_web_bridge.py::test_payload_is_derivable_from_the_human_seats_observation_only` | display | the test rebuilds the draw list from the observation alone; the draw list now also depends on the per-seat `Scroller` state (display only). Pass the same scroller (or a fresh one for the first tick) |
| `test_versus_baseline.py::test_the_baseline_does_not_die_to_a_lone_guard_from_a_guard_room_start[5]`, `test_gate_t05_eval_baseline.py::..._survives_a_guard_room_start[5]`, `test_gate_t05_qa_probes.py` (2: `..._by_fighting_a_guard[14-...]`, `[16-...]`), `test_gate_t05_fix1_qa_probes.py` (2: `test_qa_fix1_default_start_vs_wait` 3/6 wins vs needs 4, `test_qa_fix1_baseline_does_not_lose_to_wait_from_a_random_start`) | competence | not a room-rule assertion: the scripted baseline now loses guard fights it used to survive (it walks into the next room's guard while searching; flee was tuned for one room). Needs baseline re-tuning for the window (new task), not a test edit |
| `test_eval_T22_parity.py` (4), `test_eval_T22fix2_boundary.py` (6), `test_qa_T22fix1_probes.py` (3), `test_t22fix1_modes.py` (2) | pinned traces | game path vs runner path parity: in 720 frames the new duels reach a knock-down, where the runner skips a seat with no legal input and the game path submits (and is refused). Both paths are individually deterministic; the parity pin needs a scenario that does not reach a knock-down, or an update to the pinned duels |
| `test_eval_T07run1_rerun.py`, `test_eval_t19.py` (3), `test_rl_policy.py::test_pure_python_logits_equal_the_numpy_forward_pass_on_200_observations`, `test_gate_w3_qa_T07_rl.py::test_parity_holds_over_200_observations...` | shipped PPO | pinned results of the shipped policy on the old arena (wins 96 of 120, 24/0/8/0 vs 30/2/0/0), and two tests that collect 200 observations but get 132 because duels now end sooner. The weights are untouched; their meaning is now wrong (see AI notes). Re-evaluate after retraining |

## Findings

- [major, for QA/Eval] The shipped PPO weights and the scripted baseline were built for one-room
  views. Both still run (the encoder's 251 features and 3 x 10 tile block are unchanged in shape), but
  their behaviour on the window is unmeasured except the failures above. No evaluation, no H6 run, no
  held-out claim was made.
- [major] Asymmetric window. A 10-wide window cannot be centred; the rival sees 4 columns left and 5
  right. Two rivals exactly 5 columns apart on one row: the one on the left sees the other (5 to its
  right), the other does not see it (only 4 to its left). No move is affected (moves and blocks act
  on adjacent cells), but visibility is not symmetric at that one distance.
  Needs Saad's word if he wants symmetry (e.g. two 5-wide halves, or widening to 11).
- [minor] `obs["view"]` gives a seat its absolute position in the world grid. It is its own position,
  not other-seat or layout data, and the world's size is never sent, but it is a schema addition
  beyond #110 and needs the orchestrator's and Saad's eye (CQ-1). The encoder does not read it.
- [minor] `obs["room"]` is still sent (opaque hash of the rival's own room). It is what the baseline's
  and the encoder's room memory keys on. Removing it is a schema change I did not make.
- [minor] Sword flight, pushes, kicks, and a guard's patrol and sight stay room-bound (they are
  physics, not visibility), so a thrown sword stops at a room edge that is now visibly continuous.
- Not verified: web page in a browser (no JS run beyond the Python draw list); pygame only by one
  dummy-driver screenshot; no playtest.

## Known limitations

- 215 existing tests fail (listed). QA and the authors update them (as with #85/#99).
- The baseline is weaker, the PPO policy is out of distribution (see below).
- Performance: baseline-vs-baseline, my rough timing is about 0.08 ms per frame against about 0.05 ms
  before (single run, estimate). The window predicate is called per `blocks`; fine for play, a cost for
  training.

## Unresolved findings

The asymmetric window and `view` in the observation are open for Saad (above).

## PPO and training plan (no training run, #111, #152)

- **Shape change:** none in size. `N_FEATURES` is 251 before and after, and the tile block is still
  3 x 10 x 5. What changed is meaning: the tile grid is the window not the room; `me_row`/`me_col` are
  window-relative (column about 0.44 almost always, row about 0.5); `edge_left/right` mean "can scroll";
  `rooms_seen` / `in_room` count own-room label changes, which now happen mid-run. The shipped weights
  (`ppo-run-1`) are therefore invalid for this line and are not used by any new claim.
- **Plan if Saad approves** (his call; #111 asks for runtime and cost first):
  1. Optional, small, before training: encoder v2 that drops `rooms_seen`/`in_room` and adds a coarse
     "unseen strip" feature. Needs approval (CQ-1, changes the learner's input).
  2. Retrain with the existing `python -m tools.rl.train` (PPO, stdlib policy export, numpy only in
     training), same self-play mix, 5,100 s wall-clock cap (85 min; course cap 90). Runtime is that cap
     by design. Earlier measure: about 0.34 s per untrained early-ending duel on an Apple M4; the window
     adds roughly 1.5x per-frame cost in my rough timing, so expect about a third fewer episodes in the
     same cap. One run is one local machine, no API calls, no provider: cost $0 in credits.
  3. Re-baseline: retune the scripted baseline for the window first (guard fights), since the policy
     is trained against it. Then rerun the scenario suite and the held-out H6 with a new seal, and a
     fresh evaluation before any claim.
- Nothing was run. No weights were produced or changed.

## Requested next action

Commit to review: 76c744f8dc2c255c1dd5e43de0bfe91e20d1015e on task/T28 (the report commit follows it)
What changed: a seat sees a 10 x 3 scrolling window over the six joined rooms instead of its own room;
one predicate decides visibility everywhere; observation is window-relative with a `view` origin;
both renderers scroll smoothly; the baseline's SEARCH explores the scrolling world; rule rows R-V37 to
R-V40.
How to check it: `uv run --frozen --extra train --extra online pytest -q -p no:cacheprovider
tests/test_t28_window.py tests/test_t28_leaks.py` (25 pass); then the full suite (215 expected failures,
listed above); `PYTHONPATH=. uv run python tools/check_arena.py`; screenshot:
`uv run --extra play python play.py ARENA --versus --placeholder --screenshot /tmp/x.png --keys "A:RIGHT,A:RIGHT"`.
What I am unsure about: the asymmetric window; `view` in the observation; whether to re-tune the
baseline inside T28 or as its own task; the exact list of failing tests (I grouped by cause and
sampled the first assertion of each group, I did not read every one); display smoothness was seen in
one still frame only.
Touches the knowledge boundary or AI seat: yes (Gate 2 applies: observation, hidden information, server
payload, baseline, shipped-policy input)

## Student decision required

None from me. For Saad: window symmetry, `view` in the observation, and whether to approve the
retraining plan above.
