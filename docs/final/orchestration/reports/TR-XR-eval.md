---
handoff_id: HO-TR-XR-eval
task_id: TR-XR
date: 2026-12-03 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: reports/TR-XR-tech-lead.md@578cf41; reports/TR-XR-qa.md@890aeea; reports/TR-XR-c1-bug-fix.md@b03534c; reports/TR-XR-c1-qa.md@6179260; proposals/TR-X-greedy-vs-sampled.md@769e06c; tasks/TR-XR-eval.md@origin/main
source_branch: gate/TR-XR-eval
source_commit: see the final message (the commit that adds this file)
reviewed_commit: 6179260
verdict: ACCEPT WITH NOTES, conditional on one fix before any real run (F4 is a blocker; F3 is not)
---

# TR-XR Gate 2: evaluation of the greedy-versus-sampled runner

Scope: `evaluation/greedy_vs_sampled.py` at `6179260` as a methodology instrument against the accepted protocol (Option 1, baseline-4 only). Bounded smoke and targeted tests only. No full experiment, training, H7 or paid call. No checkpoint exists, so nothing here is a result.

## Findings

| # | Severity | Finding |
| --- | --- | --- |
| EV-1 (= QA F4) | **blocker before any real run** | Completeness is not checked anywhere. A table with a fraction of its planned games is read as finished. |
| EV-2 (= QA F3) | minor, acceptable with disclosure | `verify` ignores the recorded `result`/`status`. |
| EV-3 | note | `verify` has no runtime approval gate and the projection omits outcome-driven replays. |
| EV-4 | note | The central projection (smoke 7.2 min) is not the one the `run` gate uses; the gate's is conservative (34.4 min on random weights). |

### Ruling on F3 and F4

**F4: blocker before any real run.** QA called it tamper hardening. The probe below shows it is reachable with no tampering. `run` is resumable and a killed, interrupted or partially approved run leaves a prefix of the planned rows. `verify` then passes on that prefix (it replays whatever rows exist), and `report` prints a definitive pre-registered outcome row. Probe (`tests/test_TRXR_eval.py`, strict xfail, passes as xfail): 3 tuning conditions, 3 sampled seeds, 9 of 512 planned S1 tuning games, a passing gate and a passing, covering `replay-full.json`. The report printed `S1 recorded as: No stalemate to remove on this checkpoint in this table...` as a readable cell, with `n=9` and no indication it is 9 of 512, and no mention of planned or incomplete. Protocol section 4 says "All produced tables are reported whatever they show. A table is never dropped ... or reported selectively", and section 8 makes an outcome row a pre-registered description. A partial table read under that row is exactly the selective reading the protocol forbids, and nobody has to do anything dishonest to produce it. The fix is small: in `build_report` (and `verify_replay_set`, so `verified_game_ids` cannot be a subset by omission), compare each table's `game_id` set with `plan_games` for that table and make the cell "Unreadable: incomplete (n of N planned)" for the greedy and sampled arms, with the section 8 row unreadable too. Required before the first real run; it needs no new decision. Tech Lead scope (not mine to edit).

**F3: acceptable with disclosure, not a blocker.** Confirmed by probe: editing the `result` of a replay-set S1 row to "win" and `status` to "edited" leaves the cell readable. But it needs a hand edit of a local results file after the run, the replayed hashes still pin the trajectory, and non-member sampled rows (ordinary wins) are outside the protocol's replay set by design. Recommend folding it into the same Tech Lead change as EV-1 (compare `result`, `status`, fallbacks in `verify_replay_set`), because it is a few lines and closes the one remaining way a row can say something its replay does not. If the orchestrator does not want to widen the change, the report of the real run must say: "outcomes of non-replayed rows are as recorded and were not re-derived."

## Assessment against the protocol

