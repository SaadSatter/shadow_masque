---
handoff_id: HO-TOOL-X-c1-bug-fix
task_id: TOOL-X
date: 2026-12-05 ET
from: bug-fix
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: reports/TOOL-X-qa-defects.md@6b3b56b; reports/TOOL-X-qa.md@6b3b56b; tasks/TOOL-X-c1.md@1a51aec
source_branch: fix/TOOL-X-c1
source_commit: see the final message
reviewed_commit: 6b3b56b
status: done
scope: repairs QX-1 to QX-7 in the course team tool extension (clone: official 939a445 + TOOL-X.patch); no game code
next_action: QA re-check
student_decision_required: no
---

# TOOL-X c1: Bug Fix report

## Defects: all seven reproduced and fixed
Reproduced first by running the QA tests with the marks removed (6 failures), then fixed. Root causes (file in the scratch clone, official-relative):

| id | root cause | repair |
| --- | --- | --- |
| QX-2, QX-3 (one root) | `team/agents.py:_check` seeded `taken` only from other-roles `agent` paths, so render's own `team-<role>` files were never reserved; `team/render.py` stale removal deleted any `team-<unused role>` file without asking whether a registration named it | `agents.py`: reject ids starting `team-` and any definition under `.claude/agents/team-*` or `.agents/skills/team-*` (case-insensitive, `_render_owned`). `render.py`: defence in depth, a stale file that a registered definition resolves to is never removed |
| QX-4 | duplicate check compared strings | `taken` keyed by case-folded path plus the resolved real path; `_owner` also uses `os.path.samefile`. other-roles paths are seeded the same way |
| QX-5 | no check that the definition is an agent file | reject definitions inside `agent-team/` and the registration file itself |
| QX-6 | `..` test was lexical | resolve the real path and require it inside the resolved repository root |
| QX-1 | template never read `production_agents` | labelled "Production agents" block (`data-production-agents`) in `team/board/template.html`, after the "Other roles" block; absent when no registry |
| QX-7 | inventory rows shared the roles table | own `## Production agents` section after the role table, own header ("Role id (production agents; none of the eight roles)"), rows keep the `production-agent: <id>` form; omitted without a registry |

No existing check was relaxed; all new rules only add errors. No existing test was edited. Existing role rows, floor wording and the "Agents: n of 3" line are unchanged.

## Test marks
Brief ruling: the six QA `expectedFailure` tests must pass, not stay expected. Their six decorator lines are removed (no test body changed) in the regenerated QA patch; otherwise the run would report unexpected successes. QA should confirm this is the only change to that file (`git diff` of the two patch versions).

New regression tests in `tests/test_team_agents_c1.py` (inside TOOL-X.patch): skill-file definition, case-insensitive namespace, unused-role file survives, inventory is a separate section, no section without a registry, board block present.

## Tests run (scratch clone; the dev repository suite was not run, per instruction)
```
939a445 + TOOL-X.patch (4 commits) + QA patch, applied with git am to a fresh branch:
  python3 -m unittest discover -s tests -p "test_team_*.py"  ->  Ran 173 tests ... OK  (no expected failures)
939a445 original (extension absent):                          ->  Ran 113 tests ... OK
```
Fixture (copied into a temp git repo with the new `team/`): extended validate at 2026-12-05 and 2026-12-17 rc=0, `agents=4 origin_notes=2`; original tool rc=1 (same errors as `validate-original.txt`); `render --today 2026-12-05`, commit, `render --today from-team-json`, `git add -N .; git diff --exit-code` clean; validate rc=0.

## Artifacts (branch `fix/TOOL-X-c1`, from 6b3b56b)
- `docs/final/orchestration/tooling/TOOL-X.patch`: regenerated, 4 commits from 939a445 (3 TL commits unchanged in content except the README line and the new c1 commit `47dbfee`-equivalent).
- `docs/final/orchestration/tooling/qa/TOOL-X-qa-tests.patch`: regenerated, marks removed; apply after TOOL-X.patch.
- `docs/final/orchestration/tooling/TOOL-X-fixture/agent-team/coverage-map.md`: re-rendered; only the inventory moved to its own section. Status column kept `revised` for qa (git-history derived; a temp repo shows `tailored`, as QA noted). `team.json` and the validate outputs are unchanged.
- `docs/final/orchestration/tooling/TOOL-X-design.md`: three sentences updated (board, inventory, "no board edit").
- Scratch: `/private/tmp/claude-501/s/244113509349/scratchpad/fix` (branch `fixc1`, series + QA commit).

## Not done / limits
- Board not exercised in a browser (template string check only).
- GitHub Actions not run; steps reproduced locally.
- Nothing pushed anywhere; the official repository was not touched.
