---
handoff_id: HO-TOOL-X-c2-qa
task_id: TOOL-X-c2
date: 2026-12-05 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: reports/TOOL-X-c2-bug-fix.md@9653d3e; reports/TOOL-X-auditor.md@d7ee450
reviewed_commit: 9653d3e
source_branch: gate/TOOL-X-c2-qa
source_commit: see the final message
verdict: ACCEPT
next_action: orchestrator Gate 3; Saad decides on the staff message
student_decision_required: yes
---

# TOOL-X c2: QA re-check

Scratch only (never pushed, no remote): `/private/tmp/claude-501/s/244113509349/scratchpad/qa2/` (`orig` = 939a445 archive, `base` = git-initialised copy + patches by `git am`, `fxe`/`fxo` fixture runs). The dev repository's full suite was not run.

## Results (real lines)
| Step | Result |
| --- | --- |
| 939a445, `unittest discover -s tests -p "test_team_*.py"` | `Ran 113 tests ... OK` |
| + TOOL-X.patch (5 commits, applied clean) | `Ran 151 tests ... OK` |
| + both QA patches (applied clean); `grep expectedFailure tests` | none; `Ran 188 tests ... OK` |
| + my new QA tests (9) | `Ran 9 tests ... OK` |
| Mutation: replace the new `_is_render_owned_file` branch with `elif False:` | 2 of the 3 c2 tests and 6 of my 9 fail; restored |
| Scope of TOOL-X.patch | only `team/` and `tests/`; CI workflow untouched |
| Regenerated QA patches vs 8c534ac | `TOOL-X-c1-qa-tests.patch`: exactly the three `@unittest.expectedFailure  # finding QX-8` lines removed (plus header/hash/count lines); `TOOL-X-qa-tests.patch`: hash line only |

Counts: 188 = 113 + 38 + 25 + 12 (151 - 113 = 38 verified; 188 - 151 = 37 verified).

## QX-8 reproduction (fixture, extended tool)
Hard link `.claude/agents/mine.md` to `team-qa.md`, set the ML Agent definition to it: `validate` rc 1 with "same file as a generated team-* role file that render owns (hard link or symlink)"; `render` rc 1 ("Nothing was generated"), `.claude/agents` still holds 5 files before and after. File symlink, chained symlinks, directory symlink (to `.claude/agents` and to a `team-*` skill directory) and hard link to a skill file are all errors in tests, and a render after the error leaves the tree byte-identical (file list compared). No false positive: an own agent file (and a hard link to it) beside generated files counts (agents=3); also before first render.

## Fixture and render-then-diff
Extended: 2026-12-05 and 2026-12-17 `agents=4 origin_notes=2` rc 0. Original tool, 2026-12-17: rc 1, `agents=2 origin_notes=0`, the four `not a role or person` errors plus the floor error. Render, commit, `render --today from-team-json`, `git add -N .; git diff --exit-code`: rc 0; validate rc 0 afterwards.

## Docs against the auditor and #223
| Item | Status | Evidence |
| --- | --- | --- |
| Staff message no longer implies origin notes or handoffs exist on official main | met | "We have not yet written their origin notes or chain handoffs in the official repository (our fixture has placeholders only)" |
| Exact counts | met | 113 / 38 / 37 match my runs |
| Says `team.json`, board and coverage map change when a registry exists | met | last bullet of the third list item |
| Limits disclosed (manual revision, `n/a` permissions/boundary columns, Student decisions/chain/dates unchecked, definition may be any in-repo file, original weaker still) | met | "Limits we know of" |
| README-vs-validator discrepancy | met | fourth limit bullet |
| ML Agent `covers: []`, not BI | met | fixture registration, `team.json`, coverage map row `bi: student`; message and registration agree |
| No overstated claims | met, with notes | below |
| Design note matches | met | section 4 and the closing bullets (QX-8, limits, counts 38/37/188, discrepancy, `covers: []`) |

## Findings
No blocker or major. Notes (minor, not defects):
- N1. The message says each agent "has its own agent definition in the repository"; the definitions are in our dev repository, not necessarily the official one. Saad should check wording before sending.
- N2. Message and design note do not state the G4 dates (auditor point 2, unchanged, not an #223 item). Base 939a445 must be re-checked against official `main` before sending (auditor point 6); I made no network call.
- N3. The alias check covers files that exist when `validate` runs, and case-insensitive `team-*` names (Bug Fix reported this; I confirmed no gap with stale `team-*` files). Windows hard links not tested.
- N4. The auditor's `README.md` as `definition` case (not an agent file) remains a documented limit, not a defect.
- N5. The `qa: revised` status in the fixture coverage map depends on git history; a scratch re-render gave a different value in the bug-fix report's note. In my run render-then-diff was clean.

## Not checked
GitHub Actions; Windows; official repository state (no network); the dev full suite (per instruction); whether the cited origin-note links are real; Student decisions (placeholders remain Saad's).

## Files
`docs/final/orchestration/tooling/qa/TOOL-X-c2-qa-tests.patch`: `git am` patch adding `tests/test_team_agents_c2_qa.py` (9 tests) to a scratch clone with TOOL-X.patch applied. Kept as a patch, not under dev `tests/`, because it imports `tests.test_team_agents`, which exists only in the clone.
