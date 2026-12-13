# G4-PUB — Tech Lead: final dev and official documentation PR branches (prepare only; LOCAL until the orchestrator pushes)

Authority: decisions #340 and #341 (`DECISION-340-G4-PUBLICATION-2026-12-13.md`, commit 9eeb512 on `orch/G4-FINAL-AUDIT`). Read that file first; it is binding.
Handoffs to read first: `reports/G4-FINAL-FIX-tech-lead.md` @ 957b07d (`docs/G4-FINAL-FIX`) and `reports/G4-FINAL-FIX-qa.md` @ 595c9ab.

Hard limits: do not push, do not move or create tags, do not touch release assets, no training, no paid/live calls, no gameplay/runtime/asset/weights/evaluation-result change. Documentation only.

## A. Dev branch `docs/G4-PUB` (from `origin/main`)
1. Merge `orch/G4-FINAL-AUDIT` (9eeb512) and `docs/G4-FINAL-FIX` (957b07d). Resolve conflicts in favour of the corrected text.
2. **Discussion post draft**: reorganize into exactly the eight headings of #340 item 2, in that order and wording. Link corrected documents at official **main**; link the playable release and build at the frozen **gold** tags. Add a short paragraph explaining the distinction. Recording link stays the only placeholder.
3. **Gold request draft**: replace the "Proposed hold-condition clarifications" section with the approved clarification, citing #341. Signed 6.6 text byte-unchanged.
4. **T18 package** `docs/final/orchestration/drafts/T18-STUDENT-DECISION-PACKAGE.md`: the original handoff (path@sha), its evidence, a *proposed* Student decision marked "PROPOSED — not signed", and an analysis of whether T18 is required for G4 given the completed T43 chain (cite the rubric line "a routed chain of three roles" and the T43 handoff files). Sign nothing.
5. **PPP drafts** `docs/final/orchestration/drafts/PPP-G4-WEEKS-DRAFT.md`: weekly progress reports for each G4 week not yet covered, built only from dated records (REVIEW_LOG, decisions, commits, CI runs). Every statement cites its record. Personal reflection fields left as "[Saad to write]". Invent nothing.
6. **README wording proposal** (dev README and in the official root README): one section explaining official main vs official gold (f5c2cc0) vs dev gold (eb997e6) vs the deployed Pages build (game.zip c5e16318…), honest that official `game/` differs from gold in documentation only after this PR.

## B. Official scratch clone (push URL disabled), branch `docs/g4-pub` from f889495 (`docs/g4-readme`, base official main f5c2cc0)
1. Controlled Option B: sync the corrected documentation into official `game/` (GDD, CONFIGURATION, agent-config.json description strings only, LOG v1.1, tracker, Risk Register/PROJECT_PLAN, RELEASE_ALIGNMENT, other required deliverables corrected in A).
2. Write `RELEASE_DOC_ALLOWLIST.md` (official repo root): the explicit list of every path permitted to differ from gold. Every changed path must be on it, and it must contain no runtime code, assets, weights, evaluation results or release archives.
3. Three-tier verification, reported separately, without editing the existing identity check:
   - **Exact identity**: tag `gold` → f5c2cc0 and dev `gold` → eb997e6 unchanged; original identity check run on the gold checkout still prints ALIGNED.
   - **Runtime/artifact equivalence**: `git diff --name-only f5c2cc0..docs/g4-pub` ⊆ allowlist; every non-allowlisted file hash-identical to gold; the original check run on the new head reported honestly (if it no longer says ALIGNED because docs differ, say so; do not change the check).
   - **Documentation differences**: diffstat gold..head per file.
4. Apply the README section from A6. Run `python -m team validate` and `render`; report output.

## Output
Report `docs/final/orchestration/reports/G4-PUB-tech-lead.md` committed locally on `docs/G4-PUB`: dev diffstat vs origin/main, official scratch path + SHA + diffstat, allowlist, the three verifications with raw command output, validator/render output, targeted test results (agent-config test; no full suite). Do not push.
