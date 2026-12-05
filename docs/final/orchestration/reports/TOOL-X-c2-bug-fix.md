---
handoff_id: HO-TOOL-X-c2-bug-fix
task_id: TOOL-X-c2
date: 2026-12-05 ET
from: bug-fix
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: reports/TOOL-X-c1-qa.md@8c534ac; reports/TOOL-X-auditor.md@d7ee450
source_branch: fix/TOOL-X-c2
source_commit: see the final message
base_commit: d7ee450
status: done
next_action: QA re-check, then orchestrator Gate 3
student_decision_required: no
---

# TOOL-X c2: QX-8 repair and docs corrections

Scratch (never pushed, no remote): `/private/tmp/claude-501/s/244113509349/scratchpad/c2/` (`base` = 939a445 + patches, `orig` = 939a445 archive, `v` = pristine apply check, `fxe`/`fxo` fixture runs). The dev repository's full suite was not run.

## QX-8
Reproduced by QA's three tests (marked expectedFailure in c1).

Root cause: `team/agents.py` `_check` (c1) rejected render-owned names lexically (`_render_owned`) and de-duplicated by inode only against other registered definitions and `other-roles.md` lines (`taken`, `_owner`). A hard link, file symlink or directory-symlink alias to a generated `.claude/agents/team-*.md` or `.agents/skills/team-*/...` file has a different name but the same inode, and was never compared with the files render writes.

Repair (only `team/agents.py` plus README sentence): new `_render_owned_files` and `_is_render_owned_file` scan the existing `team-*` files under `.claude/agents` and `.agents/skills` and compare with `os.path.samefile`. A definition that is one of them is an error ("same file as a generated team-* role file that render owns (hard link or symlink)"). Render validates first and refuses, so nothing is deleted (verified by hand and by a test). No check relaxed.

New regression tests (3, `tests/test_team_agents_c2.py`, in TOOL-X.patch): hard link plus render refuses and deletes nothing; alias of a generated skill file; an own non-`team-` agent file beside generated files still counts (agents=3).

## Docs (#223)
- Fixture `production-agents/ml-agent.md`: `covers: []`, responsibilities sentence adjusted; fixture `coverage-map.md` (bi row now "student") and `team.json` (`covers: []`, responsibilities) re-rendered. Only those lines changed. The `qa: revised` status in the fixture is git-history dependent and was kept as committed; a scratch re-render gives `tailored`, which is a property of the scratch repo, not of this change.
- `TOOL-X-staff-message.md` (still a draft): no longer implies origin notes or handoffs exist on official main; exact counts (patch 38, QA 37 separately); says `team.json`, board and coverage map change when a registry exists; lists the limits (manual revision tracking, permissions/boundary columns n/a, Student decisions/chain/origin dates unchecked, definition may name any in-repo file, the original weaker still); reports the README-vs-validator discrepancy.
- `TOOL-X-design.md` updated to match (QX-8, limits, counts, discrepancy, `covers: []`).

## Evidence (real lines)
| check | result |
| --- | --- |
| original 939a445 archive, `unittest discover -s tests -p "test_team_*.py"` | `Ran 113 tests ... OK` |
| 939a445 + regenerated TOOL-X.patch (5 commits) + QA patch + c1 QA patch via `git am` on a pristine archive | `Ran 188 tests ... OK`; `grep expectedFailure tests` finds none |
| QX-8 tests | the three former expectedFailure tests pass with only their marks removed (diff of the c1 QA patch: three removed lines) |
| fixture, extended, 2026-12-05 and 2026-12-17 | `agents=4 origin_notes=2`, rc 0 |
| fixture, original tool, 2026-12-17 | rc 1, same errors as `validate-original.txt` |
| render, commit, `render --today from-team-json`, `git add -N .; git diff --exit-code` | rc 0; validate rc 0 |

188 = 113 + 38 (patch) + 25 + 12 (QA). Regenerated: `tooling/TOOL-X.patch` (5 commits), `tooling/qa/TOOL-X-qa-tests.patch`, `tooling/qa/TOOL-X-c1-qa-tests.patch` (marks removed only; author and message kept).

## For QA
Not checked: GitHub Actions, Windows hard-link behaviour, the dev full suite. An alias scan covers files that exist when validate runs; `team-*` entries are matched case-insensitively. The brief's "render never deletes them" holds because errors stop render before any write.
