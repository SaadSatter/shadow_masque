# G4-URL-qa — QA: PR #84 documentation diff

Decisions #333 and #334. Review `docs/G4-URL` @ c1fa5f9 (PR #84), against the merge base with main.

## Read first
`docs/final/orchestration/reports/G4-URL-tech-lead.md`, including its addendum, at c1fa5f9.

## Verify
1. **Scope.** The diff touches only `README.md` (one URL line), `docs/final/G4_RECORDING_SCRIPT.md`, `docs/final/G4_DISCUSSION_POST.md`, `docs/final/RELEASE_ALIGNMENT.md` and the report. No code, tests, workflows, weights or evaluation files.
2. **Correct URL.** Every addition uses exactly `https://saadsatter.github.io/shadow_masque/`, and the additions are concise.
3. **Preserved text.** Signed texts, the TR-3 REJECT and exception, the evaluation disclosures and the historical DNS references are unchanged. The eight headings are unchanged.
4. **Identity-check block.** The block in `RELEASE_ALIGNMENT.md` still runs as written: `PAGES_URL` is set, and nothing else in the block changed.
5. **CI.** Report the result of the PR #84 CI run if it has finished.

Do not run the full suite.

## Output
Commit and push `docs/final/orchestration/reports/G4-URL-qa.md` on branch `gate/G4-URL-qa`, with your verdict.
