# Task G4-DRAFTS: review packet of "Saad writes" drafts (tech-lead)

Requested by Saad 2026-12-12 (G4 Gold preparation, priority 1). Branch `release/G4-gold` from this commit.
G4 deadline Mon 2026-12-14 23:59 ET. Documentation only: no engine, server, web, agent or test changes.

## Deliverable
`docs/final/orchestration/drafts/G4-SAAD-REVIEW-PACKET.md`, plus `reports/G4-DRAFTS-tech-lead.md`.
Every section is headed **DRAFT — for Saad's approval; not a decision.** Nothing in it is an approval.

1. **Inventory.** Grep all branches' committed records (main, experiment/scroll, audit/G4-PKG, audit/G4-PKG-r1,
   task/fix/gate T43 branches, orchestration reports, drafts/) for "Saad writes", "Student decision",
   "student approval" and equivalents. List each placeholder with path@commit.
2. **A. Bug Fix origin note** (first person, plain, no exaggeration). Base it on G4-PKG-r1 §4 (audit/G4-PKG-r1
   @ 6976c71): the two instances (#62/#63 T18 2026-11-24; #93 T23 2026-11-25), Saad's #218 quote, first
   agent commit 9d50736. Cover: what repeatedly slowed production; why tech-lead/qa/ml-agent were not enough;
   Bug Fix's responsibility; how it changed the workflow (cite real cycles, e.g. T43-c1, CI-T-c1, PT-DK,
   RC4-THROW c1/c2); how the decision to add it was made (ARCH-2, #187–#192). Keep the auditor's caveat that
   whether the two links show "interruptions caused by QA findings" is Saad's judgement.
3. **B. T43 chain** tech-lead (da00e71) → qa (91aaa92) → bug-fix (a518c71), and the QA re-check after it.
   For each handoff: what was delivered, what evidence exists that Saad saw (quote DECISIONS rows, e.g. #194,
   or say "no record found"), what was accepted/rejected and its effect on the next role. Mark every
   inferred decision **[INFERRED — confirm]**.
4. **C. QA revision (R-C).** Trigger 76b18b8 / #201. Before/after text of `.claude/agents/qa.md` and
   `docs/final/orchestration/agents/qa.md` (find the revising commit, approved in #218; give hash or say it
   was never made); whether the official `agent-team/roles/qa.md` (course repo, read-only via `gh`) changed;
   how effectiveness was verified (later QA reports committing no images; tests/test_frontend.py image rule).
5. **D. Other voiced sections:** scope/release trade-offs; accepted defects and consequences; TR-3 exception
   (C1 146/256 < 148, C5 186 > 71 per gate/TR3-EVAL f511ea5; Saad's #302 approval quoted, thresholds
   unchanged, never called passing); release-playtest interpretations (leave as a fill-in frame where no
   observations are recorded, never invent any); Gold approval request; explicit Hold conditions.

Rules: never fabricate approvals, playtests, CI or quotes; quote decisions verbatim with row numbers; mark
every assumption. Commit your packet and report on your branch and push it (no PR to main, no merge).
