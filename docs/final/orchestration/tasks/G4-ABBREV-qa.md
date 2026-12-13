# G4-ABBREV-qa — QA: test fix integrated into PR #85

Decision #342. Read first: `docs/final/orchestration/reports/G4-ABBREV-c1-bug-fix.md` on `fix/G4-ABBREV-c1` @ 5aa0ab4. Reviewed commit: `docs/G4-PUB` @ 3aca4452710c6659d1a4330f4725dff1a3247ab5 (PR #85).

## Verify
1. **The change itself.** `git diff d776de8 3aca445` touches only:
   - `tests/test_TR3_WIRE.py`: exactly one line, adding `--abbrev=7`, with the assertion unchanged;
   - the Bug Fix report;
   - the new "Approved non-documentation exception" section in `docs/final/G4_DOC_ALLOWLIST.md`.
2. **Reproduction.** Force `core.abbrev=8` with `GIT_CONFIG_COUNT`/`KEY`/`VALUE`:
   - at d776de8, the test file must fail;
   - at 3aca445, it must pass, both forced and with normal settings.
3. **Allowlist against `gold`.** `git diff --name-only gold 3aca445`: the only path that is not documentation is `tests/test_TR3_WIRE.py`. No runtime code, weights, results, artifacts or workflows change, and neither tag has moved.
4. **Official PR #8 is unaffected.** Its `game/tests/` stays identical to `gold`.
5. **CI.** Report the PR #85 CI result on 3aca445 if it has finished.

Do not run the full suite.

## Output
Commit and push `docs/final/orchestration/reports/G4-ABBREV-qa.md` on branch `gate/G4-ABBREV-qa`, with your verdict.
