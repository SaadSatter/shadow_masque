---
handoff_id: HO-RC4-DK-ART-qa2
task_id: RC4-DK-ART
date: 2026-12-12 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
consumed: docs/final/orchestration/reports/RC4-DK-ART-fix1.md@2735527 (and RC4-DK-ART-qa.md@af93fc3)
source_branch: gate/RC4-DK-ART-qa2
reviewed_commit: 2735527fb8785a5a363a7b4416b0d607e095d172
verdict: ACCEPT
---

# RC4-DK-ART: QA re-verification (Gate 1, cycle 1 of 2)

Status: done. F1 is closed; no new findings.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | F1 closed: `pack_dir()` non-None; manifest rows equal computed size/sha256; test_generated_art passes | Met | `genart.pack_dir()` prints `.../assets/generated`. `shasum -a 256`/`wc -c`: dive_kick.png 1774 B `23243620...c2c0`, sprites.json 5389 B `32cbda10...a32b`, both equal manifest rows 29 and 47. test_generated_art is in the full run, all pass |
| 2 | Repair touched only MANIFEST.tsv plus my test | Met | `git diff --name-only 769f5bc..2735527`: `assets/generated/MANIFEST.tsv`, `tests/test_rc4_dk_art_qa.py`, and the fix1 handoff (a report, no code). MANIFEST diff is exactly the two rows; dive_kick source now `tools/art/rc4_dk_compose.py` |
| 3 | Original criteria 1-2 (strip, loader, draw path) | Met | `tests/test_rc4_dk_art_qa.py` (9 tests) in the full run, all pass, including the manifest test that failed at 769f5bc |
| 4 | Desktop render of kick ticks without bypassing the manifest check | Met | Ran `tests/pt_dk_record.py` unmodified (real `play.py --versus --art generated`, scale 3), output outside git. Engine log: `KICK` at tick 8. Frames 8-13 show textured generated tiles and sprites, not capsules, with the kick frames drawn in the air then landing: `RC4-DK-ART-qa2-evidence/desktop_kick_frames_8_13.png` (split-view panes; small at this scale). Left facing was shown in qa1 and is covered by the draw-list test `[1,-1]`; I did not re-capture a left-facing desktop render |
| 5 | Full suite on a clean checkout of 2735527 | Met | `4653 passed, 71 skipped, 49 xfailed, 11 warnings in 1455.93s (0:24:15)`, 0 failures, tree clean (`git status` empty) for the whole run |
| 6 | No original art or level data; provenance | Met | Repair adds none; ART_PROVENANCE row from 769f5bc stands, and the pack manifest now records the new file |

## fix1's 3 failures
Refuted as defects: confirmed as dirty-tree refusals. The three held-out tests (test_eval_suite heldout claim; test_qa_T08_probes x2) pass on the clean tree in the full run.

## Tests run
```
uv run --all-extras pytest -q -p no:cacheprovider   (clean 2735527)
4653 passed, 71 skipped, 49 xfailed, 11 warnings in 1455.93s (0:24:15)
```
Skips and xfails are pre-existing marks, not examined individually.

## Not checked
- Browser/Playwright screenshot of the web build (payload-level covered by the passing test; web has no manifest check).
- Left-facing desktop capture (see row 4).
- Look of the art (out of scope).
