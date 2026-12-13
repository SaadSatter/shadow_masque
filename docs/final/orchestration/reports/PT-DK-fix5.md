---
handoff_id: HO-PT-DK-fix5
task_id: PT-DK-fix5
from: bug-fix
to: qa
consumed: docs/final/orchestration/reports/PT-DK-qa4.md@91ce497
reviewed_commit: c2fa34a
source_commit: 23312f3 (code); see branch fix/PT-DK-c5 head for this report
status: done
---

# PT-DK-fix5

Branch `fix/PT-DK-c5` from c2fa34a (brief names fix/PT-DK; pushed as a new branch, no force). QA's `tests/test_pt_dk_qa4.py` brought in unchanged from 91ce497.

## DK-6 (#257): fixed

Root cause: `play.py:335` held only a comment naming `air_attack(`; the substring test passed without a call.

Repair:
- `play.py`: imports `air_attack`; the human input path now does `latched = kick_latch.apply(...)` then `act = air_attack(act, legal) if latched is not None else None`. Behaviour is unchanged: `KickLatch.apply` returns None exactly when the latch suppresses, otherwise `air_attack(act, legal)`, and `air_attack(None, ...)` is None. The latch still sees the original act. The comment-only mention is removed.
- `tests/test_pt_dk_fix.py::test_three_input_sites_use_the_helper` (change approved in #257): now parses each of play.py, web/bridge.py, server/match.py with `ast` and requires an executable `air_attack(...)` call (Name or Attribute).

## Tests

- Targeted DK files: 68 passed, 1 xfailed, 1 strict XPASS (below).
- Full suite, clean committed tree (23312f3), `uv run --all-extras pytest -q`:
  `1 failed, 3863 passed, 34 skipped, 12 xfailed, 10 warnings in 562.53s (0:09:22)`.
- The one failure is `tests/test_pt_dk_qa4.py::test_play_py_has_a_real_air_attack_call`, reported `XPASS(strict)`: QA's DK-6 xfail now passes, as the brief expected. For QA to un-xfail; I did not edit it.
- Not run: manual desktop play-through.
