---
handoff_id: HO-T41-fix4-tech-lead
task_id: T41-fix4
date: 2026-12-02 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: tasks/T41.md@d86a298 (T41-fix4 section); reports/T41-fix3-eval.md@b292680
source_branch: task/T41-fix4
source_commit: 625a1cb
reviewed_commit: n/a
verdict: n/a
---

# T41-fix4: tech-lead report

Status: done

## Work completed
Closed F1 and F2 from the combined Gate 2 and added the path-override guard (item 3). Failing tests first (ce91d32, 14 of 15 failed), then the code (625a1cb). Evaluator-only: `tools/eval/run_h7.py` and one new test file. No real H7, no training, no H6, no paid call, no existing-test edit, nothing under `agents/rl/weights`.

## Paths
- `tools/eval/run_h7.py` (changed)
- `tests/test_t41_fix4.py` (new, 15 tests)
- this report

`git diff --name-only b292680..625a1cb` lists only the first two.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | F1: ledger key canonical, from the loader's hash | yes | `run_h7` lower-cases and strips `policy_key` before the ledger check, the refusals file, the claim and the header. `main` now passes `file_sha256(weights)` (the hash the loader has just checked equals `--sha256`), not the typed string. Tests: lower-case run then upper-case copy is refused "already run" with no game played; header and ledger hold the lower-case key; `main` passes the computed hash when given an upper-case `--sha256`. `--sha256` stays required (omitting it is a usage error, and `load_net` refuses a falsy hash), so there is no "hash omitted" path to bypass. |
| 2 | F2: frozen commit from a committed file; refuse if HEAD differs outside allowed files | yes | New `FROZEN_REL = evaluation/heldout/H7.frozen_commit`, `check_frozen(path, repo_root)`, `allowed_after_seal()` (H7.json, H7.manifest.json, validation_b.json, `suite.LEDGER_FILES`, the frozen file, `tests/test_t28prep_h7_rule.py`, `tests/test_t41_fix3.py`). It reads the file, requires 40 hex, an existing commit that is an ancestor of HEAD, then `git diff --name-only frozen..HEAD` and refuses naming any file outside the allowed set. `run_h7` calls it inside the refusal block (after the ledger and dirty checks, before the claim), so a refusal does not use the run, and records `frozen_commit` in the ledger claim and the results header. Temp-git-repo tests: seal-commit descendant passes; changed `tools/eval/run_h7.py` refused; a changed weights file refused; missing file, unknown commit refused; `run_h7` refuses before claiming and records the commit. |
| 3 | Overrides only with `--test-paths` | yes | `--h7/--manifest/--ledger` (and a new test-only `--frozen-commit-file`) other than the defaults return exit 2 with a message naming `--test-paths`, before any weights are read. With `--test-paths` the frozen check runs only if `--frozen-commit-file` is given. The real run (no flag) always checks `DEFAULT_FROZEN`. Docstring says T42 and the run use the defaults. |

## Tests run
```
uv run --frozen --all-extras pytest -q -p no:cacheprovider tests/test_t41_fix4.py   (before the code)
14 failed, 1 passed
uv run --frozen --all-extras pytest -q -p no:cacheprovider tests/test_t41_fix4.py tests/test_t41_fix2_run_h7.py tests/test_t41_fix2_qa.py tests/test_t41_fix3.py tests/test_t41_fix2_docs.py   (after)
61 passed
uv run --frozen --all-extras pytest -q -rfs   (full suite, clean committed tree at 625a1cb)
2761 passed, 33 skipped, 6 xfailed, 21 warnings in 777.41s (0:12:57)
```

## Findings
No findings. Notes for QA and the seal:
- `run_h7(...)` called directly (as the older tests do) skips the frozen check unless `frozen_commit_path` is passed. Only `main` supplies it, so the CLI is the guarded path. Existing tests were not edited, which forced this default.
- The seal must commit `H7.frozen_commit` holding the 40-hex frozen commit (the commit before the seal commit). Until then the real CLI refuses ("no frozen commit file"). That is intended.
- `check_frozen` compares against HEAD and relies on `git_state` for a clean tree; renames show as two paths in `--name-only` only with rename detection off, which is the default for this command with `diff`; none of the allowed files are renamed in the seal.
- Ledger files are untracked in practice, so they rarely appear in the diff; they are allowed anyway.

## Known limitations
No real inference or real H7 run; the real `main` path was exercised only through mocks and the temp repo, never with real defaults.

## Unresolved findings
None.

## Requested next action
Commit to review: 625a1cb on task/T41-fix4 (report commit follows it).
What changed: the one-run ledger is keyed on the lower-case weights-file hash; the CLI refuses to run unless HEAD is the frozen commit plus only the sealed data, ledgers and the two seal tests; non-default evaluator paths need `--test-paths`.
How to check it: `uv run --frozen --all-extras pytest -q -p no:cacheprovider tests/test_t41_fix4.py`, then the full suite; read `check_frozen` and `main` in `tools/eval/run_h7.py`.
What I am unsure about: whether QA wants the frozen check mandatory inside `run_h7` too (would need existing-test edits); the diff-based allowlist assumes the seal commit touches only the listed files.
Touches the knowledge boundary or AI seat: no (evaluator-only; Gate 2 does not apply, short QA then Gate 3 per the brief).

## Student decision required
none
