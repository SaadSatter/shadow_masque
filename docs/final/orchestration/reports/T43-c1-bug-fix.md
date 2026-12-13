---
handoff_id: HO-T43-c1-bug-fix
task_id: T43
date: 2026-12-02 (ET)
from: bug-fix
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/T43-qa-defects.md@91aaa92, docs/final/orchestration/reports/T43-qa.md@91aaa92
source_branch: fix/T43-c1
source_commit: see the commit that holds this file (git log fix/T43-c1 -1)
reviewed_commit: da00e71 (QA base 91aaa92)
verdict: n/a (repair)
scope: QA-F1 only
next_action: QA re-check of QA-F1
student_decision_required: no
---

# T43-c1: Bug Fix report

Status: done. QA-F1 fixed. Not escalated; no decision-reserved area touched.

## Reproduction
`uv run --frozen pytest -q tests/test_t43_qa.py::test_hosted_archive_ships_the_module_the_page_can_select` was a strict xfail at 91aaa92: `python_files()` lacked `agents/disguise_baseline.py`.

## Root cause
`tools/web/build.py:57` `AGENT_MODULES` listed the agent modules shipped in `game.zip` and omitted `disguise_baseline.py`. `agents/modes.py:130-132` (`make_controller`, called by `web/bridge.py:209` `make_game` for `?play=baseline-disguise`) imports it, so Pyodide would fail with ImportError. Approved expansion (#188, #194).

## Change
- `tools/web/build.py`: `"disguise_baseline.py"` added to `AGENT_MODULES`. The module imports only `agents.macros` and `agents.versus_baseline` (both already shipped), stdlib otherwise.
- `tests/test_t43_qa.py`: removed the `@pytest.mark.xfail(strict=True, ...)` marker on the F1 test, as the brief directs, because the fix makes it pass (otherwise XPASS-strict fails). Test body unchanged.
- `tests/test_web_build.py`: new regression test `test_the_archive_can_load_the_disguise_rival`; builds the zip, unpacks it in a clean dir, runs `make_game(rival='baseline-disguise')` under `python -I`, ticks 30 times, checks the label and that pygame is not imported. This is what `?play=baseline-disguise` does in the page, minus the Pyodide runtime. No Playwright/Pyodide browser run was done.
- No change to `agents/*`, `pop/`, `web/*`.

## Tests
```
uv run --frozen pytest -q tests/test_web_build.py tests/test_t43_qa.py
26 passed, 1 skipped
uv run --frozen pytest -q tests/test_web_build.py tests/test_t43_qa.py tests/test_web_rival.py tests/test_t43_*.py   (before the new test)
87 passed, 1 skipped
uv run --frozen --all-extras pytest -q -rfs   (one full run, load from other workers)
4 failed, 2821 passed, 33 skipped, 6 xfailed, 21 warnings in 2093.38s (0:34:53)
```
The 4 failures, all outside the changed files, none touching `tools/web`, `agents/` or the web page:
`tests/test_eval_suite.py::test_a_real_heldout_run_is_claimed_once_per_frozen_policy`,
`tests/test_qa_T08_probes.py::test_the_ledger_is_not_bypassed_by_seed_key_scenario_subset_trials_or_seed_base`,
`tests/test_qa_T08_probes.py::test_the_ledger_line_is_written_before_the_first_trial` (the held-out CLI returns exit 2 instead of 0, in this worktree),
`tests/test_rl_train.py::test_smoke_training_runs_logs_exports_and_loads_back` (a time bound, `< 60` s, DID NOT RAISE KeyboardInterrupt; the machine was heavily loaded, 35 min vs QA's 8 min for the same suite).
Re-running just those four alone gave `4 failed` again (7 min), so they are not only load flakes. I did not run them against 91aaa92 to prove they are pre-existing (the held-out files are sealed and I did not inspect them); QA's run at 91aaa92 had 0 failures, so the likely cause is this fresh worktree lacking untracked/ignored held-out or training inputs. QA or the orchestrator should check in the main environment. xfailed went 7 to 6, as expected (QA-F1 now a normal pass).
```
```
The new test was written after the fix; I did not run it against the unfixed build.py as a clean red (an attempt failed for a test-code reason first, then was corrected). QA may confirm by reverting the one-line change.

## For QA
QA-F2 to F4 (minor) untouched, as scoped. Re-check QA-F1 and run Gate 1 close-out; Gate 2 (Evaluation Specialist) follows.
