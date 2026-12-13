---
handoff_id: HO-T28-fix2-tech-lead
task_id: T28-fix2
date: 2026-11-30 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/T28-fix2.md@a11a908; reports/T28-fix1-tech-lead.md@2bcbb05; decision #157
source_branch: task/T28-fix2
source_commit: 2ddaff933dae32244509ebffb1370cb8057cdf5e
reviewed_commit: n/a
verdict: n/a
---

# T28-fix2: tech-lead report

Status: partial. #157 is built and the new tests pass. One criterion cannot be met as written:
`test_online_boundary::test_a_disguised_rival_and_a_real_guard_give_a_the_same_bytes` still fails, at its own
set-up assertion, because it puts the guard 7 columns from seat A (see Findings, first item). No edit to it.

## Work completed

- One predicate, `Duel.sees_figure(seat, cell)` (renamed from `sees_rival`): inside the window, within 4 columns
  and 1 row (world distance) of the seat's own rival. Now used for every figure: the other rival, a disguised rival,
  and each guard (figure, its motion end cell, its suspicion meter), plus R-V23 blocking (`Rival.blocks`) and
  `_can_vault`. Tiles, own traps and loose swords still use `Duel.sees` (the 10 x 3 window). Rule row R-V43.
- Tests first: `8cee7e5` (`tests/test_t28_fix2_sight.py`, 8 failed before the change); engine change `2ddaff9`.
- A guard and a disguised rival at 3, 4, 5, 6 columns, and on rows 0/1/2, give identical observation bytes; local
  payload (`WebGame.payload`) and server message (`Match._state_message`) are identical at 4 and 5.
- Baseline: no re-tuning needed. The five competence tests pass unedited (below).
- No training, weights or paid calls.

## Paths

New: `tests/test_t28_fix2_sight.py`, this report. Changed: `pop/versus.py`, `docs/RULE_SOURCE_MAP.md` (R-V43).
Existing tests untouched. Scope `git diff --name-only 2bcbb05..HEAD` lists only those.

## Acceptance criteria -> evidence

| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | New tests pass | Yes | `tests/test_t28_fix2_sight.py` 8 passed |
| 2 | `test_online_boundary::...same_bytes` passes unedited | No | fails at line 133 (`assert len(fig) == 1`): the test's own scene is a guard 7 columns from A, which #157 hides. The byte comparison after it is covered by my tests at 4 and 5 columns |
| 3 | Five baseline-competence tests pass | Yes | `test_versus_baseline` lone guard; `test_gate_t05_eval_baseline_survives_a_guard_room_start`; `test_gate_t05_qa_probes`; `test_qa_fix1_default_start_vs_wait`: all pass |
| 4 | Skip count cause | Yes | below |
| 5 | Full suite, real line, failures grouped | Yes | below |

## Tests run

```
uv run --frozen --extra train --extra online pytest -q -p no:cacheprovider -rfs    (clean committed tree, HEAD 2ddaff9)
222 failed, 2122 passed, 48 skipped, 3 xfailed, 2 warnings in 540.43s (0:09:00)
```
(An earlier identical run with `-rs` gave the same line: 222 failed, 2122 passed, 48 skipped, 3 xfailed.)

Failures by cause (file: count; all unedited tests):
- Window-relative coordinates / room rules, unchanged from T28-fix1: `test_t01_disguise_tells` 83, `test_t19_grace` 27,
  `test_qa_t02_r_v23` 8, `test_gate_t19_qa_probes` 8, `test_flip` 8, `test_versus` 7, `test_t19_flip` 7, `test_flip_review` 7,
  `test_traps` 6, `test_swordplay` 6, `test_gate_t01_qa_disguise` 5, `test_gate_t01_eval_boundary` 3,
  `test_gate_w3_qa_T06b_traps` 3, `test_t23_release` 2, `test_guards` 2, `test_gate_w3_eval_T06b_probes` 2,
  `test_disguise` 2, `test_traps_leaks` 1, `test_web_bridge` 2.
- Pinned traces / parity (T22): `test_eval_T22fix2_boundary` 6, `test_eval_T22_parity` 4, `test_qa_T22fix1_probes` 3, `test_t22fix1_modes` 2.
- Shipped PPO (not valid on this line): `test_eval_t19` 3, `test_rl_policy` 1, `test_gate_w3_qa_T07_rl` 1, `test_eval_T07run1_rerun` 1.
- Schema `view` not in the baseline tests' allowed keys: `test_gate_t05_eval_baseline` 1, `test_gate_t05_fix1_eval_probes` 1.
- Strict xfail now passing: `test_gate_t05_fix1_qa_probes` 1 (baseline no longer loses from that random start).
- T28 tests that encode the old rules: `test_t28_window` 3, `test_t28_leaks` 2 (as in fix1).
- New with #157 (see old -> new): `test_t28_fix1_sight` 1, `test_macros` 2, `test_online_boundary` 1 (set-up).
- Net: 222 vs 221 in T28-fix1. I did not diff the two failure lists test by test.

