---
handoff_id: HO-TR3-ACT-fix-qa
task_id: TR3-ACT-fix-qa
date: 2026-12-09 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/TR3-ACT-fix.md@44fda47; docs/final/orchestration/reports/TR3-ACT-eval.md@e43afa6 (D1); docs/final/orchestration/tasks/TR3-ACT-fix-qa.md@8bbfef1
source_branch: gate/TR3-ACT-fix-qa
source_commit: see the commit that adds this report (tests committed one commit earlier)
reviewed_commit: 44fda476bc7f7d7f991f6f400337eb665c65c77d
verdict: ACCEPT
scope: D1 repair (KickMeter disarm hook) in agents/rl/tr3.py
next_action: orchestrator Gate 3; rebuild the TR-3 freeze manifest (tr3.py is hashed) before any approval request
student_decision_required: no
---

# TR3-ACT-fix-qa: QA report

Status: done. No training, H7, `--live`; rc4, rc5 and servers untouched; no stash used (old-code check ran in a detached worktree, since removed).

## Work completed
Read the fix report and D1, reviewed the diff, wrote two independent probes (`tests/test_qa_TR3_ACT_fix.py`), ran them on the fix and on e43afa6 (both fail there), and ran the full suite.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Meter disarm totals equal engine `drop_sword` calls in runner-driven games (independent probe) | Met | My test counts `Duel.drop_sword` calls by victim seat across all 32 combos (both seats, both start orders) x 5 opponents (TR-2, spk4, baseline-4, disguise, lurk), one meter shared by every game, through `VersusRunner`. Meter per attacker seat equals engine per victim seat, engine total above 0. Passes at 44fda47; fails at e43afa6 (meter 0 vs engine 2). Bug Fix's own 16-game test also passes. |
| 2 | Hook idempotent: no double counting across resets, rematches, seat swaps | Met | `hook` keeps an identity list per episode and runs at factory time and each tick; `hooked` is rebuilt per `make()`. Probe 2 runs one `VersusRunner` three times (seeds 10000, 10001, 10000) on 4 starts and checks the per-run meter delta equals the engine calls each run (e43afa6: fails). Probe 1 covers seat swaps with a shared meter. |
| 3 | Game identical with and without the meter | Met | Bug Fix's test asserts equality of outcome, frames, obs/legal/input chain and final snapshot hash for 16 games (`play` result dict equality). The wrapper only counts, then calls the original with the same args. I did not widen this; my probes do not compare the bare run. |
| 4 | Only `agents/rl/tr3.py` and its test file changed | Met | `git diff --name-only e43afa6 44fda47`: `agents/rl/tr3.py`, `tests/test_eval_TR3_ACT.py`, the fix report. Nothing else. |
| 5 | xfail removal justified | Met | Only the strict xfail decorator was removed; the function body is unchanged; the test now passes and fails (strictly, as xfail) before the fix. Run: 16 passed. |
| 6 | TR-2 untouched | Met | No `weights/`, `tools/rl`, encoder or policy file in the diff; `git diff --name-only d312a56 44fda47 -- agents pop tools` is `agents/kick_bot.py`, `agents/modes.py`, `agents/rl/tr3.py`, the same set as before the fix. |
| 7 | Full suite on the clean committed tree | Met | `uv run --frozen --all-extras python -m pytest -q`: `4445 passed, 71 skipped, 49 xfailed, 10 warnings in 812.78s (0:13:32)`. That is Bug Fix's 4443 plus my 2 new tests. The run was on 44fda47 plus my committed test file, clean tree. |

## Findings
None reproduced. Notes (not defects):
- Meter counts only calls through the instance attribute; code that called an unbound `Duel.drop_sword(duel, ...)` would bypass it. No engine path does so (grep shows `self.drop_sword` use).
- `agents/rl/tr3.py` changed, so the freeze manifest hash must be rebuilt (Bug Fix said so as well).
- Attribution is by `rivals[attacker].attack` kind at drop time, unchanged by the fix.
- My rematch probe could be satisfied with 0 == 0 for some starts; non-vacuity is shown by probe 1 (engine total above 0) and by the fact it fails on e43afa6.

## Not checked
Disarms caused by a kick in a pool whose opponents are the learner itself (no trained TR-3 net exists). Browser build (out of scope).
