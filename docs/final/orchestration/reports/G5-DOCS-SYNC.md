---
handoff_id: HO-G5-DOCS-SYNC-tech-lead
task_id: G5-DOCS-SYNC
date: 2026-12-18 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/G5-DOCS-SYNC.md@77c763af
source_branch: task/G5-DOCS-SYNC
source_commit: course 1c06f85b86422118601102d71aec0a27715a5aba (docs/G5-DOCS-SYNC); dev 6a03e06b01a2e9fbc74fe15cf32be1adb79b8574 (docs/G5-DOCS-SYNC)
reviewed_commit: n/a
verdict: n/a
scope: documentation-only correction of stale G4-current statements; two PRs, not merged
next_action: QA Gate 1 on both PRs; Saad approves before any merge
student_decision_required: no
---

# G5-DOCS-SYNC: tech-lead report

Status: done

## Work completed
Audited both repositories, rewrote the course root README to lead with G5 (current release `g5-final-v2`, successor of `g5-final`), added status notes to the live `game/` docs that contradicted it, and mirrored the `game/` changes to the development repository. Nothing merged, no tag or release touched. Saad's added requirement (coordinator message): the root README must link the Retrospective. Done: file path verified at course main `8cb8b92` is `game/docs/retrospective/README.md`; linked in a dedicated "Retrospective" subsection, again in the deliverables index and in the section's opening line.

## Paths
Course PR https://github.com/columbia-university-ai-games/final-saadsatter/pull/30 (branch `docs/G5-DOCS-SYNC`, base `8cb8b92`, head `1c06f85b`), 7 files:
`README.md`, `game/README.md`, `game/docs/final/README.md`, `game/docs/final/G5_REPLAY_AND_INSTALL.md`, `game/docs/final/RELEASE_ALIGNMENT.md`, `game/docs/final/RELEASE_NOTES_G5.md`, `game/docs/final/REQUIREMENTS_CHECKLIST.md`.
Dev PR https://github.com/SaadSatter/shadow_masque/pull/114 (branch `docs/G5-DOCS-SYNC`, base dev `main` `9624bf72`, head `6a03e06b`), 6 files, the same content: `README.md` and `docs/final/{README,G5_REPLAY_AND_INSTALL,RELEASE_ALIGNMENT,RELEASE_NOTES_G5,REQUIREMENTS_CHECKLIST}.md`. (Dev `README.md` and `docs/final/*` were byte-identical to course `game/` for these files before the edit, apart from G5-V2 orchestration files.) This report: dev branch `task/G5-DOCS-SYNC`.

