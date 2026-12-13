# Production agents (draft for the orchestrator to commit to `main`)

DRAFT, prepared 2026-12-12 under decision #322 item 16 (G4-DRAFTS-r2). It lists the agents Saad Satter directs in this project, what each actually does, and how the course tool treats each. It replaces the stale "Mapping" table in `COURSE_ROLE_MAP.md` when the orchestrator commits it. Nothing here is a Student decision; "claimed" rows are claims only where Saad's decisions say so (#218).

**Limitation of the course tool.** `python -m team` records an agent only under one of eight fixed role ids and renders its coverage map, board and count from them alone. It cannot represent the Bug Fix Agent and rejects handoff notes that name it. We did not file the Bug Fix Agent under another role to satisfy the validator (decision #322, items 7 to 9). The tool counts three agents (Tech Lead, QA, ML Agent); Saad directs four production agents. The companion `agent-team/external-agents.md` in the official repository carries the same statement.

## Production agents

| Agent | What it actually does | Writes | Never | Definition | Procedure | Course id and count | Claimed as a production agent |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Tech Lead | Engine, gameplay mechanics, scripted baselines, interfaces, server, web, render and infrastructure, from an approved brief; failing tests first; commits its own report | `pop/**`, `render/**`, `web/**`, `server/**`, `play.py`, `agents/*.py`, `tools/` except `tools/rl/**` and `tools/eval/**`, new tests, its report | PPO, encoder, rewards or training; QA-reported repairs; approving or closing its own work | `.claude/agents/tech-lead.md` | `docs/final/orchestration/agents/tech-lead.md` | `tech`; counted | yes (starter role) |
| QA | Independent verification of a named commit: runs the suite, writes tests, reproduces defects, returns ACCEPT, ACCEPT WITH NOTES or REJECT; writes a defect handoff to the Bug Fix Agent on REJECT | tests and its report on `gate/<task>-qa` | production code, existing tests, approving a gate, committing image files (revision R-C, 2026-12-12) | `.claude/agents/qa.md` | `.../agents/qa.md` | `qa`; counted | yes (starter role; revised by handoff, R-C) |
| ML Agent | PPO implementation, observation encoding, rewards, exploration, opponent sampling, training configuration, the ML improvement backlog; read-only PPO investigation | `agents/rl/**`, `tools/rl/**`, tests, backlog, its report on `ml/<task>` | start a training run I have not named; read held-out sets or H7; claim performance; change the observation or action contract; expand the PPO action interface for trap placement (#191) | `.claude/agents/ml-agent.md` | `.../agents/ml-agent.md` | `bi` (nominal, by path); counted | yes (#218) |
| Bug Fix Agent | One targeted repair per QA or Gate 2 defect handoff, with regression coverage, returned to QA | the files the handoff names, a regression test, its report on `fix/<task>-c<n>` | features, redesign, acceptance changes, editing or weakening tests, self-approval, merging; more than two cycles per defect | `.claude/agents/bug-fix.md` | `.../agents/bug-fix.md` | none; **not counted** (tool cannot represent it) | yes (#218) |

## Supporting-role inventory (no extra credit claimed)

These agents and roles exist and are directed or used by Saad. Per decision #322 item 16 they are listed here without any claim that they count toward the production-agent requirement, and none has an origin note unless Saad says otherwise.

| Role | What it actually does | Definition | Registration | Claim |
| --- | --- | --- | --- | --- |
| Evaluation Specialist | Gate 2: methodology, claims, hidden information, baselines, held-out discipline; writes evaluation code, eval tests and its report | `.claude/agents/evaluation-specialist.md` | none | supporting only |
| Telemetry Analyst | Counts facts from playtest logs, read-only; never interprets for Saad | `.claude/agents/telemetry-analyst.md` | none | supporting only |
| Requirements Auditor | Temporary, read-only compliance audits against the course requirements | `.claude/agents/requirements-auditor.md` | none | temporary; none |
| Rules reviewers (Claude, Codex) | Independent read-only review of rules and boundaries | `.claude/agents/rules-reviewer.md`; `.codex/agents/pop-rule-reviewer.toml` | none | none |
| Production Orchestrator | The main session: routes work, writes briefs, runs Gate 3, keeps records; my execution layer, not a course role | `.claude/agents/orchestrator.md` | none | none |
| Skills | `evaluate-rival`, `game-rules-audit`, `session-evidence` | `.claude/skills/*/SKILL.md` | none | none (skills, not agents) |
| In-game PPO rival | The AI opponent in the game (`agents/rl/`) | `docs/final/RL_POLICY.md` | none | none (the course says the in-game agent is separate) |

Course roles Saad keeps as his own lines (`other-roles.md`): producer, design, art, release; narrative is not needed. He interprets evaluation and playtests himself.
