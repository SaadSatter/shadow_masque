# G5-FINAL-TRK: regenerate the production tracker

Owner: tech-lead, then QA. Base: g5/closure after G5-FINAL-PLG merges into it. Branch: task/G5-FINAL-TRK.
Authority: `inputs/SAAD-2026-12-17-G5-FINAL.md` section 13.
Run the existing generator under `tools/tracker/` with `--refresh-gh` (read-only `gh` queries only). Keep the built-in
name redaction. Include today's PRs, REVIEW_LOG rows, decisions (through G5-FINAL) and closure tasks. Never edit GitHub
titles or anything on GitHub. Verify counts against the repo (REVIEW_LOG rows, briefs, `gh pr list` totals) and grep the
export for the redacted name (must be absent). Run `uv run pytest -q tests/test_tracker_redaction.py`.
Report `docs/final/orchestration/reports/G5-FINAL-TRK-tech-lead.md`, committed and pushed.
