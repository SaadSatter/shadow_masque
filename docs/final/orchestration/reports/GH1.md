---
handoff_id: HO-GH1-tech-lead
task_id: GH1
date: 2026-12-17
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/GH1.md@ed55513
source_branch: task/GH1
source_commit: c2d34af
reviewed_commit: n/a
verdict: n/a
scope: guards have one heart (#346); engine change is one constant
next_action: orchestrator decides how to handle 41 out-of-brief test failures (freeze pins and PT-7 p2 QA tests), then QA and Gate 2
student_decision_required: no
---

# GH1: tech-lead report

Status: partial (engine change and permitted test edits done; 41 tests outside the brief's edit list fail, see Findings)

## Work completed
`GUARD_HEARTS = 2` became `1` in `pop/guards.py`. The existing `Guard.take_hit` path then downs a standing guard on any lunge or thrown sword (R-V16), uniform takeable. The `_hearts` field stays private and out of the snapshot. Knocked-down and invulnerable protection is untouched. The `Duel._sword_meets` docstring already says "a guard is downed, R-V16", so it needed no edit. R-V59 and R-V16 amended in `docs/RULE_SOURCE_MAP.md` (`design`, Saad #346). The multi-heart mechanism (push, turn, recovery) stays in the engine and applies if the constant is raised again.

## Paths
- `pop/guards.py` (constant and comment)
- `docs/RULE_SOURCE_MAP.md` (R-V59, R-V16)
- `tests/test_gh1_one_heart.py` (new: default is 1 heart, one lunge downs, one thrown sword downs, knocked-down guard still protected). The first three fail on base ed55513 (verified in a scratch worktree) and pass now. Written after the one-line change, not committed before it; I verified the failures on base afterwards.
- Edited existing tests (the permitted ones):
  - `tests/test_guards.py` (about 129-142): `test_two_clean_lunges_down_a_guard_for_good` became `test_one_clean_lunge_downs_a_guard_for_good` (second hit removed); (about 146-158): `test_a_thrown_sword_costs_a_guard_a_heart_and_two_down_it` became `test_a_thrown_sword_downs_a_guard`.
  - `tests/test_pt4_impl_qa.py` (about 68-75): `..._hits_a_guard_there_for_one_heart` became `..._downs_a_guard_there`; asserts `g.downed`.
  - `tests/test_pt7_p2_guard_hearts.py`: the `episode()` helper sets every guard to 2 hearts (so the push/turn/recovery tests still test the retained mechanism); `test_default_is_two_hearts` became `test_default_is_one_heart`.

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Any standing hit downs a guard | yes | tests/test_gh1_one_heart.py |
| 2 | Protection rules unchanged | yes | knocked-down test; pt7_p2 tests (at 2 hearts) pass |
| 3 | Rule map amended | yes | R-V59, R-V16 |
| 4 | Only permitted test edits; list them | yes for edits made | above |
| 5 | Full suite green | NO | below |

## Tests run
```
uv run --extra play --extra train --extra online --extra model pytest -q -p no:cacheprovider
44 failed, 4921 passed, 67 skipped, 41 xfailed, 30 warnings in 1048.52s (0:17:28)
```
Plain `uv run pytest -q` cannot collect `tests/test_FREEZE_TR3_qa.py` here (no numpy), so I added the extras. That run was started before I fixed the import in my own new test file, so 3 of the 44 are `tests/test_gh1_one_heart.py` failing for that reason. After the fix, `tests/test_gh1_one_heart.py tests/test_guards.py tests/test_pt7_p2_guard_hearts.py tests/test_pt4_impl_qa.py` gives `64 passed in 0.46s`. So 41 failures remain from the full run. I did not rerun the full suite.

## Findings
The brief says "if something else fails, stop and report". These 41 fail, none in the edit list. I checked the freeze/eval group (M3F, M3_qa_equivalence, TR3_FINAL, ai3_difficulty, bl3_baselines, eval_suite, lurk_spk1_qa, qa_T08_probes): all pass on base ed55513 (151 passed, 1 xfailed), so they are caused by this change.
- [major] Pins on the frozen tree or on trace/eval keys, broken by any `pop/` edit or by the changed guard behaviour: `test_M3F_followups` (1), `test_M3_qa_equivalence` (3), `test_TR3_FINAL` manifest (1), `test_TR3_WIRE::test_the_engine_in_the_protocol_is_the_last_commit_that_changed_pop` (1), `test_ai3_difficulty::test_frozen_files_and_existing_tests_are_unchanged` (1), `test_bl3_baselines::test_agents_tree_is_untouched` (1), `test_eval_suite` ledger (1), `test_qa_T08_probes` (2), `test_lurk_spk1_qa` (2), `test_t43_baseline_disguise` fixed-seed keys key1, key2 (2), `test_t44_baseline_weapon` keys key1, key2 for baseline4 and baseline-disguise (4). The brief names the t43/t44/M3 pinned keys but not the others (TR3_FINAL manifest hash, TR3_WIRE, ai3, bl3 git-diff pins, eval_suite, qa_T08, lurk_spk1, M3F). I did not regenerate them.
- [major] `tests/test_pt7_p2_qa.py` (19 failures: push, sweep/kick turn, loose-floor, displacement, seat symmetry, spk-bot loops) and `tests/test_rc4_throw_r1.py::test_a_throw_that_hits_a_guard_draws_the_impact_and_leaves_the_duel_running` (1) encode two hearts. Same fix as in test_pt7_p2_guard_hearts (guards at 2 hearts) would likely work; not in the permitted list.
- Unverified: whether the t43/t44/M3 key shifts are purely the guard-hearts change; they pass at base so that is the only change.

## Known limitations
- Behaviour shift: baselines that wait for a guard "at 2 hearts" (`FOLLOW_HP`, `FAVOUR_HP`, in `agents/*`, that is the rival's own hit points, not the guard's) are unchanged. The PPO rival was trained against 2-heart guards and was not retrained or evaluated.
- Guard hearts remain private; no observation or snapshot change.

## Unresolved findings
The 41 failures above need an orchestrator or Saad decision on which pins to regenerate.

## Requested next action
Commit to review: c2d34af on task/GH1 (plus the test-file fix commit and this report, see git log)
What changed: a standing guard now falls to any single hit (lunge or thrown sword).
How to check it: `uv run --extra play --extra train --extra online --extra model pytest -q tests/test_gh1_one_heart.py tests/test_guards.py tests/test_pt7_p2_guard_hearts.py tests/test_pt4_impl_qa.py`
What I am unsure about: whether to extend the edit list to the 41 failures; whether `FOLLOW_HP`-style baseline heuristics should be revisited.
Touches the knowledge boundary or AI seat: no for the observation (hearts stay hidden); yes for evaluation (baselines and the PPO rival fight guards that now fall in one hit), so Gate 2 applies.

## Student decision required
none
