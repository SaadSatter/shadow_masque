---
handoff_id: HO-T41-fix4-qa
task_id: T41-fix4
date: 2026-12-02 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/T41-fix4-tech-lead.md@1b009a1
source_branch: task/T41-fix4
source_commit: 625a1cb
reviewed_commit: 625a1cb
verdict: ACCEPT WITH NOTES
---

# T41-fix4 short Gate 1: QA report

Verdict: **ACCEPT WITH NOTES** (two minor findings, both one-line fixes; no blocker).

## Checks run
- Branch `gate/T41-fix4-qa` from 1b009a1. Scope: `git diff --name-only b292680..625a1cb` lists only `tools/eval/run_h7.py` and `tests/test_t41_fix4.py`; 625a1cb..1b009a1 is only the Tech Lead report. No existing-test edit, nothing under `agents/rl/weights`.
- Full suite on the clean committed tree (1b009a1), `uv run --frozen --all-extras pytest -v -rfs`: `2761 passed, 33 skipped, 6 xfailed, 21 warnings in 442.95s (0:07:22)`. Skips are the pre-existing ones (for example PIL missing in test_web_build, t28_fix4 sword scenarios).
- A first run was killed after 2h16m: it was not hung. Load average was about 130 from other processes on the machine (corespotlightd and others); it was at 72% and moving. The rerun with `-v` finished in 7 minutes once load fell. No test hangs.
- My tests: `tests/test_t41_fix4_qa.py`, 15 passed, 2 xfailed (strict) = the two findings. Synthetic temp git repos only; no real H7, weights, network or training.

## Acceptance criteria
| Criterion | Met? | Evidence |
| --- | --- | --- |
| F1 ledger key canonical, from the loader's hash | yes | `run_h7` lower-cases and strips the key before ledger, refusals, claim and header; `main` passes `file_sha256(weights)`. My test types `--sha256` in upper case and `main` still passes a 64-char lower-case key; the Tech Lead's tests show the upper-case second run refused "already run" with no game played. |
| F2 `check_frozen` allowed set exactly as briefed | yes | `allowed_after_seal()` equals H7.json, H7.manifest.json, validation_b.json, H7.frozen_commit, the two seal tests and `suite.LEDGER_FILES` (my exact-equality test). Seal-only descendant passes; deleted evaluator, non-ancestor, malformed (empty, short, long, non-hex) frozen file refused. |
| F2 refusal before the claim | yes | check runs inside the refusal block after the ledger and dirty checks, before the claim (read of `run_h7`; Tech Lead test shows no claim). Dirty tree is caught by `git_state` with `--untracked-files=all`. |
| Overrides need `--test-paths` | yes | `--h7`, `--manifest`, `--ledger`, `--frozen-commit-file` each return exit 2 before weights are read (parametrised test). |
| Direct `run_h7(...)` path that skips the frozen check is not reachable from the real CLI | yes, with QA-F2 | `main` without flags always passes `DEFAULT_FROZEN` (tested). It is reachable only via `--test-paths`; see QA-F2. |

## Findings
**QA-F1 (minor)** `tools/eval/run_h7.py` `check_frozen`, the `git diff --name-only frozen..HEAD` call. `git diff` follows renames by default, so a rename from a production file onto an allowed name lists only the allowed new name and the deletion of the old path is hidden. Repro: `tests/test_t41_fix4_qa.py::test_rename_of_evaluator_onto_an_allowed_name_is_still_refused` (xfail strict, "DID NOT RAISE"): frozen commit holds `tools/eval/run_h7.py`; next commit `git mv`s it to `evaluation/heldout/H7.json`; `check_frozen` returns instead of refusing. Expected: refusal. Fix: add `--no-renames` to the diff. Practical risk is low (a rename onto a sealed-file name would also break the sealed data), but it is a hole in a guard whose purpose is tamper-evidence.

**QA-F2 (minor)** `tools/eval/run_h7.py` `main`, `frozen_path = ... else None if args.test_paths else DEFAULT_FROZEN`. `--test-paths` with all default paths (the real sealed H7 and the real ledger) turns the frozen-commit check off and uses up the real one-run claim. Repro: `test_test_paths_flag_with_default_paths_must_not_skip_the_frozen_check` (xfail strict): `main([... , "--test-paths"])` passes `frozen_commit_path=None`. Expected: skip the check only when a non-default path is in use (or when `--frozen-commit-file` is given), otherwise use `DEFAULT_FROZEN`. Needs a deliberate flag, documented as tests-only, so minor.

## Notes
- The Tech Lead's note stands: a direct `run_h7(...)` call skips the check unless `frozen_commit_path` is passed. Only the CLI is guarded, which is acceptable.
- The frozen file is itself in the allowed set and read from the working tree. A seal commit could name any ancestor whose diff to HEAD is allowed; that is inherent to a file-based record, and the orchestrator should record the frozen hash in `STATUS.md` too.
- The seal must commit `H7.frozen_commit`; until then the real CLI refuses, as intended.

## Is 625a1cb fit to be the frozen commit for T42?
Functionally yes: F1, F2 and the override guard work, the suite is green, and neither finding blocks a correct seal-then-run sequence. But `run_h7.py` is part of the frozen evaluator, and both fixes are one-line edits to it. Fixing them after the freeze means a new frozen commit and a rerun of this gate, so my recommendation is to fix QA-F1 and QA-F2 now (a small T41-fix5 with a short check) and freeze that commit. If Saad accepts both as minor, 625a1cb can be frozen as is; that is the orchestrator's and Saad's call, not mine.

## Student decision required
none
