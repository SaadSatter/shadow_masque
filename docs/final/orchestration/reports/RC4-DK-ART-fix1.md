---
handoff_id: HO-RC4-DK-ART-fix1
task_id: RC4-DK-ART
repair_cycle: 1
date: 2026-12-12 ET
from: bug-fix
to: qa
configured_model: claude-sonnet-5-5
consumed: docs/final/orchestration/reports/RC4-DK-ART-qa.md@af93fc3
source_branch: fix/RC4-DK-ART-c1
base_commit: 769f5bc
status: done
---

# RC4-DK-ART fix1: stale generated-art manifest (F1)

## Root cause
`assets/generated/MANIFEST.tsv` lines 29 and 47 still held the old size/sha of `rival/dive_kick.png`
and `sprites.json`; `render/genart.py:56 pack_dir()` rejects the whole pack on any mismatch.

## Repair (only MANIFEST.tsv, plus QA's test)
- Line 29: `rival/dive_kick.png`, source `tools/art/rc4_dk_compose.py`, 1774 bytes, sha256 `232436203fbf3a085cebc8a519cfebdafb9fe4efa30d838a687ea78b4eb7c2c0`.
- Line 47: `sprites.json`, 5389 bytes, sha256 `32cbda10c4d42d5cc869f39a03eb7f50f9ec4dd31b892c4da228a17ad830a32b`.
- Values computed with `shasum -a 256` / `wc -c`. Art, sprites.json values, tools and existing tests untouched.
- `tests/test_rc4_dk_art_qa.py` brought over from `af93fc3` as the regression test.

## Results
- `genart.pack_dir()` now returns `.../assets/generated` (not None).
- Targeted (test_generated_art, test_rc4_dk, test_pt_dk_qa, test_rc4_dk_art_qa): `73 passed, 1 xfailed in 20.31s`.
- Full `uv run --all-extras pytest -q`, run while the repair was uncommitted:
  `3 failed, 4650 passed, 71 skipped, 49 xfailed, 11 warnings in 863.87s (0:14:23)`.
- The 3 failures: `tests/test_eval_suite.py::test_a_real_heldout_run_is_claimed_once_per_frozen_policy`,
  `tests/test_qa_T08_probes.py::test_the_ledger_is_not_bypassed_by_seed_key_scenario_subset_trials_or_seed_base`,
  `tests/test_qa_T08_probes.py::test_the_ledger_line_is_written_before_the_first_trial`.
  Cause: the held-out CLI refuses a dirty tree (`error: a real held-out run needs a clean tree`, decision #64),
  and the tree was dirty during the run. Not caused by the repair. Evidence: at 769f5bc (clean) the two files pass
  (`39 passed, 1 xfailed`); on this branch after committing, those two files plus the four targeted files pass:
  `112 passed, 2 xfailed, 1 warning in 12.80s`.
- Not rerun: a second complete full suite on the clean committed tree (about 14 min). QA should run it.
