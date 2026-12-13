# G4-ABBREV-c1 — Bug Fix: a git abbreviation-length test failure (decision #342)

## Defect handoff
- Reviewed commit: dev PR #85 head `d776de861a285ee54b517b38d79108e4bfc63623` (`docs/G4-PUB`).
- Evidence: CI run 49162404166, Python 3.11 and 3.12, each 1 failed and 4744 passed. The main push run on 6a2cf1f fails the same way, so the failure is not caused by the PR.
- Failing test: `tests/test_TR3_WIRE.py::test_the_engine_in_the_protocol_is_the_last_commit_that_changed_pop`. It runs `git log -1 --format=%h -- pop` and compares the result with `FINAL_ENGINE = "888172a"`.
- Cause: on the GitHub runner, git's automatic abbreviation length has grown to 8, so `%h` returns `888172af`.
- Expected: the test compares a 7-character abbreviation, as it always did.

## The authorized change (only this)
Add `--abbrev=7` to that `git log` call. Make no other change:
- the assertion and its intent stay;
- do not change `evaluation/tr3_criteria.py`, runtime code, weights, results, artifacts or tags.

## Show
- Reproduce the failure locally by forcing a longer abbreviation, for example `git -c core.abbrev=8 log …`, or by running the test with `GIT_CONFIG_PARAMETERS` set so that `core.abbrev=8`.
- Show it fails before the change and passes after.
- Show the file passes normally.

## Working rules
- Work on branch `fix/G4-ABBREV-c1`, created from `docs/G4-PUB` @ d776de8, in your own worktree.
- Run the test file only. CI on the PR is the full-suite evidence.
- Commit and push `docs/final/orchestration/reports/G4-ABBREV-c1-bug-fix.md`.
- Do not merge or open a PR. Do not touch the main checkout's working tree.
