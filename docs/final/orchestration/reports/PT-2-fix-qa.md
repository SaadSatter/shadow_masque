---
handoff_id: HO-PT-2-fix-qa
task_id: PT-2-fix
date: 2026-12-05
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/PT-2-fix-tech-lead.md@5df943e
source_branch: gate/PT-2-fix-qa
source_commit: see git log (report commit)
reviewed_commit: 5df943ed61c620d9eac1b7cbf72b7aec9fe79f03
verdict: ACCEPT WITH NOTES
---

# PT-2-fix: QA report (Gate 1)

Targeted tests only (brief). Machine load average at run time: 6.19 (not timing-sensitive tests).

## Results
- Targeted run (TL set minus two encoder files, plus guards/versus/rl_encoder): `233 passed, 1 skipped in 3.98s`.
- My new file `tests/test_qa_pt2_fix_window.py`: `17 passed in 0.19s`.
- Full suite not run (brief: targeted only; orchestrator runs it at Gate 3).

## Acceptance criteria to evidence
| # | Criterion | Met | Evidence |
| --- | --- | --- | --- |
| 1 | R-V22a and failing tests precede engine commit | Yes | `git log`: 8c3656b (tests, RULE_SOURCE_MAP, VERSUS_SPEC) precedes f1b3c13 (engine). 8c3656b stat shows no `pop/` file. R-V22a row present, label `design`, locator Saad #228/#229. I did not re-run the base red state (TL reports 28 of 48 failing). |
| 2 | Change limited to rival-vs-rival lunge in `_contacts` | Yes | `git diff c8dddc7 5df943e -- pop/` = 14 lines in `pop/versus.py`: constant, `_flier_clears_lunge`, one `elif` in the lunge-active branch, after `knocked_down` (hit) and after the block branch. Kick, sweep, windup and guard paths untouched. Helper requires both `Rival`. |
| 3 | Frames 1-6 hit, 7-12 miss, standing, both seats | Yes | Traced delays 0-10: first-active frames 3-6 hit (hp 3 to 2, cell off landing), 7-12 miss (hp kept, lands col 5 for A (traced)); `test_the_window_edge_is_exactly_the_constant[standing-A/B]`, TL `test_standing_flip_is_hit_before_frame_7_...`. |
| 4 | Guards unchanged | Yes | Helper false for any non-Rival attacker; `test_a_guard_stab_is_unchanged` and unedited `test_an_alert_guard_facing_the_jumper_stabs_it_mid_flip` pass. Guard stab not changed in the diff. |
| 5 | Same-stance in-air parry kept | Yes | Block branch precedes the new `elif`; `test_armed_same_stance_parry_in_the_air_is_kept` and unedited QA-PT2-3 test pass. |
| 6 | No unconditional invulnerability | Yes | Take-off hits (standing delays 0-3; running delays 1-3 hit), grounded hit, sweep/kick branches untouched; QA `test_a_missed_lunge_is_not_a_block_or_a_disarm`; `test_the_standing_window_ignores_a_constant_below_7`. |
| 7 | Observation keys, legal actions, macros, encoder unchanged | Yes | Diff touches only `pop/versus.py` `_contacts` area, no `observe`, no `agents/`; TL key/encoder-shape tests pass. |
| 8 | Existing-test edits only in the two PT-2 files | Yes | `git diff --name-only c8dddc7 5df943e`: only `tests/test_pt2_jump_over_opponent.py`, `tests/test_qa_pt2_jump_over_opponent.py` among existing tests, plus new `tests/test_pt2_fix_window.py`, docs, TL report. Edits: (a) docstring text in both; (b) three strict-xfail markers removed (QA-PT2-1, -4, -5); (c) the QA-PT2-1 running range `3-8` to `4-8`. |
| 9 | Delay 3 to 4 change justified | Yes | Traced: running delay 3 goes active on move frame 6 and hits (hp 3 to 2), delay 4 first active frame 7 and misses. Under reading "miss from move frame 7" delay 3 correctly hits, so the old expectation (miss for 3-8) was wrong for the chosen design. Delay 3 is still asserted as a hit via `test_a_running_flip_can_still_be_hit_on_an_early_frame` and my `test_running_window_moves_with_the_single_constant`. |
| 10 | Both readings of the running flip testable by one constant | Yes, with a caveat (F1) | `test_running_window_moves_with_the_single_constant` with `FLIP_CLEAR_FROM` = 7, 9, 11 (both seats): misses from the constant, a hit exists before it. Running flight (`_airborne`) begins at move frame 3, cell changes at 5, so flight frame 7 is move frame 9 (airborne-count) or 11 (cell-change count); both pass by changing one number. |
| 11 | Reproduce vs baseline and TR-2 on new seeds | Yes | New seeds 11-16, gaps 1-3, 12 start ticks, both seats, shipped `baseline` and `ai` opponents, counting airborne-jumper hp loss: at c8dddc7 baseline 48/48 (A/B), ai 36/36; at 5df943e 0 in all four cells. (Scratch scripts outside git.) |

## Findings
No blocker or major.

- **F1 (minor, note for the owner reading):** `FLIP_CLEAR_FROM` is one constant but it applies to both flip kinds. If Saad means "flight frame 7" for the running flip, raising it to 9 or 11 also shortens the standing window (standing would then be 9-12 or empty), because the standing flip has no run-up offset. Per-kind constants would be needed if the standing window must stay 7-12. `tests/test_qa_pt2_fix_window.py::test_running_window_moves_with_the_single_constant` shows the running side; it does not assert the standing side under a changed constant.
- **F2 (cosmetic, observed not a defect):** running delay 0 (lunge active on frame 3, at run-up) does not hit; geometry, the lunge does not reach the jumper's cell then. My tests judge only "misses from the constant" and "some hit before it".

## Not checked
Full suite, renderer/browser, web build, real playtest feel, Gate 2 (ML impact: outcomes the AI seats see change; no observation, action or encoder change). Gate 2 applies per the TL handoff.

## Requested next action
Orchestrator: accept (Gate 2 next); ask Saad to confirm the running-flip reading, and if it is flight frame 7, request per-kind constants (F1).
