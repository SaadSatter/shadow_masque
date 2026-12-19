---
handoff_id: HO-G5-DOCS-SYNC-qa-r3
task_id: G5-DOCS-SYNC
from: qa
to: orchestrator
consumed: docs/final/orchestration/reports/G5-DOCS-SYNC-c2.md@fc749f59
status: done
verdict: ACCEPT WITH NOTES
cycle: 2 (re-verification, round 3)
---

# G5-DOCS-SYNC QA r3

Checked from fresh clones (scratchpad) of both repositories on 2026-12-18. Nothing merged, no tag or release touched.

| Check | Result | Evidence |
| --- | --- | --- |
| Course PR #30 head is 57633a91 | Met | `git fetch origin docs/G5-DOCS-SYNC` gives `57633a918e1e81a5ff407b92126fbb9d73957d08` |
| Diff 4771a4d3..57633a91 is README.md only, one sentence | Met | `--stat`: `README.md | 2 +-`, 1 insertion, 1 deletion; the single changed line is README line 63 (the first sentence, "No tag has been moved. ... section 0.", is unchanged) |
| New wording does not imply independent reproduction | Met | Now reads: live page "reports build `fc7b14e1`, while the archive's web zip is `d97d98f3`. `RELEASE_NOTES_G5.md` attributes the difference to the online-lobby setting that the zip omits; this was not independently reproduced (no rebuild was run)." Attribution is to the notes and the limitation is stated |
| Its link resolves | Met | `game/docs/final/RELEASE_NOTES_G5.md` exists at 57633a91 |
| Dev PR #114 head is 6a03e06b | Met | `pull/114/head` = `6a03e06b01a2e9fbc74fe15cf32be1adb79b8574` |
| Whole PRs Markdown only | Met | Course: 7 files, all `.md`; dev: 6 files, all `.md`; no non-`.md` path in either diff against main |
| Tags and releases unchanged | Met | Course tags: `g5-final` -> 62dd7ea5, `g5-final-v2` -> 0f3fc381, `gold` -> f5c2cc06, `gold-controls-panel` -> d6cb1ec5, `gold-end-screen` -> d6772d02 (peeled), same as the recorded identities. Releases `g5-final-v2` (Latest) and `g5-final` still list their original assets; digests `29a3d8ca...334c5` and `e7671f6e...014f8` (v2), `ae08401c...` and `475e76bf...` (v1) |
| No other live doc asserts the fc7b14e1/d97d98f3 difference as verified | Met with notes | See N1 |

## Notes

- **N1 (Minor, pre-existing, not introduced by either PR).** Three live passages state the cause flatly, without a "verified" claim and without hedging: `RELEASE_NOTES_G5.md` lines 44-45 ("differs from `d97d98f3` only because that setting was present when Pages was deployed"), `G5_REPLAY_AND_INSTALL.md` lines 97-98 ("reports `fc7b14e1` because Pages is built with the repository's online-server setting"), and the historical `reports/G5-V2-qa.md` N3 ("by that variable only"; immutable, leave it). The first two lines exist on main already (commit 2c3cd347) and are untouched by PRs #30 and #114. The README now correctly describes them as the notes' attribution. A reader of the notes alone could still take the cause as established; no source in the repository shows a rebuild with the setting. Optional follow-up for Saad: soften those two sentences to "is attributed to", in a separate docs change. Not a blocker for the stated condition, because neither PR adds an assertion of verification.
- **N2 (Info).** The same sentence in the README and in `game/README.md` line 18/121 report `fc7b14e1` as the live build as observed on 2026-12-18; I did not re-fetch the live manifest in this round.

Verdict: **ACCEPT WITH NOTES**. Condition from Saad (no implied independent reproduction) is met in course PR #30 at 57633a91.
