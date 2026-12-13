---
handoff_id: HO-G4-PR-qa
task_id: G4-PR-qa
date: 2026-12-13
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/G4-CI-c1-bug-fix.md@6091928; docs/final/orchestration/reports/G4-POST-c1-tech-lead.md@1dc1783
source_branch: gate/G4-PR-qa
source_commit: see branch head
reviewed_commit: b162b760adfd73ff7813cc88d0e3cae7536c3c8a
verdict: ACCEPT WITH NOTES
scope: Gate 1 on PR #83 head (release/G4-RC-pr)
next_action: orchestrator Gate 3
student_decision_required: no
---

# G4-PR-qa

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Diff vs RC 02b58ac limited to allowed paths | yes | `git diff --name-only 02b58ac b162b76` outside `docs/final/orchestration/**`: `docs/agent-sessions/README.md`, `docs/final/EVIDENCE_INDEX.md` (both allowed), `docs/final/G4_DISCUSSION_POST.md`, `docs/final/playtest/VERIFICATION_PROTOCOL_G4.md`, `tests/test_tr3_default.py`. Nothing else. No match for consent, `.github`, `ci/`, weights, results, thresholds; no `pop/ render/ agents/ server/ web/ play.py` change. `CONSENT.md` untouched. |
| 1b | 31acb03 code absent | yes | 31acb03 is reachable in history (via the merge of main, 5c1480f) but its code diff (play.py, web/draw.js, main.js, index.html, online.*, two tests) is not in the 02b58ac..b162b76 diff, and 02b58ac does not contain 31acb03. Tree files differ from 31acb03's versions (`git diff 31acb03 b162b76 -- play.py web` is large). Note for the orchestrator: a history-ancestry check (`merge-base --is-ancestor`) says yes, a tree check says the code is excluded. |
| 2 | Test change: one line, assertions unchanged, TR-3 default still checked | yes | Diff is exactly `sm.main([... "--port","0"])` -> `[... "--port","0","--lan"]` at line 83. The assertion `policy.RIVAL_SHA256 == TR3_SHA and modes.verify_shipped() == TR3_SHA` is unchanged. With `PATH=/usr/bin:/bin`, `shutil.which("cloudflared")` printed `None` and `tests/test_tr3_default.py`: `14 passed in 27.68s` (load avg ~8). |
| 3 | Documentation | yes | C1 (146/256, 148) and C5 (186/704, cap 71) now read "In the frozen TR3-EVAL development evaluation"; Evaluation A (2x72, 21-21, 30 time-up draws, legacy-command caveat) is stated separately as regression and integrity, not strength; no figure changed. Dive-kick: known-limit sentence removed from the post; protocol V1 row says resolved by PR #82 (967f9d9, in the RC). Eight headings, links and remaining placeholders unchanged in the diff. No text claims a session, P03, Braintrust reply or recording happened; protocol says "No verification session has been run". |
| 4 | Held-out ledger test in clean worktree at b162b76 | passes | `tests/test_eval_suite.py::test_a_real_heldout_run_is_claimed_once_per_frozen_policy`: `1 passed in 0.39s`; whole file `25 passed, 1 warning`. |
| 5 | No new full suite | yes | Not run. |

## Findings
No blocker or major.
- [minor, unverified cause] Bug Fix's local full run failed the held-out ledger test once, but it passes in isolation in a clean worktree and in CI run 49087132956. The test redirects `manifest.LEDGER_PATH` to `tmp_path` (tests/test_eval_suite.py:325-336), so it does not read repo state in isolation. The cause looks environmental or order/load dependent in that 17-minute run (another test leaving the real ledger or a patched module state, or machine load), not a code defect. I could not reproduce it and did not investigate further (unverified).
- [minor, carried from Bug Fix] `tests/test_t22_server.py:148` still calls `main(["--rival","ai","--port","0"])` without `--lan`. It passes either way, but without cloudflared it only tests the cloudflared exit, not the weights-failure path. Out of #329 scope.
- [cosmetic, from Tech Lead] Protocol says a new LOG.md protocol version is still to be recorded on first use; harmless, orchestrator may keep or strike.

## Not checked
Full suite (barred by #330; PR #83 CI is the evidence). Playwright/browser (no browser files changed). Gate 2 matters (no AI, observation or evaluation change).

## Environment
Clean worktree at b162b76, `uv sync --extra online --extra train --extra play`. cloudflared is installed at /opt/homebrew/bin; test 2 was run with it off PATH.
