---
handoff_id: HO-TOOL-X-qa-defects
task_id: TOOL-X
date: 2026-12-05 ET
from: qa
to: bug-fix
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: reports/TOOL-X-tech-lead.md@0aed5df; tasks/TOOL-X-qa.md@4669c7d
source_branch: gate/TOOL-X-qa
source_commit: see the final message of the QA run
reviewed_commit: 0aed5df
verdict: REJECT
scope: defects in TOOL-X.patch (clone at 2b6ccbd, official 939a445 + 3 commits); fix in the clone and regenerate TOOL-X.patch
next_action: Bug Fix repairs QX-1, QX-2, QX-3; QA re-checks
student_decision_required: no
---

# TOOL-X: QA defects

Tests: `docs/final/orchestration/tooling/qa/TOOL-X-qa-tests.patch` adds `tests/test_team_agents_qa.py` on top of TOOL-X.patch. Run: `python3 -m unittest discover -s tests -p "test_team_*.py"` (167 tests, 6 expected failures). Once a repair makes a test pass, the run reports an unexpected success; Bug Fix leaves the marks and reports that, and QA removes them on the re-check. Suspected files are advisory. Decision-reserved area: none (course tooling; no game rule).

| id | severity | defect | failing test | expected vs actual | suspected files | decision-reserved |
| --- | --- | --- | --- | --- | --- | --- |
| QX-2 | major | registration `definition` equal to a generated role file is counted as an extra agent | `B_BreakIt.test_definition_may_not_be_a_generated_role_file` | roles tech+qa added; register `ml-agent` with `definition: .claude/agents/team-qa.md` (file exists): expected an error (same file as role qa) or agents=2; actual `agents=3, errors=[]`. Fix idea: seed `taken` with `.claude/agents/team-<role>.md` and `.agents/skills/team-<role>/SKILL.md` for every added role, and reject `team-*` ids/definitions that render owns | `team/agents.py` (`load`, `_check`) | no |
| QX-3 | major | render deletes a registered agent's definition when it is a stale `team-<unused role>.md` | `B_BreakIt.test_render_does_not_delete_a_registered_definition_of_an_unused_role_file` | bi not added; `.claude/agents/team-bi.md` exists and is registered as `bi-helper`'s definition: expected the file kept (or `RenderRefused`); actual unlinked. Same root as QX-2 (reject definitions inside the render-owned `team-<role>` namespace fixes both) | `team/render.py` (`gone`/`stale`), `team/agents.py` | no |
| QX-1 | major | board does not display registered agents | `A_Coverage.test_board_template_draws_registered_agents` | #221 s4 lists the board; `team/board/template.html` never reads `production_agents` (data is embedded in board.html but not drawn). Add a labelled, separate "Production agents" block. If the orchestrator rules the board out of scope, QA withdraws this item | `team/board/template.html` | no |
| QX-4 | minor | case variants of one path count twice on case-insensitive filesystems | `B_BreakIt.test_case_variant_of_same_definition_counts_once` | `.claude/agents/alpha.md` and `.../Alpha.md`: expected error or one agent; actual `agents=4` (macOS). Compare resolved file identity (`os.path.samefile`) rather than strings | `team/agents.py` | no |
| QX-5 | minor | registry file may be its own agent definition | `B_BreakIt.test_definition_cannot_be_the_registration_file_itself` | expected error; actual counts (`agents=3`). Reject definitions under `agent-team/` | `team/agents.py` | no |
| QX-6 | minor | symlink definition pointing outside the repository passes | `B_BreakIt.test_definition_symlink_pointing_outside_the_repository` | expected error; actual counts. Resolve the real path and require it inside the repo | `team/agents.py` | no |

Reproduction for all: apply `TOOL-X.patch` to official 939a445, then the QA patch, run the command above (or `python3 -m unittest tests.test_team_agents_qa -v`) and temporarily delete the `expectedFailure` decorators to see the failures.
