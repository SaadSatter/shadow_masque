---
handoff_id: HO-G5-DOCS-SYNC-fix-c2
task_id: G5-DOCS-SYNC
from: bug-fix
to: qa
consumed: Saad pre-merge condition (build-hash explanation must not imply independent reproduction); docs/final/orchestration/reports/G5-DOCS-SYNC-c1.md@2c93b097; docs/final/orchestration/reports/G5-DOCS-SYNC-qa-r2.md@d33b09b5
status: done
cycle: 2
---

# G5-DOCS-SYNC corrective cycle 2

Scope: course PR #30, branch `docs/G5-DOCS-SYNC`, root `README.md` line 63 only. Head moved from 4771a4d3 to **57633a918e1e81a5ff407b92126fbb9d73957d08** (normal push, fast-forward). One line changed; no `game/` file touched, so dev PR #114 is unaffected.

## Defect
The README stated as fact that the live page differs from the zip's build hash (`fc7b14e1` vs `d97d98f3`) "only because" of the online-lobby setting. Nobody rebuilt to verify that.

## Fix
Replaced the sentence with: "The live page reports build `fc7b14e1`, while the archive's web zip is `d97d98f3`. `RELEASE_NOTES_G5.md` attributes the difference to the online-lobby setting that the zip omits; this was not independently reproduced (no rebuild was run)." The notes link is kept.

## Not changed
Everything else. No tag, release, artifact or runtime code touched; nothing merged; no tests run (Markdown only).

## For QA
Confirm the one-line diff 4771a4d3..57633a91 on course README.md and that line 63 now attributes the claim to the release notes.
