# G4-FINAL-DRAFTS — Tech Lead: final discussion post and Gold request drafts (documentation only)

Decision #337. Saad reviews both drafts. Nothing is posted, and no agent posts anything.

## Facts (verified by the orchestrator and QA; use them exactly)
- Dev Gold commit: `eb997e601fb676e5cc77caccb87e4e5129586c1c`, tag `gold`.
- Dev release: https://github.com/SaadSatter/shadow_masque/releases/tag/gold
- Public game: https://saadsatter.github.io/shadow_masque/
- game.zip SHA-256: `c5e1631847139efb1be53c1410120dede76adc9368cc2a993ae29fd78538ba67`.
- Source archive SHA-256: `0a50ce3cf6cb4946b8a7d6168784ec31fd721c44be7ebee3a8808670e0756cba`.
- TR-3 weights SHA-256: `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab`.
- Dev CI on release PR #83: https://github.com/SaadSatter/shadow_masque/actions/runs/49090498296 (3.11 and 3.12: 4745 passed, 72 skipped, 49 xfailed).
- Official PR: https://github.com/columbia-university-ai-games/final-saadsatter/pull/7. Its CI run, 49096167836, passed.
- Official main merge commit: `f5c2cc064372c4e64ae502b97bb06498396e8bf8`. Official tag: https://github.com/columbia-university-ai-games/final-saadsatter/releases/tag/gold (the tag page; there is no official GitHub release object).
- Official identity check: ALIGNED. Official `game/` is byte-identical to the dev gold commit.
- Gate decisions issue: https://github.com/columbia-university-ai-games/final-saadsatter/issues/1

## Work
1. **`docs/final/G4_DISCUSSION_POST.md`.**
   - Replace every placeholder whose target now exists with an official-repository link at tag `gold` (`https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/...` or `/tree/gold/...`). Check every path with `gh api repos/columbia-university-ai-games/final-saadsatter/contents/<path>?ref=gold`; do not invent a path.
   - Keep as placeholders only what does not exist: the recording link, the verification-session record (no session was run, so say so), and anything you cannot verify.
   - Keep the eight approved headings, the URL line, the disclosures and the TR-3 REJECT with the exception.
   - Update the "Link state" paragraph: the G4 push is done.
   - Say "Gold candidate" throughout. Do not imply that the instructor has awarded Gold.
2. **New file `docs/final/G4_GOLD_REQUEST_DRAFT.md`.**
   - Build it from the signed packet section 6.5 (and the holds in 6.6) in `docs/final/orchestration/drafts/G4-SAAD-REVIEW-PACKET.md` at gold. Keep Saad's signed wording unchanged and fill in only the commit, tag and links.
   - Mark it DRAFT, for Saad's approval; Saad posts it in issue #1.
   - Do not add claims about P03, an external fix verification, held-out runs, repeated live runs or Braintrust replies. List those as not done or not recorded where the request needs them.
3. Markdown only. Do not run the full suite.

## Output
- Work on branch `docs/G4-FINAL-DRAFTS` from dev origin/main, in your own worktree. Do not touch the main checkout's working tree.
- Commit and push `docs/final/orchestration/reports/G4-FINAL-DRAFTS-tech-lead.md`, with every link and the `gh api` check you ran for each.
- Do not merge, open a PR, or post anything.

## Amendment 1 (decision #338, last change)
On `docs/G4-FINAL-DRAFTS`:
1. **`G4_DISCUSSION_POST.md`:** remove the verification-session placeholder everywhere. That means item 8, the "Link state" paragraph, and checklist row 1, which becomes the recording placeholder only.
   - In item 8, keep the protocol link. Then state plainly that no external verification session was run, that P03 was not held, and that the fixes listed were verified only by internal QA reports. Keep the PT-DK, PT-6 and RC4-THROW links.
   - Keep the explicit disclosures of unmet requirements: no held-out evaluation, no repeated live runs, the TR-3 REJECT, and no external fix verification.
   - The recording link stays the only placeholder.
2. **`G4_GOLD_REQUEST_DRAFT.md`:** under "Verification record", add the dev CI run on the Gold commit itself: https://github.com/SaadSatter/shadow_masque/actions/runs/49094967543, push event on `eb997e6`, Python 3.11 and 3.12, each 4745 passed, 72 skipped, 49 xfailed.
   - Update open point 1 to say this run exists. The decision stays Saad's.
3. Change nothing else. Push, add an addendum to your report, and do not post anything.
