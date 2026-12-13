---
handoff_id: HO-PT-2-fix-tech-lead
task_id: PT-2-fix
date: 2026-12-05
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-2-fix.md@d244077 ; docs/final/orchestration/reports/PT-2-qa.md@c8dddc7
source_branch: task/PT-2-fix
source_commit: f1b3c138cec45f0b2551f85633194c276c37f306
reviewed_commit: n/a
verdict: n/a
---

# PT-2-fix: tech-lead report

Status: done (targeted tests only; the orchestrator runs the full suite at Gate 3)

## Work completed
Implemented Saad #228/#229. A rival's lunge now misses the other rival while that rival is in
flight of a flip from move frame 7 (standing flip frames 7-12; running flip counted from the
start of the move, run-up included, so frames 7-12 of 12). Earlier frames still hit and cancel.
Guards are unchanged; the armed same-stance parry runs first and is kept. Order of commits:
tests, `RULE_SOURCE_MAP` row (R-V22a, `design`) and `VERSUS_SPEC` R-V22 text first (28 of 48
new tests failed on the base, run before the engine change); then the engine change (`f1b3c13`).
QA's and the TL's PT-2 tests were converted (xfail markers removed, one running-flip range moved
from delays 3-8 to 4-8 because delay 3 goes active on frame 6, a legitimate early hit).

## Paths
- `pop/versus.py`: `Duel._flier_clears_lunge` (new), one `elif` in `Duel._contacts` (lunge branch only).
- `docs/RULE_SOURCE_MAP.md` (new row R-V22a), `docs/final/VERSUS_SPEC.md` (R-V22 text).
- `tests/test_pt2_fix_window.py` (new), `tests/test_pt2_jump_over_opponent.py` and
  `tests/test_qa_pt2_jump_over_opponent.py` (docstrings, three xfail markers removed, one range).
- Before/after frame traces outside git: scratchpad `before.txt` / `after.txt` (standing delays 0-10 both seats, running delays 0-9).
  After: standing delays 0-3 hit and cancel, 4-9 cross (landing col 5 for A, col 0 for B); running delays 4-9 cross.

## Acceptance criteria to evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Failing test before engine change | Yes | first commit is red (28 failed / 20 passed on base); engine commit makes 48 pass |
| 2 | Rival lunge misses from frame 7, both seats, standing and running | Yes | `test_standing_flip_is_hit_before_frame_7_...`, `test_running_flip_misses_from_move_frame_7` |
| 3 | Early lunges still hit | Yes | standing delays 0-3; `test_a_running_flip_can_still_be_hit_on_an_early_frame`; `test_control_a_lunge_that_lands_on_the_take_off_frames_still_hits` |
| 4 | Guards unchanged | Yes | `test_a_guard_stab_is_unchanged`, `test_an_alert_guard_facing_the_jumper_stabs_it_mid_flip` (unedited) |
| 5 | Armed same-stance parry kept | Yes | `test_armed_same_stance_parry_in_the_air_is_kept`; QA-PT2-3 test unedited |
| 6 | Existing tests pass unedited | Yes | no test outside the PT-2 files touched |
| 7 | Observation / legal actions / encoder unchanged | Yes | `test_the_fix_changes_no_observation_keys`, `test_the_encoded_observation_keeps_its_shape_through_a_flip` |
| 8 | RULE_SOURCE_MAP row and R-V22 spec text | Yes | R-V22a; VERSUS_SPEC R-V22 |

## Tests run
```
uv run pytest -q tests/test_pt2_jump_over_opponent.py tests/test_qa_pt2_jump_over_opponent.py tests/test_pt2_fix_window.py tests/test_flip_review.py tests/test_swordplay.py tests/test_flip.py tests/test_t19_flip.py tests/test_versus.py tests/test_guards.py tests/test_rl_encoder.py tests/test_t41_encoder.py
253 passed, 1 skipped in 2.86s   (run before the encoder test was appended; the appended test passes with the new file)
```
Full suite not run (brief).

## Findings
No new defects. Observations:
- Running flip: "move frame 7" is read as the raw `_move_frame` (run-up counts), so the window is flight frames 3-8 of 8, not frames 7-8. If Saad meant flight frame 7 it is a one-constant change plus the plan offset.
- The standing flip's last frame (12) is inside the window; the lunge's second active tick after landing finds an empty cell. There is no separate "landing hit" case: the lunge reaches only the cell the jumper left.
- A missed lunge is not marked resolved, so a still-active lunge could connect on a frame before frame 7 only; after the flier lands the cell is empty.
- The shipped opponents' airborne-hit trials (QA-PT2-5, seeds 2-5) now pass.

## Known limitations
Guards unchanged by design, so a guard facing the jumper can still stab it from frame 7 on.
Rendering and browser not checked. Kick/sweep rules untouched.

## Unresolved findings
None.

## Requested next action
Commit to review: f1b3c138cec45f0b2551f85633194c276c37f306 on task/PT-2-fix
What changed: a rival's lunge no longer hits (or cancels) a flipping rival from move frame 7; take-off and run-up still hit; guards and the armed parry are unchanged.
How to check it: `uv run pytest -q tests/test_pt2_fix_window.py tests/test_pt2_jump_over_opponent.py tests/test_qa_pt2_jump_over_opponent.py`.
What I am unsure about: whether "move frame 7" for a running flip means raw move frame (implemented) or flight frame; whether delay-9 style lunges (active on frame 12) should still hit.
Touches the knowledge boundary or AI seat: yes (changes outcomes AI seats see; no observation, action or encoder change). Gate 2 applies (ML impact then Evaluation Specialist).

## Student decision required
None beyond confirming the running-flip frame reading above.
