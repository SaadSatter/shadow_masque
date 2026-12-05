---
handoff_id: HO-CI-T-qa
task_id: CI-T
date: 2026-12-05 04:50 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: reports/CI-T-tech-lead.md@25fdf51 (and tasks/CI-T-qa.md@origin/main 0051511)
source_branch: gate/CI-T-qa
source_commit: 25fdf51
reviewed_commit: 25fdf51
verdict: ACCEPT WITH NOTES
---

# CI-T: qa report

Status: done. The workflow change is sound. The 6 Linux-only failures are a real
defect in the tests (bit-exact float digests), not in the engine, and they predate CI-T.
Bug Fix handoff: `reports/CI-T-qa-defects.md` (needed; it edits existing tests, which is
owner-reserved).

## Work completed
Diffed 25fdf51 against its base 8e35b97, read both CI runs, read the history of PR runs,
and reproduced the 6 failures on Linux (Docker, linux/amd64, Python 3.12, lockfile numpy 2.5.5).
Then isolated the cause by hashing each episode field separately on macOS and Linux.

## Paths
`docs/final/orchestration/reports/CI-T-qa.md`, `CI-T-qa-defects.md`. No tests added: the
reproduction is a scratch probe, not a new test, because the defect is in existing tests
that I may not edit.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Only `.github/workflows/ci.yml` changed | yes | `git diff --name-only 8e35b97 25fdf51`: ci.yml and the TL report only |
| 2 | timeout 45 justified, weakens nothing | yes | the old 10 min limit cancelled most PR runs on 12-03/04; jobs now take 10m22s (3.11) and 16m16s (3.12), so 45 has margin and still bounds a hang |
| 3 | `--extra play` justified | yes | the `play` extra exists in pyproject; earlier runs failed `tests/test_t38_rig_key.py` x3 with `No module named 'pygame'` (run 47185240045); locally with the extra, `test_ci_workflow.py` + `test_t38_rig_key.py`: 21 passed |
| 4 | `fetch-depth: 0` justified | yes | run 47496755159 (shallow) had 8 failures incl. 2 `git show 0fef4a5` tests in test_M5_qa_independent; run 47497900657 (full) has 6. Cost is clone time only |
| 5 | Nothing weakened | yes | no test, marker, skip or `-k` change; the pytest command is unchanged apart from the extra |
| 6 | Run results via `gh run view` | yes | 47496755159: both jobs failed (8). 47497900657: both failed, `6 failed, 3389 passed, 34 skipped, 7 xfailed` each, matching the TL; I read the failing-test list and assertion text from `--log-failed` |
| 7 | 6 Linux-only failures investigated | yes | F1 below |
| 8 | Defect handoff if a defect | yes | `reports/CI-T-qa-defects.md` |

## Tests run
```
gh run view 47497900657 --log-failed   (the same 6 FAILED lines on each of 3.11 and 3.12)
uv run --frozen --python 3.12 --extra train --extra online --extra play pytest -q tests/test_M3_diagnostics.py tests/test_M3_qa_equivalence.py tests/test_M3F_followups.py
  -> 24 passed in 31.14s              (macOS arm64, CPython 3.12.14, numpy 2.5.5)
same tests inside docker linux/amd64, ghcr.io/astral-sh/uv:python3.12-bookworm, uv sync --frozen
  -> 6 failed, 18 passed in 61.64s (0:01:01)   (numpy 2.5.5, the same 6 tests as CI)
uv run ... pytest -q tests/test_ci_workflow.py tests/test_t38_rig_key.py
  -> 21 passed in 20.63s
```
I did not run the full suite (CI did: 3389 passed on both jobs).

## Findings

### Reproduced
**F1 [major] The 6 M3 golden tests are not portable. The engine is deterministic.**
Failing tests (same on 3.11 and 3.12):
- tests/test_M3_diagnostics.py::test_default_trajectories_and_rng_stream_equal_the_pre_M3_code (line 52)
- tests/test_M3_diagnostics.py::test_diagnostics_off_and_broad_eval_on_leave_training_rollouts_identical (line 57)
- tests/test_M3_qa_equivalence.py::test_default_matches_aa2c0dd, ::test_diagnostics_off_matches_aa2c0dd, ::test_broad_eval_on_leaves_training_stream_and_optimiser_inputs_identical (line 70)
- tests/test_M3F_followups.py::test_default_stream_and_rows_unchanged_with_every_follow_up_on (line 66)

