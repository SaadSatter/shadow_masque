---
handoff_id: HO-A2-tech-lead
task_id: A2
date: 2026-12-02
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/A2.md@2db0546
source_branch: task/A2
source_commit: see "Commit to review" below (the commit before the report commit)
reviewed_commit: n/a
verdict: n/a
scope: add ml-agent and bug-fix to the orchestrator Agent(...) allowlist; audit agent registration; static regression test
next_action: QA Gate 1, including the one full suite
student_decision_required: no
---

# A2: tech-lead report

Status: done

## Work completed
Added `ml-agent, bug-fix` to the `Agent(...)` allowlist in `.claude/agents/orchestrator.md` and to the two places in that file that enumerate workers (front-matter description, body step 3). Added `ml-agent` and `bug-fix` rows to the §3 worker table in `docs/final/orchestration/agents/orchestrator.md`. Wrote `tests/test_agent_registration.py` first: on base 2db0546 it fails 3 of 8 (allowlist, orchestrator text, procedure table); after the change all 8 pass. Audited every definition (below).

## Paths
- `.claude/agents/orchestrator.md` (allowlist, description, body step 3)
- `docs/final/orchestration/agents/orchestrator.md` (§3 table)
- `tests/test_agent_registration.py` (new)
- this report

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Allowlist includes both; nothing else widened | yes | `git diff 2db0546 -- .claude/agents/orchestrator.md`: the `tools:` line differs only by inserting `ml-agent, bug-fix, ` inside `Agent(...)`; all other tools unchanged. Other two edits are prose |
| 2 | Orchestrator description/body and procedure §3 name both | yes | tests `test_orchestrator_text_names_every_worker`, `test_orchestration_procedure_table_names_every_worker` |
| 3 | Audit table complete | yes | below |
| 4 | New test fails on base, passes after | yes | base: `3 failed, 5 passed`; after: `8 passed` |
| 5 | No full suite run | yes | targeted file only |

## Audit of native agent definitions
| Definition | name = stem | model pinned | tools vs procedure | Agent tool | In orchestrator allowlist (base / now) |
| --- | --- | --- | --- | --- | --- |
| orchestrator | yes | claude-opus-5-5 | main session, Agent(...) | yes (intended) | n/a |
| tech-lead | yes | sonnet-5-5 | Read,Grep,Glob,Edit,Write,Bash (implements) | no | yes / yes |
| ml-agent | yes | sonnet-5-5 | same as tech-lead (implements) | no | **no** / yes |
| bug-fix | yes | sonnet-5-5 | same (repairs) | no | **no** / yes |
| qa | yes | sonnet-5-5 | Edit,Write,Bash (writes tests, report) | no | yes / yes |
| evaluation-specialist | yes | sonnet-5-5 | Edit,Write,Bash (eval code, report) | no | yes / yes |
| requirements-auditor | yes | sonnet-5-5 | no Edit; Write for its report | no | yes / yes |
| telemetry-analyst | yes | sonnet-5-5 | no Edit; Write for its report | no | yes / yes |
| rules-reviewer | yes | sonnet-5-5 | Read,Grep,Glob only (read-only) | no | yes / yes |

Other checks, all consistent: `CLAUDE.md` roles table references only existing `.claude/agents/*.md`, and its named-worker list is dispatchable now; `HANDOFF_PROTOCOL.md` v2 routes (tech-lead, ml-agent, bug-fix, qa, evaluation-specialist) are all dispatchable now; `docs/final/orchestration/README.md` agent table already listed both; `.claude/settings.json` (`agent: orchestrator`, model opus-5-5) needs no change.

## Tests run
```
python3 -m pytest -q -p no:cacheprovider tests/test_agent_registration.py
base 2db0546 (test only):  3 failed, 5 passed
after change:              8 passed in 0.02s
```
`python3` used (no `uv` invocation); full suite not run, per the brief.

## Findings (not fixed; for the orchestrator, no permission widened)
- [info] Agent definitions load at session start, so the running orchestrator session needs one restart after this merges for the allowlist to take effect.
- [minor] `docs/final/orchestration/agents/orchestrator.md` line 100 table and the README say `rules-reviewer` is read-only; it also has no `isolation: worktree` key (unlike every other worker). Harmless for a read-only role; noted only.
- [minor] `requirements-auditor` and `telemetry-analyst` lack `Edit` (intended) but have `Bash`, so "read-only" is procedural, not enforced. QA has Edit/Write by design (tests) and "never fixes production code" is likewise procedural. Not changed.
- [info] The stale text in `STATUS.md` line 3 describing the blocker should be updated by the orchestrator after merge.
- No other omission that blocks an ARCH-2 route found. No other `.claude/agents/*.md` was edited.

## Known limitations
The test parses front matter with simple line splitting (stdlib, no YAML); it assumes single-line `tools:` and `description:` fields, as all current files use. It cannot prove the runtime honours the allowlist; that is confirmed only by a restart.

## Unresolved findings
None blocking.

## Requested next action
Commit to review: the commit on task/A2 immediately before the report commit (see `git log task/A2`)
What changed: orchestrator may now dispatch ml-agent and bug-fix; a static test keeps definitions, allowlist, procedure table and CLAUDE.md roles in step.
How to check it: `python3 -m pytest -q -p no:cacheprovider tests/test_agent_registration.py`; `git diff 2db0546..task/A2 --name-only`; to see the failing base, check out `tests/test_agent_registration.py` onto 2db0546 and run it (3 failures).
What I am unsure about: whether Saad wants the test to also forbid `Edit` on read-only roles (not asserted, as qa/evaluation roles legitimately have it).
Touches the knowledge boundary or AI seat: no (Gate 2 does not apply)

## Student decision required
none
