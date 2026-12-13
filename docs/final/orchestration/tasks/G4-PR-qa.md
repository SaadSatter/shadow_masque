# G4-PR-qa — QA (Gate 1): combined release PR head

Decisions #329 and #330. Reviewed commit: `release/G4-RC-pr` @ `b162b760adfd73ff7813cc88d0e3cae7536c3c8a` (PR #83). Verified release candidate: `release/G4-RC` @ `02b58ac`.

## Read first
These handoffs, at their commits:
- `docs/final/orchestration/reports/G4-CI-c1-bug-fix.md` @ 6091928;
- `docs/final/orchestration/reports/G4-POST-c1-tech-lead.md` @ 1dc1783.

## Verify
1. **Diff against the RC.** Run `git diff --stat 02b58ac b162b76`. Outside `docs/final/orchestration/**`, `docs/agent-sessions/README.md` and `docs/final/EVIDENCE_INDEX.md`, the only changes must be:
   - the one-line `--lan` addition in `tests/test_tr3_default.py`;
   - `docs/final/G4_DISCUSSION_POST.md`;
   - `docs/final/playtest/VERIFICATION_PROTOCOL_G4.md`.
   Report anything else as unauthorized. Confirm that no production code, weights, evaluation results, thresholds, CI configuration or `CONSENT.md` changed, and that none of 31acb03's code (branch `archive/G4-excluded-31acb03`) is present.
2. **The test change.** Every assertion is unchanged, and the test still checks that TR-3 is the default. With `PATH=/usr/bin:/bin`, confirm `shutil.which("cloudflared")` is None and that `tests/test_tr3_default.py` passes.
3. **Documentation.** The C1 and C5 figures are attributed to TR3-EVAL, separately from Evaluation A, and no number changed. The dive-kick art is described as resolved by PR #82. The eight headings, links and placeholders are kept. Nothing claims that a verification session, P03, Braintrust replies or a recording happened.
4. **Held-out ledger failure.** Bug Fix's local full run reported `1 failed, 4744 passed`. The failure was `tests/test_eval_suite.py::test_a_real_heldout_run_is_claimed_once_per_frozen_policy`, and it passed in CI run 49087132956. Run that one test in a clean worktree at b162b76 and report the result. If it fails, say whether the cause looks environmental (local state) or is in the code, with evidence. Do not fix it.
5. **No new full suite.** Do not run the full local suite. PR #83 CI on Python 3.11 and 3.12 is the full-suite evidence (#330).

## Output
Commit and push `docs/final/orchestration/reports/G4-PR-qa.md` on branch `gate/G4-PR-qa`, with your verdict. Do not merge, open a PR or deploy.
