---
handoff_id: HO-INT-P2-fix-bug-fix
task_id: INT-P2-fix
date: 2026-12-08 ET
from: bug-fix
to: qa
configured_model: claude-sonnet-5-5
consumed: docs/final/orchestration/reports/INT-P2-tech-lead.md@4e4c229 (brief docs/final/orchestration/tasks/INT-P2-fix.md@f35c60b)
source_branch: fix/INT-P2
base_commit: 4e4c229
---

# INT-P2-fix: bug-fix report

## Root cause
Two tests diffed the SPK4 base 09ba565 against HEAD to assert "the SPK4 task changed only X". On the integration branch HEAD includes scroll-side work, so the diff lists other files. The intent concerns only the SPK4 task.

## Repair (endpoints only; same assertions, same path lists)
- tests/test_pt7_p2_qa2.py: `test_the_only_existing_test_changed_since_09ba565_is_the_spk5_token`, both `git diff PRIOR HEAD` calls now `PRIOR SPK4_HEAD` (new constant `SPK4_HEAD = "5a278d5"`, SPK4 head). The sibling `test_spk2_and_spk3_sources_are_byte_identical...` is unchanged (not named).
- tests/test_spk4_bot.py: `test_nothing_older_imports_...`, the git diff is `BASE SPK4_WORK` (`SPK4_WORK = "3412234"`); the import checks still read HEAD files.
Probe of the pinned ranges: `git diff --name-only 09ba565 5a278d5 -- tests` = test_pt7_p1_spk2_bot.py, test_spk4_bot.py (within allowlist); `09ba565 3412234 -- agents/rl tools/rl pop` is empty.

## Probes (checks still bite)
Scratch commits (not pushed): 5ff0cd6 = 3412234 + a line in pop/versus.py; 9c745dc = 5a278d5 + a line in tests/test_t44_qa.py. With the constants temporarily set to those SHAs, both tests FAILED (`2 failed, 31 passed`); constants restored, tree clean. 

## Tests
Targeted: `uv run --all-extras pytest -q tests/test_pt7_p2_qa2.py tests/test_spk4_bot.py` -> 33 passed.
Full suite (once, clean tree): `4254 passed, 71 skipped, 49 xfailed, 10 warnings in 855.14s (0:14:15)`. Counts separated: failed 0, passed 4254, skipped 71, xfailed 49 (was 2 failed, 4252 passed).
