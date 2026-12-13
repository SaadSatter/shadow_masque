---
handoff_id: HO-INSTR-1-c1-bug-fix
task_id: INSTR-1
date: 2026-12-05 ET
from: bug-fix
to: qa
configured_model: claude-sonnet-5-5
consumed: docs/final/orchestration/reports/INSTR-1-auditor.md@cc8b025
source_branch: fix/INSTR-1-c1
base_commit: 42cfce7
status: done
---

# INSTR-1-c1: bug-fix report

Docs-only fixes per `tasks/INSTR-1-c1.md`. No other edits; N2 and N4 left.

| Item | Change |
| --- | --- |
| N1 | `AGENT_IDENTITY_POLICY.md` point 7: second sentence is now the exact #220 quote "Keep this instruction correction separate from the proposed course-tool extension." |
| N3 | `COURSE_ROLE_MAP.md` "What is not registered": Evaluation Specialist restored (registration is Saad's, #218); section dated 2026-12-05 (#220, #218) |
| Contradiction | `COURSE_ROLE_MAP.md` lines 3-5: the eight course development roles are coverage categories for G2/G3 role coverage; the professor's G4 production-agents requirement is separate and judged on the professor's text. No counter language |

## Tests
The QA test file is not on the base commit. I copied it from 7b1cf6f temporarily, ran, and removed it (not committed).
`uv run pytest -q tests/test_instr1_identity_policy_qa.py tests/test_agent_registration.py tests/test_orchestration_config.py tests/test_eval_t08fix1_docs.py` -> `39 passed in 0.20s`. Full suite not run (docs-only).

## Not verified
Full suite; official repository.