| Item | Result |
| --- | --- |
| Plan fidelity | Met. `plan` prints tuning 1,056 + validation 528 = 1,584, with greedy repeats 1,632 (48 repeats). Seeds 30000 to 30015, greedy seed 30000 with 30015 repeat, arms G/S1/S05, tuning (`COMBOS` x `TUNING_STARTS` x seats x orders = 32) and V7 (16) as separate tables. Opponent other than baseline-4, H7 paths and heldout paths refused (tested, 84 passed). Run-1 weights refused. V7 refused before tuning is written and a tuning commit is given. |
| Replay gate | Met. Gate (items 1 to 6) is enforced in `run` and `report`; I ran `gate --conditions 1` on random-init weights: passed, 22 s wall, 0.42 s per game. Greedy golden (item 3) is delegated to `tests/test_M4FA_sampler.py` plus the `sampler=None` comparison (TL disclosed). |
| Full `verify` | Met for what it covers. Replays every member of the fixed replay set in process, in two fresh processes (hash seeds 1 and 2) and without the policy; a skipped item is not a pass; rows with another SHA or an unplanned id fail. Not covered: completeness (EV-1) and recorded outcomes (EV-2). |
| E1 reporting | Met. Smoke output separates starts (1), conditions (3), stochastic replicates (6) and duplicate deterministic executions (3); intervals only at 8 or more starts; aborts separate; greedy repeat mismatch flagged "Unreadable", not averaged; fallbacks per arm and seat. |
| Outcome table | Met. `classify_cell` matches section 8 row by row (no greedy draw; fewer and more losses; fewer and equal or fewer; equal or more), strict inequality, exact fractions, catch-all text fixed, no cross-cell summary computed. Caveat: its input can be a partial table (EV-1). |
| Runtime projection and >10-min refusal | Met. `run` computes the projection from the gate's costliest arm times all games and refuses without a quoted `--approval`: on my gate it printed 34.4 min (upper bound 78.0 min) and refused with the #205 message. `plan --per-game-s 0.45` gives 21.6 min. `run` also refuses a gate capped below 3,600 frames. Notes: the approval text cannot be verified as Saad's (TL disclosed); `verify` (3 plays per replay-set member, more than the 3 x fixed set when sampled games lose or draw) has no approval check, so the approval Saad is asked for should cover run plus verify (EV-3). |

## Gate 2 headings

Leak findings: none found. Probed: module imports neither `evaluation.manifest` nor pygame; no path under `evaluation/heldout/**`, `H6.json`, `H7.json` or `ledger.jsonl` is opened (refusal tests); runner uses the shipped `PolicyMacro` and `VersusRunner`, so the observation and action boundary is unchanged; no `agents/`, `pop/`, `tools/` change in the diff (TL and QA).

Baseline fairness: baseline-4 is the only opponent, played through the same runner and limits as the policy, same seat swap; arms differ only in `sampler`. No loop-breaker, noise wrapper or epsilon in any arm.

Reward and training method: not applicable to this task (no training). The runner refuses run-1 (`INVALID_FOR_ENCODER`) weights and requires a SHA-256.

Checkpoint reproducibility: SHA-256 mandatory at load and recorded in every row; resume refuses mixed SHAs (F1 fixed, probe-verified by QA). Reproducibility claimed on this platform and Python 3.13.5 only, as the protocol says.

Train / held-out separation: tuning table is in-sample (labelled); V7 is a validation dev file, labelled "previously read"; no held-out or H7 file is opened. Seeds 30000 to 30015 are fixed by the protocol.

Evaluation validity and confounds: valid as an exploratory, descriptive instrument once EV-1 is fixed. Remaining confounds are disclosed by design: 8 starts per table (wide intervals), one checkpoint, greedy one game per condition against 16 sampled replicates (never subtracted), in-sample tuning, aborts kept in the denominator.

Local inference performance: measured on this machine (Darwin arm64, Python 3.13.5): 0.42 s per game mean on the gate slice with random-init weights (pure-Python forward, capped nowhere). The 28.8 s smoke and 0.239 s per game in the TL report agree in magnitude. Per-decision latency is reported per game by the runner (median, p95, max). A trained policy's game lengths will differ; no trained-policy number exists.

Replay and fallback: replay without the policy reproduces the final-state hash (gate item 4, passed). Fallbacks are counted per arm, table and seat, stay in the denominator and join the replay set. A run over its fallback limit is `aborted` and counted separately, never merged into draws.

Training-run readiness: this task does not train. Experiment readiness: **not ready until EV-1 is fixed and re-checked**; then ready for Saad's approval of (a) a checkpoint, (b) the run, and (c) a projected wall time above 10 minutes. Estimated wall time: 21.6 min central, up to 49 min if every game is replayed three times (at 0.45 s per game), and the `run` gate's own conservative figure (34.4 min on random weights) will be re-derived on the real checkpoint. Measured on random-init weights, hence only an estimate for a trained policy.

## Tests run
```
uv run --all-extras pytest -q tests/test_TRXR_c1_qa.py tests/test_TRXR_qa.py tests/test_TRXR_c1.py tests/test_TRXR_runner.py
84 passed, 2 xfailed
uv run --all-extras pytest -q tests/test_TRXR_eval.py
1 xfailed
```
Also: `gate --conditions 1` and `run` (refused) on random-init weights in the scratch directory; one scripted partial-table and result-edit probe (scratch). Full suite not run.

## Paths
- `tests/test_TRXR_eval.py` (new; 1 strict xfail for EV-1; remove the marker when the Tech Lead fixes it)
- this report

## Requested next action
Orchestrator: send EV-1 (and, if you accept my recommendation, EV-2) to the Tech Lead as one small change with a test, then QA re-check and a short Gate 2 re-check from me. Do not let the first real run start before that. Record the approvals Saad must give: checkpoint, run, and runtime above 10 minutes including `verify`.

## Student decision required
None.
