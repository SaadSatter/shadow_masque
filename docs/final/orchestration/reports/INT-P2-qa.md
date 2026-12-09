---
handoff_id: HO-INT-P2-qa
task_id: INT-P2-qa
date: 2026-12-08 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/INT-P2-fix-bug-fix.md@872477f; docs/final/orchestration/reports/INT-P2-tech-lead.md@4e4c229 (brief tasks/INT-P2-qa.md@a4181a8)
source_branch: gate/INT-P2-qa
source_commit: 872477f
reviewed_commit: 872477f (code b28eed7)
verdict: ACCEPT WITH NOTES
scope: Gate 1 on fix/INT-P2 (merge 5b7b54b of gate/PT-7-p2-qa2 into experiment/scroll)
next_action: orchestrator Gate 2 / Gate 3
student_decision_required: no
---

# INT-P2-qa: QA report

Status: done

## Acceptance criteria
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Merge 5b7b54b conflicts resolved mechanically | yes | RULE_SOURCE_MAP.md has R-V-PT7a..g once each (a x3 rows as before); VERSUS_REPIN = "5b7b54b" (tests/test_t44_qa.py:29), history comment kept per TL report; 966e8ba is the only re-pin |
| 2 | No golden regenerated | yes | no golden/outcome-hash file in `git diff 4e4c229 872477f` (only 2 tests + report); M3 tests pass unchanged in full suite |
| 3 | All features present | yes | pop/guards.py `take_hit`/GUARD_HEARTS, pop/versus.py `_hit_guard`, `_pickup` clears `disguised`; agents/{spike_aware,protected_aware,hold_aware,lunge_aware}.py present; the corresponding PT-4..PT-7/spk4 test files pass |
| 4 | Locked files and agents/rl identical to 9b551c8 | yes | `git diff --stat 9b551c8 HEAD -- agents/baseline.py agents/macros.py agents/versus_baseline.py agents/rl pop/observation.py pop/interface.py pop/runner.py pop/engine.py` is empty. Other differences vs 9b551c8 are intended: pop/guards.py, pop/versus.py, agents/model_player.py, agents/modes.py, plus four added bot files |
| 5 | Two endpoint fixes keep assertions/paths, still bite | yes | `git diff 4e4c229 872477f -- tests` changes only the endpoint args plus a constant (SPK4_HEAD 5a278d5, SPK4_WORK 3412234; both ancestors of HEAD). Probe repeated: scratch commit e427f12 (3412234 + line in pop/versus.py) and 7e5078c (5a278d5 + line in tests/test_t44_qa.py), constants temporarily set to them: both tests FAILED (`2 failed, 31 deselected`); tree restored, 33 passed |
| 6 | Observation schema unchanged vs 8babd41 | yes | pop/observation.py and pop/interface.py have an empty diff vs 8babd41 (static). The only engine edits are pop/guards.py and pop/versus.py; new Guard fields `_hearts/_stagger/_displaced` start with underscore and `Guard.snapshot()` drops underscore keys (pop/guards.py:226); nothing outside guards.py reads them. No key path was added or removed, so the Gate 2 "strict subset of key paths" reading is consistent with fewer uniform takes, not a removed key |
| 7 | Full suite once, clean tree, 0 failed | yes | below |

## Tests run
```
uv run --all-extras pytest -q -p no:cacheprovider   (clean tree, HEAD 872477f)
4254 passed, 71 skipped, 49 xfailed, 10 warnings in 697.46s (0:11:37)
```
Counts: failed 0, passed 4254, skipped 71, xfailed 49. This matches the Bug Fix report. My added tests/test_int_p2_qa.py: 3 passed (run separately, not in the 4254).

## Findings
- [minor, risk, not changed per brief] tests/test_pt7_p2_qa2.py:105 test_spk2_and_spk3_sources_are_byte_identical_to_the_prior_review still diffs PRIOR (09ba565) against HEAD for agents/{protected_aware,hold_aware,spike_aware}.py. It passes now only because nobody has touched those three files since. Any later fix to a spk bot fails it. If PRIOR is unreachable (shallow clone) `git diff --quiet` returns 128 and the test FAILS rather than skipping, unlike its siblings. Reproduce: append a comment to agents/spike_aware.py and run the test. Same family as the two fixed tests; fix when it first bites (pin to the SPK4 head).
- [minor, note] The two repaired tests skip silently when the pinned SHA is unavailable (shallow clone), so they give no signal there; they ran and passed here (not in the skipped 71 for that reason; PRIOR and both SHAs resolve).
- No reproduced failures; no leaks of guard health found statically (guard hearts private, snapshot excludes underscore fields). Gameplay-level leak checks are Gate 2's scope (not rerun here).

## Known limitations
Static schema check only, no new game runs. Probe commits e427f12 and 7e5078c are unreferenced scratch, not pushed.

## Unresolved findings
The first minor above (risk only).

## Requested next action
Orchestrator: proceed to Gate 2/3 on fix/INT-P2 @ 872477f.

## Student decision required
none
