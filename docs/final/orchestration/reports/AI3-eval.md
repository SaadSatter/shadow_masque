---
handoff_id: HO-AI3-evaluation-specialist
task_id: AI3
date: 2026-12-16
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/AI3-qa.md@cf6e4d5; docs/final/orchestration/reports/AI3-ml-agent.md@2c31b21; docs/final/orchestration/tasks/AI3.md@d0c6623; docs/audits/AUDIT-2026-12-16-tr4.md; docs/final/evaluation/tr4/README.md
source_branch: gate/AI3-eval
source_commit: 2c31b21 (plus the harness under evaluation/ai3/ added on this branch)
reviewed_commit: 2c31b2140187a22b24063d996a47ecee5f1f1f46
verdict: ACCEPT WITH NOTES
scope: Gate 2 of AI3, hidden information, determinism, fallback labelling, measured strength ordering, 0.04 s budget, frozen pins
next_action: orchestrator Gate 3
student_decision_required: no
---

# AI3: evaluation-specialist report (Gate 2)

Status: done. Verdict: **ACCEPT WITH NOTES**. No defect found, so no defect handoff.

Coordinator note applied: Saad played all three on 2026-12-16 and said Aggressive is "a different play style", not necessarily the hardest (REVIEW_LOG 667a6a6). A non-monotone ordering is therefore reported as a fact below, not as a defect. Easy being clearly weakest was checked.

## Work completed
- Read `Pursuit.decide`, `_combat`, `_explore` (sm_tr4.py), `combat_options`, `TacticalPursuit`, `_recover_sword` (sm_tactics.py), `PressurePursuit` (sm_pressure.py) and `server/ai_trio.py` line by line.
- Wrote an independent seat-swapped duel harness and a production-path latency harness (new files only).
- No training, no paid call, no H6/H7 run. Saad's pasted numbers are his and are not repeated as ours.

## Paths
New: `evaluation/ai3/__init__.py`, `evaluation/ai3/duels.py`, `evaluation/ai3/latency.py`, `evaluation/ai3/results/*.json|txt`, this report. No gameplay, encoder, trainer, weights or test file edited.

## 1. Hidden information
Result: **met**. Every read in the five files is of the seat observation (`me`, `view`, `tiles`, `figures`, `swords`, `state.gates`) or the legal list.
- `Pursuit.decide`: reads `obs["me"]`, `obs["view"]`, `obs["tiles"]`, `obs["figures"]` (kind, row, col, posture, facing, stance, armed, motion), `obs["swords"]`, `legal`. Memory (`visits`, `attempts`, `tiles`) is filled from the seat's own windows only. `kind == "rival"` uses the published kind; `pop/versus.py:1434` reports a disguised rival as `"guard"`, so the policy cannot tell it apart. `me["disguised"]` is the seat's own flag.
- `_combat`/`_explore`: `obs["state"]["gates"]` is in the seat payload (`pop/observation.py` STATE_KEYS). `SpikeAwareFieldView(obs)` is built from the observation. No engine, `GameState`, seed, other rooms, trap ownership, ids or `minutes_left` is read. Target choice uses a sort key of kind and distance; no list-order or id dependence beyond that.
- `sm_tactics.combat_options`, `TacticalPursuit`, `_recover_sword`, `sm_pressure` (`visible_rival`, `PursuitView`, `_close_gap`, `_combat_choices`): features and masks come from `obs` and `legal` only. Imports of the five files are `agents.baseline/macros/rl.policy/spike_aware`, `pop.seats.WAIT`, stdlib. No `random`, `time`, file or network access (grep confirmed none in sm_tr4/tactics/pressure/ai_trio).
- Weights: only after SHA-256 check (`load_actor`, `_tr3_rival`); pins in `server/ai_trio.py` come from `sm_playtest.py`.
- [note] `sm_tr4` memory persists per controller; `make_controller` builds a fresh controller per room, and the cached nets are immutable (no RNG, no mutation in `Net.act`). No cross-room or cross-seat channel.

