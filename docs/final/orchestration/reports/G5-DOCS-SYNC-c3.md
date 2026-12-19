---
task: G5-DOCS-SYNC
cycle: 3
role: bug-fix
to: qa
status: done
consumed: QA r3 report at 4a688686abb71aa0c4ddd83c1e9d1994eef27107 (note N1); c2 report at fc749f59
---

# G5-DOCS-SYNC fix c3

Scope: Saad approved softening exactly two sentences (QA r3 N1). Markdown only, normal pushes, no merge, no tag, release or rebuild.

## Result

| PR | Branch | New head | Previous head |
| --- | --- | --- | --- |
| Course #30 | docs/G5-DOCS-SYNC | cebcfeeac21c3ba45415be6f87a1f041429bdf96 | 57633a91 |
| Dev #114 | docs/G5-DOCS-SYNC | a681d3f79a1c5e2e9e9e5f23dd077d291cb89e78 | 6a03e06b |

Each PR changes only `RELEASE_NOTES_G5.md` (+2/-1) and `G5_REPLAY_AND_INSTALL.md` (+3/-2). Both files are byte-identical across the repositories (`cmp` clean; course paths under `game/docs/final/`, dev paths under `docs/final/`).

## Before and after

`RELEASE_NOTES_G5.md`

- Before: "The live page's build `fc7b14e1` differs from `d97d98f3` only because that setting was present when Pages was deployed."
- After: "The live page's build `fc7b14e1` differs from `d97d98f3`. The documented explanation is that the online-lobby setting was present when Pages was deployed; this was not independently reproduced (no rebuild was run)."

`G5_REPLAY_AND_INSTALL.md`

- Before: "The deployed page reports `fc7b14e1` because Pages is built with the repository's online-server setting; the archive and the steps below are built without it and reproduce `d97d98f3`."
- After: "The deployed page reports `fc7b14e1`, while the archive and the steps below are built without the repository's online-server setting and reproduce `d97d98f3`. The documented explanation for the difference is that setting; this was not independently reproduced (no rebuild was run)."

Wording matches course root README line 63. The historical `reports/G5-V2-qa.md` was not touched. The "reproduce `d97d98f3`" clause is pre-existing and unchanged in substance.
