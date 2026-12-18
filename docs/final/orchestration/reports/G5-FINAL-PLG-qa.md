---
handoff_id: HO-G5-FINAL-PLG-qa
task_id: G5-FINAL-PLG
date: 2026-12-17 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
consumed: docs/final/orchestration/reports/G5-FINAL-PLG-tech-lead.md@2cc62afd
source_branch: task/G5-FINAL-PLG
reviewed_commit: 2cc62afd
verdict: PASS WITH NOTES
---

# G5-FINAL-PLG: QA Gate 1 (docs fact and link check)

Verdict: **PASS WITH NOTES**. No substantive defect. Production code, tests, LOG.md, AAR and telemetry untouched
(`git show --stat 2cc62afd`: only the log, G5-READINESS and the tech-lead report). No suite run (docs only).

## Item-by-item against Saad's sections (log v1.0)

| Saad section | Result | Evidence in log |
| --- | --- | --- |
| 1 P01 = XGJT; 5 rooms informal, unattributed, outside findings | met | 4.1, appendix A (no count, no attribution, no tally) |
| 2 P02 verbal consent scope; no recording; only TLTB-001; win on other device as firsthand, not verified; Controls panel was a direct response; option label not reconstructed | met | 4.2 (win "not verified by telemetry", "has not been independently verified"), section 9 items 1 to 4 |
| 3 P03 Cloudflare, no recording/telemetry, observations-only, external, start time not recorded, not attributable to panel alone | met | 4.3 |
| 4 P04 new participant, observations-only, local server, no invented settings, AAR spike caveat, qualitative only | met | 4.4 caveat matches AAR line 122 (pushed onto spikes beside a guard; not a general failure; not a confirmed defect; influence not establishable; preference qualitative) |
| 5 Cold G4 Playtest c19f500, distinct, consent not equal to telemetry, Space/W observation then interpretation, motivated end screen and tutorial, menu feedback kept | met | 4.5; observation precedes finding and interpretation; states "no telemetry file known" |
| 6 P05 build, consent, findings, results (2-1, 1-2, 0-4), no difficulty inference, 10 of 10 ended and replayed, Student decision, 4 deferred recommendations, no implementation | met | 4.6; counts agree with `G5-FPT-telemetry.md` (6e5e882) |
| 7 Classmates, playtimes 20/25/10, CourseWorks, Gold commits, ChatGPT link unused | met | section 6 and 6.1; link only cited as "not accessible, not evidence" |
| 8 Showcase: three comments are all; SF-1 no tutorial, SF-2/3 tutorial; no commit inferred; deferred | met | 7, 7.4; comment text matches DECISIONS-2026-12-17 verbatim |
| 9 V6 to V9 without invented dates/results; RC3 date Dec 9 with conflicting records kept | met | 5.1 (V6 to V9), section 9 item 6, S3 row |
| 10 Frozen H/M vs session questions, wording supplied Dec 17, not pre-registered, mapping not forced | met | 2.1, 2.2; question text identical to DECISIONS-2026-12-17 |
| 11 Consent verbal, never presented as written; LOG.md unchanged; limitations concise | met | header, section 11 (7 bullets), LOG.md untouched |
| 12 Markers removed; chains kept; human vs automated apart; no invention | met | grep for pending/confirm/draft finds only the file name `PT-ISSUE-DRAFTS.md` and the quoted LOG marker "P01 (confirm)" in section 9; chains in 4.1 to 4.6; section 5 vs 8 |

Other checks: no inaccessible ChatGPT link used as evidence (met); consent not overstated (met, see N4); name
redaction intact (the first name removed in `c2269982` appears nowhere in the log, readiness or tech-lead report); P02 and
P05 recording distinction preserved (met).

## Links and ids
- All 30+ relative links and anchors in the log resolve (script); evidence paths (`telemetry/2026-11-27/*`,
  `evidence/SPK-DEATH/...json`, `tasks/SPK-DEATH.md`, `reports/SPK-DEATH-qa.md`) exist.
- Every dev-repo commit id cited resolves with `git cat-file -e`; tags `gold` (eb997e6), `gold-controls-panel` (c19f500),
  `gold-end-screen` (2841d2a) resolve; PR merge commits #87 c19f500, #99 2841d2a, #103 ff4bd4a, #104 6b3f840, #106 24a0452,
  #107 851241a match `gh`; PR #105 exists.
- Not in this repo, checked read-only with `gh`: course commits 291978a, dc9fd3b, e0bfc84, 402485c, 7ae27c5 all resolve.
  Build ids (`1023d542`, `0378fa32`, `37566ffd`, `d4d9b110`) and weight/PPO hashes are not git objects; `37566ffd` and
  `1023d542` match RELEASE_ALIGNMENT/TRACKER, `0378fa32` is taken from the P05 telemetry report.
- CI claims: runs 49211981243 (4746 passed, c19f500) and 49436636849 (#99, 4746) are in TRACKER.md; 49094967543 matches REVIEW_LOG.

## Findings

| # | Severity | Finding | Reproduction | Suggested fix |
| --- | --- | --- | --- | --- |
| N1 | Low (accuracy) | Section 1 (lines 30 to 33) says COLD_START_NOTES "names the participant by first name, which this log does not repeat". At this commit the note is already redacted (`c2269982`) and names nobody. The statement is stale and false. | `grep -n "Playtester" docs/final/playtest/COLD_START_NOTES.md` shows "Cold G4 Playtest" | Reword to "the participant is identified only by this code; their name is not recorded in this log" |
| N2 | Low (completeness) | Section 9 does not list two differences with kept historical text: LOG 13 header says P04 "not counted as an additional distinct external player (previous participation unconfirmed)" against Saad's "new participant"; COLD_START_NOTES says the build was "before the end-of-duel popup (exact build not recorded)" against Saad's c19f500 (compatible, but the note itself is not updated). | LOG.md line 8; COLD_START_NOTES "Build" row | Add two rows to section 9 or accept, since 4.4 and 4.5 already use Saad's statements |
| N3 | Info | Mapping of P03 and P05 to H3 is the Tech Lead's judgement, hedged as "related, not a test of H3 as worded". Saad allowed mapping only where justified; acceptable, but Saad did not state it. | log 2.2 | Saad may confirm or drop to "not mapped" |
| N4 | Info | P01 row says "Not a signed record". No source states P01's consent medium either way; header limits "no signed or written record" to sessions after P01. Mild inference, not a strengthening of consent. | log line 88 | Optionally "no signed record is cited" |
| N5 | Info (style) | Section 6 conventions paragraph repeats the CourseWorks and Gold statements twice (lines 372 to 373). | n/a | Optional tidy |

No finding changes the meaning of any Saad statement, invents evidence, or leaves a pending marker. Rubric-relevant
"not recorded" items listed in section 11 agree with the tech-lead report.

## Acceptance criteria
All seven criteria of the brief: met (rows above). Evidence images: none produced.

## Next action
Orchestrator may proceed to Gate 3 or have N1 (and optionally N2) fixed by the Tech Lead first. No Student decision required.
