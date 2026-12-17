# G5-QA-UI: verification evidence for the controls panel (#87) and end screen (#99)

Base: `g5/closure` @ c3f2976. Worker: QA. Decision #357: "Locate the supporting verification evidence for
the controls panel and end screen. If dedicated reports cannot be recovered, coordinate a small targeted
independent QA verification for these features and document it as a new check, not a historical one.
Do not repeat the full gameplay evaluation unnecessarily."

1. Search for existing verification of PR #87 (`gold-controls-panel`) and PR #99 (`gold-end-screen`):
   PR bodies and comments, CI runs on those PRs, tests added by them, `docs/agent-sessions/`,
   REVIEW_LOG, the release notes, and Codex or Oz session records. Report what exists, with citations.
2. If no dedicated QA report exists, run a **small targeted new check** on the delivered build 851241a:
   - the controls panel shows every control in CONTROLS on both the server lobby and the Pages page,
     and opens and closes;
   - the end screen appears at match end with the correct outcome and allows a rematch;
   - their existing tests pass;
   - a short browser check, if Chromium and Playwright are available.
   Label it "new check, 2026-12-17", not historical.
Commit `docs/final/orchestration/reports/G5-QA-UI-qa.md` (and any new tests) on `gate/G5-QA-UI` and push
(no force). No gameplay code changes.
