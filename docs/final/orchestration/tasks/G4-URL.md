# G4-URL — Tech Lead: point the release documents at the working Pages URL (documentation only)

Decision #333. main @ 96512eb (D′) removed `CNAME`. The site is now served at `https://saadsatter.github.io/shadow_masque/`, and `shadowmasque.com` is not a registered domain.

## Change
- Update the live URL to `https://saadsatter.github.io/shadow_masque/` wherever the release instructions use it:
  - `README.md` (authorized by #333 for this URL change only);
  - `docs/final/RELEASE_ALIGNMENT.md` (the `PAGES_URL` used in the identity check);
  - `docs/final/G4_RECORDING_SCRIPT.md`;
  - `docs/final/G4_DISCUSSION_POST.md`;
  - any launch or online-play instruction that names the hosted page.
- In `RELEASE_ALIGNMENT.md`, add a dated note:
  - the custom domain `shadowmasque.com` was never registered (NXDOMAIN, whois "No match");
  - it was removed by decision #333 as a hosting configuration correction;
  - no change was made to the game.
- Keep historical references unchanged as history: `PROJECT_PLAN.md`, `SCOPE_LOCK.md`, audits, reviews, reports and decisions. Do not edit `docs/audits/` or `docs/reviews/`.

## Limits
- Markdown only, plus the URL lines in `README.md`.
- Do not touch code, tests, weights, evaluation files or workflows.
- Do not run the full suite.

## Working rules
- Branch `docs/G4-URL` from main @ 96512eb, in your own worktree. Do not touch the main checkout's working tree.
- Commit and push `docs/final/orchestration/reports/G4-URL-tech-lead.md`. It is the handoff to QA. List every changed line.
