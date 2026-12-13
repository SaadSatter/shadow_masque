# G4-HOST-qa — QA: hosting correction, hosted launch, identity, G4-URL docs

Decisions #332 and #333. D = 58b2561 (PR #83 merge). D′ = 96512eb (CNAME removed). Latest deployed main = 57876c5, Pages run 49092520579, environment URL `https://saadsatter.github.io/shadow_masque/`.

## Read first
`docs/final/orchestration/reports/G4-URL-tech-lead.md` on `docs/G4-URL` @ f55c78a.

## Verify
1. **Scope.** `git diff --name-status 58b2561 57876c5`: only `CNAME` (deleted) and `docs/final/orchestration/**` changed. No gameplay code, AI policy, weights, tests or evaluation results changed. `pages.yml` and `tools/web/build.py` do not write a CNAME. `gh api repos/SaadSatter/shadow_masque/pages` shows `cname` null.
2. **Public URL.** `https://saadsatter.github.io/shadow_masque/` returns 200 without authentication and does not redirect to `shadowmasque.com`.
3. **Hosted browser launch.** Use `tools/web/smoke.cjs` (or the `tests/browser_t3x` helpers) against the live URL. Use the cached Playwright Chromium and record its version. The page must load with no uncaught error and start a Human vs AI game. Confirm that the shipped default rival is TR-3: the page's `manifest.json` `weights_sha256` is `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab`, and so is the rival the page actually loads, if the page exposes it. Report exactly what was observed, plus a screenshot path. Make no claim about latency.
4. **Identity check.** Run the `RELEASE_ALIGNMENT.md` build-identity block from a clean checkout of 57876c5, with `SM_RIVAL` unset and `PAGES_URL=https://saadsatter.github.io/shadow_masque`. Expected values: build `140aa513`; game.zip `c5e1631847139efb1be53c1410120dede76adc9368cc2a993ae29fd78538ba67`; hosted build equal to the local build; `install()` returns `tr3`; local weights are the TR-3 hash. It must print `ALIGNED`. Also check that the hosted `game.zip` SHA-256 equals the hash above.
5. **G4-URL docs.** Check the f55c78a diff: only `RELEASE_ALIGNMENT.md` and the report changed, the URL is correct, and the note is factual. The tech-lead found no URL to update in `README.md`, the recording script or the discussion post. Confirm that, and say whether any instruction a player or the grader follows still points at `shadowmasque.com`.

Do not run the full suite. Do not change any file except your report.

## Output
Commit and push `docs/final/orchestration/reports/G4-HOST-qa.md` on branch `gate/G4-HOST-qa`, with your verdict.