## 2. Determinism and fallback labelling
- Same seeds twice in one process: identical final-snapshot hashes for all three matchups (6 games each). Same 96 games rerun with 2 workers instead of 6: 96 of 96 identical records and hashes.
- Fallback labelling: every AI answer goes through `ModeRival` behind `TimeLimitedRival`; `Match._note_fallbacks` writes `{"source":"fallback","reason":slow_answer_replaced_by_wait|controller_failed_no_input|policy_error}`. Wrong or missing weights raise; there is no substitute policy. ML Agent and QA tests for these paths pass (120 passed, command below). I did not force a failing controller myself beyond those tests.
- In 576 runner duels (below): 0 fallbacks, 0 aborts.

## 3. Strength (my runs)
Setup: `python -m evaluation.ai3.duels X Y`. 24 start pairs drawn with Python seed 6061977 from supported floor, pillar and torch cells of the arena, excluding every cell in the TR-4 start files, the training distribution and TUNING_STARTS (67 cells excluded; Saad's seed 4098277 not reused), `rules_ok` separation applied. Each pair: X in seat A and B, at each start = 4 games, 96 per matchup, 3,600-frame limit, six-frame cadence, match seeds 31337001+pair. H6/H7 files were not read or run; I cannot rule out an incidental cell overlap with H6 because I did not open it, but nothing was tuned or selected on these runs.
Caveat: the engine is seat-symmetric, so X's outcomes in seat A equal those in seat B exactly (checked); the effective sample is 48 start-placements per matchup, not 96.

| X vs Y | X wins | Y wins | Draws | of which time-up | mutual death |
| --- | ---: | ---: | ---: | ---: | ---: |
| Aggressive vs Average | 46 | 14 | 36 | 0 | 36 |
| Average vs Easy | 70 | 12 | 14 | 0 | 14 |
| Aggressive vs Easy | 50 | 26 | 20 | 0 | 20 |
| Aggressive vs Default | 90 | 6 | 0 | 0 | 0 |
| Average vs Default | 90 | 6 | 0 | 0 | 0 |
| Easy vs Default | 86 | 8 | 2 | 2 | 0 |

Measured ordering, as fact: Aggressive beats Average, Average beats Easy, Aggressive beats Easy, so the pairwise order Aggressive > Average > Easy holds. Margins are not monotone in the way a single scale would give: Aggressive beats Easy by a smaller margin (50-26) than Average does (70-12), and 36 of 96 Aggressive-vs-Average games end in mutual death. This fits Saad's "different style" and is not a defect. Easy is clearly weakest head to head (loses to both). Against Default all three win most games and the gap between Easy (86) and the others (90) is small, so against the scripted baseline Easy is only slightly easier. Timeout rate is 0 except 2 of 96 (Easy vs Default); draws are almost all mutual deaths. 95% intervals were not computed; the games share start pairs and are correlated.

## 4. 0.04 s budget (production path)
`python -m evaluation.ai3.latency`: `ai_trio.make_seat_rival` behind `server.rival.TimeLimitedRival(0.04)`, one call per tick, seat B vs Default baseline, 24 games per policy (6 for the paced run).
| Condition | Policy | Decisions | median / p95 / p99 / max ms | over 0.04 s | fallback-log entries |
| --- | --- | ---: | --- | ---: | ---: |
| idle-ish (machine load average about 14 on 10 cores when run) | Aggressive | 1201 | 0.86 / 4.01 / 4.53 / 5.09 | 0 | 0 |
| | Average | 1106 | 0.90 / 4.36 / 8.30 / 39.4 | 0 | 0 |
| | Easy | 1562 | 0.10 / 1.62 / 1.82 / 2.46 | 0 | 0 |
| 20 busy processes (2x cores), unpaced | Aggressive | 1207 | 1.28 / 8.27 / 15.8 / 57.95 | 3 | 0 |
| | Average | 1115 | 1.20 / 8.24 / 14.7 / 52.6 | 1 | 0 |
| | Easy | 1562 | 0.22 / 2.79 / 6.79 / 50.8 | 3 | 0 |
| same load, second run (kill of the load failed, load persisted) | Aggressive | 1232 | 1.25 / 8.45 / 21.5 / 44.7 | 3 | 0 |
| | Average | 1135 | 1.25 / 8.53 / 26.8 / 129.9 | 5 | 0 |
| | Easy | 1562 | 0.20 / 2.78 / 17.0 / 42.9 | 1 | 0 |
| same load, paced at 12 Hz, 3 games | Aggressive | 92 | 1.51 / 8.19 / 18.0 / 18.0 | 0 | 0 |
| | Average | 92 | 1.65 / 9.31 / 51.2 / 51.2 | 1 | 0 |
Result: the budget holds at median and p95 in every condition (p95 under 10 ms). Under 2x CPU oversubscription, 0.1 to 0.4 % of calls exceed 0.04 s; each such call is replaced by no input and counted in `TimeLimitedRival.slow`, which `Match` logs as `source: fallback, reason: slow_answer_replaced_by_wait`. The "slow_replaced" figures in the raw files are larger because my unpaced harness keeps counting ticks while the worker is still busy; at 12 Hz the count is one per late call, as the paced run shows. The `fallback_log_entries` column is the inner `ModeRival` log (controller or policy failures): 0 throughout. Late-call counts were read from `slow` only through the harness, not through a real `Match`. Sample sizes are small and one machine; this is not a latency guarantee.

## 5. TR-3 pins and evaluation data
- `git diff --name-status f5b339b 2c31b21 -- rival_weights agents pop evaluation tools/rl` shows only four added files, `rival_weights/tr4-{run-1,melee,throw,pressure}.json`. (`f5b339b` is the merge-base with main.) TR-3 weights, `agents/`, `pop/`, `evaluation/` and `tools/rl/` unchanged; `docs/final/evaluation/` unchanged by the AI3 commits (`d0c6623..2c31b21`).
- SHA-256 of all five weights files equals the pins in `sm_playtest.py` (tr3 7723bcee…, tr4-run-1 d46adba1…, melee 54233901…, throw 2e4b569c…, pressure 9522cb4b…).
- My additions under `evaluation/ai3/` do not break the frozen/registry tests.

## Acceptance criteria → evidence
| # | Point | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Hidden information | yes | section 1 |
| 2 | Determinism, labelled fallback | yes | section 2 |
| 3 | Strength ordering reported | yes, ordering holds pairwise, margins non-monotone (not a defect) | section 3 |
| 4 | 0.04 s budget with fallback counts | holds at median and p95; rare tail misses under 2x load are labelled | section 4 |
| 5 | Pins and data unchanged | yes | section 5 |

## Tests run
```
uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider tests/test_ai3_difficulty.py tests/test_bl3_baselines.py tests/test_eval_registry.py tests/test_online_boundary.py tests/test_frozen_suite.py tests/test_eval_pt1r_gate.py
120 passed in 28.10s
```
The full suite was not rerun (QA and the ML Agent each ran it: 4889 passed).

## Findings
- [minor] Under CPU oversubscription a few Average and Aggressive calls (and Easy) exceed 0.04 s; one Average call reached 130 ms. They are replaced by no input and labelled. Not a defect; worth knowing for hosting on a shared host.
- [minor] Aggressive vs Average ends in mutual death 37.5 % of games; Easy is only slightly weaker than the others against Default. Facts for Saad's difficulty labels, not defects.
- [note] No tools/train_tr4.py exists on the branch although the TR-4 README's reproduce command names it, so I did not reproduce Saad's matrices.
- [note] Hosted Pages build is unchanged (picker online-server only); the browser picker was not clicked by me or QA.

## Known limitations
Effective n is 48 per matchup; one machine; H6 not opened so overlap cannot be excluded; no browser check.

## Unresolved findings
None blocking.

## Requested next action
Orchestrator Gate 3.

## Student decision required
None.
