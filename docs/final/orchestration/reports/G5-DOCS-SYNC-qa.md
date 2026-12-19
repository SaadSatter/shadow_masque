---
handoff_id: HO-G5-DOCS-SYNC-qa
task_id: G5-DOCS-SYNC
from: qa
to: orchestrator
consumed: docs/final/orchestration/reports/G5-DOCS-SYNC.md@10e5c880d75d0061d999da36871a5a7e4df27419; docs/final/orchestration/tasks/G5-DOCS-SYNC.md@77c763af
reviewed_commit: course 1c06f85b86422118601102d71aec0a27715a5aba (PR #30); dev 6a03e06b01a2e9fbc74fe15cf32be1adb79b8574 (PR #114)
verdict: ACCEPT WITH NOTES (Gate 1 PASS)
---

# G5-DOCS-SYNC: QA Gate 1

Nothing merged, no tag or release touched, no server or tunnel started. Worked only in the scratchpad.

## Acceptance table
| # | Check | Result | Evidence |
| --- | --- | --- | --- |
| 1 | Links resolve | MET, one note (F1) | Script resolved every relative link in the 7 course files (237 links) and the 6 dev files (152): 0 missing, 0 bad anchors (main baseline 202, 0). Retrospective: `game/docs/retrospective/README.md` and `appendix/EVIDENCE_INDEX.md` exist at course main 8cb8b92; linked in the root README opening line, a dedicated subsection, the deliverables index, and `game/README.md` (absolute course URL, correct for dev). Deployed page returns 200, manifest `fc7b14e1`. Issue #1 exists ("Gate decisions"). Course repo is private, so unauthenticated curl gives 404 for course URLs; checked with `gh api` instead. |
| 2 | Release identities | MET | `git ls-remote` and `gh api tags`: gold 02f224a/f5c2cc06, gold-controls-panel 3ade30c/d6cb1ec5, gold-end-screen abaf114/d6772d02, g5-final 4597725/62dd7ea5, g5-final-v2 3aa7500/0f3fc381 (tag object/commit), all equal to the README table. `gh release view`: g5-final assets ae08401c...64e4, 475e76bf...e64b; g5-final-v2 assets 29a3d8ca...34c5, e7671f6e...a014f8, equal to the README and notes. I downloaded all four assets and recomputed `shasum -a 256`: identical. g5-final-v2 is "Latest". |
| 3 | Install/launch commands | MET | Unpacked `shadow-masque-f1f1ada-source.tar.gz`: `pyproject.toml` has extras `play` and `online`; `play.py` has `--mode` (choices from modes) and `--replay`; `server/__main__.py` has `--lan`, prints Players-open URL, otherwise needs `cloudflared` (error text matches the README); `traces/eval/20261026T060347Z-baseline-S3-100.jsonl` exists; rig keys `e` and `;` in `play.py`; `web/keys.js` has Hunter, Skirmisher, Disarmer, and ai-easy, ai-average, ai-aggressive. Archive web zip manifest build is `d97d98f3`. Commands were read, not executed (no server). |
| 4 | No contradictory current-release statement | MET with notes (F2, F3) | grep of live docs for current/latest/proposed/not-published wording on the PR head: each hit is either the new G5 text or sits under a dated historical banner. |
| 5 | Historical evidence intact | MET | Both diffs touch only the files listed below; no QA/audit report, REVIEW_LOG, DECISIONS, AAR, playtest log, TRACKER or orchestration file is in either diff. Existing bodies are kept; changes are additions (banners) plus heading tweaks. |
| 6 | Docs only | MET | `git diff --name-status` course 8cb8b92..1c06f85b: 7 files, all `.md`; dev 9624bf72..6a03e06b: 6 files, all `.md`. GitHub PR file lists agree. |
| 7 | Tags and assets unchanged | MET | Current tag ids equal the ids in the Tech Lead audit; assets re-downloaded and hashed (row 2). The PRs add no tag operation. |
| 8 | PRs consistent | MET | The 6 dev files are byte-identical to the course `game/` versions at the PR heads (diff, "SAME" x6). Both PRs are OPEN against `main`. Course also changes the root README (course-only). |

Files changed. Course PR #30: `README.md`, `game/README.md`, `game/docs/final/{README,G5_REPLAY_AND_INSTALL,RELEASE_ALIGNMENT,RELEASE_NOTES_G5,REQUIREMENTS_CHECKLIST}.md`. Dev PR #114: `README.md`, `docs/final/{same five}.md`.

## Findings
F1 (medium, fix before merge). The root README tag table says "published" under "Release assets" for `gold`, `gold-controls-panel` and `gold-end-screen`, and links each to `final-saadsatter/releases/tag/<tag>`. The course repository has GitHub releases only for `g5-final` and `g5-final-v2` (`gh api repos/columbia-university-ai-games/final-saadsatter/releases` lists those two). The three gold releases, with their assets, are in the development repository (`SaadSatter/shadow_masque/releases/tag/<tag>`: gold, gold-controls-panel, gold-end-screen, all non-draft). The tag objects exist in the course repo, so those links reach a bare tag page, not a release, and the "published" wording is inaccurate for the course repository. The Tech Lead report's statement "Five tags, all with a published release" is likewise wrong for the course repo. Fix: for those three rows say "tag only here; release and assets in the development repository" and link the dev release URLs (the G4 section already uses them).

F2 (low). Root README install block starts with `cd game` and then says "or from the unpacked source archive". The archive unpacks to `shadow-masque-f1f1ada/` with `play.py` at its top level, with no `game/` directory, so `cd game` fails there. Say "skip `cd game` in the archive".

F3 (low). Three stale "current" phrases remain inside historical G4 blocks without their own banner: root README line 102 ("is the current Gold candidate"; the section has the historical banner), `game/README.md` line 115 ("Current Gold candidate: gold-end-screen") and line 135 ("the current candidate"). Bullets 121 and 122 and the top "this block wins" paragraph cover the first two. Acceptable, but a reader of line 115 alone is misled.

F4 (info, not independently verified). The README claim that the live page (`fc7b14e1`) differs from the zip (`d97d98f3`) only by the online-lobby setting comes from the release notes; I did not rebuild. I confirmed both hashes and that the archive's source tree equals course `game/` apart from docs, tracker, tests and `tools/release/` (no `pop/`, `agents/`, `render/`, `server/`, `web/` difference, so "official main carries the g5-final-v2 game code" holds for runtime code).

F5 (info). `RELEASE_NOTES_G5.md` and `G5_REPLAY_AND_INSTALL.md` bodies still contain 2026-12-17 "not tagged / proposed" wording below the new banner. The banners tell the reader to supersede it; acceptable as a historical record.

No fabricated recording link, instructor approval or TR-4 result found; the TR-3 numbers (146 vs 148, 186 vs 71) and the "TR-4 not held-out evaluated, no outperformance claim" wording match the cited sources as cited by the Tech Lead; I did not re-derive them.

## Tests
The full pytest suite was not run, and no pass is claimed for it. The diff is Markdown only, so no executable input changed, and the suite does not become newly failing from prose except where tests read these docs. I therefore ran the 9 test modules that mention the edited documents on the dev PR head (`uv run --all-extras pytest -q` over `tests/test_eval_T08fix1_gate2.py`, `test_eval_registry.py`, `test_eval_t08fix1_docs.py`, `test_eval_t08fix1_h6.py`, `test_instr1_identity_policy_qa.py`, `test_orchestration_config.py`, `test_qa_T08fix1_probes.py`, `test_staged_image_check.py`, `test_t41_fix2_qa.py`): `116 passed in 8.60s`. Judgment: the full run is unnecessary for this docs-only diff; the targeted run covers the only tests that read these files. CI on the PRs is the remaining check.

## Verdict
PASS (ACCEPT WITH NOTES). F1 should be corrected before Saad merges; F2 and F3 are optional. No defect requires a Bug Fix cycle for the gate itself, but F1 is a factual error in a new statement, so the Tech Lead should amend both PRs (F1 touches only the course root README).
