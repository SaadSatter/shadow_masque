# RC4-DK-ART-qa2: Gate 1 re-verification after fix1

- Verify `fix/RC4-DK-ART-c1` @ `2735527` (repair `5d4c67d` on `769f5bc`). Read first: the Bug Fix
  handoff `docs/final/orchestration/reports/RC4-DK-ART-fix1.md` @ `2735527`, and your earlier REJECT
  `gate/RC4-DK-ART-qa` @ `af93fc3`. Cycle 1 of 2.
- Check: F1 closed (`genart.pack_dir()` non-None; manifest rows equal computed size/sha256 of the
  committed files; test_generated_art passes); the repair touched only MANIFEST.tsv plus your test;
  re-run the remaining original criteria from `RC4-DK-ART-qa.md` (brief @ 7521e74) where F1 blocked them,
  including a desktop render of the kick ticks without bypassing the manifest check.
- Run the full `uv run --all-extras pytest -q` on a clean checkout of 2735527 to completion and report
  the real result line (fix1's 3 failures were held-out tests refusing a dirty tree; confirm or refute).
- Commit the report to `gate/RC4-DK-ART-qa2` as `docs/final/orchestration/reports/RC4-DK-ART-qa2.md`.
