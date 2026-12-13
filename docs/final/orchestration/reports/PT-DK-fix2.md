---
handoff_id: HO-PT-DK-fix2
task_id: PT-DK-fix2
date: 2026-12-06
from: bug-fix
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/PT-DK-fix.md@1956174
source_branch: fix/PT-DK
status: complete
next_action: QA re-checks hint text
---

# PT-DK-fix2: hint wording (#255)

`web/keys.js` is the only place the hint appeared. HINT_A now reads "(with W: throw, with S: sweep). During a flip, press F to dive kick. G draw or sheathe, ..." and HINT_B the same with ".". The parenthesis was closed before the new sentence so the text reads as prose. No test pinned the old wording, so no test changed. No engine or logic change.
