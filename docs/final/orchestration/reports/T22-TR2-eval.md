---
handoff_id: HO-T22-TR2-eval
task_id: T22-TR2
date: 2026-12-05 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/T22-TR2-qa.md@483a60f
reviewed_commit: 483a60f
verdict: ACCEPT
---

# T22-TR2: Evaluation report (Gate 2)

Verdict: ACCEPT. Targeted tests only (brief); no training, no network, no paid call.

## Findings against the brief
1. Game rival == evaluated rival for TR-2: established.
   - Runner side builds `policy.make_rl_rival(policy.RIVAL_WEIGHTS, policy.RIVAL_SHA256)`. Game side uses `modes.make_seat_rival("ai")`, whose `make_controller` defaults to `policy.RIVAL_WEIGHTS` and `RIVAL_SHA256` and loads through `_shared_net` (hash-checked, `WeightsError` on mismatch). `_rl_rival` builds the same `PolicyMacro` and `MacroController` (decision_every 6, macro_every 1) as `make_rl_rival`. I measured `sha256(RIVAL_WEIGHTS) == RIVAL_SHA256` (True; ppo-scroll-run-3).
   - Same encoder/executor path: both wrap one `PolicyMacro`; the test compares input traces frame by frame (WAIT filtered, non-empty asserted) and whole final snapshots.
   - No fallback: `policy_errors == 0`, `fallback_log == []`, runner `seats.B.fallbacks == 0`, asserted on all 12 seeds.
   - Anti-vacuity: asserts runner_b non-empty and that the game does submit WAIT.
2. Skip-empty-legal helper mirrors VersusRunner: yes. `_game_forwarding_wait` asks a seat only `if legal:` on 6-frame ticks, with views taken before any step. This matches `pop/versus_runner.py` (~L336-346: `asking = [seat ... if views[seat][1]]`, views computed before decisions). QA mutation M6 (ask empty seats) fails the cause test, so it is load-bearing. Note the cause test does not use the game hook, so it checks the mechanism and the path test checks the real hook.
3. Evaluation code unchanged: confirmed. `git diff --name-only afddd45 483a60f` outside orchestration lists only `tests/conftest.py` (skip-reason string only) and the new test. Nothing under `agents/`, `pop/`, `evaluation/`, `tools/`, `tests/eval/`.

## Tests run
```
uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider tests/test_t22_tr2_parity.py
24 passed in 3.32s
```
(QA ran the combined five-file run, 109 passed, 15 skipped; I did not repeat it.)

## Limits (not defects)
- Parity is at 720 frames, one arena episode, seat B only; 3,600-frame and seat-swap axes remain with INT-I (QA, TL). A parity test is not new strength evidence.
- The 12 seeds are all `arena_episode` seeds; they are not held-out scenarios and were not tuned against.

Leak findings: none found. Probed: the test and code paths touched (`make_controller`, `step_ai_seat`, runner decision loop) hand the rival only `observe(seat)` and `legal_actions(seat)`; no change to encoder or observation in this diff.
Baseline fairness: unchanged; same `make_baseline()` on both sides; not in scope of the diff.
Reward and training method: not touched; no training.
Checkpoint reproducibility: RIVAL_* hash verified against the file (True); load goes through hash-checking loaders.
Train / held-out separation: not touched; no `evaluation/` or `tools/rl/` change; held-out not read.
Evaluation validity and confounds: tests only; confounds as above (single 720-frame arena, seat B).
Local inference performance: not measured (not in scope).
Replay and fallback: no fallback on any of 12 seeds (asserted); replay not in scope.
Training-run readiness: not applicable to this task.
