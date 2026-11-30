---
handoff_id: HO-T28-fix3-tech-lead
task_id: T28-fix3
date: 2026-11-30 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/T28-fix3.md@31a2fc2; reports/T28-qa.md@5215a8a; reports/T28-eval.md@19b3c6f; decisions #160-#162
source_branch: task/T28-fix3
source_commit: c142c7545e9bb19f0d3010150aea1a58d1e6af3c
reviewed_commit: n/a
verdict: n/a
---

# T28-fix3: tech-lead report

Status: done. Two existing-test groups fail by design and are listed for QA (old to new below); nothing else fails.

## Work completed

- #160: a flying sword is listed in `obs["swords"]` only if `Duel.sees_figure` (4 columns, 1 row); landed swords stay on the window (#158). One-line filter in `observe` (`pop/versus.py`).
- #161: `SIGHT_CELLS` 5 to 4 in `pop/guards.py`; `guard_sees` docstring updated. `in_sight` (suspicion) uses the same constant, so suspicion follows too.
- E-1: `docs/final/MACROS.md` memory table now lists `seen_cells` and `rival_seen` (own observations only), corrects the "rooms visited" row, and the FLEE text says sight 4.
- R-V23 row rewritten (figure-sight rule, view window) and `_settle_arrivals` docstring fixed. R-V14 row updated (4 cells, Saad #161). New row R-V44 (flying swords, `design`, Saad #160).
- Failing tests first: `tests/test_t28_fix3.py` committed at ce733f1 with 7 of 8 failing; passes after the change.

## Paths

`pop/guards.py`, `pop/versus.py`, `tests/test_t28_fix3.py` (new, 8 cases), `docs/RULE_SOURCE_MAP.md`, `docs/final/MACROS.md`, this report. `git diff --name-only 19b3c6f..HEAD` shows only these (plus this report). No existing test edited.

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | #160 flying swords on figure rule, failing test first | yes | ce733f1 then c142c75; thrower 5 to 8 columns away: no `flying` entry |
| 2 | #161 guard sight 4, rule row, test first | yes | R-V14 row; `test_guard_sight_is_4_cells` (col 5 seen, col 6 not) |
| 3 | Effect on the five baseline-competence tests | yes | all pass unchanged (see below) |
| 4 | E-1 in MACROS.md | yes | memory table |
| 5 | R-V23 row and docstring | yes | rule map, `_settle_arrivals` |
| 6 | E-2 and old to new list for QA | yes | below |

## Tests run
```
uv run --frozen --all-extras pytest -q -rfs      (clean committed tree c142c75)
5 failed, 2426 passed, 31 skipped, 5 xfailed, 2 warnings in 604.29s (0:10:04)
```
Before: 2423 passed, 31 skipped, 5 xfailed, 0 failed (QA on cb8d6a1); +3 net new passing is 8 new tests minus 5 failing.

Failures grouped by cause (all expected consequences of #161, none in baseline or leak tests):
1. Guard sight constant, 3 tests: `tests/test_guards.py::test_sight_is_same_row_in_front_within_5_cells[a0-True|a1-False|a2-False]`.
2. Suspicion-premise, 2 tests: `tests/test_t01_disguise_tells.py::test_disguised_figure_motion_effects_are_guard_effects[open_floor_left-RUN_JUMP_LEFT]` and `[below_a_ledge-RUN_JUMP_RIGHT]`.

## Baseline-competence tests (item 2)
The five tests (beats WAIT and random on tuning and held-out starts, in `tests/test_versus_baseline.py` and the T28 baseline tests) all pass unchanged with guard sight 4. No re-tune. Note: the baseline keeps its own `SIGHT = 5` constants (`agents/versus_baseline.py:31`, `agents/macros.py:43`) as its model of guard sight; they are now one cell conservative (it keeps clear of a 5th cell no guard can use). I left them: changing them is a baseline change for Gate 2 to weigh, and nothing broke.

## Old to new for QA (#160/#161, E-2)
1. `tests/test_guards.py::test_sight_is_same_row_in_front_within_5_cells`: rename to `..._within_4_cells`; params `(4,2,6,-1) True` (5 cells) becomes `(4,2,5,-1) True` (4 cells); `(4,2,7,-1) False` (6 cells) becomes `(4,2,6,-1) False` (5 cells); keep the other-row case; final `assert SIGHT_CELLS == 5` becomes `== 4`.
2. `tests/test_t01_disguise_tells.py:114` (two scenarios). Cause: the flip or leap is unmasked by `suspicious_rise` (R-V25), which does not depend on a guard seeing it, but the test equated "shown" with "that guard's suspicion rose". With sight 4 the jumper leaves the guard's sight mid-move, so a shown flip no longer comes with a rise (here level 14 not above 16). Proposed: assert `shown in GUARD_MOTIONS or d.suspicious_rise("A") > 0` (the engine's own masking condition), keeping `level > before` as an or-branch only while the guard is in sight (`d.in_sight(guard, rival)`). Alternative: move the scenario guards one cell closer so the jump stays in sight. Evaluation should note that a leap by a disguised rival is shown as a guard doing a flip wherever B sees it, in or out of the guard's sight; that is R-V25 as approved and unchanged by this task.
3. E-2, parity: `test_rl_policy.py::test_pure_python_logits_equal_the_numpy_forward_pass_on_200_observations` and `test_gate_w3_qa_T07_rl.py::test_parity_holds_over_200_observations_collected_across_several_seeds`: remove from the conftest skip list, lower the `n >= 200` minimum to 150 (186 collected on this line, worst difference 4.86e-17 against 1e-9) or add seeds; keep the 1e-9 limit. I did not touch them (existing tests, conftest).
4. `docs/final/VERSUS_SPEC.md` row R-V14 still says 5 cells; left as the original spec text (the rule map row is the live record). Say if you want it edited.

## Findings
No new defects. Reproduced: the two groups above only.

## Known limitations
- Baseline `SIGHT = 5` kept (above).
- Guard sight changes the numbers behind the Gate 2 "blind window" measurement (guard 5 versus seat 4): that gap is now zero by construction. A re-run of `evaluation/t28/guard5.py` is not needed; the 2 to 4 % figure is retired.
- Seat-swap and determinism were not re-probed beyond the full suite.

## Unresolved findings
E-2 parity re-scope and the old to new list above, for QA.

## Requested next action
Commit to review: c142c7545e9bb19f0d3010150aea1a58d1e6af3c on task/T28-fix3 (this report follows it).
What changed: flying swords visible only within figure sight (4 columns, 1 row); guards see 4 cells; docs and rule map brought in line.
How to check it: `uv run --frozen --all-extras pytest -q tests/test_t28_fix3.py`; then the full suite; then apply the old to new list and re-run.
What I am unsure about: whether QA wants the baseline `SIGHT` aligned to 4; the t01 premise fix wording.
Touches the knowledge boundary or AI seat: yes (observation content, baseline sight). Gate 2 applies (short).

## Student decision required
none
