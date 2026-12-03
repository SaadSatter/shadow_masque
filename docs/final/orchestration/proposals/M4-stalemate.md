# M4: greedy stalemate proposal (ml-agent, proposal only; nothing implemented)

Author: ML Agent (M4). Status: **proposal for Saad via the orchestrator; every item needs his approval before anything changes.** Evidence: `../reports/M4-ml-agent.md`, backlog entry ML-D11. No training, no weights change, no change to `agents/rl/**` or `tools/rl/**`, no H7, nothing read under `evaluation/heldout/**`. No performance claim is made; measurements below carry their conditions.

## 1. The problem in one paragraph

The shipped policy plays `argmax` (`agents/rl/policy.py` `Net.act`); the trainer samples. In run-1 they disagreed for about 300 updates (greedy eval 84 W / 716 D / 0 L over updates 200-300 while the sampled baseline win rate was 0.894), and the final shipped weights still draw 8 of 128 greedy games (all one scenario). A draw is a time-up at 3,600 frames and counts half a win at H7 (#185). The deployed policy is deterministic, so a scenario that stalls once stalls identically every time.

## 2. Candidate improvements

Measurements are on the dev tuning scenarios only (`env.TUNING_STARTS`, 8 ground pairs, 32 combos, seeds 10000 to 10011, the shipped weights, the baseline opponent). "Run-1 conditions" means the engine and encoder at `f08c1a8` (the commit run-1 was produced on, where the weights are valid); "current line" means this branch (`aa2c0dd`, scroll encoder, weights flagged invalid). Greedy outcomes do not depend on the seed here (the baseline is deterministic), so the 12 seeds repeat the same 32 scenarios for the greedy row.

| # | Option | Needs retraining? | Measured (this task) | Benefit | Cost | Risk | Validation | Approval |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | **Seeded sampling at inference** (temperature T; `random.Random(episode seed)` inside `PolicyMacro`, stdlib only) | No | Run-1 conditions, 384 games: greedy 360 W / 24 D / 0 L; T=1.0 373 / 6 / 5; T=0.5 374 / 8 / 2. 128 games (4 seeds): T=0.25 121 / 7 / 0. **Current line**: greedy 112 / 0 / 16, T=1.0 91 / 1 / 36, T=0.5 90 / 0 / 38 (128 games each). | Removes most draws where a cycle exists on the run-1 line. | Small code, new inference path, new weights hash is not needed. | Adds losses (5 of 384 at T=1.0, none for greedy). On the current line, where greedy does not stall, sampling loses 20 to 22 more games of 128. Breaks "same inputs, same output" unless seeded; web build and server must replay the same RNG. | Per-scenario table on dev combos with many seeds; replay-determinism test; never H7. | Saad (deployed policy; determinism story; #189) |
| B | Epsilon-random action (rate e) | No | e=0.1, 384 games: 362 / 22 / 0 (draws 24 to 22). e=0.25, 128 games: 120 / 8 / 0. | None measured. | Small | Low, but unhelpful here. | As A | Saad |
| C | Loop-breaking sampling (sample for 3 decisions after a state repeats 4 times in the last 24) | No | 128 games: 120 / 8 / 0 (10 % of decisions were sampled, no draw broken). One parameterisation only. | None measured. | Small, extra state in the controller | Low | A better detector might work; not shown. | Saad |
| D | Entropy-floored retraining or entropy schedule (ML-S1) | Yes | Not measured. | Might keep the trained policy closer to its sampled behaviour. | A training run (Saad's approval; ~85 min at two workers) | Medium (methodology) | Validation pairs, per-opponent greedy and sampled logging (M3) | Saad |
| E | Reward for victory over draw (e.g. a small negative terminal for time-up, ML-D6) | Yes | Not measured. | Targets the incentive directly if the incentive is the cause. | Run + reward change | Medium to high: can teach reckless play; frozen bar | Validation, per-opponent counts | Saad (rewards fixed by #189) |
| F | Greedy-evaluation checkpoint rule (log greedy and sampled per pair group; M3) | No | n/a | Makes a greedy stall visible during a run instead of after it. | S (M3 scope) | Low | `max_iters=0` call, a test on a synthetic episode list | orchestrator |
| G | Observation changes: opponent-last-seen memory, a clock or loop feature, a pursue macro (ML-S11, ML-S12, ML-D7, ML-D8) | Yes | Not measured. | Attacks causes 3.3 and 3.5 of the report if they hold. | L | High (contract, CQ-1, retraining) | Parity and hidden-information tests | Saad (CQ-1) |

## 3. What the measurement does and does not say about stochastic inference

- **Where a cycle exists, sampling breaks it.** In the one inspected stalemate (pair 2, learner second, run-1 conditions) the greedy policy repeats four feature vectors (`BLEND` in cells (2,5) and (2,6), no rival in sight); the top-action probability in draw games is 0.87, so a sampled policy leaves it with probability about 0.13 per decision. Sampling at T=1.0 and T=0.5 turned most of those 24 draws into wins (T=1.0: pair-2 learner-A no longer drew in any of 12 games; pair-2 learner-B 5 W / 2 L / 5 D; per-combo losses elsewhere were not tabulated, 3 of the 5 T=1.0 losses are in other combos).
- **It is not free.** The same sampled runs lost 5 (T=1.0) and 2 (T=0.5) of 384, where greedy lost none; sampled games are longer on average (mean win length 725 and 708 frames against 677). A draw scores 0.5 and a loss 0, so on this set the points tally (W + D/2) is 372 for greedy, 376 for T=1.0, 378 for T=0.5, 373 for e=0.1: differences of 1 to 6 points in 384 games on two scenarios, which I do not read as an improvement.
- **It does not transfer to the current line.** With the (invalid) weights on the current engine and encoder, greedy has 0 draws and 16 losses of 128, and sampling is worse (36 and 38 losses). A stochastic-inference rule tuned on the run-1 condition would say nothing about a freshly trained scroll-line checkpoint; it has to be re-measured on that checkpoint once it exists.
- **Statistics.** 32 distinct scenarios, 4 and 12 seeds; the effect rests on 2 scenarios (pair 2 learner second) and 1 more (pair 1 learner second at T=1.0). Games are not independent (the greedy row repeats). One checkpoint, one opponent (the scripted baseline), ground pairs only (the run-1 weights never saw the ledge pairs), loaded machine (load average up to 290 at one reading; this affects time, not results). No confidence interval is claimed.

So controlled stochastic inference **could** cut stalemates without retraining on this one checkpoint, at the price of some losses and of determinism. Whether it helps a future checkpoint is unmeasured.

## 4. Recommended order (proposal)

1. **F (M3 logging) first**, orchestrator-approvable: log greedy and sampled outcomes per opponent and per pair group each update. Without it the next run repeats the ML-D1 blind spot and the stall cannot be diagnosed.
2. When a scroll-line checkpoint exists, run this task's measurement (the scratch design is in the report) on its **dev** scenarios: greedy against A, per scenario, with at least the 16 pairs and several seeds, and decide from that. Do not choose T from the run-1 numbers.
3. D or E only with Saad's explicit approval of a run, as part of the post-M3 plan. Neither is justified by present evidence alone: the cause by which reward would help (section 3.2 of the report) is a hypothesis.
4. G only through CQ-1 and with its own proposal. Traps stay out (#191).
5. Do not ship A as a default: it changes the determinism the project relies on (AGENTS.md), it added losses in every measured condition, and the benefit shown is specific to an obsolete line.

## 5. Approvals needed

Saad: any change to the deployed policy (A to C), reward or training (D, E), the observation or macro contract (G). Orchestrator: F. This proposal is not an approval request for a run.
