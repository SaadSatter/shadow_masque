# TR-XP results: greedy versus sampled inference, Option 1 (interpretation report)

Author: Evaluation Specialist, 2026-12-04. Read-only analysis of `/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-xp-runs/TR-XP-d0c6b86` (code d0c6b86, run header git_commit 2088faf, checkpoint SHA-256 `a6fac3c8596ffc8031bcb8a313953685cbcd9d5bba3fe4b438e8f2ee4b89eb45`). No new game, no training, no H7, nothing under `evaluation/heldout/**` opened. Every figure below was recomputed by me from `rows-tuning.jsonl` and `rows-validation.jsonl` (1,632 rows, 1,584 main plus 48 greedy repeats) and agrees with `report.txt` and with QA's independent recompute (`reports/TR-XP-qa.md@99d86ec`).

## 0. Status and limits (read first)

- **Exploratory and descriptive**, one checkpoint, one opponent (baseline-4), development conditions only. Greedy stays the shipped default (#202 D5, #203, #204). Nothing here recommends changing inference, a temperature or weights.
- **Preliminary evidence only (#208).** It is not a threshold test, not evidence of strength and not evidence for H7. TR-X section 8 defines no pass or fail; this report uses none.
- The validation table (V7) is "validation, previously read", not unseen.
- Tuning figures are **in-sample** (the 8 tuning pairs are the first 8 of `TRAIN_STARTS`).

## 1. Per-cell outcomes, pre-registered wording unchanged

Wording below is the runner's `report.txt`, which is the TR-X section 8 text, copied without edit.

| Table | Arm | W / D / L (n) | draw:time_up share | loss share | Recorded as |
| --- | --- | --- | --- | --- | --- |
| tuning (in-sample) | G | 30 / 2 / 0 (32) | 0.0625 | 0 | (reference) |
| tuning (in-sample) | S1 (T=1.0) | 458 / 37 / 17 (512) | 0.0723 | 0.0332 | "No reduction of stalemates observed on this table." |
| tuning (in-sample) | S05 (T=0.5) | 464 / 42 / 6 (512) | 0.0820 | 0.0117 | "No reduction of stalemates observed on this table." |
| validation (previously read) | G | 13 / 2 / 1 (16) | 0.1250 | 0.0625 | (reference) |
| validation (previously read) | S1 | 236 / 9 / 11 (256) | 0.0352 | 0.0430 | "Fewer draws without more losses on this table (descriptive, one checkpoint, in-sample if tuning)." |
| validation (previously read) | S05 | 223 / 27 / 6 (256) | 0.1055 | 0.0234 | "Fewer draws without more losses on this table (descriptive, one checkpoint, in-sample if tuning)." |

Run-level line, as printed: "Reported as observed, per cell. No recommendation, and no summary across cells." The four cells point different ways (tuning: no reduction; validation: fewer), and they are not combined. All draws are `draw:time_up`; no aborted games, no fallbacks, no policy errors in any row. All 48 greedy repeats equal their main game (result, state hash, trace hash); no cell is "unreadable". Replay gate passed on 424 games (`replay-full.json`, scope macOS-26.5.2-arm64, Python 3.13.5, numpy 2.5.5 only).

Section 6 item 1(b) counts as printed: greedy-draw conditions where at least one sampled replicate did not draw: tuning S1 2 of 2, S05 0 of 2; validation S1 2 of 2, S05 2 of 2. Conditions where a sampled replicate lost and greedy did not: tuning S1 10, S05 2; validation S1 7, S05 2.

## 2. E1 reporting: what the counts are

| Count | Tuning table | Validation table |
| --- | --- | --- |
| Independent starts (the cluster) | 8 | 8 |
| Conditions (start, seat, start order) | 32 | 16 |
| Stochastic replicates per sampled arm | 16 per condition (512 games; 480 beyond the first per condition) | 16 per condition (256; 240) |
| Greedy arm | 1 game per condition, plus a seed-30015 duplicate deterministic execution (32 and 16), counted once | same |

The independent unit is the start, so each table has 8, not 512 or 256. Replicates are seed-based trials of the same condition; they do not add starts. Tuning has 4 conditions per start (2 seats times 2 start orders), validation 2 (seat only). The draw question sits on very few starts (section 3), so game counts must not be read as sample sizes. No interval is printed by the runner and I add none: with 8 starts per table and 3 draw-carrying starts, an interval over starts would be wide and would add nothing the counts do not show.

## 3. Per-start draw and loss rates (main games; recomputed)

Greedy non-wins, complete: tuning **T4 seat A first (D), T4 seat B first (D)**; validation **V7-1 seat B (D), V7-5 seat A (D), V7-6 seat B (L)**. Every other greedy game is a win.

**Draws, per start (draws / games):**

| Table | G | S1 | S05 |
| --- | --- | --- | --- |
| tuning | T4 2/4 | T0 1/64, T4 27/64, T5 2/64, T6 3/64, T7 4/64 | T0 1/64, T1 1/64, T4 32/64, T6 2/64, T7 6/64 |
| validation | V7-1 1/2, V7-5 1/2 | V7-1 8/32, V7-5 1/32 | V7-1 15/32, V7-4 2/32, V7-5 9/32, V7-6 1/32 |

**Per greedy-draw condition (the like-for-like view; greedy is 1 of 1 draw in each):**

| Condition | S1 W / D / L (of 16) | S05 W / D / L (of 16) |
| --- | --- | --- |
| tuning T4, A, first | 2 / 14 / 0 | 0 / 16 / 0 |
| tuning T4, B, first | 2 / 13 / 1 | 0 / 16 / 0 |
| validation V7-1, B | 7 / 8 / 1 | 1 / 15 / 0 |
| validation V7-5, A | 15 / 1 / 0 | 7 / 9 / 0 |

Pooled over these four conditions (a description, not a statistic): S1 draws 36 of 64, S05 56 of 64, greedy 4 of 4.

**Losses, per start (losses / games):**

| Table | G | S1 | S05 |
| --- | --- | --- | --- |
| tuning | 0 | T1 2, T2 1, T4 3, T5 1, T6 8, T7 2 (of 64 each; 17 of 512) | T6 6 (of 64; 6 of 512) |
| validation | V7-6 1/2 | V7-1 3, V7-3 1, V7-4 1, V7-5 2, V7-6 2, V7-7 1, V7-8 1 (of 32 each; 11 of 256) | V7-1 3, V7-5 1, V7-6 2 (of 32 each; 6 of 256) |

Observed, cause unverified: in tuning, 15 of the 17 S1 losses and all 6 S05 losses are in the **second** start order (T6 seat B second alone has 6 S1 and 4 S05). In validation, S1 and S05 losses at V7-1 are 3 of 32 each, where greedy drew one condition and won the other.

**What carries the draw effect (T9).** Greedy's draws sit on 3 starts (T4, V7-1, V7-5). Validation S1's 9 draws are V7-1 8 and V7-5 1; validation S05's 27 are V7-1 15, V7-5 9, plus V7-4 2 and V7-6 1. In tuning, T4 carries 27 of 37 S1 draws and 32 of 42 S05 draws. The "fewer draws" cells in validation are therefore the result of two starts, with an effect that differs between them (V7-5 seat A nearly vanishes under S1; V7-1 seat B halves under S1 and barely moves under S05) and a third start (T4) where the same arm shows no change.

**Sampled draws that greedy did not have.** Tuning S1: 10 draws on 4 starts outside the two greedy-draw conditions (T0 1, T5 2, T6 3, T7 4); tuning S05: 10 on 4 starts (T0 1, T1 1, T6 2, T7 6). Validation S1: 0 outside the two greedy-draw conditions; validation S05: 3 (V7-4 seat A 2, V7-6 seat B 1). So the sampled arms did create stalemates on starts that greedy wins, mainly in tuning.

**Game length (frames, all main games, descriptive).** Tuning: G mean 1,434; S1 1,252; S05 1,282. Validation: G 1,031; S1 775; S05 954. Min 103 to 285, max 3,600 in every arm. Means include 3,600-frame draws, so a lower mean follows partly from fewer draws; it is not a statement about speed.

## 4. QA N1 robustness: how fragile the validation labels are

The validation labels follow the pre-registered rule on table-level shares, as QA confirmed. They rest on very little:

- **"Without more losses" (S1).** Greedy's loss share is 1 of 16 (V7-6 seat B). S1 lost 11 of 256 games, in 8 conditions on 7 starts (seven conditions where greedy did not lose, plus V7-6 B). With greedy on n = 16 conditions, **one fewer greedy loss would have made the label "Trade of draws for losses"**: greedy 0 of 16 against S1 0.0430. The label depends on a single greedy game.
- **"Fewer draws" (S1).** The draw share is 0.0352 against 0.125, from 2 greedy draw conditions. Carried by V7-1 and V7-5 (above).
- **"Fewer draws" (S05).** The margin is smaller still: 0.1055 against 0.125. One more greedy draw would have given 3 of 16 = 0.1875 (a larger gap); one fewer would have given 1 of 16 = 0.0625, which is below S05, and the label would have been "No reduction of stalemates observed". So the S05 validation label also depends on greedy's exact draw count, and S05 at validation is close to no change (greedy draw conditions V7-1 B 15 of 16 draw).
- Both validation labels are table-level and cannot be read as "sampled inference removes draws". The count the pre-registration asks to print beside the label is the right one: S1 in 7 conditions a sampled replicate lost where greedy did not.

I do not change any label; this is wording sensitivity, not a defect (QA N1).

## 5. Tuning (in-sample) versus validation

- Tuning S1 and S05: draw shares of 0.072 and 0.082 against greedy's 0.0625 (2 of 32), "No reduction". Greedy draws on one start (T4, 2 of 4 conditions); S1 leaves T4 at 27 of 64 and S05 at 32 of 64 (S05 draws in every replicate of the two greedy-draw conditions) while adding 10 draws elsewhere. Sampled losses: S1 17, S05 6, against 0 for greedy.
- Validation: the same arms show fewer draws, on two starts, with greedy at 2 draws and 1 loss in 16 games.
- The two tables disagree in direction. They are not combined, and a mixed result is exactly the catch-all row. Because tuning is in-sample, it is where greedy has had training exposure; validation is not in the training pool but was read before. Neither gives a held-out estimate. T4 (training start) shows the sampled arms not resolving the stalemate at all, which sits against the idea that the effect is general.

## 6. F3 disclosure (verbatim)

"Outcomes of non-replayed rows were not independently re-derived; only replay-set rows had result, reason, status and fallback counts checked."

Added scope facts: the replay set covers 424 of 1,584 main games (all greedy, sampled seeds 30000 and 30001, and every sampled draw, loss, abort or fallback; QA confirmed the set). Reproducibility is verified on the recorded platform and Python build only. Latency was measured on this machine under load and is not an inference-speed claim for any other machine: median per-game decision latency 0.10 to 0.15 ms in every arm, worst per-game p95 6.3 ms, single worst decision 29.6 ms (S05 tuning), all within the 6-frame cadence in scale terms.

## 7. What this says, preliminarily, about ML-SD1-1 and its provisional threshold

Context. ML-SD1-1(a) (SD-1 r1, `backlog/ML_BACKLOG.md@ef65746`) proposes that sampled inference might resolve the never-sighted stalemates because greedy almost never selects SEARCH (0.12 % of no-figure picks). It carries a **provisional** validation threshold, not approved: at least 20 sampled games per arm on each of the 4 draw starts (p04f, p11l, V7-1, V7-5); the draw rate on each of the 4 below 50 % of its greedy value (taken as 100 %); at most 1 other start newly loses or draws; per-start win rate on previously won starts not down by more than 10 points. The orchestrator already noted the 20 games exceed Option 1's 16 seeds per condition.

What Option 1 is, against that text:

- **Coverage.** The run reproduces greedy's SD-1 draw pattern (draws on exactly T4 first, V7-1 seat B and V7-5 seat A; one V7-6 seat B loss). I infer, without comparing hashes, that T4 first is SD-1's `p04f` (pair index 4, first order; `TUNING_STARTS` is the first 8 `TRAIN_STARTS`). `p11l` is pair index 11 and is **not in the tuning table**, so Option 1 covers 3 of the 4 draw starts and none of `p11l`.
- **Counts.** 16 replicates per condition, so 16 per greedy-draw condition. Per start the counts are 32 (V7-1, V7-5; 16 of them are in the one greedy-draw condition and 16 in a condition greedy wins) and 64 for T4 (32 in the two greedy-draw conditions). Whether 20 is met depends on the unit (section 8), but in the unit that matches "greedy is 100 %" it is **not met** (16 per condition).
- **Rates against the "below 50 %" idea, descriptive only.** In the greedy-draw conditions S1 draws 14 of 16 (T4 A), 13 of 16 (T4 B), 8 of 16 (V7-1 B, exactly 50 %), 1 of 16 (V7-5 A, 6 %). S05 draws 16, 16, 15, 9 of 16 (100, 100, 94, 56 %). Read as a condition rule, S1 would be below 50 % on one condition of four and exactly at the limit on a second; S05 on none. Read as a start rule, the greedy value is 50 % on each start (1 of 2 or 2 of 4 conditions), and the criteria then change meaning (section 8).
- **Collateral.** S1 produced draws or losses on previously won starts: 6 of the 7 tuning starts other than T4 had at least one sampled draw or loss, and the "any new loss or draw" reading would fail by a wide margin; a rate reading (at least 10 % of games) flags T6 (11 of 64) in tuning and none in validation (V7-6 2 of 32). Per-start win rate on previously won starts: S1 T6 down 17 points (53 of 64 against 4 of 4), T7 down 9; S05 T6 down 12 points. These are per-start rates against greedy's 100 %, an unreliable base for 4 greedy games.
- **Direction consistent with the SD-1 caveats (E7).** S05 resolved less than S1 on every greedy-draw condition, as the arithmetic (SEARCH about 9 % at T = 0.5, 18 % at T = 1.0) suggests. The run did not record the SEARCH share of picks, so the mechanism is untested; the draw reduction at V7-5 A is a pattern, not evidence that SEARCH is the cause.

Reading, as preliminary evidence only: sampled inference at T = 1.0 reduced draws strongly on one of four greedy-draw conditions, halved them on a second, and left two (both T4) near greedy's draw rate, while adding sampled losses and some new draws on starts greedy wins. That is the "mixed" outcome the pre-registered catch-all anticipates. It neither confirms nor refutes ML-SD1-1(a): the run is underpowered for the provisional threshold (3 of 4 draw starts, 16 per condition), the threshold's units are ambiguous (section 8), and the WAIT-lock and baseline co-causes (ML-SD1-2, ML-SD1-4) remain untested here. The SD-1 reading rule stands: a null does not justify a retrain on this evidence alone; it also does not justify shipping sampled inference.

## 8. The draw-start criterion ambiguity (for Saad to clarify)

The provisional criterion says "the draw rate on each of the 4 draw starts is below 50 % of its greedy value (greedy is 100 %)". It can be read at least three ways, and they give different greedy values, different n and different outcomes on this run:

| Reading of "start" | Greedy value on this run | Replicates per unit (Option 1) | S1 draw rate | S05 draw rate |
| --- | --- | --- | --- | --- |
| A. Condition (start, seat, order) where greedy drew | 100 % (1 of 1) | 16 | T4A 88 %, T4B 81 %, V7-1B 50 %, V7-5A 6 % | 100, 100, 94, 56 % |
| B. Directional start (pair, order), both seats | 100 % for T4 first (2 of 2); 50 % for V7-1 and V7-5 (1 of 2) | 32 | T4 first about 84 % (27 of 32); V7-1 25 % (8 of 32); V7-5 3 % (1 of 32) | T4 first 100 %; V7-1 47 %; V7-5 28 % |
| C. Start including both start orders (the tuning "start" of E1 reporting) | T4 50 % (2 of 4) | 64 | T4 42 % (27 of 64) | T4 50 % (32 of 64) |

Under B and C, "greedy is 100 %" is false for three of the four starts, and "50 % of greedy" then means 25 % or less in absolute terms for V7-1 and V7-5, or 25 % for C at T4 (S1 42 %, S05 50 %: not below). Under B, the second seat of V7-1 and V7-5 is a condition greedy wins, and its replicates dilute the draw rate. The "at most 1 other start newly loses or draws" rule has the same problem: under any single-replicate reading (any 1 of 16 counts as "newly draws") it is violated by 6 of 7 other tuning starts in S1; under a rate reading it needs a stated cut-off. And "win rate on previously won starts" rests on greedy 1 game per condition (a base of 2 or 4).

Questions for Saad, none answered by me: (1) which unit is a "start"; (2) whether "greedy value" is the condition's single greedy game or the start's greedy rate; (3) the minimum replicates per unit; (4) what counts as "newly loses or draws" (any replicate, or a rate over how many games); (5) whether the 4 draw starts include `p11l`, which Option 1 did not cover.

## 9. Proposed focused follow-up (not authorised; a proposal for Saad)

**Purpose.** Test ML-SD1-1(a) on the draw conditions only, with fresh seeds, a fixed unit and enough replicates, without rerunning the whole TR-XP design. Greedy stays the default; no inference change; no H7; no training.

**Frozen before any game (all of this requires Saad to confirm; I propose, he decides):**

- Checkpoint `a6fac3c8…89eb45` (last weights). Opponent baseline-4 only.
- **Unit = condition** (start, seat, order) where greedy drew (reading A). Six conditions: T4 A first, T4 B first, `p11l` A and B (pair index 11, last order, added to the table), V7-1 B, V7-5 A. Greedy is run once each (and its duplicate), and must reproduce draws on all six; if it does not, the follow-up is "not run".
- **Collateral set:** every other condition of the 16 `TRAIN_STARTS` pairs and V7 (80 conditions in total with the six), 1 greedy game each, same seeds.
- Arms G, S1 (T = 1.0), S05 (T = 0.5), the same three as TR-X; **S1 is the primary arm** (the training temperature, named first in TR-X; chosen before this run's results, not after). S05 is secondary and reported whatever it shows.
- **Fresh seeds** 40000 to 40031 (32 replicates per greedy-draw condition), 40000 to 40015 (16) per collateral condition, checked disjoint from public seeds, 30000 to 30015 and the training log. Not extended or replaced.
- Same replay gate as TR-X section 5 and the same replay-set rule; F3 text carried verbatim; wording rule of TR-X section 7.
- **Cost.** Games: greedy 80 plus repeats; sampled S1 and S05: (6 x 32 + 74 x 16) x 2 = 2,752. TR-XP's measured cost was about 0.09 s per game for the run and 221 s for the replay verify, so about 5 minutes of play and 4 minutes verify; this is a projection that the implementing brief must replace with a timed slice (TR-X P6), and Saad's quoted approval is needed if it can exceed 10 minutes.

**Frozen acceptance criteria for ML-SD1-1(a), in descriptive form, for S1 (primary), to be fixed by Saad at the unit above.**

1. Coverage: all 6 greedy-draw conditions have 32 S1 replicates (at least 20 per condition and per start); every collateral condition has 16.
2. Draw reduction: the 4 draw starts are p04f (T4 first, 2 conditions, 64 replicates), `p11l` (2 conditions, 64), V7-1 (1 condition, 32) and V7-5 (1 condition, 32). A start passes when S1 draws in fewer than 50 % of the replicates pooled over its greedy-draw conditions (greedy is 100 % there by construction). At least 3 of the 4 starts must pass.
3. Collateral: at most 1 collateral **start** (pair and order, both seats) has a sampled draw plus loss share of 10 % or more of its games; and no previously won start has a win rate below 90 % (more than 10 points below greedy's 100 %). (Both cut-offs are proposals chosen with knowledge of TR-XP, where the 10 % clause would flag 1 start in tuning (T6) and none in validation, and the 90 % win-rate clause would flag T6 under S1 at 83 % and under S05 at 88 %. They must be frozen before the follow-up and labelled as chosen with that knowledge. On TR-XP data S1 would not meet criterion 3.)
4. Reported, not gated: SEARCH share of sampled picks (needs a logging wrapper: a Tech Lead request, no gameplay change), the loss count per arm, and the greedy duplicate check.
5. **Reading rule.** All met: record "provisional criteria met on these development conditions, one checkpoint" and nothing about shipping. Criterion 2 met and 3 not: the trade stays a trade ("Trade of draws for losses"). Criterion 2 not met: sampled inference alone is not enough here, and ML-SD1-2 (WAIT lock) and ML-SD1-4 (baseline blind spot) become the next targets; a null does not justify a retrain by itself. Any adoption of sampling is a separate Saad decision and a separate protocol; H7 is never a source of it.

Alternative if Saad prefers a smaller step: the same six conditions only (192 S1 games plus 192 S05 games, a few seconds of play), with criteria 1 to 2 and no collateral set. That cannot say anything about cost to won starts, which is the part TR-XP shows is not free.
