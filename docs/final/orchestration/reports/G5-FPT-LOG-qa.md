---
handoff_id: HO-G5-FPT-LOG-qa
task_id: G5-FPT-LOG
date: 2026-12-17
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/G5-FPT-LOG-tech-lead.md@0bcc25af6ff09a53a1603824f75567627cf9b99c
reviewed_commit: 0bcc25af6ff09a53a1603824f75567627cf9b99c
verdict: ACCEPT WITH NOTES
scope: docs-only check of section 4.6 of FINAL_PLAYTEST_LOG.md against its two sources
student_decision_required: no
---

# G5-FPT-LOG: QA report (Gate 1)

Verdict: **ACCEPT WITH NOTES**. One sourcing defect (N1) is a one-clause fix; nothing else blocks.

## Scope
`git diff --name-only faaec6e..0bcc25a`: only `docs/final/playtest/FINAL_PLAYTEST_LOG.md` and the tech-lead report. No file under `traces/` added (the 25 tracked `traces/` files predate the diff). `tools/check_staged_images.py --staged` exit 0. No test in `tests/` references the playtest log or `docs/final/playtest`, so no doc test applies; the suite was not rerun (docs-only; tech-lead reported 5078 passed, not reproduced by me).

## Acceptance criteria
| Criterion | Met | Evidence |
| --- | --- | --- |
| Every number traceable | yes | Checked against telemetry report tables 1, 2.3, 2.4, 3: duel table (rooms, frames, winners, opponents), 3/10 and 7/10 wins, 1 of 7 vs automated, inputs 25 to 413, 7 gaps (5 seat A, longest 62; 2 seat B in VSVY-007, longest 76), 343 of 459 and 348 of 398, RIG in 2 duels (VSVY-007 A, VSVY-005 B), SWEEP 14 and 3, LUNGE/THROW/KICK in 4, DRAW in 8 of 10, TAKE 0, no disguise, seed 0, 14 files, 3600-frame limit (longest 908), forfeit null in 10. All match. |
| Saad quoted exactly | yes | Five quotes compared character by character with DECISIONS-2026-12-17.md lines 385-396; identical (trailing spaces trimmed only). |
| Behaviour before interpretation | yes | Counts table and bullets precede the quotes; the log adds no explanation. |
| No added motives | partly | See N2. |
| No participant name | yes | Code P05 only; P05 unused elsewhere in the log. |
| Consent verbal, no written record | yes | Index row, field table, item 12. Anonymisation stated as not consent. |
| No Student decision | yes | "none written", no chain, "no changes were made". |
| 4 empty rooms excluded | yes | Named and quoted. |
| Build wording | yes | `0378fa32`/`291978a` attributed to server.log, verify.py, manifest, "not independently confirmed". Pages "build not recorded"; RELEASE_NOTES_G5.md line 18 does record a Pages deploy of `851241a`, correctly not asserted as live then. |
| Scope = log + report | yes | See Scope. |

## Findings
- **N1 (Low/Medium, sourcing).** The Pages bullet says "Saad says GitHub Pages does not allow playing against another person in a room." That sentence is in neither permitted source. It is not in DECISIONS-2026-12-17.md; it matches a coordinator-session message that was not recorded there. It is also a paraphrase placed beside verbatim quotes. Fix: delete the clause, or have the orchestrator record Saad's exact words in DECISIONS first and quote them. The brief allows no other source.
- **N2 (Low, wording).** The difference note says Saad's statement "that the tester laid traps". Saad wrote "He tried laying traps". "Laid" is slightly stronger. Use "tried laying traps".
- **N3 (Low, inference stated as fact).** The seat Saad held in VSVY is inferred, not stated. Saad said only that the tester was seat A and that he "also played" the human-vs-human rooms. The table cell "seat B keyboard (Saad)", the Participant row ("Saad played the human seat in VSVY") and the note "(the seat Saad played)" present it as fact. It is a sound inference (two keyboard seats, tester seat A), but label it "inferred" once, as the telemetry report does.

## Tech-lead's open points
1. **RIG by seat B vs "no one else tried":** handled correctly. Both facts are reported, labelled "Difference to show, not resolve", with "Saad to reconcile" and no explanation added. Note the traces show RIG by seat A in VSVY-007 and seat B in VSVY-005, so the tester need not have been the one who laid them; the log rightly does not say. Apart from N2, no change needed. Saad's "no one else tried" may refer to other testers across all play; the log does not guess.
2. **Saad in seat B of VSVY:** inference accepted, see N3.
3. "Hypothesis: none recorded" is fair: no source states one; it is marked pending Saad.

## Not checked
No access to the git-ignored traces; I relied on the telemetry report for all counts and did not replay.
