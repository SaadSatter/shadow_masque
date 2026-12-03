---
handoff_id: HO-T42-eval
task_id: T42
date: 2026-12-02 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
consumed: tasks/T42.md@b6bffa1; reports/T41-fix3-eval.md@b292680; reports/T41-fix5-qa.md@58b6115
source_branch: seal/T42
source_commit: aa2c0dd27ab20ee68e71b4fbe05edb9af0194595
reviewed_commit: aa2c0dd27ab20ee68e71b4fbe05edb9af0194595
verdict: SEALED (no RuleError; all checks pass)
---

# T42: H7 and validation batch (b) sealed

## Result
- Seal commit: **aa2c0dd27ab20ee68e71b4fbe05edb9af0194595** on `seal/T42` (exactly 58b6115 + this one commit).
- Timestamp: 2026-12-03 00:50:45 UTC = 2026-12-02 19:50:45 ET (-0500).
- Frozen commit recorded in `evaluation/heldout/H7.frozen_commit`: 58b6115147b95707147b4455d2aed281529e38cf.
- **H7 SHA-256: 63c61cd6817531c37c2ef4e3cd42c196efb423a44f183ffa548b4a80ab902820** (equals the manifest).
- Generation: `python -m tools.eval.h7_rule --write-sealed`, default paths, run once (00:50:30 UTC), no `RuleError`, nothing retried or changed.

## `git diff --name-only 58b6115..aa2c0dd` (inside `allowed_after_seal()`)
```
evaluation/heldout/H7.frozen_commit
evaluation/heldout/H7.json
evaluation/heldout/H7.manifest.json
evaluation/scenarios/validation_b.json
tests/test_t28prep_h7_rule.py
tests/test_t41_fix3.py
```
Two test edits only (the F3 pair): the "absent" assertions became "present, and `sha256(H7.json bytes)` equals the manifest hash". The rest of each test is unchanged.

## The 8 H7 starts by stratum
`run_h7.stratum_of` (ground only if both rivals start on room row 2): **ground 0, ledge 8**. So the ground stratum has no sample (below the 4-start minimum): the post-run report must say "insufficient sample, no claim" for ground. Cause: the pool is 62 cells (upper 34, mid 25, ground 3) after exclusions, so the rule almost never draws ground. By world height stratum, H7 rival cells are upper 11, mid 5, ground 0. Batch (b): 0 ground / 8 ledge by `stratum_of` (world strata upper 9, mid 6, ground 1).
H7 starts (room, row, col, facing): A/B
H7-1 (3,0,8,-1)/(2,1,0,1); H7-2 (3,1,2,-1)/(4,1,3,1); H7-3 (5,1,4,-1)/(4,1,2,1); H7-4 (3,0,3,-1)/(1,0,7,1); H7-5 (2,0,7,-1)/(5,0,8,-1); H7-6 (2,0,2,1)/(3,0,5,-1); H7-7 (6,0,2,1)/(3,0,7,-1); H7-8 (2,0,8,-1)/(4,0,2,1).

## Separation checks (independent recomputation, script in the scratchpad, not committed)
| Check | Result |
| --- | --- |
| H7 and batch (b) each have 8 starts, 2 guards each, `other_controller` unset | yes (`verify_sealed` enforces it) |
| 16 distinct rival cells in each of H7 and batch (b) | yes |
| H7 cells and batch (b) cells disjoint | yes (empty intersection) |
| Disjoint from training cells and from the used set U | yes (empty) |
| Disjoint from the S2 keep-out | yes (empty) |
| Disjoint from H6 rival cells (16 cells) | yes (empty) |
| 32 guard posts distinct and not in used posts | yes |
| 9-column rival separation at start | yes; H7 min 11, batch (b) min 9 |
| 5-column guard keep-out from either rival (same or adjacent row) | no violations |
| Guard 2 vs guard 1 span, 9 columns | no violations (my check is looser than the rule, which already enforced it) |
Batch (b) is split `tuning` (validation), H7 split `heldout`.

## Read-only verification (no game played, ledger not touched)
Using `tools.eval.run_h7` functions directly:
- `verify_sealed(H7.json, H7.manifest.json)` returned hash 63c61c...2820 and 8 starts.
- `check_frozen(DEFAULT_FROZEN, ROOT)` returned 58b6115147b95707147b4455d2aed281529e38cf.
- H6.json SHA-256 still d013152a84aed5d6ddf189a306e1dfa66f8b178a68dde2f6d5039684e82a5266; `ledger.jsonl` still 348 bytes; `git status` clean after the suite.

## Full suite on the seal commit
Clean tree at aa2c0dd, `uv run --frozen --all-extras pytest -q -rfs -p no:cacheprovider`:
```
2787 passed, 33 skipped, 6 xfailed, 21 warnings in 449.58s (0:07:29)
```
Same counts as QA's line at 8c1af90; skips and xfails are the known set (for example PIL missing).

## Not done, by instruction
No training, no H7 run, no H6 run, no paid call, nothing under `agents/rl/weights`, no ports used, main checkout untouched.

## Notes for the next gates
- The ledger-free state is intact, so T42 does not consume the one H7 run.
- Ground stratum will report "insufficient sample" at run time (0 of 8).
- Residuals from earlier gates still apply: reference is vacuous by symmetry (T41-fix3 F4); direct `run_h7(...)` without `frozen_commit_path` skips the frozen check, only the CLI is guarded.
- The frozen commit is 58b6115, as briefed. Per the T41-fix5 QA caveat, orchestration-record commits outside the allowed set between 58b6115 and the run HEAD would make `check_frozen` refuse; the run must come from `seal/T42` (or a fast-forward of it carrying no other changes).

## Student decision required
none
