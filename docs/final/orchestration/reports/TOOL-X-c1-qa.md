---
handoff_id: HO-TOOL-X-c1-qa
task_id: TOOL-X
date: 2026-12-05 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: reports/TOOL-X-c1-bug-fix.md@340549a; reports/TOOL-X-qa-defects.md@6b3b56b
source_branch: gate/TOOL-X-c1-qa
source_commit: see the final message
reviewed_commit: 340549a
verdict: ACCEPT WITH NOTES
status: done
next_action: orchestrator Gate 3; QX-8 (minor) is for the orchestrator or Saad to accept or send back
student_decision_required: no
---

# TOOL-X c1: QA re-check

Scratch (never pushed, remote removed): `/private/tmp/claude-501/s/244113509349/scratchpad/c1/` (`base` = official 939a445 + TOOL-X.patch + QA patch; `orig` = 939a445 archive). Load average at the run: 3.83 5.49 5.04.

## Acceptance criteria to evidence
| criterion | met | evidence |
| --- | --- | --- |
| TOOL-X.patch (4 commits) applies to 939a445 | yes | `git am` clean; 4 commits |
| Original suite passes (extension absent) | yes | `Ran 113 tests ... OK` on a 939a445 archive |
| Extended suite incl. QA patch | yes | `Ran 173 tests ... OK`, no expected failures, no unexpected successes |
| QX-1..QX-7 each fixed | yes | the six former expectedFailure tests now pass unmarked; QX-7 (inventory) verified in the rendered `coverage-map.md` (own `## Production agents` section) and by `tests/test_team_agents_c1.py` |
| Old vs new QA patch differ only in the six marks | yes | `diff` of the two patches: header/sha/author lines, line counts, and exactly six removed `@unittest.expectedFailure` lines (QX-1..QX-6); no test body changed |
| Board shows registered agents | yes | headless Chrome on the rendered fixture `board.html`: a "Production agents (2)" block after "Other roles (6)" lists Bug Fix Agent and ML Agent (also covers bi); screenshot `/private/tmp/claude-501/s/244113509349/scratchpad/c1/board.png` |
| Fixture, both tools | yes | extended validate at 2026-12-05 and 2026-12-17: `agents=4 origin_notes=2`, rc 0; original tool at 12-17: rc 1, same errors as `validate-original.txt` |
| Render-then-diff | yes | render, commit, `render --today from-team-json`, `git add -N .; git diff --exit-code` rc 0; validate rc 0 |
| No original check relaxed | yes | `git diff 939a445` of `validate.py`/`render.py`: removed lines are only the agent count, the `known` set, the inventory-row placeholder and the `where` label, each replaced by a superset; all new rules only add errors; the 113 originals pass |
| New adversarial cases on the c1 checks | partly | 12 tests in `tests/test_team_agents_c1_qa.py`: 9 pass, 3 reproduce QX-8 |

## Findings
**QX-8 (minor, reproduced).** `team/agents.py` `_check`/`load`: the c1 namespace rule is lexical. A file that is the same inode as a generated role file but reached under another name still counts as an extra agent. Reproductions (extended tree, after `render` created `.claude/agents/team-qa.md`; register `mine-agent`):
- hard link: `os.link(team-qa.md, mine.md)`, `definition: .claude/agents/mine.md`
- file symlink `mine.md -> team-qa.md`
- directory symlink `alias -> .claude/agents`, `definition: alias/team-qa.md`

Expected: an error or `agents == 2`. Actual: `agents=3 errors=[]`. Tests (marked `expectedFailure`, reason QX-8): `test_hard_link_to_generated_role_file`, `test_symlink_alias_to_generated_role_file`, `test_symlinked_directory_alias_to_generated_role_file`. Minor because it needs a deliberate alias, and the original 939a445 tool accepts the same evasion through an `other-roles.md` `agent` line naming `team-qa.md` (`agents=3`, reproduced), so it is not a regression. Fix idea: seed `taken` with the real paths of the role files render writes. If the orchestrator rules it major, it goes to Bug Fix as cycle 2.

Attempted and held (no finding): `..` segments into the generated namespace and inside the repo (same file counts once), `..` escape, mixed-case directory into `team-*`, NFC vs NFD, `ß`/`STRASSE`, ids `qa`, `tech`, `student`, `instructor`, `team-*`, alias to `agent-team/team.json`, render never deleting a registered `team-bi.md` reached through an alias.

Cosmetic: the board's "Production agents" block shows a collapsed-style arrow while the list is already visible.

## Not checked
GitHub Actions itself (steps reproduced locally); Windows and non-APFS behaviour of hard links and case; the dev repository's full suite (instructed not to run it).

## Artifacts
`docs/final/orchestration/tooling/qa/TOOL-X-c1-qa-tests.patch` adds `tests/test_team_agents_c1_qa.py` on top of TOOL-X.patch and the QA patch; the suite then reports `Ran 185 tests ... OK (expected failures=3)`. No defect handoff: the verdict is not REJECT.
