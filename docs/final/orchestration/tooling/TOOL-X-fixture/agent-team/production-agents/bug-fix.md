---
kind: production-agent
id: bug-fix
name: "Bug Fix Agent"
definition: .claude/agents/bug-fix.md
status: active
covers: []
---
## Responsibilities
Corrective maintenance: it reproduces a defect from a committed QA or Gate 2 handoff, finds the root cause, makes one targeted repair with regression tests, and returns the repair to QA (source: `.claude/agents/bug-fix.md`). It adds no features, never redesigns, never weakens a test, never approves its own repair, never merges, and does not own release; `covers` is empty because no course role is accurate.
