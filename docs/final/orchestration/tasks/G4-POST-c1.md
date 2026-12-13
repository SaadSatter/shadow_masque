# G4-POST-c1 — Tech Lead: discussion post corrections (documentation only)

Decision #329. File: `docs/final/G4_DISCUSSION_POST.md`.

## Corrections
1. **Dive-kick art.** The "Known limits" line says the dive-kick art is `<PENDING: Saad's art session>`. That is stale: the art was resolved by PR #82, merged into experiment/scroll as 967f9d9 and included in the RC. Remove it from the known limits, or state it as resolved with that reference.
2. **TR-3 figures.** In heading 5, the C1 figure (146 wins of 256, threshold 148) and the C5 figure (186 time-up draws of 704, cap 71) must be attributed explicitly to the frozen TR3-EVAL development evaluation. Keep them separate from Evaluation A, the local regression and integrity run: 2×72 games, 21–21 wins each way, 30 time-up draws, legacy-command caveat. Evaluation A is regression and integrity evidence, not strength evidence. Change no number.

## Also apply
- The eight headings are approved (#329). Keep them, keep every link and every placeholder, and drop the "[INFERRED: confirm against the announcement]" marker on the grouping. Add nothing that implies a verification session, P03, Braintrust replies or a recording happened.
- `docs/final/playtest/VERIFICATION_PROTOCOL_G4.md`: record that the added consent sentence was approved by Saad (#329, 2026-12-13). Keep it as a protocol addition, keep `CONSENT.md` unchanged, and state that no verification session has been run.
- Edit Markdown only. Make no other change.

## Working rules
- Work on branch `docs/G4-POST-c1`, created from `release/G4-RC-pr` @ 5c1480f, in your own worktree.
- Commit and push `docs/final/orchestration/reports/G4-POST-c1-tech-lead.md`. That report is the handoff to QA.
- Do not merge and do not open a PR.

## Amendment 1 (orchestrator, after report 28984c5)
Same correction as item 1 (dive-kick art resolved by PR #82, merged into experiment/scroll as 967f9d9), applied to the two stale mentions the report lists:
- the V1 "Known limit" row in `VERIFICATION_PROTOCOL_G4.md`;
- checklist row 3 in `G4_DISCUSSION_POST.md` ("the dive-kick art wording").

Leave the protocol's status header unchanged: using the protocol is not approved, only the sentence is. Commit on `docs/G4-POST-c1` and add a short addendum to your report.
