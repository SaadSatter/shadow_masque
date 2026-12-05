---
handoff_id: HO-INSTR-1-c1-qa
task_id: INSTR-1
date: 2026-12-05 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
consumed: docs/final/orchestration/reports/INSTR-1-c1-bug-fix.md@6097f56; docs/final/orchestration/reports/INSTR-1-auditor.md@cc8b025
reviewed_commit: 6097f56
source_branch: gate/INSTR-1-c1-qa
verdict: ACCEPT
---

# INSTR-1-c1: QA re-check

Branch `gate/INSTR-1-c1-qa` from 6097f56. QA test file `tests/test_instr1_identity_policy_qa.py` merged in from 7b1cf6f (unchanged).

## Acceptance criteria -> evidence
| Criterion | Met | Evidence |
| --- | --- | --- |
| N1 exact quote | yes | `AGENT_IDENTITY_POLICY.md:31-32` has "Keep this instruction correction separate from the proposed course-tool extension." line-wrapped; the text is a verbatim substring of the #220 row in `DECISIONS-2026-11-28.md` (grep confirmed) |
| N3 list and date | yes | `COURSE_ROLE_MAP.md:79-86`: section dated "As of 2026-12-05 (#220, #218)"; Evaluation Specialist listed as not registered, registration is Saad's (#218) |
| Lines 3-5 contradiction | yes | `COURSE_ROLE_MAP.md:3-7`: eight roles are coverage categories for G2/G3; the professor's G4 production-agents requirement is separate, judged on the professor's text; no counter language |
| Nothing else changed | yes | `git diff --name-only 42cfce7 6097f56`: `AGENT_IDENTITY_POLICY.md`, `COURSE_ROLE_MAP.md`, `reports/INSTR-1-c1-bug-fix.md` only |
| Four targeted test files | yes | `uv run pytest -q tests/test_instr1_identity_policy_qa.py tests/test_agent_registration.py tests/test_orchestration_config.py tests/test_eval_t08fix1_docs.py` -> `39 passed in 0.20s` (load avg 3.89 4.97 4.79) |

## Findings
None. Minor observation: the `COURSE_ROLE_MAP.md` header still reads "Written 2026-11-24" while the lower section is dated 2026-12-05; the auditor's ruling asked only for the section date, so this is acceptable. N2 and N4 left per auditor rulings (N4 goes to workstream C).

## Not checked
Full suite (docs-only change, targeted tests only per brief); official repository.
