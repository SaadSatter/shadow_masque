---
handoff_id: HO-PT-DK-qa3
task_id: PT-DK-qa3
date: 2026-12-06 17:20 ET
from: qa
to: bug-fix
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/PT-DK-fix3.md@4ec8484
source_branch: gate/PT-DK-qa3
source_commit: see git log of gate/PT-DK-qa3 (tests commit precedes this report)
reviewed_commit: 4ec848447122ea7e6276ed9b1a6cce7645f29c62
verdict: REJECT
scope: verify #255 (no follow-up attack after a dive kick with attack held) on desktop, web bridge, online Match
next_action: Bug Fix keeps the #255 behaviour and restores 5 existing tests that fix3 broke (see defects)
student_decision_required: no
---

# PT-DK-qa3: QA report

Status: done

## Work completed
Branched `gate/PT-DK-qa3` from 4ec8484. Brought in QA tests from qa (6727d01, unchanged) and qa2 (654cd99, unchanged), removed the strict xfails that now pass (DK-1 x3, DK-1b, DK-4, DK-4b x2), kept DK-2 xfail (#253). Added `tests/test_pt_dk_qa3.py` (online Match: held attack through kick and landing queues nothing; fresh press after release attacks again). The #255 behaviour is fixed. The change however breaks 5 existing tests (4 are a real behaviour regression in refusal logging, 1 is a brittle source-grep), so the verdict is REJECT.

## Paths
tests/test_pt_dk_qa.py (xfails removed), tests/test_pt_dk_qa2.py (from 654cd99, xfails removed), tests/test_pt_dk_qa3.py (new), this report.

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Kick works with keys held (desktop, web, online) | Met | qa/qa2 tests pass: standing/running flip, held Up/Down/Shift, online `dive_kick`, desktop window test (57 pass in the DK files) |
| 2 | No throw/lunge/sweep after a kick when attack held through landing | Met | DK-4, DK-4b (2 params) pass un-xfailed on WebGame; new online Match test passes; desktop uses the same `KickLatch.apply` (play.py:335) |
| 3 | Fresh presses and ground controls unchanged | Met | `test_ground_*`, `test_non_attacks_unchanged...`, new `test_online_fresh_press_after_release_attacks_again`, fix3's latch tests |
| 4 | AI paths untouched | Met | diff 226c499..4ec8484 is play.py, server/match.py, web/bridge.py, tests, report only; no agents/ pop/ render/ |
| 5 | Hint wording | Met | web/keys.js:115,117 unchanged by fix3; `test_hint_text_says_attack_kicks_in_the_air` passes |
| 6 | Full suite real line; ledger tests re-run if they fail | Not met | see Tests run: 5 existing tests fail because of this change |

## Tests run
```
uv run --all-extras pytest -q   (dirty tree, load avg ~3.5)
8 failed, 3852 passed, 34 skipped, 12 xfailed, 10 warnings in 607.83s
```
Failures: 3 heldout-ledger tests (test_eval_suite heldout claim, 2 in test_qa_T08_probes): environmental. They exit 2 because my tree was dirty (uncommitted test edits). After committing, `pytest tests/test_eval_suite.py::test_a_real_heldout_run_is_claimed_once_per_frozen_policy tests/test_qa_T08_probes.py` gives `15 passed, 1 xfailed`. Not a fix3 issue. Remaining 5 failures are real:
```
uv run --all-extras pytest -q tests/test_t20_qa_refused_mirror.py tests/test_pt_dk_fix.py
5 failed, 11 passed     (4 refused_mirror params [1-None],[2-None],[4-baseline],[5-baseline]; test_three_input_sites_use_the_helper)
at 226c499 (scratch worktree): 31 passed, 1 xfailed for the same files plus ledger tests
```
4568dbf: the ledger tests and refused-mirror tests pass there too (20 passed, 1 xfailed; rootdir run from the scratch worktree).
```
uv run --all-extras pytest -q tests/test_pt_dk_qa.py tests/test_pt_dk_qa2.py tests/test_pt_dk_fix3.py tests/test_pt_dk_qa3.py
all pass, 1 xfailed (DK-2, by design)
```

## Findings
Reproduced:
- [major] server/match.py:142-143 (`_note_refused`) and web/bridge.py `KickLatch.apply` — the latch drops a held attack (LUNGE etc.) in `WebGame.tick` without stepping it, while `_note_refused` skips it, so the input is neither stepped nor logged. `tests/test_t20_qa_refused_mirror.py::test_refused_mirror_agrees_with_real_resolution[1-None|2-None|4-baseline|5-baseline]` fail with 26 `'dropped silently', 'LUNGE'` mismatches (existing test contract: a requested action the real tick did not step must be logged refused). Repro: `uv run --all-extras pytest -q tests/test_t20_qa_refused_mirror.py`. Expected pass (as at 226c499); actual 4 fail.
- [minor] tests/test_pt_dk_fix.py:25 `test_three_input_sites_use_the_helper` greps for `air_attack(` in play.py; play.py now calls `kick_latch.apply`. Behaviour fine; the existing test is stale. Fix by keeping the call visible or by an approved test update (existing tests are not editable by Bug Fix or QA without approval).
Unverified: none.

Choice for Bug Fix: either log the suppressed attack as refused (e.g. mirror the latch result so the log and the tick agree) or, if suppression should be invisible, get an approved update to the refused-mirror contract. I recommend the first, which needs no test change.

## Not checked
Real keyboard/pygame window play and the Playwright browser smoke (not run: no browser in this task's scope; covered through WebGame/Match/play.py-loop tests). The desktop loop is covered by `test_desktop_window_held_up_and_down_kick` and shared `KickLatch.apply`, not by a new held-through-landing desktop test.

## Cycle note
This is corrective cycle 2 of 2 for DK-4; the defect above is new (a regression from fix3), so a further failure goes to the orchestrator.
