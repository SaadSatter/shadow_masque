---
handoff_id: HO-T43-c1-qa
task_id: T43
date: 2026-12-03 (ET)
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/T43-c1-bug-fix.md@a518c71, docs/final/orchestration/reports/T43-qa.md@91aaa92, docs/final/orchestration/reports/T43-qa-defects.md@91aaa92
source_branch: gate/T43-c1-qa
source_commit: see the commit that holds this file (git log gate/T43-c1-qa -1)
reviewed_commit: a518c71
verdict: ACCEPT WITH NOTES
scope: QA-F1 re-check (T43-c1), Gate 1 close-out; no new tests needed
next_action: Gate 2 (Evaluation Specialist) per the T43 brief, then Gate 3
student_decision_required: no
---

# T43-c1: QA re-check

Verdict: **ACCEPT WITH NOTES**. QA-F1 is fixed. No new blocker or major finding. The note is that no real browser (Pyodide) run was possible here.

## Acceptance rows
| # | Criterion | Met | Evidence |
|---|---|---|---|
| 1 | QA-F1 test passes as a normal test, not weakened | met | `git diff 91aaa92 a518c71 -- tests/test_t43_qa.py` removes only the `@pytest.mark.xfail(strict=True...)` line; the body is unchanged. `pytest tests/test_t43_qa.py::test_hosted_archive_ships_the_module_the_page_can_select tests/test_web_build.py`: 13 passed, 1 skipped (PIL missing, pre-existing). |
| 2 | Built app loads `?play=baseline-disguise` | met at the archive level; not run in a browser | see below |
| 3 | New regression test is red on unfixed build.py | met | see below |
| 4 | Triage of the 4 reported failures | done | see below |
| 5 | Scope | met | a518c71 touches `tools/web/build.py` (+1 module), `tests/test_t43_qa.py` (marker only), `tests/test_web_build.py` (+1 test), the bug-fix report. No `agents/`, `pop/`, `web/` change. |

## (2) Built app
Done: `python -m tools.web.build --out <scratch>/dist` built 77 files. `web/keys.js` `parseOptions("?play=baseline-disguise")` (run in node) gives `{mode: human_vs_ai, seat: A, seed: 0, rival: "baseline-disguise"}`. Served `dist/` with `python -m http.server 8911`, fetched `game.zip` over HTTP (200, 316683 bytes), unzipped to a clean dir, which contains `agents/disguise_baseline.py`. Ran the page's exact call from that dir under `python -I`: `make_game('human_vs_ai','A',0,'baseline-disguise',False,True)` (honest=true, as `web/main.js:90`), ticked 60 times: label "Baseline, disguise specialist (scripted)", `pygame` not imported. Server stopped afterwards.
Could not run: Pyodide and Chromium. Playwright is not installed here (no node module, no browsers), and the Pyodide CDN is unreachable from this sandbox (HTTP 403 on cdn.jsdelivr.net). So the JS-in-browser path (loadPyodide, unpackArchive, Phaser render) is not exercised; `tools/web/smoke.cjs` (CI web-smoke) was not run and also only covers `?play=baseline`. Note: `baseline-disguise` is deliberately not in the manifest mode chooser; it is reached only by URL. Suggest the orchestrator or CI run the smoke against `?play=baseline-disguise` when a browser is available.

## (3) Red on unfixed build
At a518c71 I temporarily restored `tools/web/build.py` from 91aaa92 (then `git checkout` back; tree clean) and ran both tests: `2 failed`.
- `tests/test_web_build.py::test_the_archive_can_load_the_disguise_rival`: `ModuleNotFoundError: No module named 'agents.disguise_baseline'` (from `agents/modes.py` import in the unpacked archive).
- `tests/test_t43_qa.py::test_hosted_archive_ships_the_module_the_page_can_select`: assertion on the missing path.
Both pass with the fix. The new test would fail with the feature removed, so it is a real regression guard.

## (4) Triage of the 4 reported failures
Run at both commits in this same worktree, same command (`uv run --frozen --all-extras pytest -q` on the 4 node ids):
| test | 91aaa92 | a518c71 |
|---|---|---|
| test_eval_suite::test_a_real_heldout_run_is_claimed_once_per_frozen_policy | pass (2.0 s) | pass |
| test_qa_T08_probes::..._not_bypassed_by_seed_key_... | pass (2.8 s) | pass |
| test_qa_T08_probes::..._ledger_line_is_written_before_the_first_trial | pass (0.6 s) | pass |
| test_rl_train::test_smoke_training_runs_logs_exports_and_loads_back | FAIL: `time.time()-t0 < 60` took 424 s | FAIL: same assert, 545 s |
Result: `1 failed, 3 passed` at both (7:12 and 9:48).
- The 3 ledger/held-out tests pass at both commits in a fresh worktree, so they are NOT caused by the fix and NOT by missing ignored inputs here. The bug-fix's "exit 2" was probably transient, e.g. the held-out CLI claiming a ledger or frozen policy under concurrent worker runs or heavy load (not proved; I did not reproduce it).
- `test_smoke_training_runs_...` fails identically at both commits only on its wall-clock bound; machine load average was 339/312/244 (1/5/15 min) with about 10 pytest processes running. It is a load flake of a time-bound test, unrelated to the change (`tools/web`, no `agents/rl` or training code touched). The test's own training budget is `total_seconds=40`, so it cannot pass under this load; re-run when the machine is idle to confirm.

## Not checked
Full suite (the single full-suite slot is held by an ML worker, #190); targeted tests only. Browser/Pyodide run (above). QA-F2 to F4 (minor, from `T43-qa.md`) were out of scope for the fix and are unchanged. The `rl_train` test not re-run on an idle machine.
