---
handoff_id: HO-G4-URL-tech-lead
task_id: G4-URL
date: 2026-12-13
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/G4-URL.md@57876c5
source_branch: docs/G4-URL
source_commit: dd0ed3d8047ba73041ec7e12f13c1263d78f76a4
reviewed_commit: n/a
verdict: n/a
scope: documentation only, one file changed
next_action: QA checks the diff and the grep claims below
student_decision_required: no
---

# G4-URL: tech-lead report

Status: done

## Work completed
Branched docs/G4-URL from 96512eb. Searched all non-historical Markdown/HTML/JS for the live URL and for shadowmasque.com. Only RELEASE_ALIGNMENT.md named or implied the hosted URL, so it is the only file changed.

## Paths
docs/final/RELEASE_ALIGNMENT.md (commit dd0ed3d8047ba73041ec7e12f13c1263d78f76a4). This report.

## Changed lines (RELEASE_ALIGNMENT.md)
- Identity-check comment (line ~75) now reads "decision #333: the working Pages URL, no custom domain".
- Added line `PAGES_URL=https://saadsatter.github.io/shadow_masque` before the curl (the variable was previously undefined).
- "Open facts" bullet about shadowmasque.com being unverified replaced by: page is served at https://saadsatter.github.io/shadow_masque/ (#333).
- Added dated note (2026-12-13, #333): domain never registered (NXDOMAIN at 8.8.8.8, whois "No match"), removed by #333 as a hosting configuration correction (CNAME deleted in 96512eb), no change to the game.

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | URL updated in README, RELEASE_ALIGNMENT, G4_RECORDING_SCRIPT, G4_DISCUSSION_POST, launch/online docs | Yes, where present | grep for github.io / shadowmasque / PAGES_URL / http links: README, G4_RECORDING_SCRIPT, G4_DISCUSSION_POST, ONLINE_PLAY, GAME_MODES, WEB_BUILD contain no hosted-page URL and no shadowmasque.com, so nothing to change. I did not add new URL mentions. |
| 2 | Dated note in RELEASE_ALIGNMENT | Yes | above |
| 3 | History untouched | Yes | PROJECT_PLAN.md:111, SCOPE_LOCK.md:31,69, STATUS, REVIEW_LOG, audits, reviews, reports, decisions not edited (they still mention shadowmasque.com as history) |
| 4 | Markdown only, no suite | Yes | git diff --name-only 96512eb..HEAD lists only RELEASE_ALIGNMENT.md plus this report |

## Tests run
None, by the brief (documentation only).

## Findings
No findings. Note for QA: README.md was not edited because it contains no hosted URL; if Saad wants one added to the launch block, that needs a new brief.

## Known limitations
Public URL reachability not re-checked in this task.

## Unresolved findings
None.

## Requested next action
Commit to review: dd0ed3d8047ba73041ec7e12f13c1263d78f76a4 on docs/G4-URL (report commit follows it)
What changed: release identity check uses the Pages URL; dated note on the unregistered domain.
How to check it: git diff 96512eb..docs/G4-URL; grep -rn shadowmasque.com docs/final README.md
What I am unsure about: whether Saad expected a URL to be added to README/recording script/post where none existed.
Touches the knowledge boundary or AI seat: no (Gate 2 does not apply)

## Student decision required
none

## Addendum G4-URL-r2 (decision #334, brief docs/final/orchestration/tasks/G4-URL-r2.md@538fc7c)
Work commit: 69a580efcb5636a0acf5773003cf0fac59ebe9a4 on docs/G4-URL. Markdown only; no tests run.
Changed lines:
- README.md: added before "Launch and replay": `Play the released browser build: <https://saadsatter.github.io/shadow_masque/>` plus a blank line.
- docs/final/G4_RECORDING_SCRIPT.md (Windows line): W1 now reads "the game (pygame window, or the released browser build at https://saadsatter.github.io/shadow_masque/, the hosted page to demonstrate)".
- docs/final/G4_DISCUSSION_POST.md: inside heading 2, added line "Deployed game (browser build): https://saadsatter.github.io/shadow_masque/". Eight headings unchanged.
- docs/final/RELEASE_ALIGNMENT.md: the dated #333 note moved (text unchanged) from between the Open-facts bullets to after the last bullet; the blank line that followed the first bullet was removed so the bullets are contiguous.
Nothing else changed; signed statements, TR-3 exception, disclosures and historical DNS references untouched.
