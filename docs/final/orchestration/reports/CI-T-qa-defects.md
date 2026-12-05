---
handoff_id: HO-CI-T-qa-defects
task_id: CI-T
date: 2026-12-05 04:50 ET
from: qa
to: bug-fix
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: reports/CI-T-qa.md@gate/CI-T-qa
source_branch: gate/CI-T-qa
source_commit: 25fdf51
reviewed_commit: 25fdf51
verdict: n/a (defect handoff for a pre-existing test defect; the CI-T workflow change is ACCEPT WITH NOTES)
---

# CI-T: QA defect handoff

Reviewed commit: 25fdf51 (experiment/scroll 8e35b97 plus ci.yml). Decision-reserved area
touched: **yes**. The fix edits existing tests, which needs Saad's approval before dispatch.
No production code needs to change.

## D1 [major] Six M3 equality tests compare bit-exact float digests and fail on Linux
Failing test ids:
- tests/test_M3_diagnostics.py::test_default_trajectories_and_rng_stream_equal_the_pre_M3_code
- tests/test_M3_diagnostics.py::test_diagnostics_off_and_broad_eval_on_leave_training_rollouts_identical
- tests/test_M3_qa_equivalence.py::test_default_matches_aa2c0dd
- tests/test_M3_qa_equivalence.py::test_diagnostics_off_matches_aa2c0dd
- tests/test_M3_qa_equivalence.py::test_broad_eval_on_leaves_training_stream_and_optimiser_inputs_identical
- tests/test_M3F_followups.py::test_default_stream_and_rows_unchanged_with_every_follow_up_on

Reproduction: the docker command in `CI-T-qa.md` F1 (linux/amd64, Python 3.12, `uv sync --frozen`).
CI: run 47497900657, both jobs, each `6 failed, 3389 passed`.

Expected: the tests assert the real property, that M3 diagnostics change nothing about the training
stream (tasks, seeds, opponent choice, sampled actions, features, rewards, outcomes, frames)
relative to the pre-M3 code. That holds on every platform I tried.
Actual: they also hash `logps`, `values`, params and the optimiser batch to the bit. Those floats
differ in the last ulp across BLAS, CPU and numpy version, so a golden captured on macOS cannot
match a Linux runner (and differs even between the 3.11 and 3.12 jobs).

Evidence the engine is fine: in 18 episodes (seed 5, the test_M3_diagnostics harness), `features`,
`actions`, `rewards`, `outcome` and `frames` were bit-identical between macOS and linux/amd64;
only `values` (18 of 18) and `logps` (5 of 18) differed in the last digits.

Suggested direction (advisory; keep the tests as strong as possible on everything deterministic):
1. Split each digest into a discrete part (task fields, features, actions, rewards, outcome, status,
   frames, snapshot_sha, opponent choice, update count and seeds) that stays bit-exact with goldens
   recomputed on that part, and a float part (logps, values, params, batch floats) compared with
   `np.allclose` against stored arrays, or rounded (for example 6 decimals) before hashing.
   Recompute the goldens on the old commit aa2c0dd, as the file docstrings say they were produced.
2. Do not skip or xfail on Linux; that would hide the property in CI.
3. Check the fix on linux/amd64 for both 3.11 and 3.12, since numpy differs (2.4.6 vs 2.5.5).

Suspected files (advisory): tests/test_M3_diagnostics.py (`_record_digest`, `GOLDEN_*`),
tests/test_M3_qa_equivalence.py (`_h`, `_norm`, `GOLDEN`), tests/test_M3F_followups.py (around line 66).
Predates CI-T: first failure was ml/M3 run 47048705083 on 2026-12-03.
