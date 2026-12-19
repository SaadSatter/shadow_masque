---
handoff_id: HO-G5-DOCS-SYNC-2-qa
task_id: G5-DOCS-SYNC-2
from: qa
to: orchestrator
consumed: docs/final/orchestration/reports/G5-DOCS-SYNC-2.md@baca5ed99e5b07f51ba4b841cc8b2b66a2114b3c
reviewed_commit: 72a2fb5867e7e1d3ea30bb4e89611e10d7daccea (course PR #31, base main dd176460)
verdict: ACCEPT WITH NOTES
---

# G5-DOCS-SYNC-2 QA (targeted Gate 1)

| # | Check | Met | Evidence |
| --- | --- | --- | --- |
| 1 | Diff is README.md only, Markdown only | yes | `git diff --name-only origin/main pr31` returns `README.md`; 6 insertions, 4 deletions; merge-base equals main dd176460 |
| 2 | Four caveats removed | yes | `fc7b14e1` no longer in README; the Gold-approval bullet, ", with what was and was not tested" and the build-hash sentences are gone; diff matches the report's before/after |
| 3 | TR-3/TR-4 results kept | yes | TR-3 C1 146 vs 148, C5 186 vs 71 and TR-4 "not evaluated on the held-out test set" lines are unchanged context in the diff |
| 4 | Start-playing commands match README, ONLINE_PLAY.md and code | yes | `brew install cloudflared` and `uv run --extra online python -m server` and `--lan` are in README (lines 47, 53) and ONLINE_PLAY.md (19-42). `server/__main__.py`: default launches `cloudflared tunnel --url` (line 110), `--lan` is an argparse flag (140), missing cloudflared errors unless `--lan` (159-161); `online` extra exists in pyproject. Server not run |
| 5 | Links resolve | yes | All 53 relative paths in README exist in the tree. Pages URL returns 200. Course-repo URLs return 404 anonymously only because the repo is private; `gh api` confirms releases g5-final and g5-final-v2 and issue #1 exist. The three gold course tags have no course release by design (README says "Tag only here"); their dev-repo release links return 200. These links are unchanged by the PR |
| 6 | No new claims | yes | New block only restates existing instructions. Wording "Tutorial, Baseline and AI play run in the browser" matches line 53 |
| 7 | Tags unchanged | yes | `git ls-remote --tags` on the course repo: 5 tags; each peeled SHA appears in the README table (g5-final 62dd7ea5, g5-final-v2 0f3fc381, gold f5c2cc06, gold-controls-panel d6cb1ec5, gold-end-screen d6772d02). Dev repo tags also listed and not touched |

## Findings
- [minor] README line 53 still says "Nothing is hosted for you" and that the zip has no online server configured, so "Human vs Human says no server is configured". This is the one remaining limitation-style sentence in the G5 section. It is accurate and not in the brief's list, so it was left. Saad may want it softened for the grader. Same as the Tech Lead note.
- [info] game/ docs (RELEASE_NOTES_G5.md, G5_REPLAY_AND_INSTALL.md) still carry the build-hash and approval caveats, out of scope. The README now links to them without the caveat, so the README and those docs differ in emphasis only, not in fact.

No defects. Nothing merged; no server or tunnel started.
