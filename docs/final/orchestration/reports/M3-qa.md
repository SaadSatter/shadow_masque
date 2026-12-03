---
handoff_id: HO-M3-qa
task_id: M3
date: 2026-12-03
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/M3-ml-agent.md@7dac1b0 (code 11831e9); docs/final/orchestration/tasks/M3.md@3c958b1
source_branch: gate/M3-qa
source_commit: see the commit that adds this file (git log -1 gate/M3-qa)
reviewed_commit: 7dac1b0
verdict: ACCEPT WITH NOTES
scope: Gate 1 for M3 training diagnostics (logging only)
next_action: evaluation-specialist Gate 2 (N1, N4, N5), then orchestrator Gate 3
student_decision_required: no
---

# M3 QA report

## Verdict: ACCEPT WITH NOTES
No blocker or major finding. No production code or existing test edited. No training, no H7, no heldout.

## Acceptance criteria -> evidence
| # | Criterion | Met | Evidence |
| --- | --- | --- | --- |
| 1 | Logging only: no change to rewards, scoring, inference, architecture, contracts, opponent mix, hyperparameters; summary.json keys and `eval_vs_baseline_tuning` unchanged | met | `git diff aa2c0dd 7dac1b0` on `tools/rl/env.py`/`train.py` read in full. Changes: probe hooks (try/except, read-only), `_Shaper.totals` (the `credit` passed to `policy.credit` is the same expression), `diag` key, new config fields, `broad_eval_tasks`. No edit to `ppo.py`, `agents/`, `pop/`. `config.json` gains the three new config fields (additive, minor). `summary` key set asserted unchanged (my equivalence run: 13 keys, same as base). Old eval still the first 8 combos, seed 900000, n unchanged |
| 2 | Equivalence: default trajectories and RNG stream identical to aa2c0dd, diagnostics on/off, broad eval on | met | My own harness `tests/test_M3_qa_equivalence.py`: `ppo.update` replaced by a recorder hashing batch (so advantages), hyper-params, per-update seed and live params; tasks hashed incl. opponent dicts (snapshot pick = trainer RNG draws); every pre-M3 episode field hashed; old log rows hashed minus `elapsed_s`/`diag`. Golden taken by running the same file on a clean aa2c0dd checkout (the file passes there too: 1 passed, 3 skipped). On 7dac1b0: default, `diagnostics=False`, and `broad_eval_every=2` (training tasks, optimiser inputs and old log rows equal; 12 + 2x64 greedy games) all match. Also 8 combos x greedy/stochastic: `play_episode` old fields identical with and without diagnostics |
| 3 | Metrics correct on synthetic fixtures | met | `tests/test_M3_qa_metrics.py`: 7-episode fixture with hand-computed W/D/L (2/4/1), ends, `no_rival_sight_time_up`=1 (only the time-up with no sight; not both_died or aborted), opponent/group/seat splits partition n, means for frames/steps/sight/sight-to-end, wait share; empty input; loop-probe counters on a hand-built observation sequence (distinct positions, still runs, macro run, guard is not a rival, armed/disguise/hp deltas) |
| 4 | Diagnostics read only the learner's own observation | met | Spy observation: probe touches only `me`, `figures`, `view` and does not iterate; planted hidden keys never read. Rival detection uses `kind=="rival"`, and `pop/versus.py:1239` shows a disguised rival is rendered `"guard"`, so a disguised opponent is not revealed. Pair group is the start-pair label (known to the trainer, not the seat). Aggregation is in the main process. Probe fault test: a raising probe leaves actions/frames/policy_errors identical and is not a policy error |
| 5 | ~8% CPU overhead plausible | met (not precisely) | My re-measure (6 episodes, max_frames 1200, hidden 64, 5 alternating repeats, process_time, load high): off median 1.41 s, on 1.36 s, i.e. within noise (-4%). Claim "under about 10%" is credible; the probe is a few dict reads and a numpy entropy per decision |
| 6 | Broad-eval policy errors labelled per #47 | met | Injected `policy_errors=2` on each seed-901000 greedy game: `eval_policy_errors` = 128, `policy_errors` includes it, `diag.broad_greedy_eval.policy_errors` = 128, and with `fail_on_policy_error` the run raises `TrainingError` (the row is written first) |

Tests: `uv run --frozen --all-extras pytest -q tests/test_M3_qa_metrics.py tests/test_M3_qa_equivalence.py` -> 14 passed (incl. the 4+... see commit). Targeted only; full suite is the orchestrator's slot (#190). `tests/test_rl_train.py` smoke wall-time failure is the known pre-existing load issue; not chased.

## Findings (all minor, none reproduced as a defect)
1. [minor] `diagnostics=False` still builds shaper totals (tiny cost, no effect on trajectory). Cosmetic.
2. [minor] `aborted` (max_frames cap) episodes count as `draws` in W/D/L, same as time-up, separated only in `ends`. Consistent with old `terminal == 0` eval meaning; the Evaluation Specialist should read `ends` before calling a draw a stalemate. With default `max_frames=None` aborts do not occur.
3. [minor] `max_same_position_run` counts repeats (a run of 3 identical positions gives 2). Raw probe, no thresholds; document when interpreting.
4. [minor] `broad_eval_every` defaults to 0, so the sealed run recipe gets no wider eval unless the flag is passed (already flagged by the ML agent; an orchestrator choice, ML-D1).
5. [minor] `eval_policy_errors` includes broad-eval errors only when broad eval is on (already flagged).
6. [minor] `config.json` is not byte-identical to pre-M3 (three new fields). Nothing reads it for equivalence, but a diff-based reproducibility check on config would show it.

## Not checked
Full suite (orchestrator slot). Multi-worker pool path (`workers>1`) for the `diag` key: pickles plain dicts/Counters, tests used `workers=1`. Real stalemate frequency on greedy policies (needs trained weights; Gate 2). Pure-Python `final_check` path unchanged by the diff and not exercised (`final_eval_seeds=0`).
