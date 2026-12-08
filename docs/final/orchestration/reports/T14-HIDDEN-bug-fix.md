---
handoff_id: HO-T14-HIDDEN-fix
task_id: T14-HIDDEN
from: bug-fix
to: qa
configured_model: claude-sonnet-5-5
consumed: docs/final/orchestration/reports/PT-7-pickup-qa.md@afa5da3 (gate/PT-7-pickup-qa); brief docs/final/orchestration/tasks/T14-HIDDEN.md on main
base: task/PT-7-pickup @ 16b85ff
branch: fix/T14-hidden
status: done
---
# T14-HIDDEN: bug fix report

## Root cause
1. Failing test: stale expectation, not a code defect. `test_human_on_seat_b_uses_seat_b_keys_only` (tests/test_gate_t14_qa_bridge.py) asserted that WASD does nothing for a human on seat B in the default `human_vs_ai` mode. Commit 7bbab99 (T19, 2026-11-24) added `ALL_KEY_NAMES`/`to_seat_keys` and the `KEY_MAP.values()` held-key path (web/bridge.py:62-73, 314) under decision #55, and #89 confirms it: outside local two-player the player's own seat accepts both WASD and the arrows. The test has failed since then. It was hidden because of (2).
2. Hiding: line 185 `yaml = pytest.importorskip("yaml")` was module level, so without PyYAML (uv env) all 18 tests were skipped.

## Repair (test file only; no web/ or pop/ change)
- Changed the one assertion to `!=`, with a CHANGED comment citing #55/#89/T19. "A's keys never move B" is still asserted for `local_two_players` by the existing test just above it (passes). Nothing removed or skipped.
- Moved the `importorskip("yaml")` into `load_wf`, so only the 3 workflow tests (2 parametrized + 1) skip without PyYAML. No dependency added.

## Results (uv, `--all-extras`, no PyYAML)
- tests/test_gate_t14_qa_bridge.py: 15 passed, 3 skipped (yaml). Before: 18 skipped. So 15 previously hidden tests now run.
- With anaconda python (PyYAML present): 18 passed.
- Full suite, clean committed tree, run once: `4148 passed, 67 skipped, 41 xfailed, 10 warnings in 407.79s`. 0 failed.
- Note: an earlier full run with the edit uncommitted gave 3 failures (test_eval_suite held-out claim, 2 in test_qa_T08_probes). Cause: the held-out ledger tests require a clean tree (decision #64). They passed once committed. Not a defect.
- Skips: 65 -> 67 relative to QA's count is +3 yaml skips in the t14 file less 1 elsewhere is not verified; I did not diff skip lists.

## Not done
- Bisect of the exact failing commit: attributed from code history (7bbab99), not by running each commit.
- Browser and Pyodide behaviour.
