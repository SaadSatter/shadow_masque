# G5-REL: release notes, replay instructions, docs drift, release archive, issue #1 draft

Base: `g5/closure` @ c3f2976. Worker: Tech Lead (documentation and release packaging). Gate: QA (Gate 1).
Decisions: `DECISIONS-2026-12-17.md` #346 to #362 (Saad's words win). Evidence: `g5/G5-READINESS.md`,
`g5/A-release-audit.md`. This is closure work, not development: **no gameplay, AI or test-logic changes.**

Identities (#360): Gold = tag `gold` → eb997e6 (official f5c2cc0), never touched; delivered game code =
dev 851241a = official 291978a `game/`; final submission commit = whatever merges these docs (to be named later).

Deliver, on branch `task/G5-REL`:
1. `docs/final/RELEASE_NOTES_G5.md` (or extend the existing release-notes convention, if there is one):
   - the three identities;
   - the post-Gold changelog, classified as feature / AI opponent addition / corrective (table in
     G5-READINESS section 3);
   - the deployed agent configurations: default TR-3; Aggressive = TR-4 Pressure (`tr4-run-1` +
     `tr4-pressure` + `tr4-throw`); Average = TR-4 Tactics (`tr4-run-1` + `tr4-melee` + `tr4-throw`);
     Easy = TR-3; baselines Default, Hunter, Skirmisher, Disarmer; with the SHA-256 pins;
   - CI evidence (run ids from the audit, plus the CI run on the final PR);
   - deterministic fallback evidence (README 58-77, `evidence/G4-RC/forced_failure/`,
     `test_ai3_difficulty.py:188`, the WEB-PARITY eval);
   - the SPK-DEATH corrective patch: defect, patch, regression tests, QA, Saad's approval, the
     preserved Eval waiver (#349);
   - an index of QA and Eval reports with stable paths on main (the gate reports are now merged into
     `g5/closure`);
   - TR-4 limitations (#359): additional styles, no claim they beat TR-3, Aggressive not necessarily
     hardest, **not evaluated on the held-out test set**, TR-3 stays the default;
   - links to the AAR, Final Playtest Log and `tracker/` (paths: `docs/final/AAR.md`,
     `docs/final/playtest/FINAL_PLAYTEST_LOG.md`, `tracker/`; they may not exist yet, so mark them
     pending).
2. Replay and installation instructions for the delivered build: from the archive (clean machine,
   `uv`), the local server (`python -m server`), the browser-only page (Pages URL and a local build),
   and replaying a trace. Test every command yourself from a fresh clone of 851241a in the scratchpad.
3. Fix the documentation drift named in the audit: README:99 (`gold-end-screen` build named as
   current), `GAME_MODES`, GDD and CONFIGURATION (tutorial, baselines, TR-4 picker), and a dated
   caveat note in `G4_EVALUATION_SUMMARY.md` near line 59 about P04 running before the SPK-DEATH fix.
   Add notes; never rewrite historical results.
4. Release archive (do **not** tag or publish, #348): a reproducible script under `tools/release/`
   that builds a source archive of 851241a (`git archive`) plus the built web `dist`, writes SHA-256
   sums, and checks the archive's `game` content matches official `main` `game/`. Run it; record the
   hashes and the run in your report. Do not commit the archive binaries.
5. `docs/final/orchestration/g5/ISSUE1-DRAFT.md`, a **draft** Gate decisions comment for Saad to post
   himself (#350). It covers: Gold identity; the statement that no instructor approval is recorded in
   issue #1 (never claim one); the post-Gold inventory; Saad's approvals with dates and quotes from
   REVIEW_LOG and DECISIONS-2026-12-17; QA and CI evidence; the corrective patch; a concise archive
   checklist (labelled as release evidence, not a graded item, #354); and the proposed `g5-final`
   identity.
Do not post, tag, merge or publish. Run the full suite on a clean tree
(`uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider`), then commit
`docs/final/orchestration/reports/G5-REL-tech-lead.md` and push (no force).
