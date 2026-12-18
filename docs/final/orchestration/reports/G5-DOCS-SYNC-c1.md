---
handoff_id: HO-G5-DOCS-SYNC-fix-c1
task_id: G5-DOCS-SYNC
from: bug-fix
to: qa
consumed: docs/final/orchestration/reports/G5-DOCS-SYNC-qa.md@bfe05ff23ddab95f1d207891b36c35b7f4fe9bbe (F1, F2); docs/final/orchestration/tasks/G5-DOCS-SYNC.md@77c763af
status: done
cycle: 1
---

# G5-DOCS-SYNC corrective cycle 1

Scope: course PR #30 (columbia-university-ai-games/final-saadsatter), branch `docs/G5-DOCS-SYNC`, root `README.md` only. Head moved from 1c06f85b to **4771a4d3da730b0e7a13973a26e40592508a9833** (normal push, no force). No `game/` file changed, so nothing to mirror into dev PR #114. Markdown only; no tag or release touched; nothing merged.

## F1 (fixed)
Root README tag table, rows `gold-end-screen`, `gold-controls-panel`, `gold`: the "published" cell is now "Tag only here; release and assets in the development repository: [`<tag>` release](https://github.com/SaadSatter/shadow_masque/releases/tag/<tag>)". The tag-name link in each row now points to the course tag tree (`final-saadsatter/tree/<tag>`) instead of a non-existent course release page. g5-final and g5-final-v2 rows unchanged (they have course releases).

## F2 (fixed)
Install paragraph now says the source archive unpacks to `shadow-masque-f1f1ada/` with `play.py` at its top level, so `cd game` is skipped there.

## Not changed
F3 (stale "current" phrases inside bannered G4 blocks) was optional and out of the stated scope; left as is. Existing tests and tags untouched. No tests run (Markdown-only change to the course repo root README, which no dev test reads).

## For QA
Re-check the three table rows and the install paragraph on course head 4771a4d3; confirm the 6 mirrored dev files are still identical to course `game/` (unchanged by this cycle).
