---
handoff_id: HO-INSTR-1-tech-lead
task_id: INSTR-1
date: 2026-12-05 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/INSTR-1.md@3cdbc52
source_branch: task/INSTR-1
source_commit: ec19fac
reviewed_commit: n/a
verdict: n/a
scope: one authoritative agent identity policy; conflicting passages replaced by references (docs only)
next_action: QA gate, then requirements-auditor compliance review, then Gate 3
student_decision_required: no
---

# INSTR-1: tech-lead report

Status: done

## Work completed
Wrote `docs/final/orchestration/AGENT_IDENTITY_POLICY.md` (the #220 points quoted, plus how they apply). Replaced the conflicting passages below with references. Scope extension r1 (3d15cdf) applied in a second commit. No engine, test or official/grading file touched; TOOL-X untouched.

## Before/after (line numbers at base 3cdbc52)
| File:line | Old text | New text | Reason |
| --- | --- | --- | --- |
| docs/final/orchestration/agents/orchestrator.md:14-16 | "Course mapping: **none.** ... not a formal course production agent and does not count toward the G2/G3 or G4 agent totals" | Reference to the policy; "execution architecture ... no course role id" | Counter language decided classification |
| agents/orchestrator.md:264-265 | "Count yourself, the Evaluation Specialist, the Requirements Auditor or a temporary worker as a formal course role." | "Classify or rename any agent to satisfy a counter, or modify official grading infrastructure (policy)." | Pre-judged who is a production agent; now states #220 point 6 |
| agents/requirements-auditor.md:8-9 | "temporary worker. It is not a production agent and does not count toward the course totals." | Policy reference; temporary read-only worker; report professor-vs-validator discrepancies; never recommend reclassifying to satisfy a counter | Same |
| COURSE_ROLE_MAP.md:1 | "...the course's formal production roles" | "...course coverage categories" | Roles are categories, not identities |
| COURSE_ROLE_MAP.md:4-7 | "are what is graded ... maps one to the other so nothing is double-counted" | coverage categories; identity rules in the policy; file records the category only | Counter framing |
| COURSE_ROLE_MAP.md:16 | column "Counts as a formal production agent?" | "Registration status (Saad's to change)"; "Course role id (coverage category)" | Counter framing |
| COURSE_ROLE_MAP.md:77-81 | "## What never counts" ... Evaluation Specialist (unless Saad adds it) | "## What is not registered": dated status, not a rule; #218 supersedes | Rule held a count; stale after #218 |
| CLAUDE.md:81-82 | "Course roles ... are mapped in COURSE_ROLE_MAP.md" | Coverage categories, not agent identities; policy link | Minimal reference |
| agents/qa.md:8 | "the formal **qa** production role (G2/G3 starter agent)" | "Identity rules: policy. Coverage category: `qa`." | r1 |
| agents/tech-lead.md:7 | "the formal **tech** production role (G2/G3 starter agent)" | "Identity rules: policy. Coverage category: `tech`." | r1 |
| agents/evaluation-specialist.md:9-11 | "**not** a formal production agent ... becomes one only if Saad decides" | Policy reference; registration is Saad's decision on dated friction | r1 |
| agents/telemetry-analyst.md:8 | "**not a formal production agent** (decision #69" | "Identity rules: policy (decision #69" | r1 |
| agents/ml-agent.md:3 | "none unless Saad registers a formal course role" | policy reference | r1 |
| agents/bug-fix.md:3 | same | policy reference | r1 |
| README.md:18 | "relate to the formal course roles" | course coverage categories + policy link | r1 |
| README.md:110 | "mapped to the course's formal production roles" | "mapped to course coverage categories" | r1 |

## Left unchanged (outside permitted paths or judged out of scope), for the orchestrator
- `.claude/agents/telemetry-analyst.md:13` (native definition, awaits Saad); `.claude/agents/requirements-auditor.md:3` ("course production-agent rules", acceptable on reading).
- COURSE_ROLE_MAP.md table cells still say Yes/No under the renamed column, and its G4 section ("At least three production agents ... python -m team add") describes the tool's counter. Left as dated records.
- AGENTS.md and `.claude/agents/orchestrator.md` have no conflicting passage; unchanged.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | One policy file, no duplicated policy text | Yes | AGENT_IDENTITY_POLICY.md; others reference it |
| 2 | No passage instructing misclassification for a counter | In the listed files yes; see unchanged list | table above |
| 3 | Doc tests pass | Yes | below |

## Tests run
```
uv run pytest -q tests/test_agent_registration.py tests/test_orchestration_config.py tests/test_eval_t08fix1_docs.py
34 passed in 0.17s
```
Full suite not run (another worker is running it, per instruction).

## Requested next action
Commit to review: ec19fac on task/INSTR-1
What changed: instruction text only; one policy file, references elsewhere.
How to check it: `git diff 3cdbc52..ec19fac`; compare the policy's quotes with decision #220 in DECISIONS-2026-11-28.md.
What I am unsure about: whether the orchestration README and the six other agent files should also be edited under #220 (needs permission); whether leaving the table Yes/No cells is acceptable.
Touches the knowledge boundary or AI seat: no
