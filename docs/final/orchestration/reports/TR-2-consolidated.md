# TR-2 consolidated report: scroll-run-3 (ML Agent, #212 item 7)

Author: ml-agent (claude-sonnet-5-5), 2026-12-05. Branch `ml/TR-2-R` from `ml/TR-2-I` d046f33. Sources are read-only: run `sm-run-88e9978/tools/rl/logs/scroll-run-3` (+ `.stdout.log`, `.driver.log`), comparison `sm-xp-runs/TR2-cmp` (`report.json`, rows), `RUN-scroll-run-3-record.md` and decision #212 at origin/main 32c67e6, `TR-1-CONSOLIDATED-REPORT.md` for TR-1 numbers. No training, no H7, no held-out file, no weights written, no threshold changed.

> **Read first (#213 claim and disclosure).** The only claim this report makes is: "the TR-2 training configuration produced a substantially improved candidate in this single-seed experiment". **The TR-2 run completed 3,018 updates against 324 for TR-1 (9.3 times as many; 6.1 times the macro decisions), so every comparison with TR-1 is confounded with about nine times more training.** Only a matched-budget control run could separate the mix from the budget, and that run was not authorised.
>
> **PASS wording (Gate 2).** PASS on the pre-registered pooled point estimates. Descriptive start-clustered intervals (starts resampled, 10,000 draws) are weaker: the TR-2 learner-initiated share of sighted baseline-4 games has a clustered lower bound of 36.3% (QA 36.5%), below the 38.5% threshold, although the improvement over TR-1 stays positive (+9.3 to +28.2 points on the conditional share; +11.1 to +31.4 on all games); the sampled combat upper bounds are 0.144 to 0.148 hearts (limit 0.15) and 4.6 to 4.7 points (limit 5), just inside the limits. Criterion 1 and D2 use probes (WAIT-only, baseline-4) that TR-2 partly trained against (the lurker), so the discovery gain is partly in-distribution by design. PASS does not authorise deployment, replacing the shipped policy, or running H7.

## 0. Wording and scope

Every improvement below is **associated with the TR-2 opponent distribution in a single training run**. There is no causal claim. Confounds (all three apply to every comparison here):

1. **One training seed** (0) per arm. Nothing here estimates seed-to-seed variation.
2. **Self-play fell from 50% to 30%** of the mix, because the lurker took 20 points. The lurker effect and the self-play effect cannot be separated by this run.
3. **Training budget is not matched.** TR-2 completed **3,018 updates / 48,288 episodes / 2,082,275 macro decisions**; TR-1 completed **324 / 5,184 / 342,733** (9.3x the updates, 6.1x the decisions). Both runs stopped on the same 5,100 s cap; TR-2 ran at about 1.7 s per update, TR-1 at 15.7 s (TR-1 had 13 stalled updates of more than 40 s each). TR-2 beating TR-1 is therefore confounded with 9 times more training.
4. Also: replay logging (ML-SD1-6) was on in TR-2 and off in TR-1 (claimed to touch no RNG, reward or draw; the TR-2 run's own replays reproduce, section 10). The evaluation conditions are development starts (40 starts: 32 training, 8 V7); V7 had been seen by the analysis. H7 was not touched. Thresholds were set from TR-1 before any TR-2 row existed and were not changed.

This report does not claim the policy is better, ready or approved for deployment. `MARGINAL`/`PASS` are the #212 labels for the six pre-registered criteria only.

## 1. Artifact verification (done first)

Re-hashed on 2026-12-05 before and after all analysis; all equal the run record's values and did not change (replays and probes read only).

| File | SHA-256 |
| --- | --- |
| weights.json | `254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab` |
| config.json | `da228b33319d18559b8e1ae402c361f322d053d5afb8796aaa7a76cae6fec2bd` |
| games.jsonl | `058e43f63a8ab1a2e6bf4d2fb500f72a62259c3f16c336f93151e710109b53ae` |
| log.jsonl | `47be3f9436b77354582e625dd70ceb2bbf23ca4cc0f43cd7406b104c485c51ab` |
| provenance.json | `e89c82ee28033d0d0cd93f384d1d5e33b67fcebcc84933e141c20b63ec82d261` |
| snapshots.jsonl | `33fa7452fc0d25b078f2eb6438d4f9c1320eb06427b5b072ad8f568ebd8321ed` |
| summary.json | `03252b81280f69b5f07e21b9b5484c2558868780e62c53fe4efdef24f07fed32` |
| scroll-run-3.stdout.log | `65a8e5bf31b7df63054862d95022b7185d27d850fc7561bb7e4bdebaea688da3` |
| TR2-cmp/report.json | `d37835b8b0da14ded5d788cdadd45e8e8b8647d1bf15da857dd25a8e957e0475` |

`snapshots/` has 3,018 files. Run commit `88e997892c84c115f67f1aa3f7e8a492e594d3c9` (`provenance.json`, `summary.json`). I recomputed every criterion below from the raw rows with my own code (`cmp_an.py`); each number equals the tool's `report.json`.

## 2. Runtime, updates, macro decisions

| Item | TR-2 (scroll-run-3) | TR-1 (scroll-run-2) |
| --- | --- | --- |
| Authorisation | #212, one run, seed 0, 2 workers, cap 5,100 s | #206 |
| Start / end | 2026-12-05 04:53:49Z / 06:19:04Z | 2026-12-03 23:01:38Z / 2026-12-04 00:27:18Z |
| Trainer wall / stop | 5,107.9 s, `time_cap`; driver 5,115 s, exit 0; course limit 5,400 s not reached; no retry | 5,133.9 s, `time_cap` |
| Updates / episodes / macro decisions | **3,018 / 48,288 / 2,082,275** | 324 / 5,184 / 342,733 |
| Mean decisions per update | 690 | 1,058 |
| Seconds per update | 1.69 (one update above 10 s, max 11.2 s) | 15.7 |
| Policy errors / fallbacks / aborts | 0 / 0 / 0 | 0 / 0 / 0 |

Matched comparison (separate from training): 4,896 rows, 288 s, no policy error, fallback or abort in either checkpoint's 2,448 rows.

## 3. Completion and integrity verdicts

Re-run read-only: `python -m tools.rl.completion tools/rl/logs/scroll-run-3` gives `successful: true`; integrity: stopped_without_error, no_policy_errors, weights_exported, final_check_passed, log_finite all true; `integrity_ok` true; floor met (3,018 >= 100 updates, 2,082,275 >= 50,000 decisions); learning signal true (first-20 window win rate vs baseline-4 0.146, last-20 0.987). `final_check_vs_baseline_tuning_pure_python` 128/0/0. `checkpoint_chosen_by_score` false: **the last weights are the candidate**.

Limit of the first-vs-last comparison (as in TR-1): the opponent mix changes during the run (the first 20 updates drew baseline-4 114 times of 320 games; the last 20, 85 of 320; snapshot games were few early). It is a floor, not a performance claim.

## 4. Actual opponent distribution (log.jsonl, `opponent_mix` = played; `opponent_sampled` = drawn)

| Opponent | Requested | Drawn | Played |
| --- | --- | --- | --- |
| baseline-4 | 25% | 12,099 (25.1%) | 12,125 (25.1%) |
| baseline-disguise | 15% | 7,257 (15.0%) | 7,257 (15.0%) |
| baseline-weapon | 10% | 4,678 (9.7%) | 4,678 (9.7%) |
| baseline-lurk | 20% | 9,752 (20.2%) | 9,752 (20.2%) |
| snapshot (self-play) | 30% | 14,502 (30.0%) | 14,476 (30.0%) |

Total 48,288. **26 snapshot draws were played by baseline-4** (updates 1 to 5, empty pool, logged as `opponent_substituted`; first usable snapshot at update 6). TR-1: 47.

## 5. Learning curves (stochastic training play, 250-update windows)

"b4 win" = win rate against baseline-4 only (the completion quantity). "All W/D/L" is all training games in the window (4,000 per window). Snapshot draw share is the self-play time-up share. Entropy is the policy entropy.

| Updates | b4 win | all W / D / L | entropy | self-play draw share |
| --- | --- | --- | --- | --- |
| 1-250 | 0.742 | 2705 / 268 / 1027 | 0.85 | 0.153 |
| 251-500 | 0.951 | 3021 / 456 / 523 | 0.56 | 0.333 |
| 501-750 | 0.952 | 2929 / 595 / 476 | 0.54 | 0.409 |
| 751-1000 | 0.960 | 3085 / 410 / 505 | 0.42 | 0.325 |
| 1001-1250 | 0.960 | 2988 / 503 / 509 | 0.36 | 0.365 |
| 1251-1500 | 0.970 | 3044 / 496 / 460 | 0.30 | 0.389 |
| 1501-1750 | 0.966 | 3059 / 513 / 428 | 0.29 | 0.399 |
| 1751-2000 | 0.975 | 3132 / 434 / 434 | 0.24 | 0.364 |
| 2001-2250 | 0.981 | 3094 / 522 / 384 | 0.21 | 0.428 |
| 2251-2500 | 0.978 | 2998 / 563 / 439 | 0.22 | 0.415 |
| 2501-2750 | 0.978 | 3009 / 577 / 414 | 0.21 | 0.435 |
| 2751-3000 | 0.977 | 2971 / 633 / 396 | 0.17 | 0.495 |
| 3001-3018 (18 updates) | 1.000 | 227 / 48 / 13 (288) | 0.15 | 0.610 |

Macro mix first to last window: STRIKE 0.30 to 0.52, WAIT 0.16 to 0.02, BLEND 0.13 to 0.09, SEARCH about 0.18 to 0.20, FOLLOW 0.04 to 0.09, CLIMB 0.18 to 0.07. `RIG_TRAP` share is 0 in all 3,018 updates (it stays masked, #191).

TR-1 comparison (from its report): policy entropy ended at 0.33 (TR-2 0.15); STRIKE ended at 0.18 (TR-2 0.52); BLEND ended at 0.64 (TR-2 0.09); WAIT ended at 0.09 (TR-2 0.02). The windows are not matched in length.

## 6. Broad greedy progression (diagnostic only; 64 combinations vs baseline-4, every 25 updates, 1 seed)

120 checks. First check (update 25): 36/8/20. Selected: 100: 46/4/14; 200: 56/6/2; 300: 58/6/0; 500: 58/2/4; 1000: 60/4/0; 1500: 58/4/2; 2000: 62/2/0; 2500: 62/0/2; 3000: 64/0/0.

| Window of checks | checks | W | D | L |
| --- | --- | --- | --- | --- |
| 25-300 | 12 | 612 | 56 | 100 |
| 325-1000 | 28 | 1,662 | 98 | 32 |
| 1025-2000 | 40 | 2,432 | 68 | 60 |
| 2025-3000 | 40 | 2,482 | 56 | 22 |

Across all 120 checks: 7,188 W / 278 D / 214 L; 41 checks had zero draws; 21 were 64/0/0; the most draws in one check were 10 (update 550); the most losses 20 (update 25). Of the 278 greedy draws, 210 had no rival sighting and 68 were after a sighting. TR-1's checks ended at 58/6/0 (update 300). This is a diagnostic on training combinations; it supports nothing about generalisation.

## 7. Per-opponent W / D / L (stochastic training play, whole run)

| Opponent | Games | W | D (time-up) | L | Draw share |
| --- | --- | --- | --- | --- | --- |
| baseline-4 | 12,125 | 11,509 | 82 | 534 | 0.7% |
| baseline-disguise | 7,257 | 6,931 | 59 | 267 | 0.8% |
| baseline-weapon | 4,678 | 4,452 | 42 | 184 | 0.9% |
| baseline-lurk | 9,752 | 8,928 | 364 | 460 | 3.7% |
| snapshot (self-play) | 14,476 | 4,442 | 5,471 | 4,563 | 37.8% |
| All | 48,288 | 36,262 | 6,018 | 6,008 | 12.5% |

By third of the run (updates 1-1006, 1007-2012, 2013-3018), baseline-4 L/games: 354/4,035, 113/4,023, 67/4,067 (8.8%, 2.8%, 1.6%); self-play draws: 1,484/4,834, 1,821/4,800, 2,166/4,842 (30.7%, 37.9%, 44.7%). TR-1 (different length): baseline-4 1,047 W / 46 D / 255 L of 1,348; self-play 949 / 976 / 679 of 2,604 (37.5% draws). In self-play wins and losses balance by symmetry; the meaningful number is draws.

## 8. The six #212 criteria (matched TR-1 vs TR-2; same tool, harness, conditions, seeds; last weights; 40 starts)

Thresholds are exactly those in `evaluation/tr2_eval.py` at 88e9978 and proposal r2 section 6, approved in #212. I recomputed each from the rows.

| # | Criterion | Threshold | Measured | Verdict |
| --- | --- | --- | --- | --- |
| 1 | D1 WAIT-only discovery, testable starts improved | >= 27 of 36, >= 6 of 8 V7 | **33 of 36** (train 26 of 28, V7 7 of 8); 0 worsened | pass |
| 2 | D2 learner-initiated share of sighted sampled baseline-4 games | >= 38.5% and Wilson lower > TR-1 upper | **48.3%** (764 of 1,582; Wilson 45.8 to 50.8) vs TR-1 29.6% (427 of 1,442; 27.3 to 32.0) | pass |
| 3 | Draw reduction at problem starts (headroom starts: p04f, p11l, V7-1) | all 3 below half the control rate, incl. V7-1 | p04f 0.925 to 0.000; p11l 0.625 to 0.000; V7-1 0.225 to 0.000 (each 0 of 40; Wilson upper 0.088 < cut 0.1125 for V7-1) | pass |
| 4 | Greedy losses | train <= 1 of 64, V7 <= 2 of 16 | train **0**, V7 **1** (V7-4 seat A) | pass |
| 5 | Previously successful starts (35) | <= 2 starts with draw+loss up by >= 10 points | **1** failing start: p02f 2 to 9 of 40 (+17.5 points) | pass |
| 6 | Hearts and length on paired wins | hearts +<0.15, share>=2 +<5 pts, length <= 1.25x | sampled (n 1,433): hearts 0.529 to 0.537 (+0.008); share >=2 7.9% to 8.5% (+0.6 pts); length ratio 0.681. Greedy (n 72): 0.458 to 0.444; 4.2% to 5.6%; 0.688 | pass |

**Overall (#212 rule: PASS = all six pass): PASS on the pre-registered pooled point estimates**, on development starts, with the confounds in section 0. The descriptive start-clustered intervals are weaker (see the PASS wording at the top and the sensitivity paragraph below: the clustered lower bound of the TR-2 learner-initiated share is 36.3%, below 38.5%; combat upper bounds 0.144 to 0.148 hearts and 4.6 to 4.7 points, just inside the limits); the discovery probes are ones TR-2 partly trained against. It is the ML Agent's measurement, not an acceptance; QA and Gate 2 decide. The tool's six verdicts are all "pass", provisional per the run record; my independent recomputation agrees. This is not a deployment authorisation.

Sensitivity (not criteria): the thresholds are applied to pooled point estimates. With starts as the resampling unit (10,000 bootstrap draws over the 40 starts), the 95% interval of the sampled hearts difference is -0.126 to +0.148 (limit +0.15) and of the share>=2 difference -3.2 to +4.6 points (limit +5): the combat criterion passes on the point estimate and the start-clustered upper bounds sit close to the limits. Greedy (n 72, 40 starts): hearts -0.29 to +0.27, share -8.1 to +10.8 points; this test cannot discriminate.

## 9. Matched TR-1 vs TR-2 comparison (#212 item 3)

Same 80 conditions (64 training combinations + 16 V7 duels), greedy seed 10,000; sampled T = 1.0 at seeds 60,000 to 60,019. C3 determinism: TR-1 greedy-b4 reproduction 80 vs 80 and TR-2 greedy-b4 re-run 80 vs 80 gave identical state hashes (0 differing; I re-checked both).

### 9.1 Outcomes

| Block | TR-1 W/D/L | TR-2 W/D/L |
| --- | --- | --- |
| Greedy vs baseline-4 (80) | 73 / 6 / 1 | **79 / 0 / 1** |
| Greedy vs disguise+weapon (128) | 120 / 8 / 0 | **128 / 0 / 0** |
| Greedy vs WAIT-only (80) | 10 / 70 / 0 | 61 / 19 / 0 |
| Greedy vs lurker (80; diagnostic) | 2 / 78 / 0 | 68 / 10 / 2 |
| Sampled vs baseline-4 (1,600 = collateral 1,440 + problem 160) | 1,464 / 98 / 38 | 1,563 / 2 / 35 |
| Sampled collateral, 36 starts (1,440) | 1,381 / 24 / 35 | 1,407 / 2 / 31 |
| Sampled lurker (160; diagnostic) | 53 / 104 / 3 | 148 / 7 / 5 |

**Matched greedy stalemates (baseline-4):** TR-1 6 draws (p04f A and B, p11l A and B, V7-1 B, V7-5 A; none sighted the rival); TR-2 0. Specialists: TR-1 8 draws (p04f and p11l, both seats, both opponents), TR-2 0. All 8 greedy conditions at the four problem starts are wins for TR-2 (first-sight frames 312, 126, 120/210, 402/60). Greedy "problem starts convert" criterion in r2 section 6.3: 4 of 4 convert. TR-2's sampled draws vs baseline-4: 2 of 1,600, never sighted 0.

### 9.2 Problem starts, sampled, baseline-4 (V7-5 reported)

| Start | TR-1 W/D/L (rate) | TR-2 W/D/L (rate) | Disguise TR-1 / TR-2 | Weapon TR-1 / TR-2 |
| --- | --- | --- | --- | --- |
| p04f | 3/37/0 (0.925) | 40/0/0 (0.000) | 4/36/0 / 40/0/0 | 4/36/0 / 40/0/0 |
| p11l | 15/25/0 (0.625) | 40/0/0 (0.000) | 11/29/0 / 40/0/0 | 15/25/0 / 40/0/0 |
| V7-1 | 29/9/2 (0.225) | 39/0/1 (0.000) | 29/9/2 / 39/0/1 | 28/9/3 / 34/0/6 |
| **V7-5** | 36/3/1 (0.075) | 37/0/3 (0.000) | 36/3/1 / 37/0/3 | 36/3/1 / 37/0/3 |

V7-5 has no headroom (control 0.075 < 0.20), so it could not pass or fail the criterion; TR-2 had no draw there, with 3 losses against 1 (n 40 each; not a result). At V7-1 against baseline-weapon, losses rose from 3 to 6. Draws fell to zero but not every converted draw became a win: sampled losses against baseline-4 did not fall (38 to 35 of 1,600).

### 9.3 Discovery: absolute improvements beside the improved-start counts

WAIT-only probe (the seat never moves, so every sight is the learner's own), greedy, 80 conditions:

| | TR-1 | TR-2 |
| --- | --- | --- |
| Games with a rival sighting | **2 of 80** (2.5%; Wilson 0.7 to 8.7) | **63 of 80** (78.8%; 68.6 to 86.3) |
| Training starts / V7 starts | 0 of 64 / 2 of 16 | 52 of 64 / 11 of 16 |
| Starts by seats sighted (0 / 1 / 2) | 38 / 2 / 0 | 6 / 5 / 29 |
| Wins | 10 (2 with a sighting, 8 unaided) | 61 (53 with a sighting, 8 unaided) |
| Draws | 70 | 19 |

Absolute change: +76.3 percentage points of games with a sighting (improved-start counts: 33 of 36 testable starts, Wilson 78.2 to 97.1). The 8 unaided wins are the 4 untestable starts (p02f, p03f, p05l, p06l: the WAIT-only seat dies on its own in 46 to 86 frames), identical in both. Start-clustered: the mean change is +1.53 sighted seats per start (of 2), 95% bootstrap interval over the 40 starts +1.28 to +1.75; the start-level sighted rate is 0.025 (0 to 0.062) for TR-1 and 0.788 (0.675 to 0.900) for TR-2. Starts that still sighted nothing in TR-2: p02f, p03f (unaided), p04l, p05l (unaided), p06l (unaided), p11f. Median first sight frame on jointly sighted games: 216 (TR-1) vs 192 (TR-2), **n = 2 games**, not interpretable. TR-2's WAIT-only first sights have median 252 frames (n 63, quartiles 168 to 486).

### 9.4 Rival vs guard discovery

The stored rows record only the rival sight. I re-played the 160 greedy games per checkpoint (greedy-wait and greedy-b4; section 11 lists the probe) with one added read-only check: the first decision at which the seat's own observation holds a `guard` figure. All 320 games reproduced the stored state hash, first-sight frame and result. The sampled arm was not re-played, so this is greedy only.

| Block | Checkpoint | Rival seen | Guard seen | Both | Guard before rival | Rival before guard |
| --- | --- | --- | --- | --- | --- | --- |
| WAIT-only (80) | TR-1 | 2 | 14 | 1 | 1 | 0 |
| WAIT-only (80) | TR-2 | 63 | 62 | 51 | 37 | 12 (2 same decision) |
| baseline-4 greedy (80) | TR-1 | 68 | 54 | 54 | 48 | 6 |
| baseline-4 greedy (80) | TR-2 | 80 | 70 | 70 | 47 | 15 (8 same decision) |

Against the WAIT-only seat TR-1 saw a guard in 14 games and the rival in 2: where it moved at all, it met guards far more often than the rival. TR-2 saw a guard in 62 games and the rival in 63; in 12 WAIT-only games it saw the rival without ever seeing a guard, and in 37 it saw a guard first. Against baseline-4 (the rival comes to the learner) TR-2 saw the rival in all 80 games and TR-1 in 68. A guard sight is not a goal and a guard sight is not independent of how far the seat travels; this is reported as the contrast #212 asked for, not as a mechanism.

### 9.5 First contact: conditional on meetings, and over all games (sampled baseline-4, 1,600 games per checkpoint = 40 starts x 2 seats x 20 replicates)

| | TR-1 | TR-2 |
| --- | --- | --- |
| Sighted (a "meeting") | 1,442 (90.1%) | 1,582 (98.9%) |
| Never sighted | 158 | 18 |
| Learner / opponent / tie among sighted | 427 / 967 / 48 | 764 / 759 / 59 |
| **Learner-initiated, conditional on a meeting** | **29.6%** (Wilson 27.3 to 32.0) | **48.3%** (45.8 to 50.8) |
| **Learner-initiated, over all 1,600 games** | **26.7%** (24.6 to 28.9) | **47.8%** (45.3 to 50.2) |
| Greedy baseline-4 (80), conditional | 8 of 68 (11.8%) | 43 of 80 (53.8%) |

Start-clustered (the 40 starts are the resampling unit; the 20 replicates per start are not independent starts, and replicates repeat the same game when the policy is nearly deterministic, section 12): conditional share TR-1 20.8 to 38.7%, TR-2 36.3 to 59.8%, **difference +9.3 to +28.2 points**; over all games, difference +11.1 to +31.4 points; sighted fraction difference +2.4 to +16.8 points. Per start (sighted games only), TR-2's share is higher than TR-1's at 25 starts and lower at 5 (10 equal or undefined); 22 starts reach 38.5% (TR-1: 17). Training starts 32.1% to 50.0%; V7 starts 20.1% to 41.6%. The Wilson intervals on the pooled 1,600 games treat the games as independent and are narrower than the start-clustered intervals; the clustered lower bound of the difference is positive, so the direction holds, but the 38.5% criterion is a pooled point estimate and TR-2's clustered lower bound (36.3%) is below it.

Never-sighted games: TR-1 90 wins and 68 draws; TR-2 18 wins. Sighted games, TR-1 1,374 W / 30 D / 38 L; TR-2 1,545 W / 2 D / 35 L.

### 9.6 Combat and length on common wins

Common-win n (the same game id won by both): **72** greedy (TR-1 won 73, TR-2 79) and **1,433** sampled (TR-1 1,464, TR-2 1,563). Greedy: mean hearts lost 0.458 vs 0.444, share losing >= 2 hearts 4.2% (Wilson 1.4 to 11.6) vs 5.6% (2.2 to 13.4), mean win length 978 vs 673 frames (median 658 vs 363). Sampled: 0.529 vs 0.537 hearts; 7.9% (6.6 to 9.4) vs 8.5% (7.2 to 10.1); 881 vs 600 frames (median 501 vs 339); length ratio 0.68. Wins are conditional on winning; the sets differ (TR-2 wins more games), so the common wins are those both won.

### 9.7 Previously successful starts

35 starts (TR-1 greedy wins both seats; all in the 36 collateral starts). Sampled collateral draw+loss: TR-1 59 of 1,440 (4.1%), TR-2 33 of 1,440 (2.3%). The one failing start is **p02f**: TR-1 2 of 40, TR-2 9 of 40 (22.5%). All 9 TR-2 non-wins are losses, and all 9 are the same game (identical 224-frame trajectory, first sight at frame 198, 26 frames of contact, 2 hearts each): see sections 11 and 12.

## 10. Self-play timeout progression, before and after rival sighting (training, whole run)

"Before sighting" = a time-up in a game where the learner's own observation never held an undisguised rival (the policy never found the rival). "After sighting" = a time-up after the rivals saw each other (`no_rival_sight_time_up`, `time_up_after_sight` in the run's own diagnostics).

| Updates | Self-play games | Time-ups | Before sighting | After sighting |
| --- | --- | --- | --- | --- |
| 1-250 | 1,173 | 179 | 18 | 161 |
| 251-500 | 1,184 | 394 | 7 | 387 |
| 501-750 | 1,275 | 521 | 13 | 508 |
| 751-1000 | 1,180 | 383 | 2 | 381 |
| 1001-1250 | 1,221 | 446 | 2 | 444 |
| 1251-1500 | 1,193 | 464 | 1 | 463 |
| 1501-1750 | 1,215 | 485 | 4 | 481 |
| 1751-2000 | 1,132 | 412 | 1 | 411 |
| 2001-2250 | 1,131 | 484 | 5 | 479 |
| 2251-2500 | 1,252 | 520 | 0 | 520 |
| 2501-2750 | 1,214 | 528 | 1 | 527 |
| 2751-3000 | 1,229 | 608 | 1 | 607 |
| 3001-3018 | 77 | 47 | 0 | 47 |
| **Whole run** | **14,476** | **5,471 (37.8%)** | **55 (1.0%)** | **5,416 (99.0%)** |

TR-1: 976 self-play time-ups of 2,604 (37.5%), of which 232 (24%) before and 744 (76%) after a sighting. The pre-contact share of self-play time-ups was lower in TR-2 (24% to 1%; 232 of 976 against 55 of 5,471, from runs with 2,604 and 14,476 self-play games and a 9.3x different update budget, so the counts are not like for like), but the overall self-play draw share is **not lower** (37.8% vs 37.5%) and rises over the run from 15% to about 50% (61% in the last 18 updates; TR-1's last window was 74%). The self-play draws of TR-2 are post-contact stalemates (section 11). Non-self-play draws: TR-2 547 of 33,812 (1.6%) against scripted opponents, TR-1 80 of 2,580 (3.1%).

## 11. Replay-based analysis of the remaining stalemates

All replays are read-only re-runs of logged games (same code at 88e9978, same logged seeds, no optimiser step) and each was checked against its logged `trace_sha256`, `final_snapshot_sha256`, frames, outcome and decision counts before any analysis. Scripts and outputs: `reports/tr2r/` (`standoff.py`, `standoff_replays.json`, `eval_stalemates.py`, `eval_stalemates.json`, `guard_probe.py`, `guard_probe.json`).

### 11.1 Replay verification of training games (>= 10 required)

- `python -m tools.rl.replay tools/rl/logs/scroll-run-3 --n 10`: **10 of 10**; `--only-snapshot --n 10`: **10 of 10**.
- My own probe-instrumented replay (independent code path: it rebuilds the episode, the learner and the snapshot opponent, hooks the frame callback and re-hashes the traces) of **27 games: 27 of 27 matched**: 12 late self-play time-ups (updates 2,800 to 3,000), 4 early self-play time-ups (updates 7 to 59), 3 decisive self-play games (updates 2,000, 2,381, 2,727), and 8 scripted-opponent games (baseline-4, lurker, disguise, weapon; 2 each). Snapshot weight files were re-hashed by name as the tool does.

### 11.2 Self-play standoffs (12 late, replayed)

Every one of the 12 late self-play time-ups (updates 2,800 to 3,000, 3,600 frames) has the same shape over the last 1,200 frames: the two rivals stand **adjacent (mean distance 1.0 to 1.02 cells, minimum 1; close share 1.0)** on 1 to 2 distinct positions each; the number of heart changes in the last 1,200 frames is 0 or 2; the learner's last 100 decisions are about half STRIKE (40 to 53 of 100). It is a post-contact mirror duel in which neither side lands the decisive blows, not a failure to find the rival. Both seats are the same family of policies (the opponent is a stored snapshot, so it is near-identical). Final hearts ranged from 1 to 3 on each side.

The 4 early (updates 7 to 59) time-ups differ: distance 5.5 to 17 cells, the learner on 16 to 40 distinct positions, macros CLIMB / BLEND / WAIT / SEARCH: wandering, never in contact. These are the TR-1 type. Early self-play stalemate: wandering; late: adjacent standing duel.

Repetition warning: games with identical trace hashes recur because the policy is almost deterministic. Whole run: 48,288 games, **35,579 distinct traces** (73.7%), one trace repeated 292 times. Late self-play time-ups (updates 2,500 and later): 1,184 games, 895 distinct traces; two traces account for 54 repetitions each. Two of the 12 replayed standoffs have the same trace hash. Effective sample sizes for training-side counts are lower than the game counts.

### 11.3 Remaining stalemates in the matched evaluation (TR-2, replayed, 45 of 45 matched)

- **WAIT-only, 19 draws**: 9 with no sight (7 starts: p04l and p11f both seats, V7-1 A, V7-3 B, V7-5 B, V7-7 A, V7-8 A) and **10 with a sight**. Of the 10: six (p08f, p10l, p15f, both seats each) stand at one position at distance 4 to 5 from the passive rival for 3,300 to 3,550 frames after sighting (distinct positions 1 and 1, hearts 0 and 0): a **WAIT lock after finding the rival**. V7-6 seat B stands adjacent (distance 1) for 3,576 frames without a hit. V7-2 A, V7-4 B and V7-7 B sight late (426, 396, 1,602) and never close.
- **Lurker greedy, 10 draws**: 9 never sighted, 1 (V7-7 B) late sight and no closing. **Lurker sampled, 7 draws**: all sighted late (frames 828 to 3,132); three ended adjacent or close (final distance 1, 1 and 4; p05l A, V7-3 B twice), the others at 6 to 17 cells. The lurker is the opponent that does not search (in-distribution for TR-2, diagnostic only).
- **p02f (failing start, sampled)**: 9 of 40 are losses, all the same 224-frame game: first sight at frame 198, contact for 26 frames, the learner loses 2 hearts and the rival 2, then dies. Not a stalemate; a losing line the stochastic policy takes in 9 of 40 seeds (at the other 31 seeds it wins).
- The matched greedy baseline-4 table has no stalemate for TR-2.

## 12. Remaining weaknesses (demonstrated vs hypothesis kept apart)

Demonstrated in this report:

1. **Self-play stalemates after contact** (5,416 time-ups, 37.8% of self-play games, rising to about 50% late). Observed in the replays: an adjacent standing duel in which neither side finishes. Not measured: whether any human or scripted opponent induces it (the scripted draw share is 1.6%). The shipped game does not use self-play.
2. **WAIT lock after finding a passive rival** (6 of 19 WAIT-only draws, 3 starts, both seats; greedy only).
3. **Late or no discovery on some starts**: 6 WAIT-only starts with zero sightings (4 unaided), lurker draws.
4. **p02f**: a single start went from 2 to 9 non-wins of 40 (all one losing line). This is the one failing start; it passed the allowance.
5. **Low policy entropy (0.15) and repeated games**: 26% of training games repeat another game's trace, so sampled replicates are not independent games; this inflates counts but not the start-level conclusions.
6. **Losses did not fall as draws did**: sampled losses to baseline-4 38 to 35 of 1,600; V7-1 weapon 3 to 6 and V7-5 1 to 3 (small n).
7. Procedural: the run folder is 1.3 GB against the 500 MB N-2 budget (orchestrator's record; nothing deleted). See section 12a.

Hypotheses (not demonstrated): that the lurker, not the 9x training budget or the lower self-play share, produced the discovery gain; that the self-play standoff would be reduced by a stalemate-aware reward or a different opponent pool; that p02f is a gap in the training starts.

## 12a. Storage

The run folder exceeded the 500 MB N-2 budget (orchestrator's record: `RUN-scroll-run-3-record.md` on `main`, "STORAGE OVERRUN"). The estimate was wrong because it assumed 270 to 330 updates (the TR-1 rate of about 15.7 s per update) whereas the run completed 3,018 updates at about 1.7 s each, so about nine times as many snapshot files were written; storage was also not monitored during the run. The compression result, the reason the size estimate failed and the decision on what to keep are recorded in `RUN-scroll-run-3-record.md` on `main`; this report gives no storage figure beyond the one quoted above, does not restate or verify the compression result, and the ML Agent compressed and deleted nothing. A future run's budget should be set from the expected number of updates at the measured seconds per update, not from the previous run's rate.

## 13. Weights and provenance (#209 item 4)

| Item | Value |
| --- | --- |
| Weights SHA-256 | `254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab` (last weights; format `sm-ppo-mlp-1`, tanh MLP 251-64-64-9; not written under `agents/rl/weights/**`; stays in `sm-run-88e9978/tools/rl/logs/scroll-run-3/weights.json`) |
| Training | seed 0, from scratch, 2 workers, 16 episodes per update, lr 5e-4, gamma 0.995, lambda 0.95, clip 0.2, 4 epochs, minibatch 256, entropy coefficient 0.01, shaping on, snapshot every 5 updates (pool 6), `config.json` as above |
| Mix | baseline 25, baseline-disguise 15, baseline-weapon 10, baseline-lurk 20, snapshot 30; empty-pool draws played by baseline-4 and logged |
| Observation encoder | `agents/rl/encoder.py` (N_FEATURES 251; file SHA-256 prefix `635138f621e826e9`) unchanged from the TR-1 run commit 03ead03 (diff of `agents/`, `pop/` between 03ead03 and 88e9978 touches only `agents/lurk_baseline.py`) |
| Action vocabulary and masking | 9 slots (BLEND, DISGUISE, WAIT, FOLLOW, STRIKE, FLEE, CLIMB, SEARCH, RIG_TRAP); `RIG_TRAP` masked, chosen 0 times; no interface change (#191) |
| Inference strategy | greedy argmax (shipped default) for the headline table; sampled T = 1.0 with `SeededSampler` as labelled experiments |
| Macro executor | `agents/macros.py` (prefix `70a664a12bcfe4d7`), unchanged from TR-1; BLEND not touched |
| Engine commit | 88e997892c84c115f67f1aa3f7e8a492e594d3c9; `pop/` unchanged from 03ead03; `ml/TR-2-I` d046f33 differs only in documents |
| Opponent code | baseline-4 (`agents/versus_baseline.py`, not edited), disguise, weapon, lurker (`agents/lurk_baseline.py`, new at 88e9978) |
| Replay | `python -m tools.rl.replay tools/rl/logs/scroll-run-3`: derivations in `provenance.json` |
| TR-1 comparator | `a6fac3c8596ffc8031bcb8a313953685cbcd9d5bba3fe4b438e8f2ee4b89eb45` (`sm-run-03ead03/tools/rl/logs/scroll-run-2/weights.json`, re-hashed) |

## 14. What this does not show

- Not a deployment, shipping or H7 result. No H7, H6 or held-out file was read or run. The shipped policy is unchanged.
- Not a causal result (section 0). One seed; self-play share and training budget differ.
- The V7 and training starts are development starts the TR-1 analysis has seen; V7-1 had the only V7 headroom.
- Criterion 6 holds on the point estimates; the start-clustered intervals include values near the limits (section 8).

## 15. Recommended next action (a proposal; Saad decides)

1. Send this report to QA, then Gate 2, then Gate 3. Both verdict and wording are for them.
2. Before any causal or deployment question: a matched-budget control (TR-1's mix at TR-2's update count) is the only way to separate the opponent distribution from the training budget. #212 told us not to execute the optional control run; this report does not ask for it, and only notes that without it the confound in section 0 stays open.
3. The self-play standoff (section 11.2) and the WAIT lock after sighting (11.3) are the demonstrated remaining weaknesses; any change to rewards, opponent pool or training length is a methodology proposal needing Saad's approval and is not made here.

## 16. Reproduction

All scripts use the frozen worktree `sm-run-88e9978`'s virtual environment and read the run and comparison folders only. Outputs are committed in `reports/tr2r/`: `log_an.py`/`log2.py` (training log), `cmp_an.py`/`d1b.py` (matched comparison and bootstrap), `guard_probe.py`/`guard_sum.py` (guard probe, 320 games), `standoff.py` (27 training-game replays), `eval_stalemates.py` (45 evaluation-game replays). Total replay compute, about 2.5 minutes (cap 10).
