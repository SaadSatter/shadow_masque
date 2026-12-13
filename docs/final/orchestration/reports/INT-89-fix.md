---
handoff_id: HO-INT-89-fix
task_id: INT-89-fix
date: 2026-12-07 ET
from: bug-fix
to: qa
configured_model: claude-sonnet-5-5
consumed: docs/final/orchestration/reports/INT-89-qa.md@1ba1d55
source_branch: fix/INT-89-c1
reviewed_commit: 1ba1d55
status: done
---

# INT-89-fix report

Defect F1 reproduced (test failed on the stale source-string) and fixed. Test-only change.

Root cause: `tests/test_pt9_help_panel.py::test_dive_kick_wording_and_air_conversion` asserted the pre-fix source line `act == "LUNGE" and "KICK" in legal`. PT-DK (#253, #257) replaced it with `web/bridge.py:87 air_attack` and `KickLatch.apply`.

Changed assertion (authorised by #264 item 6; the old one contradicted an approved change):
- Old: `'act == "LUNGE" and "KICK" in legal' in bridge.py source`.
- New: behavioural checks that `air_attack` maps LUNGE, THROW and SWEEP to KICK when KICK is legal, leaves them unchanged when it is not, and leaves non-attack actions and None alone; plus source checks that `WebGame` goes through `self.kick_latch.apply(seat, act, legal` and `air_attack`. All wording checks are kept unchanged. The new assertion is stricter than the old one (three attacks, the negative cases).

Tests: `uv run --all-extras pytest -q tests/test_pt9_help_panel.py` gave `11 passed in 4.55s`. No full suite run (per instruction).

Not touched: F3 (timing test), the full suite, the #263 re-check.