## Audit findings (2026-12-18)
Remote state, read with `gh`/`git`:
- Course `main` `8cb8b92` (merge of PR #29, Retrospective). PR #27 (G5 closure docs), #28 (PR #108 port) and #29 all MERGED.
- Tags (annotated; tag object / commit): `gold` 02f224a / `f5c2cc06`; `gold-controls-panel` 3ade30c / `d6cb1ec5`; `gold-end-screen` abaf114 / `d6772d02`; `g5-final` 4597725 / `62dd7ea5`; `g5-final-v2` 3aa7500 / `0f3fc381`. Five tags, all with a published release (`g5-final-v2` is "Latest").
- Release assets (GitHub digests match RELEASE_NOTES_G5): `g5-final`: `shadow-masque-851241a-source.tar.gz` ae08401c..., `shadow-masque-web-0378fa32.zip` 475e76bf...; `g5-final-v2`: `shadow-masque-f1f1ada-source.tar.gz` 29a3d8ca..., `shadow-masque-web-d97d98f3.zip` e7671f6e....
- Deployed page https://saadsatter.github.io/shadow_masque/ serves manifest build `fc7b14e1` (differs from the zip's `d97d98f3` only by the online-origin setting, per the release notes; I did not rebuild to confirm).
- Dev repo: tags `gold`, `gold-controls-panel`, `gold-end-screen` only; G5 tags/releases exist only in the course repo. Dev PR #110 (GUARD-DISARM) open, deferred, in neither release.

Stale statements found (live, fixed):
1. Root README: G5 absent; G4 section presented as current ("current Gold candidate", deployed build = `gold-end-screen` `37566ffd`, official `main` same runtime as `gold-end-screen`). Fixed: G5 section added first; G4 and G2/G3 headed as historical.
2. `game/README.md`: heading "updated for G4"; bullet saying `g5-final` is "proposed ... nothing is tagged yet"; "Play the released browser build" unqualified. Fixed with a current-state block and a supersession bullet (older bullets kept as history).
3. `RELEASE_NOTES_G5.md`: "Nothing here is tagged or published", v2 "proposed". Fixed with a dated status banner (body left as the historical record).
4. `G5_REPLAY_AND_INSTALL.md`: "proposed release `g5-final-v2`". Status line added.
5. `RELEASE_ALIGNMENT.md` ("Current candidate ... gold-end-screen") and `REQUIREMENTS_CHECKLIST.md` (status banner naming `gold-end-screen` current): historical banners added.
6. `docs/final/README.md`: header stopped at G4. G5 line added.

Left alone (historical): `gold*` sections and tables, QA/audit/orchestration reports, REVIEW_LOG, DECISIONS, G4 evidence, AAR, Final Playtest Log (its "latest deployed G5 build" wording is dated 2026-12-17 and Saad-approved v1.0), the G5 closure documents, `GAME_MODES.md`, `TRACKER.md`.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | G5 prominent, before G4/G2-G3 | yes | root README, section after "Where things live" |
| 2 | g5-final, g5-final-v2 current, tag table | yes | tag/commit ids from `git rev-parse <tag>^{commit}`, assets from `gh release view` |
| 3 | Deployed link only if verified | yes | manifest read live: `fc7b14e1` |
| 4 | Install/play/replay | yes | commands copied from `G5_REPLAY_AND_INSTALL.md` (tested by the G5 tasks on 2026-12-17); I did not re-run them |
| 5 | Tutorial, 4 baselines, 3 AI styles | yes | RELEASE_NOTES_G5 section 3 |
| 6 | TR-3/TR-4 with limitations, no invented results | yes | wording from RELEASE_NOTES_G5 section 4, README fallback table, `evaluation/tr4/README.md`; no TR-4 win rates quoted (decision #359) |
| 7 | Deliverables index, Retrospective link | yes | AAR, Final Playtest Log, release notes, tracker export, install doc, evidence; Retrospective at `game/docs/retrospective/README.md` |
| 8 | Online: run your own server | yes | cloudflared / `--lan`, from ONLINE_PLAY |
| 9 | Docs only, tags/assets untouched | yes | `git diff --name-only 8cb8b92..HEAD` lists only the 7 `.md` files; no tag/release command run |

Link check: a script resolved every relative link in the three edited READMEs against the tree (no missing). External URLs were not fetched except the deployed page.

## Tests run
Dev branch `docs/G5-DOCS-SYNC` (docs only): `uv run --all-extras pytest -q -x -p no:cacheprovider`:
NOT COMPLETE. I stopped the run at about 41% (all dots, no failure; x/s markers only) after roughly 55 minutes, because the machine was slow (the 2026-12-18 full run took 16.5 minutes). No result line exists, so no pass is claimed. The change set is Markdown only (no `.py`, `.js`, test or data file), so no test input changed. QA should run the suite or accept the docs-only diff check instead.

## Findings
No defects. Remaining discrepancies and judgment calls for QA/Saad:
- No G5 recording link exists in either repo; none was invented (stated in the README).
- Instructor approval of Gold is not recorded (course issue #1 comments); README says so.
- The root README G5 commit table gives tag commits; the "current release official commit" is the tag commit `0f3fc381`, not a main merge commit (release notes say it is named when Saad merges; it is that tag).
- Course `main`'s `game/` differs from the `g5-final-v2` archive in docs and 9 dev-only QA files (documented in release notes section 0).
- Install commands were not re-run by me; the deployed build hash `fc7b14e1` vs zip `d97d98f3` explanation is from the release notes.
- Dev-only and course-only files: the dev PR cannot link the retrospective relatively (it is course-only), so `game/README.md` uses an absolute course URL.

## Known limitations
Documentation judgment (what counts as "live") is mine; historical bodies were not rewritten, only bannered.

## Unresolved findings
None.

## Requested next action
Commit to review: course `1c06f85b86422118601102d71aec0a27715a5aba` on `docs/G5-DOCS-SYNC` (PR #30) and dev `6a03e06b01a2e9fbc74fe15cf32be1adb79b8574` (PR #114).
What changed: status/currency of documentation only.
How to check it: `git diff --name-only 8cb8b92..1c06f85b`; resolve links; compare tag table with `git tag -l --format='%(refname:short) %(*objectname)'` and `gh release view`.
What I am unsure about: whether Saad wants the Retrospective link duplicated in `game/README.md` (done, absolute URL).
Touches the knowledge boundary or AI seat: no (Gate 2 not applicable).

## Student decision required
none. Merge of both PRs needs Saad's approval.
