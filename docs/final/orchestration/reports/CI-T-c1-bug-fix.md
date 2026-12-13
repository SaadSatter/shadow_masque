---
handoff_id: HO-CI-T-c1-bug-fix
task_id: CI-T-c1
from: bug-fix
to: qa
configured_model: claude-sonnet-5-5
consumed: reports/CI-T-qa-defects.md@658699f (gate/CI-T-qa); reports/CI-T-qa.md@658699f
source_branch: fix/CI-T-c1
base_commit: 25fdf51
status: done
---

# CI-T-c1: portable M3 golden tests

## Defect D1: fixed
Reproduced by QA's Docker command (6 failed on linux/amd64). Root cause: the digests hashed the exact bits of
`logps`, `values`, `adv`, `ret`, params and log-row floats (`test_M3_diagnostics.py::_record_digest`,
`test_M3_qa_equivalence.py::_norm/_h`), which move by about 1 ulp across BLAS/CPU/numpy. No production code changed.

## Change (tests only, 3 files plus helper)
- New `tests/_m3_portable.py`: `canon()` (canonical form; float content under keys `logps, values, logp, adv, ret, params`
  rounded to **6 decimals**, -0.0 folded) and `round_floats()` (log rows).
- `test_M3_diagnostics.py`: discrete fields (actions, rewards, outcome, status, terminal, frames, snapshot_sha,
  fallbacks, task fields, features bytes) hashed bit-exact; only `logps`, `values` rounded. Goldens recomputed.
- `test_M3_qa_equivalence.py`: `_norm` delegates to `canon`; params passed under key `params`; log rows rounded.
  Features, masks, actions, rewards, terminal, tasks, seeds, opponent choice and RNG-driven stream stay bit-exact. Goldens recomputed.
- `test_M3F_followups.py`: no edit needed; it imports `GOLDEN`/`run_harness` from the qa file and passes with them.
- Goldens were recomputed by running the new harness on an extract of aa2c0dd (no M3 code; confirmed `tools.rl.train`
  imported from that tree), under Python 3.12, numpy 2.5.5. The current code reproduces them.

Tolerance and why: 6 decimals (about 5e-7 absolute). Observed platform noise is about 1e-16 relative, ten orders below.
A real change in the training numerics or stream exceeds it; rounding straddling a boundary has probability about 1e-10 per value.

## Evidence
```
macOS arm64, py3.12:       24 passed in 30.12s
docker linux/amd64 py3.12: 24 passed in 64.39s (0:01:04)   (was 6 failed, 18 passed)
docker linux/amd64 py3.11: 24 passed in 57.52s             (numpy 2.4.6 lock)
```
Negative checks (temporary edits, reverted, not committed), `test_default_trajectories_and_rng_stream_equal_the_pre_M3_code`:
- `frames + 1` (discrete): fails.
- `values + 1e-3`: fails.
- `values + 1e-10` (below tolerance): passes.

Not run: the full suite (another worker). Native amd64 hardware (emulated only). Hosted-runner CPU differences are not
reproduced, but the rounding margin is far above ulp noise.

Commit: 721101c on `fix/CI-T-c1`. No existing test was skipped, xfailed or removed. Edited exactly the three files named
(the 6 failing tests live in them) plus the new helper.
