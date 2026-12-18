---
handoff_id: HO-G5-PEER-2-qa
task_id: G5-PEER-2
date: 2026-12-17
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
consumed: docs/final/orchestration/reports/G5-PEER-2-tech-lead.md@5b193b01ad742607c7774dc19805c886e0288343
source_branch: gate/G5-PEER-2-qa
reviewed_commit: 5b193b01ad742607c7774dc19805c886e0288343
verdict: ACCEPT WITH NOTES
scope: Gate 1 docs check of the G5-PEER-2 edits
student_decision_required: no
---

# G5-PEER-2: QA report

Verdict: **ACCEPT WITH NOTES** (no blocking defect; two wording notes).

## Scope
`git diff --name-only bd9bc26..5b193b01` = FINAL_PLAYTEST_LOG.md, G5-READINESS.md, the tech-lead report. In scope.
DECISIONS file not touched. Docs only; no test suite run.

## Acceptance table (brief vs Saad's "(G5-PEER follow-up)", DECISIONS-2026-12-17.md:441-444)
| # | Item | Met | Evidence |
| --- | --- | --- | --- |
| 1 | Last Source build = tag gold, e0bfc84; 402485c context only; pill note applies to e0bfc84 | yes | log table row "Build actually played", observation cell, 6.1 Gold row |
| 2 | Channel = Saad's written peer review on CourseWorks (Canvas), 12-14 to 12-15 | yes | log conventions and table; no "G4 ... replies" leftovers |
| 2b | No "Braintrust" in the two files | yes | `grep -n -i braintrust` on both: no match (rc 1) |
| 2c | G5-READINESS line 50 reworded | yes | "peer-review/draft schedule" |
| 3 | Reply URLs: on CourseWorks, not publicly linkable, location per Saad | yes | 6.1 row "Reply URLs and timestamps" |
| 4 | may quote: yes (Saad); removed from section 11 | yes | conventions, table, item 7 now lists only timestamps, assignment source, durations, configurations |
| 5 | No new observations | yes | observation, recommendation and decision cells unchanged except the parenthetical "(this note applies to e0bfc84)" |
| 6 | Tag check (read-only) | yes | `gh api repos/columbia-university-ai-games/final-rogerwangdev/git/ref/tags/gold` returns commit `e0bfc84d7a8304f31a496a21e4beba9040f66242`. Nothing posted. |

## Findings
**N1 (medium, scope creep, fix recommended).** Row "Build actually played" now says `commit dc9fd3b (tag gold)` for Peer A and `commit 7ae27c5 (tag gold)` for Peer C. Saad's follow-up covered only The Last Source; brief item 1 says nothing on A or C. Before, these cells said "not recorded". Saad's original message names those commits as "Gold commit" and "Gold candidate commit", which is a naming, not a statement that he played that build (and the Ninth Life release was published 12-17, after his play window). Recommend reverting A and C to: "commit `dc9fd3b` named by Saad as Gold; build played not separately recorded" (and likewise `7ae27c5`). If Saad confirms, record it then.

**N2 (low, the tech-lead's open point: gold-tag-moved sentence).** The 6.1 Gold row still says "one commit message says the gold tag moved to the final build, so the tag target at the time of Saad's reply may differ from today's", directly followed by Saad's statement. The two do not contradict, but the reader is left unsure. Facts: tag commit date 12-15T02:29Z, release published 12-15T17:15Z, Saad's window 12-14 to 12-15, so he may have played an earlier tag target. Saad's statement is the authority and the sentence is a true caveat, so keep it, but make the dependence explicit. Suggested wording to replace that clause and the next sentence:

> "One commit message says the `gold` tag was moved to the final build, so the tag may have pointed elsewhere earlier in Saad's 12-14 to 12-15 window; the log does not establish that independently. It relies on Saad's statement (2026-12-17) that the build he played is the tag `gold`, commit `e0bfc84` (checked today against GitHub), so the pill-mixing note applies to `e0bfc84`; `402485c` is only the recording commit."

**N3 (cosmetic).** Table cell "(Saad, verified 2026-12-17)" blurs who verified: Saad stated, the orchestrator verified the tag. Suggest "(Saad's statement; tag checked 2026-12-17)".

No other findings. Section 11 item 7 and the G5-READINESS classmates row are consistent with the log.

## Requested next action
Orchestrator: send N1 (and N2/N3 wording) to the tech-lead as a docs fix, or accept as is at your discretion.

Touches the knowledge boundary or AI seat: no.