### Old -> new rows (existing tests I did not edit)

| Test | Old | New |
| --- | --- | --- |
| `test_t28_fix1_sight::test_a_rival_five_away_does_not_block_my_move_but_one_four_away_does` last assertion | a standing guard 5 columns away still blocks (guards used the window rule) | a guard 5 columns away does not block; at 4 it does |
| `test_online_boundary::test_a_disguised_rival_and_a_real_guard_give_a_the_same_bytes` | A at col 1, guard/disguised rival at col 8 (7 apart) shown | place them 4 apart (A col 4, figure col 8) to keep the precondition; at 7 apart nothing is shown, which is the rule |
| `test_macros::test_blend_has_no_idle_gap_between_steps_and_matches_a_guard_patrol_shape` | the observer at col 7 watches a guard patrolling cols 1-6 the whole time | the guard is out of sight 5+ columns away, so the observer sees no turn; put the observer inside 4 columns of the whole patrol |
| `test_macros::test_flee_leaves_by_a_pit_when_both_sides_are_walls` | FLEE sees an armed guard at cols 7-8 from col 3 and runs to leave the room (`left_room`) | the guard is 4-5 away, drops out of sight, FLEE finishes `clear` first; move the guard to cols 5-6 |
| `test_t28_window`, `test_t28_leaks` (5) | 4 left / 5 right (fix1 report) | rival 4 away is seen, 5 is not |

The `test_macros` rows are consequences of #157 for macros, not baseline tuning. FLEE now ends `clear` once an armed guard is
beyond 4 columns; that is a macro-semantics change Saad may want to see (the macro vocabulary itself is unchanged).

## Skip count: 11 -> 48

Cause: this environment, not the code. 48 skips: 6 are "original Level 1 not fetched", 1 "images not bundled", and the
rest are `importorskip` of packages missing from the venv built by `--extra train --extra online`: `pygame` (24 skips in the first 30 lines of the sorted skip list that I counted, the
remainder not tallied; 12 files), `PIL` 1, `anthropic` 1, `yaml` 1. The T28 run with 11 skips must have had pygame etc. installed
(for example another environment or the dev extra). Nothing in this task changed any skip. Gate runs that need pygame
tests should say how pygame was installed; I did not install anything (no dependency changes).

## Findings

- [major, for Saad/orchestrator] Criterion 2 conflicts with #157 as the test is written: `_guard_scene` puts A at col 1
  and the figure at col 8. I did not edit it. The proposed edit is in the table above (4 columns apart).
- [minor] Loose swords on the floor keep the window rule (they are objects, not figures); a drawn sword held by a figure
  goes with the figure. If #157 meant loose swords too, it is a one-line change.
- [minor] `rig_target`, `_nearest_free` (arrival settling) and `body_in` still use `Duel.sees`/own-cell tests; they ask about
  the seat's adjacent cells, not about seeing a figure. R-V23 blocking and vault use `sees_figure`.
- [info] Baseline competence tests are single-seed; they passed without a re-tune.

## Known limitations

Suite not green (222). PPO invalid on this line. No browser, no playtest, no live runs.

## Unresolved findings

Criterion 2 (above).

## Requested next action

Commit to review: 2ddaff933dae32244509ebffb1370cb8057cdf5e on task/T28-fix2 (the report commit follows it)
What changed: every figure (rival, guard, disguised rival) and its derived outputs (sword, meter, move end, blocking, vault) is visible only within 4 columns and 1 row, via `Duel.sees_figure`; tiles and traps keep the 10 x 3 window; R-V43.
How to check it: `uv run --frozen --extra train --extra online pytest -q -p no:cacheprovider tests/test_t28_fix2_sight.py tests/test_t28_fix1_sight.py tests/test_versus_baseline.py tests/test_gate_t05_eval_baseline.py tests/test_gate_t05_qa_probes.py tests/test_gate_t05_fix1_qa_probes.py tests/test_online_boundary.py`; then the full suite.
What I am unsure about: whether loose swords should use the figure rule; the `test_macros` FLEE/BLEND consequences; criterion 2.
Touches the knowledge boundary or AI seat: yes (Gate 2 applies: observation, hidden information, disguise, baseline)

## Student decision required

None from me.