What the tests hash: `test_M3_diagnostics.py::_record_digest` sha256s, per episode, the task
fields, the `features` bytes, and `json.dumps` of actions, logps, values, rewards, outcome and
more. `test_M3_qa_equivalence.py::_h` pickles the same plus `params` and the optimiser batch.
So the digests include every float's exact bits. The goldens were captured on the developer's
Mac (Accelerate BLAS).

Cause, shown by hashing each field separately (macOS vs linux/amd64, same Python 3.12 and
numpy 2.5.5, the `_record_digest` harness, seed 5, 18 episodes):
- `features`, `actions`, `rewards`, `outcome`, `frames` are bit-identical in all 18 episodes.
- `values` differ in 18 of 18 episodes and `logps` in 5. One logp differs in the last digit
  (`-1.4092220658833787` vs `-1.4092220658833785`): the 1-ulp signature of a different
  matmul/exp summation order (BLAS kernel), not a rules or RNG difference.
So the RNG stream, trajectories and engine agree; only last-bit float output moves.

Platform sensitivity goes beyond the OS. For the same code the "train" digest took several values:
CI py3.12 `08e98d8d...` (qa_equivalence) and `7382eb87...` (diagnostics), CI py3.11 `6848749e...`,
my emulated linux/amd64 `e9eafce6...`, and CI py3.12 on 2026-12-03 `6848749e...`. `uv.lock` has not
changed since 2026-11-24. numpy differs by Python (2.4.6 below 3.12, 2.5.5 from 3.12), which
explains part of the 3.11/3.12 gap. The 3.12 value changing between 12-03 and 12-05 under the same
lock fits a different runner CPU (OpenBLAS selects kernels by CPU), but I did not prove it.
Either way a bit-exact golden cannot pass reliably on hosted runners.

Predates CI-T: yes. The ml/M3 PR run 47048705083 (2026-12-03, py3.11) failed the same 5 M3 tests.
The M3-F test fails in run 47185240045 (M4-FA, 12-03). PR runs for #43 to #46 were `cancelled` by
the old 10-minute timeout before reaching a result, so CI never got past these tests. No CI run on a
branch containing these tests has passed. `main` CI is green only because `main` has no tools/rl M3 tests.

Reproduction (from a checkout of 25fdf51):
```
docker run --rm --platform linux/amd64 -e UV_PROJECT_ENVIRONMENT=/venv -v "$PWD":/src:ro \
  ghcr.io/astral-sh/uv:python3.12-bookworm bash -c "cp -r /src /w && cd /w && \
  uv sync --frozen --extra train --extra online --extra play -q && \
  uv run --frozen --extra train --extra online --extra play pytest -q \
  tests/test_M3_diagnostics.py tests/test_M3_qa_equivalence.py tests/test_M3F_followups.py"
```
Expected: 24 passed (as on the Mac). Actual: 6 failed, 18 passed.
The per-field probe: run `train._run` with `ppo.update` patched out, hash `features`, `actions`,
`logps`, `values`, `rewards` separately, and diff macOS against Linux.

### Minor
**F2 [minor] CI duration.** The 3.12 job takes 16m16s; 45 min is generous. No action.

### Unverified
- That runner CPU, not only the numpy version, drives the 12-03 vs 12-05 difference.
- Whether "logging-only, same stream as pre-M3 code" still holds exactly: the discrete parts match
  across the two platforms I compared, which supports it.

## Verdict reasoning
The CI-T change meets its brief and weakens nothing: ACCEPT WITH NOTES. CI is still red (the TL's
criterion 4, "CI green", is not met) because of F1, a pre-existing test defect outside this task's
paths. It needs a Bug Fix cycle. The fix edits existing tests, so the orchestrator needs Saad's
approval first. I skipped or weakened nothing.

## Not checked
Full suite locally (CI ran it). The CI run for 25fdf51 (47499570057) was still in progress; it only
adds the TL report. Native amd64 hardware (emulated only). Python 3.11 on Linux (inferred from the CI
logs, not run). Whether the goldens were captured on aa2c0dd as the docstrings say.

## Requested next action
Orchestrator: obtain approval to edit the 6 tests, then dispatch Bug Fix per `CI-T-qa-defects.md`.
Until then PR #47 stays red for a known reason that is not CI-T.

## Student decision required
none
