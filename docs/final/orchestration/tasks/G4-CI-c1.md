# G4-CI-c1 — Bug Fix: release test needs cloudflared on CI

Corrective task, decision #329 (explicit authorization to edit one existing test).

## Defect handoff
- Reviewed commit: `release/G4-RC-pr` @ `5c1480f9d0e16b725f64194f2db4b8a66aabc108` (PR #83).
- Evidence: GitHub Actions run 49087132956, pytest on Python 3.11 and on Python 3.12. Each gave 1 failed, 4744 passed, 72 skipped, 49 xfailed.
- Failing test: `tests/test_tr3_default.py::test_the_server_entry_point_loads_tr3_by_default`. It calls `sm.main(["--rival", "ai", "--port", "0"])`, and `server/__main__.py:160` exits with status 2: "cloudflared is required for public play ... or use --lan".
- Expected: the test checks that TR-3 is the default rival and passes on a machine without cloudflared.

## The authorized change (only this)
Add `"--lan"` to that `sm.main([...])` call.

## Conditions
- Keep every existing assertion and the test's purpose unchanged.
- Do not skip it, mock it away or weaken it in any other way.
- Do not change production code, the public-play requirement, weights, evaluation results or thresholds.
- Do not edit any other test. If another test in that file or anywhere else has the same problem, report it and do not fix it.
- Show that the test passes when cloudflared cannot be found: for example, run it with PATH set to exclude cloudflared, and confirm `shutil.which("cloudflared")` returns None in that run.
- Show that without `--lan` it fails the same way under that PATH, which reproduces the defect.

## Working rules
- Work on branch `fix/G4-CI-c1`, created from `release/G4-RC-pr` @ 5c1480f, in your own worktree.
- Run that test file, then the full suite in a clean worktree with `--extra online --extra train --extra play`. Report the real result lines.
- Commit and push `docs/final/orchestration/reports/G4-CI-c1-bug-fix.md`. That report is the handoff to QA.
- Do not merge, do not open or update a PR, and do not deploy.
