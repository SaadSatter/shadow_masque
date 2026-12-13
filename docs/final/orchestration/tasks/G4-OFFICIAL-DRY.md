# G4-OFFICIAL-DRY — Tech Lead: official repository dry run (scratch only)

Decision #334 authorizes the dry run and course-tool validation. It does **not** authorize any push, PR, tag or issue comment on `columbia-university-ai-games/final-saadsatter`.

## Do
Approval packet, section 7, step 10:
1. Clone `columbia-university-ai-games/final-saadsatter` into a scratch directory. Remove or disable its push remote (`git remote set-url --push origin DISABLED`). Record the official `main` SHA.
2. Replace `game/` with the dev release source. Use `git archive` of dev `main` at the commit named when you start (the Gold candidate; the orchestrator will give the final one, otherwise use origin/main). Use the same copy procedure as the G2/G3 snapshot, and exclude whatever that procedure excludes.
3. Apply `docs/final/orchestration/drafts/official/` exactly as the packet describes: qa.md R-C, other-roles `bi`/`release`, `external-agents.md`, origin notes, handoffs.
4. Run `python -m team validate` and `python -m team render` in the clone. Expected: `agents=3 origin_notes=1` and no warnings. Report the exact output.
5. Run the official fast CI subset locally, as defined by the official repo's workflow. Report the result lines.
6. Run `diff -rq` between the dev source and the clone's `game/`, then the build-identity block on the clone's `game/` with `PAGES_URL=https://saadsatter.github.io/shadow_masque`. Report whether it prints ALIGNED. Note: the official repo does not host Pages, so state which leg compares against which.
7. Produce the exact patch the official PR would contain: `git diff --stat` and the file list. Save it as `docs/final/orchestration/drafts/official/G4-OFFICIAL-PATCH.md`, with the summary only, no game/ file contents.

## Do not
- Push, open PRs or issues, or tag anything on the official repo. Change nothing in dev except your report and that summary file.
- Run paid calls, training or held-out runs. Do not touch the main checkout's working tree.

## Output
Work on branch `release/G4-OFFICIAL-DRY` from origin/main, in your own worktree. Commit and push `docs/final/orchestration/reports/G4-OFFICIAL-DRY-tech-lead.md` with the official SHA, every command, every output line and any discrepancy.
