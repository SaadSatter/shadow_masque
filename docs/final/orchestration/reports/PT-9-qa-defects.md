---
handoff_id: HO-PT-9-qa-defects
task_id: PT-9
date: 2026-12-06 ET
from: qa
to: bug-fix
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-9-qa.md@4c36c9d
source_branch: gate/PT-9-qa
source_commit: 89a85c30e394bf44a02f43c7488fe4345302bdcd
reviewed_commit: 89a85c30e394bf44a02f43c7488fe4345302bdcd
verdict: REJECT
scope: PT9-QA-1 (major); PT9-QA-2 (minor, may wait for fix/PT-DK)
next_action: Bug Fix Agent repairs the panel CSS on task/PT-9; QA re-checks
student_decision_required: no
---

# PT-9 defects

| id | sev | where | repro | expected vs actual |
| --- | --- | --- | --- | --- |
| PT9-QA-1 | major | `web/index.html` and `web/online.html`: `#help td:not(:first-child) { white-space: nowrap }`, `#help { max-width: 520px }` | build with `tools.web.build`, serve on 8217, `node tests/pt9_qa_layout_probe.cjs` (playwright and Chrome), or open at 1920 px | table 706 px in a 520 px panel; arrow column clipped in the sidebar, spills outside the panel when below. Expected: every column inside the panel at all widths, canvas still 1056x600 |
| PT9-QA-2 | minor | `web/keys.js` dive-kick note | `tests/test_pt9_qa_probes.py::test_panel_tells_the_player_to_release_the_jump_keys` (strict xfail) | say to release the jump keys before attack; QA un-xfails after the repair |
