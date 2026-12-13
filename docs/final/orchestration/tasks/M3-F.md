# M3-F: M3 diagnostic follow-ups (ml-agent → qa → evaluation-specialist → Gate 3; #202 item 4)

handoff_id: HO-M3-F-orchestrator · Base `experiment/scroll` at 852d1d7. Branch `ml/M3-F`. Consume first: `reports/M3-ml-agent.md@7dac1b0`, `reports/M3-qa.md@fb05385`, `reports/M3-eval.md@4dc8609` (notes N2, N3).

**Approved (#202):**
1. Default broad greedy development check every 25 updates with one fixed dev seed (`--broad-eval-every 25 --broad-eval-seeds 1`), tuning pairs only. If changing the default would alter the training RNG stream or default trajectories, keep it opt-in and say so; the equivalence proof from M3 must still hold.
2. Log the learner's start order (moves first / second) per episode and aggregate W/D/L by it.
3. Log frames since the rival was last seen (at termination, and its distribution per episode).

**Rules:** preserve every existing metric key and meaning (`eval_vs_baseline_tuning`, `diag`, `summary.json`). Label deterministic repeated evaluations as duplicates, not independent evidence (E1 rule E1-1). Count stalemates from `draw:time_up` only; aborts separate. Measure and report the diagnostic overhead with a no-learning timing comparison. No reward, draw-scoring, inference, architecture, observation/action, opponent-mix or hyperparameter change. No training, no H7, no `evaluation/heldout/**`. Failing tests first; synthetic fixtures and dev scenarios only. Targeted tests; no full suite. Report `docs/final/orchestration/reports/M3-F-ml-agent.md` (v2 header); push, draft PR to `experiment/scroll`.
