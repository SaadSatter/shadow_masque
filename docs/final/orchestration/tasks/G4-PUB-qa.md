# G4-PUB-qa — QA (Gate 1): both documentation PRs, and a clean game.zip smoke check

Decision #341. Read first: `docs/final/orchestration/reports/G4-PUB-tech-lead.md` on `docs/G4-PUB` @ 771e13f.

Reviewed:
- dev PR #85 (`docs/G4-PUB` @ 771e13fe2336d4dc7c9e2d5f2398510b7bce517f);
- official PR #8 (`docs/g4-final` @ a6431ad4d3183996d334ddadda9cc04b897301b2, base f5c2cc0).

## Verify
1. **Allowlist.** Recompute every changed path yourself, using your own scratch script, against `docs/final/G4_DOC_ALLOWLIST.md`:
   - dev PR against main;
   - dev head against `gold`;
   - official head against f5c2cc0.
   Report each file. Decide whether `evidence-artifacts.tsv` belongs in the allowlist and say so.
   Also confirm that nothing changed in: runtime, assets, weights, evaluation results, workflows, lock files, and the `agent-config.json` `limits` and `test_command`.
2. **Frozen items.**
   - Both `gold` tags still resolve to eb997e6 and f5c2cc0 (`git ls-remote`).
   - The dev release assets are unchanged (`gh release view gold --json assets`), and re-downloading them matches `SHA256SUMS`.
3. **Identity.**
   - (a) Re-run the original identity block at dev `gold`, unchanged. It must print ALIGNED.
   - (b) Build with `tools/web/build.py` at the dev PR head and at the official PR head's `game/`. The manifest must be `8b66ca08…5fe7`, build `140aa513`, and game.zip `c5e16318…ba67`.
   - (c) The documentation diff summary in `RELEASE_ALIGNMENT.md` matches `git diff --name-status gold <head>`.
   - No current document may claim that the tree or `game/` equals `gold` byte for byte after this change.
4. **Clean `game.zip` smoke.**
   - Download `game.zip` from the dev `gold` release into a new empty directory and check its SHA-256 (`c5e16318…`).
   - Copy it and extract only the copy; never modify the original.
   - Serve the extracted page locally the way `docs/final/WEB_BUILD.md` or the README describes for local release use. If `game.zip` is the in-browser engine archive rather than the whole page, record what it is and run the documented local route instead.
   - Load the page headless, start "AI Model (trained)", and confirm it reaches ready and frames advance, with no console errors.
   - Record the browser version. Store any screenshot outside the repository, under `../shadow_masque_evidence_images/G4-PUB-qa/`, with its SHA-256.
5. **Content.**
   - The discussion post uses exactly Saad's eight categories, in order (#341).
   - Documentation links point to official main and build links to `gold`, with an explanatory paragraph.
   - Category 6 states that no live or paid evaluation was run.
   - Category 7 makes no external-verification claim.
   - The recording is the only placeholder.
   - The Gold request quotes #340 accurately, and the signed 6.6 text is unchanged.
   - The README relationship wording is accurate.
   - Every link in the official README index resolves through `gh api` at the ref it cites, or is clearly marked as resolving after the PR #8 merge.
6. **Course tool.** Run `python -m team validate` and `render` at the official PR head in a throwaway clone with pushing disabled, and report the output.
7. **CI.** Report the checks on PR #85 and PR #8 if they have finished.

Do not run the full suite. Change nothing except your report.

## Output
Commit and push `docs/final/orchestration/reports/G4-PUB-qa.md` on `gate/G4-PUB-qa`, with your verdict.
