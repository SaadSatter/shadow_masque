---
handoff_id: HO-CI-T-c1-qa
task_id: CI-T-c1
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
consumed: reports/CI-T-c1-bug-fix.md@927c02a (fix/CI-T-c1); reports/CI-T-qa-defects.md@658699f
reviewed_commit: 927c02a
source_branch: gate/CI-T-c1-qa
verdict: ACCEPT WITH NOTES
---

# CI-T-c1: QA re-check

## Acceptance criteria -> evidence
| Criterion | Met | Evidence |
| --- | --- | --- |
| Only approved tests plus helper changed (#217) | met | `git diff --name-only 25fdf51..927c02a`: `tests/_m3_portable.py`, `tests/test_M3_diagnostics.py`, `tests/test_M3_qa_equivalence.py`, the bug-fix report. No production code. test_M3F_followups.py untouched (imports GOLDEN). Diff shows no skip/xfail/removal. |
| Discrete fields stay exact | met | Diff read: diagnostics hashes actions, rewards, outcome, status, terminal, frames, snapshot_sha, fallbacks, features bytes exactly; only `logps`/`values` rounded. `canon` rounds only under keys logps, values, logp, adv, ret, params. My tests confirm actions, frames, rewards (1e-12 change) and features (1 ulp) still change the canon form. |
| Tolerance justified | met | 6 decimals; ulp noise (~1e-16 relative) absorbed (tested 1e-15, 1e-9 f32, 1e-12), 1e-3 and 1e-4 changes detected. Boundary straddle risk is negligible. |
| macOS repro | met | `uv run --frozen --extra train pytest -q` on the 3 M3 files: `24 passed in 34.54s` (load ~3). |
| Docker linux/amd64 py3.12 | met | QA's command from CI-T-qa.md: `24 passed in 76.70s` (was 6 failed). |
| Docker linux/amd64 py3.11 | met | `24 passed in 59.20s`. |

My added tests: `tests/test_CI_T_c1_qa_portable.py`, 5 passed (0.10s).

## Findings
- Note 1 [minor]: the 6-decimal rounding means a real numerics change below ~5e-7 in logps, values, adv, ret or params, or in a float inside the log rows, is no longer caught. That is the cost of portability, and it is accepted in the handoff. Discrete stream equivalence is unaffected.
- Note 2 [minor]: `round_floats` rounds every float in the log rows (reward means, losses and the like), not only network floats. Same trade-off.
- Note 3: goldens were recomputed on an aa2c0dd extract by the Bug Fix Agent. I did not recompute them from aa2c0dd myself.

## Not checked
- Bug Fix's negative checks (frames+1, values+1e-3) not re-run, since that needs a temporary edit to existing tests. The canon-level equivalents are in my tests.
- Full suite (targeted only, per the brief). Native amd64 hardware and the hosted CI runner. Nothing pushed.
- The checkout needed `--extra train` for numpy, a plain `uv run pytest` does not have it.
