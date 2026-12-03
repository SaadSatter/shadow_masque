# M4-T: stalemate decision table (ml-agent, read-only proposal → evaluation-specialist → Gate 3; #202 item 5)

handoff_id: HO-M4-T-orchestrator · Base `experiment/scroll` at 852d1d7. Branch `ml/M4-T`. Consume first: `reports/M4-ml-agent.md@55dd346`, `proposals/M4-stalemate.md@55dd346` (branch `ml/M4`, PR #31), `reports/M4-eval.md@8e1e447` (branch `gate/M4-eval`), `backlog/ML_BACKLOG.md` (ML-D11), `proposals/E1-revised.md@f05a7ab`.

Write `docs/final/orchestration/proposals/M4-decision-table.md`: one row per option A–G with supporting evidence (demonstrated vs hypothesis, with file@sha), expected benefit, implementation cost, risks, required validation, retraining needed (yes/no), and whether shipped gameplay or inference changes. Rank by how directly each addresses a demonstrated weakness.

For controlled stochastic inference (experimental comparison only, not deployment): specify a sampling experiment on matched development conditions, pre-fixed seeds, separate reporting from greedy, and deterministic replay verification (seeded sampler; same seed + same actions = identical trace). Never H7, never select an inference mode with H7.

No code changes outside an optional scratch script under `docs/final/orchestration/proposals/m4t/`; no reward, architecture, action-interface or gameplay change; no training. Report `reports/M4-T-ml-agent.md` (v2 header).
