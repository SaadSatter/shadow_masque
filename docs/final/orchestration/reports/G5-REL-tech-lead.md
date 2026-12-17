---
handoff_id: HO-G5-REL-tech-lead
task_id: G5-REL
date: 2026-12-17 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/G5-REL.md@e2b5098
source_branch: task/G5-REL
source_commit: see "Commit to review" below
reviewed_commit: n/a
verdict: n/a
scope: G5 release notes, replay instructions, docs drift notes, release archive script, issue #1 draft (documentation and packaging only)
next_action: QA (Gate 1), then orchestrator
student_decision_required: no
---

# G5-REL: tech-lead report

Status: done

## Work completed
- Release notes (`docs/final/RELEASE_NOTES_G5.md`): three identities, post-Gold changelog, agent configurations with SHA-256 pins (recomputed from the files on `851241a`), TR-4 limitations, SPK-DEATH corrective patch, CI and fallback evidence, index of QA/Eval reports, pending links to AAR, log and `tracker/`.
- Replay and install instructions (`docs/final/G5_REPLAY_AND_INSTALL.md`), commands run from the unpacked archive (and several from a fresh clone of `851241a`).
- Drift fixed by dated notes, no historical text rewritten: README (deployed build and official `main` bullets), `GAME_MODES.md`, GDD, CONFIGURATION, and a dated caveat in `G4_EVALUATION_SUMMARY.md` section 5 (P04 ran before SPK-DEATH).
- `tools/release/build_archive.py`: `git archive` of a commit, web page built from the archive's own contents and zipped deterministically, `SHA256SUMS`, `release.json`, byte-level comparison with official `main` `game/`.
- `docs/final/orchestration/g5/ISSUE1-DRAFT.md`: draft comment for Saad to post himself. Says no instructor approval is recorded (issue #1 re-read 2026-12-17: 0 comments, last updated 2026-11-21).
- Merged `origin/g5/closure` c1ea325 (orchestrator's instruction) before the final suite run.

## Paths
New: `docs/final/RELEASE_NOTES_G5.md`, `docs/final/G5_REPLAY_AND_INSTALL.md`, `docs/final/orchestration/g5/ISSUE1-DRAFT.md`, `tools/release/build_archive.py`, this report. Edited (dated notes): `README.md`, `docs/final/GAME_MODES.md`, `docs/final/GDD.md`, `docs/final/CONFIGURATION.md`, `docs/final/evaluation/G4_EVALUATION_SUMMARY.md`. No change to `pop/`, `agents/`, `web/`, `server/`, tests, pins or weights. Not touched: `tracker/`, `FINAL_PLAYTEST_LOG.md`, PT drafts, `docs/final/evaluation/ai3/`.

## Release archive run (not committed, not tagged)
`python3 tools/release/build_archive.py --commit 851241a --out <new dir> --official https://github.com/columbia-university-ai-games/final-saadsatter.git`
```
ae08401c1a83f7bf52cad7c6d7e95cb4b115e875ab9d66ea73ec850e4af664e4  shadow-masque-851241a-source.tar.gz
475e76bfe04767469bc99fc65c856c33dd28e85be996f50613e6ae7d5131e64b  shadow-masque-web-0378fa32.zip
official main 291978a61bd107db7342d9583c2a615971845137: 2098 archive files, 2098 in game/, differ 0, only-archive 0, only-official 0: MATCH
```
- Second run gave identical SHA256SUMS (reproducible).
- Web build `0378fa32` equals the deployed Pages build (curl of the live manifest) and a clean build in a fresh clone.
- Negative check: pointing `--official` at a dev checkout exits 1 with MISMATCH, so the comparison does fail.
- Source archive was `git archive` of the commit; hashes depend on the commit only.

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Release notes with identities, changelog, configs and pins, CI, fallback, SPK-DEATH, report index, TR-4 limits, pending links | Yes | `RELEASE_NOTES_G5.md`; "CI on the final PR" and AAR/log/tracker links are marked pending |
| 2 | Replay/install instructions tested from fresh clone | Mostly | Archive and fresh clone; interactive menu, public tunnel and a browser/Pyodide load were not run (table in the file) |
| 3 | Drift fixed, notes only | Yes | git diff of the five files; agent-config.json not touched (not named in the brief) |
| 4 | Reproducible archive script run, hashes recorded, game content matches official | Yes | section above |
| 5 | Issue #1 draft | Yes | `g5/ISSUE1-DRAFT.md`, with notes for Saad |

## Tests run
```
uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider      (clean tree, merge commit 512120c = my commit 2c824c5 + origin/g5/closure c1ea325)
5075 passed, 72 skipped, 55 xfailed, 16 xpassed, 30 warnings in 728.13s (0:12:08)
```
Python 3.13.5 via `uv`. After that run I made two further documentation-only commits (the ai3 data path in the release notes, and this report); the suite was not re-run on them.

## Findings
- [minor] `README` and `RELEASE_ALIGNMENT.md` still describe `gold-end-screen` as "current candidate" in many bullets; I added a superseding note rather than rewriting. `RELEASE_ALIGNMENT.md` and `agent-config.json` were not in the brief and were not edited.
- [minor] `play.py --replay` opens a window and never exits by itself; I verified it starts and runs 90 s with the dummy driver, not what it draws.
- [info] Controls panel and end-of-duel popup have no QA/Eval report (as the audit said); the notes say so and do not invent one.
- [info] Official `main` is later than the code; after the G5 docs sync, run the script with `--allow-doc-drift`.
- Earlier run on the pre-merge base (not reported as a result) was stopped when the orchestrator named the known AI3 pin failure.

## Known limitations
Course PR numbers and official tag short ids in the issue draft come from the audit, unverified by me (flagged in the draft). Hashes of the archive rely on the local `git archive`/gzip behaviour; two local runs matched.

## Unresolved findings
None blocking.

## Requested next action
Commit to review: the head of `task/G5-REL` (see final message for the sha; this report is the last commit)
What changed: documentation, a stdlib release script; no runtime behaviour.
How to check it: `python3 tools/release/build_archive.py --commit 851241a --out <empty dir> --official <official URL>` and compare with the hashes above; read the two new docs and the draft; `git diff --name-only e2b5098..HEAD`.
What I am unsure about: whether Saad wants `RELEASE_ALIGNMENT.md` and `agent-config.json` updated too; the course PR numbers in the draft.
Touches the knowledge boundary or AI seat: no (Gate 2 does not apply)

## Student decision required
None. Saad posts the issue comment, approves the tag and the publication himself.

## Update 2026-12-17 after Gate 1 QA (ACCEPT WITH NOTES, `gate/G5-REL-qa` fbefc3a)
Merged `origin/g5/closure` (05899fe or later). Findings 1 to 4 fixed, docs only: `RELEASE_NOTES_G5.md` sections 2, 4, 6, 7 and `g5/ISSUE1-DRAFT.md` sections 3, 5 and the notes now cite G5-QA-UI (`fdbbf35`, ACCEPT WITH NOTES) as a new independent check dated 2026-12-17, not historical QA, with its notes, and keep that no independent QA existed at #87/#99; course range is #8 to #26 (Gold is course #7); documentation labels no longer include code syncs #10, #21 or features #87, #99; CI run 49436636849 is labelled as the PR #99 run on `a02058f`; one clause says why the TR-4 development majority is not claimed (#359). No code changed, so no full suite. Docs-touching tests re-run: `74 passed, 2 skipped` (test_ai3_difficulty, test_docs_pt9_sync, test_e1_i_docs, test_eval_t08fix1_docs, test_g5_qa_ui, test_pt2_doc_qa, test_qa_T09_evidence, test_t41_docs, test_t41_fix2_docs, test_t43_evidence, test_t44_evidence).
