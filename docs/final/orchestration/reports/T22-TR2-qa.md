---
handoff_id: HO-T22-TR2-qa
task_id: T22-TR2
date: 2026-12-05 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/T22-TR2-tech-lead.md@cdcc2eb
reviewed_commit: cdcc2ebfe72e8162922f03ee159a659bc17e62f8
source_commit: see git log of gate/T22-TR2-qa (report-only commit)
verdict: ACCEPT
---

# T22-TR2: QA report (Gate 1)

Verdict: ACCEPT. No findings. Targeted tests only (brief); full suite not run.

## Acceptance criteria -> evidence
| Criterion | Met | Evidence |
| --- | --- | --- |
| New file covers every check of the old five | met | map below |
| 12 seeds | met | `SEEDS` has 12 distinct values (0,3,1,2,5,7,11,4,6,8,9,10); superset of every old seed set ({0,3}, {0,1,2,5,7,11}) |
| Helper skips empty-legal seats like VersusRunner | met | `_game_forwarding_wait` `if legal:`; mutation M6 (ask empty seats) makes the test FAIL, so the skip is load-bearing |
| conftest change is reason text only | met | `git diff afddd45..cdcc2eb -- tests/conftest.py`: one constant `PINNED_T22` string; skip map untouched |
| Old five untouched | met | diff name-only: conftest, new test, report only; old five still skipped (15 skipped cases in the combined run) |
| Non-vacuity | met | mutations below |

## Old assertion -> new assertion
- test_eval_T22_parity cause (runner snapshot == WAIT-forwarding game snapshot) -> `test_tr2_cause_is_wait_mapped_to_no_input`.
- test_eval_T22_parity game==runner: non-empty runner_b, game submits WAIT, runner_b == game non-WAIT acts, snapshot equal, policy_errors==0 and fallback_log==[] -> `test_tr2_game_path_matches_runner_path` (identical assertions, plus `res["seats"]["B"]["fallbacks"] == 0`, extra).
- test_eval_T22fix2_boundary hook==runner (snapshot equality, no errors/fallbacks) -> same test; its seeds 0,1,2,5,7,11 are all included.
- test_qa_T22fix1_probes other seeds (act equality, snapshot, fallback_log==[]) -> same test.
- test_t22fix1_modes (runner_b non-empty and equal, WAIT present, snapshot, errors) -> same test.
Nothing lost. Not mirrored: the old runner side used `SHIPPED_*`; new uses `RIVAL_*` on both sides (the stated purpose). Old tests' checks of the game side were via `modes.make_seat_rival("ai")` (TR-2) in both versions, unchanged.

## Tests run
```
uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider tests/test_t22_tr2_parity.py tests/test_eval_T22_parity.py tests/test_eval_T22fix2_boundary.py tests/test_qa_T22fix1_probes.py tests/test_t22fix1_modes.py
109 passed, 15 skipped, 1 warning in 29.19s   (load average ~4.8-6.5)
```
24 new cases pass.

## Mutation checks (scratch, seeds 0,3,1,2, all killed; script not committed, monkeypatches only, no production edit)
- M1 helper drops WAIT: cause test FAILS 4/4.
- M3 game hook `step_ai_seat` drops WAIT submit: path test FAILS 4/4.
- M4 hook never submits: FAILS 4/4.
- M5 runner side on legacy SHIPPED weights: FAILS 4/4 (sides must agree on TR-2).
- M6 helper asks empty-legal seats: cause test FAILS 4/4.

## Not checked
Full suite; 3600-frame and seat-swap axes (stay with INT-I per TL); CI files (tests only change). Remaining seeds 4,6,8,9,10 were run only in the unmutated pass.
