# G4-URL-r2 — Tech Lead: add the public URL (documentation only)

Decision #334, which explicitly authorizes adding `https://saadsatter.github.io/shadow_masque/` to three files. Continue on branch `docs/G4-URL` (currently f55c78a, PR #84).

## Add, concisely
1. `README.md`: one line giving the public browser-playable game link.
2. `docs/final/G4_RECORDING_SCRIPT.md`: name the URL as the released browser build to demonstrate (W1, the hosted page).
3. `docs/final/G4_DISCUSSION_POST.md`: add the URL as the deployed game link. Keep the eight approved headings. A line under the build identity or inside heading 2 is fine.
4. QA's cosmetic note: in `RELEASE_ALIGNMENT.md`, move the dated #333 note so it no longer splits the "Open facts" bullets.

## Preserve
- Every signed statement (T1 to T4, P02 text), the TR-3 REJECT and Saad's exception, the evaluation disclosures, and historical DNS references (`PROJECT_PLAN.md`, `SCOPE_LOCK.md`).
- Change nothing else. Markdown only. No code, tests or workflows. Do not run the full suite.

## Output
Commit, append an addendum to `docs/final/orchestration/reports/G4-URL-tech-lead.md` that lists every changed line, push, and return the SHA. Work in your own worktree, and do not touch the main checkout's working tree.
