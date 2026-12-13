---
task: FB-COUNT-c1
role: qa
to: orchestrator
status: done
consumed: docs/final/orchestration/reports/FB-COUNT-c1-bug-fix.md@740d365
reviewed_commit: 740d365
source_commit: see branch head gate/FB-COUNT-c1-qa
verdict: ACCEPT WITH NOTES
---
# FB-COUNT-c1 Gate 1 QA

## Acceptance criteria to evidence
| # | Criterion | Result | Evidence |
|---|---|---|---|
| 1 | Unique failed decisions in play.py, server/__main__.py, Match.trace(); key never merges across seats/matches; log keeps both reasons | met | Diff read: play.py:415 and server/__main__.py:68 use the helper / `trace['failed_decisions']`; `trace()` keeps `fallbacks` and adds `failed_decisions`. Real TR-3 injected error: `len(fallback_log)==2`, unique count 1, `fallbacks`==`policy_errors`==1; server trace `failed_decisions==1`, `fallbacks` 2 entries with both reasons. Key test over 2 matches x 2 seats x 2 calls x 2 reasons = 16 entries -> 8. |
| 2 | Regression tests catch the defect; F1 tests pass on top of 740d365 | met with note | Pre-fix behaviour reproduced: with the strict-xfail markers removed, the two F1 tests from fe6d197 FAIL (`assert 2 == 1`, the old `len(log)` count). They assert the log has one entry, which contradicts the chosen design (both reasons stay in the log). So they cannot "pass"; the same scenarios rewritten onto the new count pass (`tests/test_qa_FB_COUNT_c1.py`). Bug Fix's own tests are import-bound to the new helper (not seen failing); my seat/server tests show len() would give 2 where the helper gives 1. |
| 3 | Out of scope untouched | met | `git diff 0de32d6 740d365` over agents/ pop/ evaluation/ tools/ web/bridge.py is empty (agents/modes.py byte-identical). Changed: play.py, server/__main__.py, server/match.py, new web/fallback_count.py, new tests/test_fb_count.py. No existing test edited (only an A in tests/). Weights/TR-2/TR-3 policies untouched. |
| 3b | Helper location / import boundary | met, note | `web/fallback_count.py` has no imports beyond `__future__`; subprocess check shows importing it plus `server.match` loads no pygame. `play.py` and `server/` importing from `web/` matches existing layering (server already imports web.bridge). Note: web/ is part of the hosted build tree; the module is tiny and tools/web/build.py was not checked for whether it ships it (harmless either way). |
| 4 | Already-correct consumers still 1 per failure | met | `ModeRival.fallbacks` / bridge label count: 1 for the injected error (test). Evaluation code untouched and reads per-seat `fallbacks` counters, not log lengths (grep of evaluate.py, evaluation/*). |
| 5 | Full suite, fresh clean worktree of my commit d276fa7 (adds only my test and report), extras online, train, play | met | `4666 passed, 72 skipped, 49 xfailed, 11 warnings in 948.38s (0:15:48)` (4658 + my 8 tests) |

## Findings
- N1 (note, minor): the TR3-DEFAULT QA F1 tests (fe6d197) assert `len(log)==1` and remain failing by design; the orchestrator should treat F1 as resolved by the unique count, not by changing the log. Not a defect in the fix.
- N2 (note, cosmetic): the server key uses `frame`; two distinct failures in one frame on the single AI seat would merge. Only one decision per seat per frame exists, so none reproduced.
- N3 (note): Bug Fix did not watch its tests fail pre-fix; mitigated above.

## Not checked
Browser/Playwright (no UI change); live model; the print strings of play.py/server were verified by source, not by running a full duel.

## Tests
`tests/test_qa_FB_COUNT_c1.py` (8 tests) + `tests/test_fb_count.py`: 15 passed.
