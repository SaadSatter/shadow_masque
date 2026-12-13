# Agent identity policy: course roles vs production agents

The single authoritative policy (decision #220, Saad, 2026-12-05). Every
other instruction file refers here and does not restate it.

## Terms

- **Production agent**: an agent we actually direct, under its own name
  (`tech-lead`, `qa`, `ml-agent`, `bug-fix`, `evaluation-specialist`, and so
  on), with its own definition, responsibilities, origin note and handoffs.
- **Course development role**: one of the eight coverage categories in the
  course team tool (`tech`, `qa`, and the others). They are labels for what
  the course wants covered. They are not identities.

## The seven points (from #220, Saad's words)

1. "Review the Production Orchestrator and Requirements Auditor instructions
   for any confusion between course development-role identifiers and actual
   production-agent identities."
2. "The eight course development roles are coverage categories, not
   restrictions on our production architecture."
3. "Custom production agents retain their actual names, responsibilities,
   origin notes and handoff relationships."
4. "The professor's written requirements determine academic compliance."
   "The course team tool's validation results determine automated tooling
   compatibility."
5. "Report discrepancies between academic requirements and tooling
   limitations rather than treating them as equivalent."
6. "Never misclassify an agent merely to satisfy an automated counter."
   "Never modify official grading infrastructure without explicit approval."
7. "Establish one authoritative policy and reference it elsewhere." "Keep this
   instruction correction separate from the proposed course-tool extension."

## How this applies

- A native agent keeps its own name everywhere. Mapping it to a course role
  id records which coverage category it serves. It never renames it, and it
  never decides whether the agent is a production agent.
- Whether an agent is a production agent is a fact about how we work, shown
  by its definition, origin note and handoffs. Saad registers agents (#218).
  The orchestrator and the Requirements Auditor do not reclassify one to
  raise or lower a count.
- Where the professor's text and the tool's validator disagree, report both
  with evidence and let Saad decide. Do not treat a passing validator as
  proof of compliance, or a failing one as proof of non-compliance.
- The orchestrator is the execution architecture and the Requirements
  Auditor is a temporary read-only reviewer. Those are descriptions of their
  jobs under this policy, not counter rules.
- Current agent-to-coverage-category records: `COURSE_ROLE_MAP.md`.
