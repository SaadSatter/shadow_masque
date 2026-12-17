# AI3 Gate 2 harness and results (relocated, 2026-12-17)

These files are the Evaluation Specialist's AI3 Gate 2 harness and results, byte for byte, from commit
3bbb102 (`gate/AI3-eval`; report `docs/final/orchestration/reports/AI3-eval.md`). The orchestrator moved
them here unchanged from `evaluation/ai3/` when it preserved the gate evidence for G5 (decision #358).
The AI3 guard test (`tests/test_ai3_difficulty.py::test_frozen_files_and_existing_tests_are_unchanged`)
protects `evaluation/` against changes after 24a0452, so they could not stay at their original path.

The report's commands (`python -m evaluation.ai3.duels`, `python -m evaluation.ai3.latency`) run at the
original commit: `git worktree add /tmp/ai3-eval 3bbb102`, then run them from that worktree. No result
was re-run or changed.
