# RC4-DK-ART-fix1: stale generated-art manifest (QA F1)

- Defect handoff: `docs/final/orchestration/reports/RC4-DK-ART-qa.md` on `gate/RC4-DK-ART-qa` @ `af93fc3`
  (REJECT of `art/RC4-DK-ART` @ `769f5bc`). Read it at that commit first. Cycle 1 of 2.
- Repair only F1: update the `rival/dive_kick.png` and `sprites.json` rows of
  `assets/generated/MANIFEST.tsv` to the committed files' real size and sha256 (computed, not copied).
  Do not rerun `tools/build_generated_art.py` (it restores the old 6-frame strip). Do not change the
  art, sprites.json values, or any test. QA's `tests/test_rc4_dk_art_qa.py` may be brought onto your
  branch as the regression test.
- Work on `fix/RC4-DK-ART-c1` from `769f5bc`. Show `genart.pack_dir()` non-None, the targeted files
  (test_generated_art, test_rc4_dk, test_pt_dk_qa, test_rc4_dk_art_qa) passing, and the full
  `uv run --all-extras pytest -q` real result line. Commit your report as
  `docs/final/orchestration/reports/RC4-DK-ART-fix1.md` (handoff to QA) and push.
