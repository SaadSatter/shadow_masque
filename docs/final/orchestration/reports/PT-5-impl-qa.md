---
handoff_id: HO-PT-5-impl-qa
task_id: PT-5-impl
date: 2026-12-07 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/PT-5-impl-bug-fix.md@ae9aa15 (fix/PT-5-impl); docs/final/orchestration/tasks/PT-5-impl-qa.md@d4e53dd
source_branch: gate/PT-5-impl-qa
source_commit: see the commit that holds this report (receiver records it)
reviewed_commit: ae9aa15b79a9728d6ca23d1cf8b88ef0b8b390d3
verdict: ACCEPT WITH NOTES
scope: Gate 1 on the R-V-PT5 gate cut (Rival._gate_cut/_tick/_enter), engine 9f13b87
next_action: Gate 2 (Evaluation Specialist: policy sees changed hazard behaviour), then orchestrator Gate 3
student_decision_required: no
---

# PT-5-impl: QA report

Status: done

## Work completed
Checked out ae9aa15, read the diff against e9eb09c (pop/versus.py +44 lines only in `pop/`), ran the full suite once, and wrote `tests/test_qa_pt5_impl_gate_cut.py` (12 tests: careful step sweep, seat B mirror, run-flip, spent-in-place, cut-to-origin, standing climb on custom geometry, determinism, hit push and recoil, shove-into-gate probe, two hidden-information checks). All 12 pass at ae9aa15. Run against the pre-fix base e9eb09c, 5 of them fail (careful step x2, run flip, cut to origin, standing climb), so they do test the feature.

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Gate cut for run, careful step, flip, standing climb, one-frame bar; spent-in-place; no damage; determinism | Met | Bug Fix's gate_crossing file (run into slam, flip, one-frame bar, determinism) plus mine: STEP_RIGHT offsets 0-8 and seat B STEP_LEFT never end beyond or inside a barred gate, hp 3 throughout; standing climb onto a gate ledge (custom geometry, `(2,1,6)` set to SPACE) stays below; cut to origin leaves the rival standing, hp 3; two runs identical for seats A and B. The standing climb and careful step coverage the fix report said it lacked is now in my file. |
| 2 | Hang climbs and hit pushes/recoil through a barring gate | Met (no crossing found; see N1, N2) | `Duel._push` goes through `_free` -> `Rival.blocks` -> `gate_bars`, so a gate barred on that frame stops a one-cell shove both ways (`test_hit_push_and_recoil_do_not_pass_a_barred_gate`). Hang climb: its ledge is the cell the rival hung down from; in the shipped arenas no gate cell sits beside a gap, so none can be a hang ledge (arena A room 2 row 1 and room 6 row 2: gate neighbours are floor). Not reachable, so no probe test; stated as reasoning, not a reproduction. |
| 3 | Hidden info: no new observation field leaks gate timing | Met | The diff touches only `pop/versus.py` Rival internals (`_cut`, `_cut_origin`, `plan["to"]`); `observe`/`_motion_view` unchanged. `test_observation_has_no_gate_cut_or_timing_field` finds no cut/origin key in either seat's observation during a cut. See N3 for the one visible effect. |
| 4 | Changed assertions are D4-approved only, old values kept | Met | `git diff e9eb09c..ae9aa15 -- tests`: M3 GOLDEN "train" and "updates" regenerated (old hashes in a comment; "greedy", "rows" unchanged); `VERSUS_REPIN` f1b3c13 -> 9f13b87 in test_t44_qa.py and test_t44c1_qa.py with history comment. test_qa_pt5_gate_crossing.py: only the 4 strict-xfail decorators removed, bodies untouched, 3 tests added. No other test or assertion changed. `pop/versus.py` at ae9aa15 differs from 9f13b87 by nothing in `pop/` or `agents/` (empty diff). |
| 5 | Explain skip count 34 -> 35 | Not reproduced | My clean-tree run: `3936 passed, 34 skipped`. The 34 skips listed by `-rs` are all static (T28 legacy fixtures, original Level 1 not fetched, images not bundled, `test_committed_episodes_replay_exactly` pre-R-V22a skip, plus `yaml` and `PIL` missing here); none is in a file the fix touched. The report's totals (3937 + 35 + 12 = 3984) exceed mine (3936 + 34 + 12 = 3982) by 2 collected tests, so the difference is in the environment (modules importable there, an untracked evidence file, or a worktree-dependent test), not in the diff. I cannot attribute the extra skip to a cause; no test in the diff is marked skip (`git diff` shows no added skip decorators). |
| 6 | Frozen midterm tests untouched | Met | Changed paths in the range: docs/RULE_SOURCE_MAP.md, the Bug Fix report, pop/versus.py and the four test files above. None of `pop/situations.py`, docs/EVALUATION_SUITE.md, midterm tests, `.github/`, `ci/`. |
| 7 | Full suite once, real result lines | Met | Below. |

## Tests run
```
uv run --all-extras pytest -q -rs -p no:cacheprovider      (load average 2.9 to 4.6, one pytest of mine at a time)
3936 passed, 34 skipped, 12 xfailed, 10 warnings in 639.94s (0:10:39)

uv run --all-extras pytest -q -p no:cacheprovider tests/test_qa_pt5_impl_gate_cut.py tests/test_qa_pt5_gate_crossing.py
(first 10 of my tests + 11 of theirs: 21 passed, 1 skipped; skip was my climb geometry, fixed; final)
tests/test_qa_pt5_impl_gate_cut.py: 12 passed
Same file against e9eb09c (no fix): 5 failed, 7 passed
```
The full-suite run started before my test file existed, so 3936 excludes it (3936 + 12 mine = 3948 passed expected with it). One difference from the Bug Fix figure (3937 passed, 35 skipped, one pass and one skip fewer here) is explained in row 5 only as environmental.

## Findings
No blocker or major.
- [minor] N1, pop/versus.py `Rival._gate_cut`: a rival that begins a move standing inside the gate cell (e.g. shoved into the open gate by `_push`, which is not cut, and the gate then slams) has origin = gate cell, so the cut has nothing behind it to protect and the rival walks out on the far side. Reproduction: `d._push(rival, +1)` from col 4, set `gates[GATE].pos = 0`, `STEP_RIGHT`; rival ends at col 5 or 6, hp 3 (`test_probe_rival_shoved_into_the_open_gate_cell_then_barred_can_walk_out_either_way`, pins current behaviour). Whether a body inside a slamming gate may pass is a design question; unverified as a player-visible complaint.
- [minor] N2: hang climbs are not cut (stated out of scope). Not reachable in the shipped arenas (reasoning above); would matter on a new layout with a gate cell next to a gap.
- [minor, unverified] N3: after a cut, `motion()["to"]` shortens mid-move. The opponent sees the other rival's `to` only when it sees that cell (same #155 rule, `test_other_seats_view_of_the_move_end_matches_its_sight_rule` passes), so no new hidden fact is observed, but the opponent can see the landing change in flight; the gate itself is in the same room window. For Gate 2: the policy observes its own `to`, so a flip that is cut changes its own motion view, and TR-2 evidence will not hold (stated by Bug Fix).
- [note] Skip count (row 5) is unexplained but not attributable to the diff.
- [note] Warnings: 10, unchanged type (not examined).

## Not checked
- Careful step and flip via the real RL seat or the baseline agents; Gate 2 scope.
- A policy replay across the M3 "train"/"updates" new goldens: only that they were regenerated and old values kept; I did not independently regenerate them.
- Playwright web smoke (not in scope; `pop/versus.py` only, no web change).
- Hang-climb through a gate on a custom layout.
