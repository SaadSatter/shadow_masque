---
handoff_id: HO-G5-SHOW-qa
task_id: G5-SHOW
from: qa
to: orchestrator
consumed: docs/final/orchestration/reports/G5-SHOW-tech-lead.md@61b6d78c0e4c24c2791d3e5dc90fa1eb2c8dde2a
reviewed_commit: 61b6d78c0e4c24c2791d3e5dc90fa1eb2c8dde2a
verdict: ACCEPT WITH NOTES
---

# G5-SHOW QA (Gate 1)

Docs only; no suite run, none claimed. Checked against DECISIONS-2026-12-17.md (a1b88916), section "Showcase feedback ...".

| Check | Met? | Evidence |
| --- | --- | --- |
| Scope: 2 files + report | yes | `git diff --name-only a1b88916..61b6d78c`: G5-READINESS.md, G5-SHOW-tech-lead.md, FINAL_PLAYTEST_LOG.md |
| SF-1..SF-3 quotes exact | yes | compared with the decisions text (paragraphs of SF-1 and SF-3 joined, omitted greeting only; no wording changes; suggestions and positives preserved) |
| No commenter names | yes | grep of both files for the three names and surnames: none |
| No "Braintrust" | yes | grep of both files: none |
| Observation before interpretation | yes | each SF: observation, suggestion, finding, disposition |
| Disposition "future work", no Student decision, no change claimed | yes | sections 7, 7.1-7.4, readiness 10 |
| Showcase comments not called consent | yes (see N2 on "public") | section 3 row and section 7 intro |
| Consent only as stated | yes | P02, P03, CS-1 "verbal, no written record"; P05 already verbal; P04 untouched; P02 Option A discrepancy kept, unresolved |
| Hypotheses in Saad's words, no forced mapping | yes with note N1 | section 2.1 quotes exact |
| P05 trap clarification | yes | 4.6 quotes Saad exactly; seat-B-is-Saad rests on trace plus Saad's statement, labelled inferred (line 259) |
| Section 11 / readiness / gap list consistent | yes | item 6, 12, 13 and readiness section 10 gaps agree; P05 reconcile item removed everywhere |

## Findings (none blocking)

- N1 (low): section 2.1 labels P03 and P05 "closest to H3, but not mapped by Saad". It is clearly marked as not Saad's, but it is still a soft mapping the brief said to avoid ("without forcing a mapping"). Suggest dropping "closest to H3" for both, or leave it as marked.
- N2 (low): section 3 and 7 call the comments "public written comments". Saad said only that they were on CourseWorks; "public" is unsupported (course-site discussions are normally visible to course members only). Use "written comments on the course site".
- N3 (low): section 7 intro says "The comments are Saad's to use in his own words and are quoted verbatim here (Saad, 2026-12-17)". Saad's permission (G5-PEER follow-up) covered his own words, not other people's comments. Verbatim quoting of the commenters is a decision for Saad; reword the sentence so it does not attribute a permission he did not give.
- N4 (low): 7.1 cross-reference "PR #87 (section 4.2)" is wrong (PR #87 and the Controls panel are in 4.3; 4.2 is P02). The statement that the match-running warning "is part of PR #87" is also not shown by a quote in this file.
- N5 (low): 7.3 says the "Done!" message "matches the tutorial (TUT-1, section 4.5)". That links a comment to a mode the commenter did not name, while the next clause says the log does not assume one. Remove the "matches" clause or soften it.
- N6 (info): 7.1 "Whether the scroll position is the cause" is slightly off: the commenter attributes the missed warning to the scroll memory, not the loss. Wording only.

Verdict: ACCEPT WITH NOTES. N2-N4 are best fixed before Saad reads v0.2; none changes a decision or a fact.
