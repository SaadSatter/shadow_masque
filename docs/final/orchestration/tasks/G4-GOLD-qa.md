# G4-GOLD-qa — QA: identity and hosted launch on the Gold source commit

Decisions #334 to #336. Gold source commit G = `eb997e601fb676e5cc77caccb87e4e5129586c1c` (merge of PR #84). Pages run 49094967503 succeeded on G.

## Verify
1. **Scope.** `git diff --name-only 02b58ac G -- . ':!docs' ':!README.md'` lists only `CNAME` (deleted, #333) and `tests/test_tr3_default.py` (the one-line `--lan`, #329). No runtime, evaluation tooling, weights or CI configuration changed.
2. **Identity check.** Run the `RELEASE_ALIGNMENT.md` build-identity block from a clean checkout of G, with `SM_RIVAL` unset and `EXPECT_COMMIT` set to G. It must print `ALIGNED`, with build `140aa513`, game.zip `c5e1631847139efb1be53c1410120dede76adc9368cc2a993ae29fd78538ba67`, `install()` returning `tr3`, and TR-3 weights `7723bcee…f7ab`. Also check that the hosted `game.zip` SHA-256 equals that game.zip hash.
3. **Hosted launch.** Load `https://saadsatter.github.io/shadow_masque/` and start "AI Model (trained)". It must reach ready, frames must advance, and there must be no console errors. The manifest weights must be TR-3. Record the browser version. Store any screenshot outside the repo at `../shadow_masque_evidence_images/G4-GOLD-qa/`, with its SHA-256 in your report.

Do not run the full suite. Change nothing except your report.

## Output
Commit and push `docs/final/orchestration/reports/G4-GOLD-qa.md` on branch `gate/G4-GOLD-qa`, with the exact identity output lines and your verdict.
