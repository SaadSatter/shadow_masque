---
handoff_id: HO-TR-1A-ml-agent
task_id: TR-1A
date: 2026-12-03 ET
from: ml-agent
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/TR-1A.md@5c7613e902b8c4ac3b56f270739f43660ebc3067; RUN-scroll-run-2-record.md@5c7613e; READINESS-TR-1.md; decisions #204-#206
source_branch: ml/TR-1A
source_commit: 2cae5b33dff8e547f14b3fa8e7b0131e97da27ae
reviewed_commit: n/a
verdict: n/a
scope: scroll-run-2 analysis and training report (#206 section 5); read-only on artifacts; no training, no H7, no sampled inference
next_action: QA verifies artifact hashes and the numbers below against log.jsonl, then Evaluation Specialist reviews methodology and wording
student_decision_required: no
---

# TR-1A: scroll-run-2 training report (ml-agent)

Status: done

This report states measurements and the conditions they were taken under. It does not claim that the new weights are better or worse than the shipped policy (see section 3). "Demonstrated" means read from the logs or re-run here; "hypothesis" means an explanation that was not tested.

## 0. Provenance and integrity

- Artifacts (read-only, outside git) at `/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-run-03ead03/tools/rl/logs/`. SHA-256 recomputed this session with `shasum -a 256`; all five equal the run record:

| file | SHA-256 |
| --- | --- |
| scroll-run-2/config.json | 3fd486698bcc733b094ad056f6187a7da96ac9aad334bf01164c784ed3ee2800 |
| scroll-run-2/log.jsonl | e9962095a5939879f56145efeaccc765084201a6904204ac4eace30d0662429b |
| scroll-run-2/summary.json | 059157b08287c2cc51c584e227decb2485fc7cbe8ebd8c83ccd029390288b692 |
| scroll-run-2/weights.json | a6fac3c8596ffc8031bcb8a313953685cbcd9d5bba3fe4b438e8f2ee4b89eb45 |
| scroll-run-2.stdout.log | 512c86cbcdcc0fdcdef36e04a7f196506ced775a4977ff05a4a830efc72c63a5 |

- Nothing under that folder was modified, moved or committed. Analysis opened it read-only; the evaluation script loads `weights.json` and checks its SHA-256 before use.
- Branch `ml/TR-1A` from `origin/experiment/scroll` 03ead03f4a9d267d2037b72a09c7d9b6f2982d4a (the frozen run commit; `summary.json` records the same commit).
- Weights of this run: **a6fac3c8596ffc8031bcb8a313953685cbcd9d5bba3fe4b438e8f2ee4b89eb45** (last weights, no checkpoint chosen by score). Shipped `agents/rl/weights/ppo-run-1.json` SHA-256 80e4a110...ba4c, untouched.
- Scripts: `docs/final/orchestration/reports/tr1a/` (`analyze_log.py`, `extra_stats.py`, `dev_compare.py`; derived data `analysis_scroll-run-2.json`, `dev_compare_results.json`). No chart was produced; the tables below are the series (charts would live outside git per EVIDENCE_STORAGE.md).

## 1. Run, completion verdict and integrity (#206 s5 items: runtime/updates/decisions; verdict)

| Item | Value |
| --- | --- |
| Start / end | 2026-12-03T23:01:38Z / 2026-12-04T00:27:18Z, exit 0 (run record) |
| Trainer wall seconds | 5,133.9 (cap input 5,100 s; log `elapsed_s` of update 324 = 5,101.0; stopped `time_cap`); course limit 5,400 s not reached |
| Updates / episodes / decisions | 324 / 5,184 / 342,733 (`steps`, macro decisions) |
| Mean seconds per update | 15.7 overall (run 1: 3.06). See the stall finding below |
| Policy errors, fallbacks | 0 and 0 (summed over all 324 rows, plus `eval_policy_errors` 0) |

`uv run --frozen --extra train python -m tools.rl.completion <run>` (re-run here): `successful: true`, `integrity_ok: true` (stopped_without_error, no_policy_errors, weights_exported, final_check_passed, log_finite all true), `floor_met: true` (updates_ok, steps_ok, learning_signal true), first-20 window 0.2652, last-20 window 0.9108. Matches the orchestrator's record.

Final in-trainer check (`summary.json`, training starts, greedy, baseline-4, pure-Python path): 128 games, 120 W / 8 D / 0 L. This is a smoke check on training starts; per the readiness package it is not comparable with run 1's 120/128.

**Throughput finding (demonstrated).** 13 updates took more than 40 s each (updates 32, 44, 57, 70, 84, 95, 125, 192, 250, 260, 261, 267, 273: 604.6, 402.7, 95.8, 79.4, 99.5, 759.9, 384.3, 182.5, 246.1, 44.2, 42.3, 71.9, 47.7 s), 3,061 s in total, about 60 % of the run's 5,101 s. The other 311 updates average about 6.6 s. The decision count of those slow updates was normal (e.g. update 95: 914 decisions in 759.9 s; update 32: 1,140 in 604.6 s), so the time was not spent on game work. Cause: not identifiable from the artifacts (hypothesis: stalls outside the training loop, such as machine contention or worker start-up; unverified). Effect: 324 updates against the ~4,600 of the 1.0 s planning figure; at the 6.6 s normal rate the same time would have allowed roughly 770 updates. Decisions per update rose from 849 (first 20) to 1,605 (last 20) because games got longer (see section 7).

## 2. Opponent distribution, requested vs actual (#204)

Requested (`config.json`): baseline-4 25 %, baseline-disguise 15 %, baseline-weapon 10 %, snapshot 50 %; snapshot weight not redistributed while the pool is empty.

| Opponent | Requested | Drawn (`opponent_sampled`), 5,184 games | Played (`opponent_mix`), 5,184 games |
| --- | --- | --- | --- |
| baseline-4 | 25 % | 1,301 (25.1 %) | 1,348 (26.0 %) |
| baseline-disguise | 15 % | 766 (14.8 %) | 766 (14.8 %) |
| baseline-weapon | 10 % | 466 (9.0 %) | 466 (9.0 %) |
| snapshot | 50 % | 2,651 (51.1 %) | 2,604 (50.2 %) |

- **Substitutions:** 47 snapshot draws were played by baseline-4, all in updates 1 to 5 (pool empty). In those 80 games the played mix was baseline-4 64 (80 %), disguise 7, weapon 9, snapshot 0.
- **First usable snapshot:** update 6 (pool size 0 for updates 1-5; first snapshot written after update 5, `snapshot_every` 5). From update 6 to 324 the played mix equals the draw: baseline-4 25.2 %, disguise 14.9 %, weapon 9.0 %, snapshot 51.0 % (2,604 of 5,104 games). Pool size reached its cap of 6 (`snapshot_pool` 6) and stayed there.
- Fidelity: draws match the request within sampling noise; the played mix deviates only through the five substituted updates.

## 3. Comparison with the shipped run-1 policy under matched E1 development conditions (#206 s5)

Conditions: greedy argmax, pure-Python inference path, opponent baseline-4 (`make_baseline`), both seats, no H7, no held-out file, no V7 selection (no choice was made on these numbers), engine and encoder at 03ead03. One game per condition: deterministic, repeats would be duplicates (E1 D1; the table shows 0 duplicate executions and 0 nondeterministic conditions). Reporting through `evaluation/e1_reporting.py` (`start_level_summary`, `stalemate_table`, `execution_kinds`). Script: `tr1a/dev_compare.py`. Measured evaluation time: **39.7 s** wall for all 160 games (limit 10 minutes).

| Set | Weights | W / D / L | stalemate (draw:time_up) | starts net+ / net- / neutral | start-level exact "not net negative" 95 % (labelled) | policy errors |
| --- | --- | --- | --- | --- | --- | --- |
| Training/tuning starts, 64 distinct combos (32 starts x 2 seats) | run-1 shipped | 50 / 2 / 12 | 2 (3.1 %) | 25 / 6 / 1 | 26/32, [0.636, 0.928] | 0 |
| same | scroll-run-2 | 60 / 4 / 0 | 4 (6.3 %) | 30 / 0 / 2 | 32/32, [0.891, 1.000] | 0 |
| V7 validation duels (tuning split), 8 starts x 2 seats | run-1 shipped | 12 / 0 / 4 | 0 | 5 / 1 / 2 | 7/8, [0.473, 0.997] | 0 |
| same | scroll-run-2 | 13 / 2 / 1 | 2 (12.5 %) | 7 / 0 / 1 | 8/8, [0.631, 1.000] | 0 |

Per-condition differences (run-1 to run-2): training starts, 18 of 64 conditions differ (12 loss to win, 2 draw to win, 4 win to draw); V7, 7 of 16 differ (4 loss to win, 2 win to draw, 1 win to loss: V7-6 seat B). Rows are in `dev_compare_results.json`.

Caveats that limit what this table says:

1. **The run-1 weights are marked `INVALID_FOR_ENCODER` on this line** (`agents/rl/policy.py`: trained on the older one-room encoder; the same 251 features mean something else on the scrolling line; loading warns). So the run-1 column is the shipped weights executed through the new encoder, which is not how run 1 was ever measured or shipped. It is not a measurement of the shipped game's strength. The run-1 results in its own code (120/128) are not reproduced here and are not comparable.
2. The training-start set is in-distribution for run 2 (it trained on exactly these 16 pairs, with the 50 % self-play and specialist mix); only V7 is a start set it did not train on, and it has 8 starts (wide intervals).
3. Mirror conditions (seat A and B of the same start) gave the same result in every training-start pair, so 32 starts, not 64 games, are the effective units; the E1 start-level counts above already use that.
4. Draws are stalemates (`draw:time_up`, 3,600 frames); scoring is win/draw/loss, not weighted here.

I make no claim of superiority over the shipped model. The measured fact is the table. Whether the shipped game should change is a separate decision (#206).

## 4. Stalemate share at the first and last broad check (#206)

Broad check = greedy vs baseline-4, 64 distinct combos (16 pairs x 4), dev seed 901,000, every 25 updates (12 checks, updates 25..300; none at 324).

| Check | W / D / L | stalemates | share | no sight before time-up | time-up after sight | aborts |
| --- | --- | --- | --- | --- | --- | --- |
| First (update 25) | 42 / 6 / 16 | 6 | 9.4 % | 6 | 0 | 0 |
| Last (update 300) | 58 / 6 / 0 | 6 | 9.4 % | 4 | 2 | 0 |
| Peak (updates 200, 225, 250) | 50-52 / 12 / 0-2 | 12 | 18.8 % | 6 | 6 | 0 |

The share is 9.4 % at both ends and 18.8 % in the middle; the mid-run excursion is demonstrated, a reason for it is not (see section 8). The per-update greedy 8-game check did not log stalemates beyond draws (section 5).

## 5. Training-time vs greedy performance; per-opponent results; learning curves

Training games are stochastic (sampled actions) against the mix; the per-update eval and the broad check are greedy against baseline-4. They are different conditions and are not interchangeable.

Per-window series (25 updates each; `analysis_scroll-run-2.json` `series`). `train win` is the unweighted mean of the per-update `train_win_rate_vs_baseline` (stochastic, baseline-4 games only; the criterion's quantity); `greedy-8` is the per-update fixed 8-game greedy check vs baseline-4 on the tuning combos (wins/total).

| Updates | train win vs baseline-4 (stoch.) | greedy-8 W/D/L (of 200) | entropy | train games: loss / time_up / win (all opponents) |
| --- | --- | --- | --- | --- |
| 1-25 | 0.302 | 62 / 0 / 138 | 1.40 | 250 / 31 / 119 |
| 26-50 | 0.687 | 110 / 0 / 90 | 1.10 | 113 / 12 / 275 |
| 51-75 | 0.664 | 100 / 2 / 98 | 0.92 | 111 / 5 / 284 |
| 76-100 | 0.636 | 82 / 2 / 116 | 1.01 | 114 / 21 / 265 |
| 101-125 | 0.834 | 178 / 2 / 20 | 0.96 | 88 / 55 / 257 |
| 126-150 | 0.819 | 172 / 0 / 28 | 0.83 | 85 / 64 / 251 |
| 151-175 | 0.941 | 194 / 4 / 2 | 0.78 | 69 / 93 / 238 |
| 176-200 | 0.890 | 200 / 0 / 0 | 0.60 | 55 / 139 / 206 |
| 201-225 | 0.933 | 192 / 8 / 0 | 0.52 | 55 / 110 / 235 |
| 226-250 | 0.969 | 178 / 22 / 0 | 0.41 | 42 / 117 / 241 |
| 251-275 | 0.947 | 198 / 2 / 0 | 0.37 | 74 / 104 / 222 |
| 276-300 | 0.934 | 200 / 0 / 0 | 0.34 | 38 / 129 / 233 |
| 301-324 | 0.917 | 188 / 4 / 0 | 0.33 | 35 / 176 / 173 |

Training-time vs greedy at the end: stochastic win rate vs baseline-4 over updates 301-324 is 0.917; greedy-8 over the same updates is 188/192 W (0.979), broad check at update 300 is 58/64 (0.906), the in-trainer final check 120/128 (0.9375), and my deterministic 64-combo run (section 3) 60/64 (0.9375). These use different seeds, combo sets and sample sizes (8, 64, 128, 64 games); the differences between them are not interpreted.

**Learning criterion and its limit.** First-20 vs last-20 mean `train_win_rate_vs_baseline`: 0.2652 vs 0.9108. The changing mix limits this comparison: in the first 20 updates 133 of 320 games (41.6 %) were against baseline-4 (80 % in updates 1-5), in the last 20 only 66 of 320 (20.6 %); the baseline-4 rate is also estimated from far fewer games in the later window. Pooled baseline-4-only rate: 28/133 = 0.211 (updates 1-20), 29/85 = 0.341 (updates 6-25, after substitution ended), 60/66 = 0.909 (updates 305-324). The pooled baseline-4-only rates compare like opponents, but the learner also trained against changing snapshots, so the improvement is not attributed to any single cause. The criterion is a floor, not a performance claim.

**Fixed-opponent greedy series (diagnostic, not a criterion).** Greedy vs baseline-4 on 64 distinct combos, same seed, every 25 updates:

| Update | 25 | 50 | 75 | 100 | 125 | 150 | 175 | 200 | 225 | 250 | 275 | 300 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Wins | 42 | 48 | 46 | 50 | 52 | 58 | 56 | 50 | 52 | 52 | 58 | 58 |
| Draws | 6 | 8 | 4 | 10 | 6 | 6 | 8 | 12 | 12 | 12 | 6 | 6 |
| Losses | 16 | 8 | 14 | 4 | 6 | 0 | 0 | 2 | 0 | 0 | 0 | 0 |

Losses against baseline-4 fall from 16 to 0 (none from update 225 on; two at update 200); wins rise from 42 to 58 with a dip around updates 175-250 that is converted to draws, not losses. One seed, deterministic, 12 points: a diagnostic series only.

**Per-opponent W/D/L, training-time stochastic play, learner's result (whole run; ≥ 10-update windows are in the next table).**

| Opponent | games | W | D (time-up) | L | aborts |
| --- | --- | --- | --- | --- | --- |
| baseline-4 | 1,348 | 1,047 | 46 | 255 | 0 |
| baseline-disguise | 766 | 631 | 18 | 117 | 0 |
| baseline-weapon | 466 | 372 | 16 | 78 | 0 |
| snapshot (self-play) | 2,604 | 949 | 976 | 679 | 0 |

Windows (25 updates; counts n = W/D/L):

| Updates | baseline-4 | disguise | weapon | snapshot |
| --- | --- | --- | --- | --- |
| 1-25 | 149 = 35/4/110 | 57 = 20/2/35 | 36 = 8/4/24 | 158 = 56/21/81 |
| 26-50 | 95 = 65/4/26 | 53 = 37/1/15 | 31 = 23/0/8 | 221 = 150/7/64 |
| 51-75 | 101 = 68/2/31 | 56 = 37/0/19 | 31 = 19/0/12 | 212 = 160/3/49 |
| 76-100 | 103 = 66/3/34 | 66 = 50/0/16 | 41 = 29/1/11 | 190 = 120/17/53 |
| 101-125 | 118 = 96/6/16 | 58 = 44/3/11 | 38 = 29/2/7 | 186 = 88/44/54 |
| 126-150 | 91 = 75/5/11 | 54 = 46/2/6 | 44 = 42/0/2 | 211 = 88/57/66 |
| 151-175 | 88 = 82/0/6 | 76 = 73/2/1 | 36 = 31/3/2 | 200 = 52/88/60 |
| 176-200 | 100 = 89/6/5 | 58 = 53/1/4 | 41 = 36/0/5 | 201 = 28/132/41 |
| 201-225 | 103 = 97/2/4 | 74 = 69/2/3 | 41 = 40/0/1 | 182 = 29/106/47 |
| 226-250 | 112 = 106/3/3 | 58 = 56/0/2 | 38 = 35/1/2 | 192 = 44/113/35 |
| 251-275 | 97 = 92/0/5 | 49 = 47/1/1 | 25 = 23/1/1 | 229 = 60/102/67 |
| 276-300 | 107 = 99/5/3 | 60 = 57/2/1 | 33 = 32/0/1 | 200 = 45/122/33 |
| 301-324 | 84 = 77/6/1 | 47 = 42/2/3 | 31 = 25/4/2 | 222 = 29/164/29 |

In self-play the "W" and "L" are the learner seat's result against its own snapshot, so a win rate near the mean of W and L is expected by symmetry; the draws are the signal there. Per-update opponent counts are small (16 games), which is why windows of ≥ 10 updates (here 24-25) are used.

## 6. Termination and stalemate breakdown (#206)

All 5,184 training games ended as one of: win 2,999, loss 1,129, time_up 1,056 (20.4 %); 0 aborts. Time-up by opponent: baseline-4 46 of 1,348 (3.4 %), disguise 18 of 766 (2.3 %), weapon 16 of 466 (3.4 %), snapshot 976 of 2,604 (37.5 %); the snapshot share of time-ups is 92 % (976 of 1,056). Snapshot time-up share per window: 13 % (updates 1-25), 3 % (26-50), 1 % (51-75), 9 % (76-100), 24 %, 27 %, 44 %, 66 %, 58 %, 59 %, 45 %, 61 %, 74 % (301-324).

Of the snapshot time-ups, rivals had not seen each other before time-up in 232 and had seen each other before time-up in 744 (`no_rival_sight_time_up` vs `time_up_after_sight`); against baseline-4 the split is 25 and 21. Greedy broad check (section 4): all 12 checks, 0 aborts, 0 fallbacks, 0 policy errors; draw count per check 4 to 12, always `time_up`.

## 7. Observed loops and weaknesses (demonstrated vs hypothesis)

**Demonstrated (from logs, with the numbers above):**

- **Self-play games increasingly end as stalemates** (13 % to 74 % of snapshot games per window; section 6), with mean game length in updates 225-324 of 3,062 frames vs 1,043 against baseline-4 and first rival sight at frame 1,197 vs 347. Same-position runs: last 100 updates, 166 decisions in snapshot games vs 70 against baseline-4; longest same-macro run 30 vs 13.
- **Macro mix narrowed** (stochastic training, all opponents): BLEND 28 % to 64 %, CLIMB 23 % to 1.2 %, SEARCH 19 % to 5 %, STRIKE 6.5 % to 18 %, WAIT 18.7 % to 8.6 % (first 20 vs last 20 updates). In snapshot games of the last 100 updates BLEND is 54 %; against baseline-4 BLEND 37 %, STRIKE 42 %. Policy entropy fell from 1.40 to 0.33.
- **Recurrent greedy draws on two starts** against baseline-4: over 12 broad checks, pair 4 (ground-ground, (3,2,1,+1) vs (6,2,6,-1)) 22 draw games and pair 11 (ground-ledge, (6,2,6,-1) vs (1,1,5,+1)) 20 of the 96 greedy draw games over the 12 checks; these are the same two pairs that turn from wins (run-1 weights, section 3) to time-up draws in the deterministic dev run, in one start order each.
- **Early-training losses concentrated on pairs 1, 5, 0, 8, 14** (10, 10, 6, 4, 4 loss games summed over the 12 checks; 16 of the 64 combos lost at update 25); no greedy loss at updates 225 to 300 (the last, 2 games on pair 5, at update 200).
- **Throughput stalls** (section 1).
- No policy errors, fallbacks or aborts anywhere.

**Hypotheses (not tested here):**

- The rise in self-play draws is a stable mutual-avoidance pattern (both seats hide with BLEND and wait) that a draw reward of 0 does not penalise relative to the risk of a -1 loss. Consistent with the BLEND share and long unseen gaps, not proven; no ablation was run.
- The mid-run bump in greedy draws (updates 200-250) is related to the same shift; not tested.
- A policy that learns to beat baseline-4 and specialists quickly may be spending most of its later updates on a self-play distribution that gives little learning signal (74 % draws); this would explain the flat win rate vs baseline-4 after update 175. Not tested.
- The run-2 greedy wins on the dev starts are not evidence of general strength: the training starts are in-distribution and V7 has 8 starts.

Specialist divergence on the new checkpoint (the exploratory re-measure named in READINESS-TR-1 section 7) was not part of this task and was not done.

## 8. Recommended next ML opportunities (proposals; nothing implemented, nothing approved)

Each is an idea for the backlog with the evidence above; all methodology changes need a brief and Saad's approval.

1. **Self-play stalemate handling** (evidence: sections 6 and 7). Options: a small time-up (draw) penalty, a capped or decaying snapshot share, or pool diversification (older snapshots plus baselines). Methodology change (reward/opponent mix): Saad approval.
2. **Evaluate the new weights on more dev starts**: a larger dev set of starts (not H7) and the specialist opponents, with the E1 start-level reporting, to see whether pairs 4 and 11 draws are start-specific. Evaluation only; none needed beyond orchestrator approval.
3. **Stall diagnosis**: reproduce the 13 slow updates with a zero-update trainer call under worker timing, to see whether they are start-up or contention. No learning run is required (F6).
4. **A reporter script** for the #204 summary (opponent counts, windows): `tr1a/analyze_log.py` is a candidate; the #205 optional reporter was not built.
5. **Sampled vs greedy experiment**: unauthorised and not run (#206).
6. Anything that touches `RIG_TRAP` stays out (#191).

## Paths

- `docs/final/orchestration/reports/TR-1A-training-report.md` (this report)
- `docs/final/orchestration/reports/tr1a/analyze_log.py`, `extra_stats.py`, `dev_compare.py`, `analysis_scroll-run-2.json`, `dev_compare_results.json` (commit 2cae5b3)
- Read-only artifacts: `/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-run-03ead03/tools/rl/logs/`

## Acceptance criteria → evidence

| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | SHA-256 verified first, artifacts untouched | yes | section 0 |
| 2 | requested vs actual opponent distribution | yes | section 2 |
| 3 | comparison with shipped run 1, matched E1 dev conditions, no H7, no V7 selection | yes, with encoder caveat | section 3 |
| 4 | stalemate share, first and last broad check | yes | section 4 |
| 5 | runtime, updates, decisions; verdict; integrity | yes | section 1 |
| 6 | training-time vs greedy; per-opponent W/D/L with counts, windows ≥ 10 | yes | section 5 |
| 7 | substitution count, first usable snapshot | yes | section 2 |
| 8 | curves, fixed-opponent greedy series, mix limitation stated | yes | section 5 |
| 9 | stalemate and termination breakdown | yes | section 6 |
| 10 | loops/weaknesses, demonstrated vs hypothesis | yes | section 7 |
| 11 | weights SHA-256, artifact locations, next opportunities | yes | sections 0, 8 |
| 12 | dev games < 10 min, measured | yes | 39.7 s (section 3) |
| 13 | no training, H7, sampled inference, no change to shipped weights | yes | none run; `git diff origin/experiment/scroll -- agents tools` is empty |
| 14 | no superiority claim | yes | section 3 |

## Tests run

No test suite was run: the change is a report and three read-only scripts under `docs/`, with no code under `pop/`, `agents/`, `tools/` or `tests/` touched. The completion check `python -m tools.rl.completion` and `dev_compare.py` were run as described. The full suite was not run.

## Findings

No blockers. Items for review:

- [major, interpretation] The run-1 comparison uses weights marked invalid for this encoder; it is not a measurement of the shipped game (section 3, caveat 1).
- [minor] The first-vs-last-20 criterion is confounded by the changing opponent mix (section 5); the criterion passes as defined.
- [minor] 13 stalled updates used about 60 % of the wall budget; cause unknown (section 1).
- [minor, wording] The diff counts were taken from the two rows lists in `dev_compare_results.json` (training starts 12 + 2 + 4 = 18; V7 4 + 2 + 1 = 7).

## Known limitations

- Dev evaluation uses one deterministic game per condition; no confidence is claimed beyond the labelled exact intervals.
- Per-update windows pool episodes; per-update rates are from 16 games.
- Charts were not produced.
- Specialist-opponent evaluation of run 2 and run 1 was not run (brief matched conditions: baseline-4).

## Unresolved findings

None opened by this task.

## Requested next action

QA: recompute the section 1, 2, 4 and 6 numbers from `log.jsonl` with `tr1a/analyze_log.py` (python3 -I, standard library), re-run `tr1a/dev_compare.py` (about 40 s) and compare with `dev_compare_results.json`. Then the Evaluation Specialist reviews section 3 wording and the demonstrated/hypothesis split. Commit to read: this report at the commit that contains it on `ml/TR-1A`.

## Student decision required

None. Whether to replace the shipped policy, and any change to rewards or the opponent mix (section 8), are for Saad and are not answered here.
