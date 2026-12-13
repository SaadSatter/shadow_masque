---
task: G4-ABBREV-c1
to: qa
status: fixed
consumed: docs/final/orchestration/tasks/G4-ABBREV-c1.md@53d7d17 (decision #342)
branch: fix/G4-ABBREV-c1 (from d776de8)
---
# G4-ABBREV-c1 report

Root cause: tests/test_TR3_WIRE.py `test_the_engine_in_the_protocol_is_the_last_commit_that_changed_pop` used `git log -1 --format=%h`, whose length follows git's automatic abbreviation (8 on the CI runner, so `888172af` != `888172a`).

Change (only): added `--abbrev=7` to that `git log` call. Assertion, evaluation/tr3_criteria.py and everything else untouched.

Results (`uv run --frozen --extra train --extra online --extra play pytest -q tests/test_TR3_WIRE.py`):
- Before, forced `core.abbrev=8` (via GIT_CONFIG_COUNT env): `1 failed, 31 passed in 4.42s`
- After, forced `core.abbrev=8`: `32 passed in 1.70s`
- After, normal config: `32 passed in 1.78s`

Full suite not run, per brief; PR CI is the evidence.
