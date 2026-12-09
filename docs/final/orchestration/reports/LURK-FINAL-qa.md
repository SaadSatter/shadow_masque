---
handoff_id: HO-LURK-FINAL-qa
task_id: LURK-FINAL
date: 2026-12-08 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/TR3-D6-ml-agent.md@b4ba9a0 (branch ml/TR3-D6); brief docs/final/orchestration/tasks/LURK-FINAL-qa.md (main)
reviewed_commit: e367e7f
source_branch: gate/LURK-FINAL-qa
verdict: ACCEPT WITH NOTES
scope: the 3 failing tests of tests/test_lurk_spk1_qa.py at e367e7f, and lurk-spk1 behaviour on the final engine
---

# LURK-FINAL QA

Dev starts only, seed 0, no training, no held-out, no H7, no paid call. No production code or existing test edited. Full suite not run (brief).

## Verdict: ACCEPT WITH NOTES
All three failures are stale expectations from the pre-guard-combat engine. No defect in lurk-spk1 found. Three existing assertions need new numbers (below), through the Bug Fix Agent or orchestrator, since I may not edit existing tests.

## Reproduction (e367e7f)
`uv run --frozen --all-extras pytest -q tests/test_lurk_spk1_qa.py` gives `3 failed, 12 passed`.

Cause isolated by swapping only `pop/` under the same bots (`python -m tests.lurk_spk1_qa_survey`, 156 runs):

| pop/ at | hist own spike deaths | spk1 own spike deaths | identical traces |
| --- | --- | --- | --- |
| 8babd41 (LURK-SPK1 base) | 6 | 2 | 149/156 |
| e38c39c (pickup, #277) | not run separately (pop diff between 8babd41 and 0b628b2 includes it) | | |
| 0b628b2 (guard hearts, push, walk-back, knockdown turn; #264.3, #278) | 11 | 2 | 144/156 |
| 2d1eed5 = e367e7f engine (#281 downed guard never re-hit) | 11 | 2 | 144/156 |

The step to 11 is commit 0b628b2 (pop/guards.py, pop/versus.py). The #282 change (3412234) touches only baseline-weapon-spk4 and does not affect this bot.

## Each failure
1. `test_the_historical_lurk_does_die_there...[validation_b-V7-8-A]`: **stale.** The historical lurk now dies `died:stabbed` there (inputs WAIT, RIGHT, LEFT, LEFT), not on spikes. Guard/rival timing shifted. spk1 still survives (the sibling test passes). Change: remove `("validation_b", "V7-8", "A")` from the parametrisation of this test only (keep it for `test_spk1_survives_where...`), e.g. `@pytest.mark.parametrize("fn,sid,seat", [x for x in HIST_SPIKE_DEATHS if x != ("validation_b","V7-8","A")])`.
2. `test_spk1_dies_on_spikes_strictly_less...`: `assert (hist, new) == (6, 2)` -> `(11, 2)`. Five new historical spike deaths: D1-a A (b4s1, stand-in), D1-a-B B (both), D1-b A and D1-b-B B (stand-in). Mechanism: in the D1 starts the lurk now fights the guard longer (knockdown turn, #278) and reaches the spike cell on a different frame; hist does `STEP_LEFT`/`STEP_RIGHT` onto the spike, spk1 does `JUMP_LEFT`/`JUMP_RIGHT` over it at the same decision frame (300, 162). V7-8 A is no longer a spike death. spk1's two deaths are the unchanged knockback residuals (D1Lb B, V7-2 B).
3. `test_lurking_is_otherwise_unchanged...`: `assert len(rows) - len(diff) == 149 and len(diff) == 7` -> `== 144 and len(diff) == 12`. The loop assertions after it hold with the new data (verified in my test). The 5 extra differing runs are the five D1 rows above.

## lurk-spk1 behaviour on the final engine (156 runs vs baseline-4-spk1 and stand-in, plus 78 vs TR-2, `ppo-scroll-run-3`, 254690a8)
| Opponent (78 each) | win / loss / time-up | own deaths (spike / stabbed / guard) | crashes | fallbacks, errors, refused, timeouts |
| --- | --- | --- | --- | --- |
| baseline-4-spk1 | 28 / 25 / 25 | 2 / 14 / 9 | 0 | 0 |
| stand-in | 24 / 8 / 46 | 0 / 0 / 8 | 0 | 0 |
| TR-2 | 30 / 27 / 21 | 1 / 15 / 11 | 0 | 0 |
Historical lurk, same engine: b4s1 24/29/25 (spike 7, guard 7); stand-in 24/10/44 (spike 4); TR-2 30/27/21 (spike 5).

Against gate/LURK-SPK1-eval (pre-guard-combat, 156 runs): spk1 51/29/76 became 52/33/71 over the same 156 (wins +1, losses +4, time-ups -5); spike deaths 2 -> 2; guard deaths 13 -> 17; stabbed 14 -> 14. The four extra guard deaths are the D1 starts where hist died on spikes and spk1 now jumps clear and is later killed by the guard (D1-a A and D1-a-B B, both opponents). That is guard combat, not a spike or planner fault. D1-b A stand-in and D1-b-B B stand-in change from a spike death to a 1800-frame time-up (lurk waits). Opponent spike deaths: 0 vs scripted opponents.
- Illegal actions: 0 fallbacks, 0 invalid in all 234 runs plus the survey.
- Loops: longest run of one repeated non-WAIT input is 47 (B2Lb A vs baseline-4-spk1, 1200-frame time-up, same as hist and in the eval report), 7 vs TR-2, 3 vs stand-in. I did not build a guard-knockdown counter (C9); only repeated-input length.
- Residual spike deaths vs TR-2: V7-2 B only (the known knockback residual).

## Acceptance criteria
| Criterion | Met | Evidence |
| --- | --- | --- |
| Reproduce 3 failures at e367e7f | met | 3 failed, 12 passed |
| Per failure: stale or defect, with rule change cited | met | above; 0b628b2 (#264.3, #278) |
| lurk-spk1 vs TR-2 and baseline-4-spk1 on dev starts: crashes, illegal, loops, spike/guard deaths, time-up | met | table above |
| Compared with LURK-SPK1-eval numbers | met | above |
| Exact assertion changes proposed | met | above |
| No production code or existing test changed | met | only tests/test_lurk_final_qa.py and this report added |

## My tests
`tests/test_lurk_final_qa.py`: `7 passed in 65.28s`. They pin the final-engine numbers (11/2, 144/12, the 11 hist spike rows, D1 STEP to JUMP divergence), the two residuals, and TR-2 runs on every dev start with zero fallbacks and only V7-2 B as a spike death. Would fail on the pre-p2 engine (hist count 6).

## Notes
- [minor] spk1 guard deaths up 13 to 17 on the final engine; stated above. Not a defect, but TR-3 will see a lurker that still walks into guard fights.
- [minor] Residuals remain 2 of 156 plus 1 of 78 vs TR-2: knockback onto a spike behind the kid (eval F1). Do not claim "never dies on spikes".
- [minor] The TR3-D6 report's other failures (4 trainer pin tests) are outside this brief.

## Not checked
Full suite; C9 knockdown-count detector; seeds other than 0; spk1 against spk4/disguise bots; hidden-information review (no bot or observation change in scope); pop at e38c39c alone.
