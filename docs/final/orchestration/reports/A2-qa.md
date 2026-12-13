---
handoff_id: HO-A2-qa
task_id: A2
date: 2026-12-02
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
consumed: docs/final/orchestration/reports/A2-tech-lead.md@5f9d08e
reviewed_commit: 5f9d08e5f5dace1290a3ac951b5c492a8ebcb939
source_commit: gate/A2-qa head (this report; no tests added)
verdict: ACCEPT WITH NOTES
next_action: orchestrator Gate 3; full suite there; restart after merge
---

# A2 QA report (Gate 1)

Verdict: **ACCEPT WITH NOTES**. No blocker or major finding.

## Acceptance criteria -> evidence
| Criterion | Met | Evidence |
| --- | --- | --- |
| Allowlist permits every intended dispatch | met | `.claude/agents/orchestrator.md` tools line now `Agent(tech-lead, ml-agent, bug-fix, qa, evaluation-specialist, requirements-auditor, telemetry-analyst, rules-reviewer, Explore, claude-code-guide, web-fetch)`. All 8 workers have a definition file and appear in the list. HANDOFF_PROTOCOL v2 line 107 routes (tech-lead, ml-agent, qa, evaluation-specialist, bug-fix) are all covered |
| No permission widened | met | `git diff --name-only 2db0546..5f9d08e`: only orchestrator.md (agent def), the procedure doc, the new test, the tech-lead report. No other `.claude/agents/*` file changed. The orchestrator diff is the two names inserted in `Agent(...)` plus two prose lines; every other tool is unchanged. Worker tools verified by reading all 9 front matters: none has `Agent`; read-only rules-reviewer has Read, Grep, Glob only; requirements-auditor and telemetry-analyst have no Edit; all pin `claude-sonnet-5-5` (orchestrator opus-5-5). `settings.json` untouched |
| Audit table correct | met | Re-derived independently from front matter; matches the Tech Lead's table row for row (name = stem, model, tools, Agent tool, isolation) |
| New test fails on base, passes on fix | met | Base 2db0546 plus the new test copied in (scratch export): `3 failed, 5 passed` (allowlist, orchestrator text, procedure table). On 5f9d08e: `uv run pytest -q tests/test_agent_registration.py` -> `8 passed in 0.02s` |
| Test catches a future unlisted agent | met | Scratch copy of 5f9d08e with a new `newbot.md` (copy of qa): 3 failures, including `test_every_worker_is_in_orchestrator_allowlist`. A second variant with a mismatched `name` and an `Agent` tool added 5 failures (name-stem, allowlist, no-worker-Agent, text, table). Scratch only, nothing committed |
| Other omissions that would force a restart | none found | CLAUDE.md roles table, README agent table, settings.json, HANDOFF_PROTOCOL routes all consistent with the nine definitions. `.codex/agents/pop-rule-reviewer.toml` is outside the Claude dispatch path |

## Findings
- [minor, unverified-by-runtime] The test proves static consistency only; it cannot show the runtime honours the allowlist. The new types become dispatchable only after the orchestrator session restarts (Tech Lead noted this too). Confirm by checking the agent-type list after restart.
- [minor] `rules-reviewer.md` has no `isolation: worktree` (every other worker has it). Read-only role, so harmless; not asserted by the test and not changed.
- [minor] "Read-only" for requirements-auditor, telemetry-analyst and rules-reviewer is enforced only by omitting Edit; the first two keep Write and Bash. Procedural, consistent with the brief; no change requested.
- [info] The test does not assert that the orchestrator's other tools stay unchanged, so a later accidental widening would not be caught. Optional follow-up.
- [info] STATUS.md line 3 blocker text needs updating by the orchestrator after merge.

## Tests run
- `uv run pytest -q tests/test_agent_registration.py` on 5f9d08e: 8 passed.
- Base and negative-mutation runs in the scratchpad only.

## Not checked
Full suite (not run, per instruction; another QA holds #190). CI workflows (not touched by this diff). Runtime dispatch of the new types (needs restart).
