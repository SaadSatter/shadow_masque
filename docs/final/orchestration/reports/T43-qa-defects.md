---
handoff_id: HO-T43-qa-defects
task_id: T43
date: 2026-12-02 (ET)
from: qa
to: bug-fix
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/T43-tech-lead.md@da00e71
source_branch: gate/T43-qa
source_commit: see the commit that holds this file (git log gate/T43-qa -1)
reviewed_commit: da00e71
verdict: REJECT
scope: one major defect, hosted build omits the new module
next_action: add the module to the hosted build list, un-xfail nothing yourself (QA does), report
student_decision_required: no
---

# T43: QA defect handoff

reviewed commit: da00e71 (branch task/T43). Decision-reserved area touched: no.

## QA-F1 (major): hosted archive lacks agents/disguise_baseline.py
- Steps: `uv run --frozen python -c "from tools.web import build; print('agents/disguise_baseline.py' in {n for n,_ in build.python_files()})"`
- Expected: True (the page's `?play=baseline-disguise` and `?rival=baseline-disguise`, added in `web/keys.js`, build `modes.make_seat_rival` which imports `agents.disguise_baseline`).
- Observed: False; `AGENT_MODULES` at `tools/web/build.py:57` is `("__init__.py", "baseline.py", "macros.py", "versus_baseline.py", "modes.py")`.
- Failing test: `tests/test_t43_qa.py::test_hosted_archive_ships_the_module_the_page_can_select` (strict xfail, reason QA-F1; it becomes XPASS, which fails the run, once fixed: QA removes the marker on re-check).
- Suspected files (advisory): `tools/web/build.py` (add `"disguise_baseline.py"`). The T43 brief's write set does not name this path; the orchestrator's dispatch must grant it. Then run `tests/test_web_build.py` and `tests/test_web_rival.py` (stdlib-only and archive checks), and confirm `agents/disguise_baseline.py` imports only the stdlib and `agents.macros` / `agents.versus_baseline`.
- Constraint: no change to `agents/versus_baseline.py`, `agents/macros.py`, `agents/baseline.py` (baseline-4 pins).

Not defects, for the record: QA-F2 to F4 (minor, see `T43-qa.md`).
