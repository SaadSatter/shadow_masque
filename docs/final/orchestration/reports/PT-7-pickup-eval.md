---
handoff_id: HO-PT-7-pickup-eval
task_id: PT-7-pickup-eval
date: 2026-12-08
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/PT-7-pickup-qa.md@afa5da3 (gate/PT-7-pickup-qa, ACCEPT); brief docs/final/orchestration/tasks/PT-7-pickup-eval.md on main
source_branch: gate/PT-7-pickup-eval
source_commit: afa5da3
reviewed_commit: afa5da3
verdict: ACCEPT
scope: Gate 2 on "pickup breaks disguise" (decision #277, R-V21), development starts only
next_action: Gate 3
student_decision_required: no
---

# PT-7-pickup-eval: Evaluation Specialist report

Status: done. Verdict: ACCEPT. No findings. No held-out, H7, training or `--live` was used.

## Work completed
Read the QA report and the one-line engine diff (`pop/versus.py` `_pickup`, `dab7c21..afa5da3`; nothing else outside tests and docs changed, `git diff --stat` on `pop/observation.py`, `pop/interface.py`, `agents/` is empty). Ran the focused hidden-information, encoder, policy and determinism tests, checked the TR-2 checkpoint, and ran a paired diagnostic of 1,092 games at the base and at the candidate.

## Paths
- `docs/final/evaluation/pt7_pickup_diag.py` (diagnostic; development starts only)
- `docs/final/evaluation/pt7_pickup_diag_base_dab7c21.json`, `pt7_pickup_diag_afa5da3.json` (per-game hash, pickup counts)
- this report

## Acceptance criteria -> evidence
| # | Criterion | Met | Evidence |
| --- | --- | --- | --- |
| 1 | Hidden info: other seat learns of the break only as R-V21 allows; no new keys | yes | The only code change sets `self.disguised = False` at the start of `_pickup`, the same field and moment DRAW clears. Observation, interface and agent code are untouched. QA's frame-by-frame parity test shows the other seat's figure kind flips exactly as for DRAW and the observation key set is unchanged. Leak suites pass (below). Not re-derived beyond that: I did not write a new observation probe. |
| 2 | Observation and legal-action vocabulary unchanged | yes | No diff in `pop/observation.py`, `pop/interface.py`, `agents/macros.py`, `agents/rl/`. |
| 3 | TR-2 checkpoint loads | yes | `modes.make_controller("ai")` loads `ppo-scroll-run-3.json`, SHA-256 `254690a8...6ebab` matches `RIVAL_SHA256`; a wrong hash raises `WeightsError`. |
| 4 | Games that change vs dab7c21, TR-2 and spk bots | yes | 0 of 1,092 (table below). |
| 5 | How often bots or TR-2 pick up while disguised | yes | 0 games in 1,092 (table below). |
| 6 | Determinism | yes | Two runs of all 1,092 games at the candidate give identical hashes (0 differ); `tests/test_determinism.py` passes. |

## Diagnostic
Method: every development start (`tuning`, `tuning_ledge`, `validation_b`: 39 starts), both seats, opponents standin and baseline-4 (`b4`), seven bots, seed 0, 3,600-frame duel limits, one run per cell. Per game: hash of both seats' input traces plus outcome and status, and a count of entries to `Rival._pickup` with `disguised` true on entry (wrapper, meaningful on both commits). Base is `dab7c21` in a separate worktree; candidate is `afa5da3`.

| Bot (in the studied seat) | Games | Games whose trace or outcome changed | Games with any pickup | Games with a pickup while disguised |
| --- | --- | --- | --- | --- |
| ai (TR-2) | 156 | 0 | 1 | 0 |
| baseline | 156 | 0 | 0 | 0 |
| baseline-disguise | 156 | 0 | 0 | 0 |
| baseline-weapon | 156 | 0 | 23 | 0 |
| baseline-weapon-spk1 | 156 | 0 | 24 | 0 |
| baseline-weapon-spk2 | 156 | 0 | 23 | 0 |
| baseline-weapon-spk3 | 156 | 0 | 22 | 0 |

Result: the change alters no game for TR-2 or any bot on the development starts, because no seat in these games ever picks up a sword while disguised. The weapon bots pick up swords, but undisguised. TR-2 picks up in one game.

## Tests run
```
uv run --all-extras pytest -q -p no:cacheprovider tests/test_leakage.py tests/test_t28_leaks.py tests/test_traps_leaks.py tests/test_rl_encoder.py tests/test_rl_policy.py tests/test_rl_run1_shipped.py tests/test_determinism.py tests/test_pt7_pickup_qa.py tests/test_pt7_p1_disguised_drawn.py
65 passed, 2 warnings in 3.10s
```
I did not run the full suite (QA's run: 4133 passed, 0 failed).

## Findings
No findings.

## Known limitations
- Zero differences means the diagnostic shows no effect on these bots, not that the rule is irrelevant: a human can pick up while disguised, and TR-2 might on other starts. The dev starts are not designed to put a disguised seat on a dropped sword, so this is an absence of occurrence, not a measured rate.
- One seed (0) and one trial per cell; the seed is deterministic and greedy policy and scripted bots have no other randomness in these runs. TR-2 here is the playable rival only (greedy, `RIG_TRAP` masked); TR-1 (`ppo-run-1`) was not run.
- The checkpoint check covers hash and load only; the numpy parity test was not rerun separately beyond `tests/test_rl_policy.py`.
- No behavioural claim about TR-2 strength follows from this; no success criterion was evaluated (B2 "low" and D1 "on screen" stay pending Saad).
- Replay fidelity was checked only through the deterministic trace hashes, not through the replay tool.

## Unresolved findings
None.

## Requested next action
Orchestrator: Gate 3 on `gate/PT-7-pickup-eval`.

## Student decision required
none
