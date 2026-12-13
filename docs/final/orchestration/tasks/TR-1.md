# TR-1: first-training-run specification draft (ml-agent, documents only → evaluation-specialist → Gate 3; #204 item 5)

Base `experiment/scroll` at dfdfa23 plus the accepted heads `ml/M5`@53f83f6 (gate) and M4-FA `gate/M4-FA-c2-qa`@e09a88b (both being merged; the orchestrator supplies the final commit). Branch `ml/TR-1`. Consume: decisions #196–#204; `reports/M1-ml-agent.md@ca868ef`, `reports/M3-F-eval.md@37ea1fb`, `reports/M3-F-c-qa.md@9f41b56`, `reports/M5-eval.md@53f83f6`, `docs/final/evaluation/PROTOCOL-E1-revised.md` (dfdfa23), `docs/final/RL_POLICY.md` and prior training run records.
Write `docs/final/orchestration/proposals/TR-1-training-spec.md`, every item with its source:
1. Exact command: approved mix `--opponent-mix baseline=25,baseline-disguise=15,baseline-weapon=10,snapshot=50`, `--broad-eval-every 25 --broad-eval-seeds 1`, two workers (#197), seed, runtime cap, output directory; all other settings at sealed defaults (list them from code).
2. Expected throughput and runtime on this machine: measure seconds per update with a **zero-update / max_iters=0 or timing harness only** (no optimiser steps beyond what existing tests do); state the updates achievable within the cap and the broad-eval cost.
3. Training floor and development validation criteria (from existing approved criteria; mark anything new as a proposal for Saad).
4. Candidate-selection and checkpoint-export rules consistent with E1 (last weights exported; no H7 selection; time-ordered evidence only).
5. Training summary contents required by #204 item 2.
6. Frozen-code provenance (how the run commit is frozen and recorded) and rollback strategy.
No training run, no H7, no `--live`. Report `reports/TR-1-ml-agent.md` (v2 header).
