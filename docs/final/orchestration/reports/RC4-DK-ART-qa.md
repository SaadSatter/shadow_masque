---
handoff_id: HO-RC4-DK-ART-qa
task_id: RC4-DK-ART
date: 2026-12-12 ET
from: qa
to: bug-fix
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/RC4-DK-ART-qa.md@7521e74 (no worker handoff exists; the brief and commit 769f5bc are the change summary)
source_branch: gate/RC4-DK-ART-qa
source_commit: see the commit that adds this file (the gate branch head)
reviewed_commit: 769f5bcd15ce1510ba5cd4cb1b3b3e2f358c218d
verdict: REJECT
---

# RC4-DK-ART: QA report (Gate 1)

Status: done

## Work completed
Checked out `art/RC4-DK-ART` @ 769f5bc on `gate/RC4-DK-ART-qa`. The strip, the sprites entry and
the draw path are correct (criteria 1 and 2). But the change leaves `assets/generated/MANIFEST.tsv`
stale, so on the desktop the generated art pack is rejected as a whole and the game draws placeholder
shapes (finding F1, blocker; criteria 3 and 4 not met). Gate 2 not required (art only).

## Paths
- `tests/test_rc4_dk_art_qa.py` (new, 9 tests; 8 pass, 1 fails = F1)
- `docs/final/orchestration/reports/RC4-DK-ART-qa-evidence/montage_right.png`, `montage_left.png`
  (kick ticks, both facings; rendered with the manifest check bypassed in a scratch script, see F1)

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1a | Strip 192x48 RGBA, 4 non-empty distinct 48x48 frames, matches sprites.json (n 4, w 48, h 48) | Met | `test_strip_is_192x48_rgba_with_four_nonempty_frames`, `test_sprites_json_entry_is_four_48px_frames` pass |
| 1b | Loader accepts it; versus_view draws one frame per kick tick (KICK_FRAMES = 4), no index past 4, no code change | Met for the drawing path; Not met for the desktop loader (F1) | `kick_strip_index` gives 0,1,2,3 (`test_kick_strip_index_...`); draw list shows index 0,1,2,3 once each, in order, both facings (`test_draw_list_shows_each_of_the_four_frames_once_in_order[1,-1]`). Diff touches no code. BUT `genart.pack_dir()` returns None (F1), so `render.draw.Renderer(art="generated")` falls back to placeholder |
| 2a | Drawn in desktop build, both facings, one capture per kick tick | Not met as shipped (F1); met once the manifest check is bypassed | As shipped, `play.py ARENA --versus --art generated` draws capsule placeholders and no kick strip (frames captured, white capsules, no flip). With `genart.pack_dir` monkeypatched to return PACK_DIR in a scratch script (`tests/pt_dk_record.py` approach, scale 3), engine log `KICK` at tick 8 and window frames 8-11 show the 4 kick frames, frame 12 landed; both facings, left is mirrored: `reports/RC4-DK-ART-qa-evidence/montage_right.png`, `montage_left.png` (7 frames each, 8..14) |
| 2b | Drawn in the web build during a dive kick, both facings | Met (at payload level) | `WebGame` payload: `test_web_payload_draws_kick_frames_in_order[1,-1]` pass: `rival/dive_kick` src x = 0,48,96,144, flip true for left. Web build reads `assets/generated` directly (`tools/web/build.py` PACK, `webart.art_meta`) with no manifest check, so web is not affected by F1. No browser screenshot: Playwright/browser not run (see Not checked) |
| 3 | Full suite `uv run --all-extras pytest -q` at 769f5bc, real result line, compared with base | Not met (not completed) | The full run was too slow (many suites running on the machine concurrently): reached 30% with 0 failures in that portion, then stopped by me. Targeted run at 769f5bc: `tests/test_generated_art.py tests/test_rc4_dk.py tests/test_pt_dk_qa.py tests/test_rc4_dk_art_qa.py` -> `3 failed, 70 passed, 1 xfailed`. Same three existing files at base f3fe8e1: `64 passed, 1 xfailed`. New regressions vs base: `test_generated_art.py::test_pack_matches_its_manifest` and `::test_generated_art_is_the_default_without_original_images` (both pass at base), plus my F1 test |
| 4 | No original-art or level data committed; provenance row present | Met for original data, Not met for provenance completeness | Diff is 4 files: dive_kick.png, sprites.json, ART_PROVENANCE.md, tools/art/rc4_dk_compose.py. No original images or level data. ART_PROVENANCE.md has the new `rival/dive_kick.png` row (and the old row's list edited). The pack's own provenance record, `assets/generated/MANIFEST.tsv`, still lists the old file (2962 bytes, sha b52a24fb...) |

## Tests run
```
uv run --all-extras pytest -q -p no:cacheprovider tests/test_generated_art.py tests/test_rc4_dk.py tests/test_pt_dk_qa.py tests/test_rc4_dk_art_qa.py   (769f5bc + my test)
3 failed, 70 passed, 1 xfailed in 4.84s
same first three files at f3fe8e1:   64 passed, 1 xfailed in 5.45s
full suite at 769f5bc: started, 30% / no failures seen, stopped (not a pass)
```

## Findings
### F1 [blocker] assets/generated/MANIFEST.tsv not updated: desktop loses all generated art
- `assets/generated/MANIFEST.tsv:29` (`rival/dive_kick.png`, 2962 bytes, sha256 `b52a24fb...`) and `:47` (`sprites.json`, 5389 bytes, sha256 `9eb15f69...`) no longer match the files.
- `render/genart.py:56 pack_dir()` hashes every manifest file and returns None on any mismatch; `render/draw.py:61-66` then sets art to "placeholder", and `play.py:236-237` / `play.py:724` follow.
- Reproduce at 769f5bc: `uv run --all-extras python -c "from render import genart; print(genart.pack_dir())"` prints `None` (base f3fe8e1 prints the pack path). `uv run --all-extras pytest -q tests/test_generated_art.py` -> 2 failed.
- Expected: the pack validates and the desktop draws generated art, tiles and rivals. Actual: the whole desktop game, not only the kick, draws placeholder shapes. Web is unaffected (no manifest check on that path), which is why the draw-list and payload tests pass.
- Fix (for the Bug Fix Agent): update the two manifest rows to the new byte counts and sha256 (dive_kick.png 1774 bytes `232436203fbf3a085cebc8a519cfebdafb9fe4efa30d838a687ea78b4eb7c2c0`; sprites.json 5389 bytes `32cbda10c4d42d5cc869f39a03eb7f50f9ec4dd31b892c4da228a17ad830a32b`; sprites.json size is unchanged, hash differs) and set the dive_kick `source` to `tools/art/rc4_dk_compose.py` (or a `PixelLab ...` string; the test requires it to start with `PixelLab`, `hand-built` or `tools/`). Do not rebuild with `tools/build_generated_art.py` (it would restore the 6-frame strip, as the provenance row notes). Rerun `tests/test_generated_art.py` and `tests/test_rc4_dk_art_qa.py`.

### Unverified concerns
- Full suite not completed; other tests that read the pack could fail for the same cause. The Bug Fix Agent / orchestrator should run the full suite after the manifest fix.

## Not checked
- Browser (Playwright) screenshot of the web build: not run here; web verified at the draw-list/payload level only.
- Look of the art (out of scope per brief).
- Full suite to completion (see criterion 3).

## Known limitations
Desktop captures in the evidence folder were made with the manifest check bypassed in a scratch script (not committed), so they show what the art looks like once F1 is fixed, not what ships at 769f5bc.
