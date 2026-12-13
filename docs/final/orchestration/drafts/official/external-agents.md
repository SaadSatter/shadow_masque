# Production agents outside the course tool's eight roles

DRAFT, prepared 2026-12-12 for the one approved official push (not pushed). Hand-written; `python -m team` does not read this file.

**Limitation (read first).** `python -m team` records an agent only under one of eight fixed role ids and renders a coverage-map row, a board entry and a count from them alone. It has no field for a specialised agent that matches none of those roles, and it rejects handoff notes that name one. Shadow Masque directs two such agents: the ML Agent, which we register under `bi` by path (nominal; it is not a business-intelligence analyst), and the Bug Fix Agent, for which no role id is accurate. We did not file the Bug Fix Agent under `release` or any other id to satisfy the validator, because it does not own release or any other course role. The Bug Fix Agent is therefore absent from `coverage-map.md`, `team.json` and `board.html`, and the tool's count is three agents (Tech Lead, QA, ML Agent), not four. We did not modify the validator or any generated file. We did not exclude the Bug Fix Agent from our G4 evidence: its definition, origin note, responsibilities and handoff evidence are below and in `agent-team/external-agents/`, and the development repository's `docs/final/orchestration/PRODUCTION_AGENTS.md` lists every agent we direct.

## Agents and responsibilities

| Agent | Course id | Counted by the tool | Does | Never | Definition | Origin note |
| --- | --- | --- | --- | --- | --- | --- |
| Tech Lead | `tech` | yes (role file) | Engine, gameplay mechanics, scripted baselines, interfaces, server/web/render, infrastructure; commits its own report | PPO, encoder, rewards and training (ML Agent); QA-reported repairs (Bug Fix Agent); approving its own work | `roles/tech.md`; `.claude/agents/tech-lead.md` | starter role |
| QA | `qa` | yes (role file) | Independent verification of a named commit; tests and reports; a defect handoff on REJECT | production code, existing tests, approving a gate, committing image files (revision R-C, 2026-12-12) | `roles/qa.md`; `.claude/agents/qa.md` | starter role |
| ML Agent | `bi` (nominal) | yes (by path) | PPO, observation encoder, rewards, exploration, opponent sampling, training configuration, ML backlog | training without my approval of the exact run, held-out sets or H7, the observation or action contract, trap-placement actions (#191) | `.claude/agents/ml-agent.md` | `handoffs/2026-12-12-student-to-bi.md` |
| Bug Fix Agent | none | **no** | One targeted repair per QA or Gate 2 defect handoff, with regression coverage, returned to QA | features, redesign, acceptance changes, editing or weakening tests, self-approval, merging; more than two cycles per defect | `.claude/agents/bug-fix.md` | `external-agents/2026-12-12-student-to-bug-fix.md` |

Supporting roles (listed for completeness; no origin note and no claim that they count toward the production-agent floor): Evaluation Specialist (Gate 2 on methodology, claims, hidden information and baselines; `.claude/agents/evaluation-specialist.md`), Telemetry Analyst (counts facts from playtest logs, read-only; `.claude/agents/telemetry-analyst.md`), Requirements Auditor (temporary, read-only compliance audits), Production Orchestrator (routes and verifies; my execution layer, not a course role). I keep producer, design, art and release, and my interpretation of evaluation and playtests, as my own lines. The in-game PPO rival (`agents/rl/`) is a game component, not a production agent.

## Chain and handoff evidence

| Handoff | File | Commit | Branch |
| --- | --- | --- | --- |
| H1 tech to qa | `reports/T43-tech-lead.md` | da00e71 | task/T43 |
| H2 qa to bug-fix | `reports/T43-qa-defects.md`, `T43-qa.md` | 91aaa92 | gate/T43-qa |
| H3 bug-fix to qa | `reports/T43-c1-bug-fix.md` | a518c71 | fix/T43-c1 |
| H4 qa to orchestrator | `reports/T43-c1-qa.md` | ec1267c | gate/T43-c1-qa |

My decisions on each handoff are in the Student decision text I sign (development repository `docs/final/orchestration/drafts/G4-SAAD-REVIEW-PACKET.md`, section 3.2). H2 and H3 name `bug-fix`, which the tool rejects, so those two notes stay in the development repository and are indexed here.
