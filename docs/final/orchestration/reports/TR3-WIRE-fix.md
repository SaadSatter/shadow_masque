---
handoff_id: HO-TR3-WIRE-fix-c1
task_id: TR3-WIRE-fix
date: 2026-12-09 ET
from: bug-fix
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/TR3-WIRE-qa.md@94692fc (F1, F2); docs/final/orchestration/tasks/TR3-WIRE-fix.md@15621e5
source_branch: fix/TR3-WIRE-c1
source_commit: code bf52259 (tests f3e688c); this report is the next commit
reviewed_commit: 94692fc
status: done
---

# TR3-WIRE-fix c1

No training, no checkpoint, no H7, no `--live`, no `git stash`; `../sm-play-rc4`, `../sm-play-rc5`, servers and `gate/TR3-WIRE-eval` files untouched. No existing test edited.

## Defects
Both reproduced (8 of the 11 new tests failed on 94692fc plus the tests-only commit f3e688c), now pass.

**F2 (D6 output dir).** Root cause: `tools/rl/train.py:330` `out.mkdir(parents=True, exist_ok=True)`; the guard was only a convention. Repair in `tools/rl/train_tr3.py` `main()`: if `--out` exists, print `REFUSED: ...` and `sys.exit(2)` before `train.train`, so nothing is written (decision #290). The guard is in the TR-3 entry point only, not in `train()`: about 40 existing tests rerun `train.train` on an existing tmp dir (`test_gate_T17_qa` reruns the same dir on purpose), and TR-2 tooling (`tools.rl.train`) is unchanged. `train.py` is untouched, so its pin and the byte-identity tests hold.

**F1 (`tr3_criteria run`).** Root cause: `run()` resumed by `gid` from any file without looking at row identity, and the stale-file path check lived only in `control`. Repair in `evaluation/tr3_criteria.py`: new `ResumeRefused` and `_guard_out`, called first in `run()` (so it covers `run` and `control`, before the checkpoint loads and before any write). It refuses (a) the stale `tr2_control.jsonl` path in any spelling (resolved), and (b) an existing file with any row whose engine != `FINAL_ENGINE`, `weights_sha256` != this run's, or `policy_label` != this run's (a row lacking those fields also refuses). Refusal, not silent ignore, so a mixed file cannot be half-resumed. `main()` catches it, prints `refused: ...` to stderr, returns 2. The separate `control` path check was folded into the shared guard (same message, same exit code).

## Tests
`tests/test_TR3_WIRE_fix.py`, 11 tests, temp dirs only, no games played (`max_games=0`): three identity fields, missing fields, same-identity resume untouched, stale file (absolute and `..`), `main` exit 2 for `run` and `control`, D6 refuses an existing dir with nothing written, D6 starts on an absent dir, `train()` still reuses a dir.
```
uv run --frozen --all-extras pytest -q -rfs -p no:cacheprovider      (clean committed tree, bf52259)
4611 passed, 71 skipped, 49 xfailed, 11 warnings in 792.83s (0:13:12)
```
The skips are the existing ones (PIL, pre-PT-6 historical tests).

## Manifest
Regenerated on the committed code with `python -m evaluation.tr3_thresholds manifest tr2_control.jsonl PROTOCOL_MANIFEST.json "<provisional note from the committed manifest>"`. Only `evaluation/tr3_criteria.py` changed among the hashed files (its `code_sha256` entry and the code hash line). Still provisional/STALE-control.
New SHA-256: `4b923791caecbcc422e98f8dc59f008cd2a969cd67a3f84ce5890681d78b2a27` (was `49fc78f8...`). `tools/rl/train_tr3.py` is not a manifest-hashed file and is not content-pinned by any test; it is within the exact-path allowance in `test_pt7_p2_guard_hearts.py`.

## Notes
The control command from the Evaluation Specialist's report uses a fresh output file, so it is unaffected. A control file already holding rows of another label/weights/engine now needs a new path. The manifest must still be regenerated after the RC4 control and before freezing.

## Unresolved
None for F1, F2. QA's N1 to N5 untouched (not defects).
