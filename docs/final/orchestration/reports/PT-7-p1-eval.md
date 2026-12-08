---
handoff_id: HO-PT-7-p1-eval
task_id: PT-7-p1-eval
date: 2026-12-08
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/PT-7-p1-qa2.md@1c9a5e1 (gate/PT-7-p1-qa2); docs/final/orchestration/reports/PT-7-p1-qa.md@aa8cbbf (gate/PT-7-p1-qa); docs/final/orchestration/tasks/PT-7-p1-eval.md (main)
source_branch: gate/PT-7-p1-eval
source_commit: base 1c9a5e1 (code dab7c21); the report commit is returned in the final message
reviewed_commit: 1c9a5e178cbb (code dab7c21) against be6afaf34eab
verdict: ACCEPT WITH NOTES
---

# PT-7-p1-eval: evaluation-specialist report (Gate 2)

Status: done. ALL RESULTS ARE PROVISIONAL (pre guard-combat, PT-7 part 2; the final re-measurement is later).
Development starts only. `evaluation/heldout/**` was not opened, H7 was not run, nothing was trained, no `--live` call
was made. Raw tables: `docs/final/evaluation/PT7-p1-eval-results.md` (section letters A to G below).

## Verdict
ACCEPT WITH NOTES. No leak, no determinism fault, no fallback or policy error in 33,600 TR-2 games (plus 800 repeated greedy rows), observation keys and legal-action vocabulary unchanged. The notes the orchestrator needs:
(N1) TR-2, trained before the disarm roll existed, drops from 0.685 to 0.410 greedy win rate (400 games, five spk bots)
on the candidate engine, and the revert table says the roll hunk is what moves it, so this is a rule effect and a
retraining question, not a bot or harness fault; (N2) spk3 removes rival knockdown chains but does not change who
wins, and the guard-sweep loops remain; (N3) the observed disarm rate is 20.5 percent over games and 23.6 percent
over distinct random draws, against 25 percent; (N4) a greedy seat gap against two bots is a one-seed artifact.

## Work completed
Read both QA handoffs and the brief. Built `evaluation/pt7_p1_eval.py` (reuses `tr2_eval.play_game` and
`pt6_eval` unchanged; adds spk2 and spk3 opponents, event counters by observation of `Duel.tick`, `Duel._hit` and the
duel rng, and text-revert variants of `pop.versus` built in memory), `evaluation/pt7_p1_loops.py` (the Tech Lead's survey
reused, spk1 added), `evaluation/pt7_p1_probe.py` (hidden-info and determinism probe), `tests/test_eval_pt7_p1_eval.py`
(4 tests). No gameplay, encoder, trainer, bot or success-criterion file was edited. Engine labels: `be6afaf` is the
engine before PT-7 part 1; `candidate` is 1c9a5e1 (code dab7c21). TR-2 (ppo-scroll-run-3, SHA-256 254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab) was loaded with the SHA checked, on both
engines, with `agents/rl/**` and the weights byte-identical (`git diff be6afaf 1c9a5e1` touches only agents/hold_aware.py,
agents/modes.py, agents/protected_aware.py, evaluation/controllers.py, pop/versus.py). To get an engine-only comparison
for spk2 and spk3, their unmodified files were copied into a detached be6afaf checkout (outside the repository); the
scripted bots do not read engine internals, so each bot version is the same on both engines.

Cells (each: 80 development conditions = 64 training combos and 16 V7 duels, 40 distinct starts, both seats, greedy arm
1 game per condition at engine seed 10000, and sampled arm 20 seeds 60000 to 60019 per condition; 5 bots):
be6afaf x 5 bots, candidate x 5 bots (8,400 games each). Revert cells: 5 bots, greedy plus 6 sampled seeds
(2,800 games each; no-gate has the full 8,400).

## Paths
- `evaluation/pt7_p1_eval.py`, `evaluation/pt7_p1_loops.py`, `evaluation/pt7_p1_probe.py` (new)
- `tests/test_eval_pt7_p1_eval.py` (new)
- `docs/final/evaluation/PT7-p1-eval-results.md` (tables, row-file SHA-256)
- this report

Regenerate: `python -m evaluation.pt7_p1_eval tr2 --engine LABEL --variant none|no-protection|no-roll|no-gate|all-reverted --bots b4s1,diss1,wpns1,wpns2,wpns3 --reps 20 --out FILE`
(resumable, under 10 minutes per call), then `report|rolls|uniq|combat|perstart|paired FILE`; the be6afaf run needs a detached
checkout with the three scripts and spk2/spk3 copied in.

## Acceptance criteria -> evidence
| # | Brief item | Met | Evidence |
| --- | --- | --- | --- |
| 1 | TR-2 aggregate and per start vs 5 bots, both engines | yes | Tables 1 and 2, results A and E |
| 2 | Disarm frequency | yes | Table 3, results B |
| 3 | Combat engagement, spk2 vs spk3, sweep loops | yes | Table 4, results C and G |
| 4 | Attribution by in-memory revert | yes | Table 5, results D and F |
| 5 | Hidden info, determinism, checkpoint, observation keys, legal actions | yes | Section "Leak findings" |

## Table 1: TR-2 against each bot, greedy arm (80 games per cell; bot names and versions as labelled)
Every cell: 0 fallbacks, 0 policy errors, 0 aborted. Wilson 95 percent on games; three bots play near-identical games
(mirror rows are exact duplicates of each other for training combos), so true n is nearer 40 and the intervals are optimistic.

| Bot (version) | be6afaf W/L/D | win rate [Wilson] | candidate W/L/D | win rate [Wilson] | TR-2 spike / guard / stabbed deaths (cand; be6afaf) | time-up draws (cand; be6afaf) |
| --- | --- | --- | --- | --- | --- | --- |
| baseline-4-spk1 | 54/25/1 | 0.675 [0.566, 0.768] | 39/35/6 | 0.487 [0.381, 0.595] | 15 / 4 / 16; 16 / 2 / 7 | 6; 1 |
| baseline-disguise-spk1 | 58/21/1 | 0.725 [0.619, 0.811] | 44/30/6 | 0.550 [0.441, 0.654] | 12 / 4 / 14; 14 / 0 / 7 | 6; 1 |
| baseline-weapon-spk1 | 54/25/1 | 0.675 [0.566, 0.768] | 25/53/2 | 0.312 [0.222, 0.421] | 13 / 4 / 36; 16 / 2 / 7 | 2; 1 |
| baseline-weapon-spk2 | 54/23/3 | 0.675 [0.566, 0.768] | 27/49/4 | 0.338 [0.243, 0.446] | 13 / 3 / 33; 18 / 3 / 2 | 4; 3 |
| baseline-weapon-spk3 | 54/23/3 | 0.675 [0.566, 0.768] | 29/49/2 | 0.362 [0.266, 0.472] | 13 / 3 / 33; 18 / 3 / 2 | 2; 3 |
| all five | 274/117/9 | 0.685 | 164/216/20 | 0.410 | | 20; 9 |

Check on the harness: be6afaf against the three spk1 bots gives 166W 71L 3D, exactly the PT-6-eval figure for "candidate x spk1"
(166/71/3), so the measurement is reproducible across sessions. Sampled arm (20 seeds, 1,600 games per bot, descriptive):
candidate 0.489 / 0.532 / 0.399 / 0.401 / 0.403 (b4, disguise, weapon spk1, spk2, spk3) against be6afaf 0.696 / 0.738 / 0.682 / 0.711 / 0.706.
Time-up draws over all arms: 321 of 8,400 on the candidate, 41 of 8,400 on be6afaf.
The loss mechanism is stabbing: TR-2 stabbed deaths 7 to 36 against baseline-weapon-spk1 (be6afaf to candidate). Guard deaths of TR-2 (a lower bound,
a guard push onto spikes counts as spikes, carried from PT-6): 126 of 8,400 on be6afaf, 443 on the candidate.

Per start (results E): on be6afaf 26 of 80 conditions are not won against baseline-4-spk1, nearly all spike losses at the PT-6 starts (p02f, p03l, p04l, p06l, p08f, p11f, p11l)
and a few stabbed (V7-1/4/6/7/8, p15f). The candidate adds 14 to 29 not-won conditions per bot (41, 36, 55, 53, 51 of 80), almost all "stabbed" at
p00l, p01l, p05f, p08l, p09, p10, p12, p13 and V7-2/V7-3 (seat both), i.e. conditions TR-2 won on be6afaf; the spike starts are the same
as before. Seat asymmetry: see N4 (greedy seat A 0.350 vs B 0.625 against baseline-4-spk1 is not reproduced in the sampled arm, A 0.509 vs B 0.470).

## Table 2: engine rule effects versus scripted-bot changes (greedy W/L/D over 80 conditions)
| Comparison | What changes | Result |
| --- | --- | --- |
| be6afaf, spk1 -> spk2 -> spk3 (weapon) | bot only | 54/25/1 -> 54/23/3 -> 54/23/3: no change in TR-2 results |
| candidate, spk1 -> spk2 -> spk3 (weapon) | bot only | 25/53/2 -> 27/49/4 -> 29/49/2: within noise (2 to 4 wins of 80); TR-2 knockdowns per game 6.42 -> 5.60 -> 3.44 |
| weapon spk1/spk2/spk3, be6afaf -> candidate | engine only | 54/25/1 -> 25/53/2; 54/23/3 -> 27/49/4; 54/23/3 -> 29/49/2: about 27 paired wins become losses per bot |
| baseline-4/disguise spk1, be6afaf -> candidate | engine only | 54/25/1 -> 39/35/6; 58/21/1 -> 44/30/6 |
So the fall in TR-2's results is an engine-rule effect. The bots (spk2, spk3) change engagement (Table 4), not TR-2's outcome.

## Table 3: disarm frequency (candidate; be6afaf has no roll, 0 rolls in 8,400 games)
| Measure | Value |
| --- | --- |
| Rolls per game (sampled arm) | 2.77 (baseline-4-spk1), 2.78 (disguise-spk1), 3.49 (weapon-spk1), 3.44 (spk2), 3.34 (spk3) |
| Disarms per game | 0.57, 0.57, 0.72, 0.71, 0.68 |
| Observed rate per game-level rolls (n = 1,600 games per bot, 4,436 to 5,577 rolls) | 0.204 to 0.207 [Wilson 0.193, 0.218] for every bot |
| Observed rate over distinct (engine seed, roll index) draws | 59 zeros of 250 = 0.236 [0.188, 0.292] |
| Greedy arm (one fixed engine seed) | 0.58 of 105 rolls (61 disarms), not a rate: every greedy game replays the same random stream |
Reading. The 0.205 game-level figure sits below 25 percent with an interval that excludes it, but the games are not
independent draws: the 20 sampled seeds are reused across 80 conditions, so the first rolls repeat, and the greedy arm shares one seed. Over distinct (seed, index) pairs the rate is 0.236, consistent with 25 percent.
The independent 400-seed check is QA's (`test_disarm_rate_is_about_a_quarter_over_many_seeds`, 18 to 32 percent). I conclude the rate is compatible with 25
percent and not shown to differ; the game-level rate is a clustered estimate and I do not report it as the rule's rate.
Guaranteed dive-kick disarm is gone (rolls only). I did not measure the rate over many fresh seeds in the live harness; QA did.

## Table 4: combat engagement (all arms, means per game; candidate unless labelled)
| Bot | bot lunge / sweep per game | TR-2 lunge / sweep | hits on bot / on TR-2 | knockdowns of bot / of TR-2 / guards | games with 4 or more knockdowns of one rival (greedy 400) | max guard knockdowns in one game (greedy) |
| --- | --- | --- | --- | --- | --- | --- |
| spk1 weapon, be6afaf | 0.74 / 5.63 | 1.13 / 6.32 | 1.93 / 0.83 | 6.07 / 5.38 / 0.21 | 25 of 80 | 2 |
| spk1 weapon, candidate | 1.30 / 3.60 | 0.95 / 2.61 | 1.14 / 1.31 | 1.73 / 6.42 / 1.10 | 2 of 80 (max 259, p02l, a draw) | 12 |
| spk2 weapon, candidate | 1.38 / 7.24 | 0.86 / 2.31 | 1.17 / 1.25 | 1.62 / 5.60 / 1.99 | 4 of 80 (max 186, p14f, a draw) | 183 (p03f, a draw) |
| spk3 weapon, candidate | 1.37 / 4.72 | 0.84 / 2.34 | 1.19 / 1.24 | 1.64 / 3.44 / 1.67 | 0 of 80 (max 3) | 137 (p03f, a draw) |
| baseline-4/disguise spk1, candidate | 0.98 to 1.22 / 1.57 to 1.89 | 1.2 / 2.3 to 2.4 | 1.36 to 1.44 / 0.89 to 0.94 | 1.50 / 1.20 / 0.87 to 1.17 | 0 of 80 | 12 to 13 |
Findings from the table. (1) On be6afaf rival knockdown chains are common for every bot (19 to 26 of 80 games with 4 or more knockdowns, up to 157); on the
candidate the downed-body protection removes them for baseline-4, disguise and spk3 (0 of 80), and spk3 is the only weapon bot with no rival chain in the
greedy set. spk1 still has one 259-knockdown draw (p02l) and spk2 one 186-knockdown draw (p14f) and 4 games with 4 or more. spk3's hold-back therefore does what #275 intended in this set.
(2) Combat is not repeated-knockdown but disarm-then-stab: TR-2 is knocked down more often than the bot (spk1 weapon 6.42 vs 1.73 per game; spk3 3.44 vs 1.64), and each knockdown rolls a 25 percent chance
to lose the sword. spk3 halves TR-2's knockdowns compared with spk1 (3.44 vs 6.42) without changing TR-2's win rate (0.362 vs 0.312, difference of 4 wins, within noise).
(3) The tool-wide survey (results G, 156 runs per bot, stand-in and baseline-4 opponents, all development starts, both seats): max sweeps 513 (spk1) / 194 (spk2) / 138 (spk3);
runs over 150 sweeps 2 / 3 / 0; runs with 20 or more knockdowns 2 / 1 / 0; draws 33 / 35 / 34; hearts landed 303 / 295 / 293, taken 117 / 114 / 118. spk2 and spk3 numbers equal QA's.
The guard-sweep loops: V7-7 seat B and V7-8 seat A against the stand-in are still 138 and 137 sweeps for spk3 (185 and 182 for spk2) with 0 knockdowns, 0 hearts landed
and a time-up draw (spk1 won the first and drew the second with 14 and 30 sweeps, so spk2/spk3 trade a loss for a draw at V7-7 B). It is a sweep into an armed standing guard that blocks, not a knockdown chain; spk3 trims, does not end it.
In TR-2 games the same loops appear at p03f (guard knocked down 183 times for spk2, 137 for spk3, a time-up draw both seats; also a time-up draw on be6afaf), which is pre-existing and part-2 territory (guard combat).
In the TR-2 games at V7-7 B and V7-8 A the bots do not loop: TR-2 loses by stabbing at frames 395 to 491 against every bot (TR-2 makes 12 to 15 sweeps at V7-7 B).

## Table 5: attribution by in-memory revert (diagnostic only; greedy, 5 bots, 400 games per variant; as in PT-6-eval, the engine files are not edited)
Hunks reverted by exact text: protection (thrown sword harmless on a downed body, a lunge on a downed body spent, kick and sweep on a downed body spent, same-frame second knockdown refused);
roll (the 25 percent roll replaced by the old guaranteed dive-kick disarm); gate (a downed defender cannot disarm its attacker).

| Variant (candidate engine) | W / L / D | Win rate | Notes |
| --- | --- | --- | --- |
| be6afaf (real) | 274 / 117 / 9 | 0.685 | |
| all three hunks reverted in memory | 274 / 117 / 9 | 0.685 | identical to be6afaf per bot; no other part-1 change matters here |
| gate reverted only | 164 / 216 / 20 | 0.410 | identical to the candidate (the gate hunk is inert for TR-2) |
| protection reverted only | 161 / 212 / 27 | 0.403 | about the same as the candidate: 4 to 8 more draws per bot |
| roll reverted only | 140 / 99 / 161 | 0.350 | losses fall 216 to 99, but 161 games become time-up draws |
| candidate (real) | 164 / 216 / 20 | 0.410 | |
Per bot (win rate: candidate; protection off; roll off): baseline-4-spk1 0.487; 0.463; 0.350. Disguise-spk1 0.550; 0.525; 0.400. Weapon-spk1 0.312; 0.300; 0.375. Spk2 0.338; 0.350; 0.325. Spk3 0.362; 0.375; 0.300.
Reading, with the interaction in plain sight. The roll hunk is what turns TR-2's wins into losses (reverting it alone removes 117 of the 216 losses, and the greedy loss count at the stabbed
deaths falls 33 to 2 per weapon bot), but it does so by deciding games that are otherwise stalemates: with protection on and no roll the duel has no way to hurt a downed body, TR-2 sweeps 43 to 68 times per game
(7 times the be6afaf figure), and 161 of 400 games run to the time limit. So protection alone does not change the outcomes (reverting it changes nothing material), and protection without the roll is a deadlock
generator. These are single-hunk reverts, not a decomposition; they are not additive. The attribution is by revert, not an explanation of why TR-2 loses the fights (it was trained before the roll existed, and
I did not examine its policy).

## Tests run
```
.venv/bin/python -m pytest -q -p no:cacheprovider tests/test_determinism.py tests/test_leakage.py tests/test_t28_leaks.py tests/test_traps_leaks.py tests/test_rl_encoder.py tests/test_t41_encoder.py tests/test_t28prep_encoder_view.py tests/test_pt6b_spike_aware.py tests/test_pt6_impl_r2.py tests/test_pt7_p1_spk3_bot.py tests/test_pt7_p1_qa2.py tests/test_eval_pt7_p1_eval.py tests/test_eval_pt6_eval.py
131 passed in 32.05s
```
No full suite was run by me (QA ran it once on this code: 4129 passed, 65 skipped, 42 xfailed, 0 failed; my new file adds 4 tests).

## Findings
No blocker or major. Routed to the orchestrator; none is a Gate 2 defect for the Bug Fix Agent.
- [N1, notable, rule effect] Candidate engine, TR-2 greedy 0.685 -> 0.410 over the five spk bots (be6afaf vs candidate; 274/117/9 vs 164/216/20), weapon bots worst (0.312 to 0.362).
  The PT-6-eval note N2 said a third change would join; here the roll hunk is the driver (Table 5). TR-2 has never trained against a roll, so this
  is not a statement about the AI rival's ability, and the final re-measurement should decide whether the policy is retrained (ML, with Saad's approval; not my call). A comparison against the pre-PT-7 figures must be labelled pre-PT-7 (QA said the same).
- [N2, minor] spk3 versus spk2: removes rival knockdown chains (0 of 80 greedy games with 4 or more knockdowns against 4) and halves the survey's knockdown total (131 vs 352), no change in TR-2's outcome, and the guard-sweep loops are only trimmed (138/137 vs 185/182 sweeps, still time-up draws at V7-7 B and V7-8 A against the stand-in, and p03f in TR-2 games). HOLD_FRAMES = 6 is argued not swept; I did not sweep it.
- [N3, minor] Disarm rate: see Table 3. Game-level 0.205 is clustered; 0.236 over distinct draws; the rate is not shown to differ from 25 percent. A proper test needs many fresh seeds in one place, which is QA's 400-seed test, not mine.
- [N4, minor] Greedy seat gap against baseline-4-spk1 and disguise-spk1 on the candidate (A 14/40 vs B 25/40; A 17/40 vs B 27/40) is not seen on be6afaf (27/40 both seats) and not replicated in the sampled arm (A 0.509 vs B 0.470; 0.542 vs 0.521). The greedy arm is one engine seed, so with a roll in the engine it is one random stream. I treat it as a seed artifact and do not claim a seat bias; the weapon bots show no gap (12/40 vs 13/40).
- [N5, minor] The three bots play nearly the same game and mirror conditions are duplicates, so true n is nearer 40 greedy games per cell; every interval above is optimistic.
- [N6, minor] Pre-existing and carried: death reasons "guard" and "stabbed" cannot separate a guard push onto spikes; guard deaths are a lower bound.
- [info] The disguised+drawn roll and the R-V21 pickup gap are Saad's rule decisions (QA finding 2); the roll on a disguised rival is counted here as any roll, no disguised rival with a drawn sword occurred knowingly in my rows.

## Leak findings
none found. Probed: (1) `evaluation/pt7_p1_probe.py` plays all 80 development conditions, two scripted bots against each other (spk2 weapon and baseline-4-spk1), every observation and legal tuple of BOTH seats recorded as key paths:
76 key paths on both engines with the same digest (6f4a4e316afe9e24), the same 21-action vocabulary digest (ac6fcbba70946296); the candidate's legal sets include two tuples the be6afaf run did not reach (the same entries with SWEEP, KICK), which come from game states reached later,
and no action or key is new; (2) `git diff` of the candidate over be6afaf touches no observation, interface, seats, runner or encoder file (so no new key and no roll value reaches an observation; QA's tests show an event-frame-only visibility); (3) `agents/protected_aware.py` and `agents/hold_aware.py` read only `obs` and `legal`; (4) the leak, encoder, determinism and spk tests above pass; (5) 33,600 TR-2 games, 0 fallbacks, 0 policy errors, so no inference path failed silently.

## Determinism and replay
Each of 80 conditions was played twice (spk2 vs baseline-4-spk1) with the same final-state hash on both engines (0 non-deterministic pairs of 80 on each, 0 aborted). The rolls draw from the duel's own `random.Random(seed)`, so they are deterministic in
the seed. Greedy rows repeat one stream, which is why the greedy arm cannot measure a rate. Full-snapshot replay was not re-tested; a replay is never counted as new evidence. Pre-PT-7 traces replay differently (QA noted the rng stream shift); evidence must be labelled pre-PT-7.

## Baseline fairness
spk1, spk2 and spk3 receive the same observation and macro vocabulary as TR-2 (verified through the probe and the code). spk2 and spk3 are weapon-bot-only
corrections (#273); they still sweep a guard to no effect at V7-7 B and V7-8 A, which a competent bot would not do, so the weapon baseline is not yet competent against guards and the guard loops are part 2.
The baseline-4 and disguise bots play on the candidate engine unchanged (spk1), and still strike a downed body (their spent strikes are wasted frames); they are not weak, but not protected-aware either (#273 limits the fix to the sword bot).
Memory or compute asymmetry: the bots keep small per-controller memory (spk3 stores the decision it last saw a figure down); disclosed in `agents/hold_aware.py`, not in `MACROS.md`.

## Reward and training method
n/a: no training, reward or trainer change.

## Checkpoint reproducibility
SHA-256 of `agents/rl/weights/ppo-scroll-run-3.json` is checked by `load_checkpoint` at every start (recomputed value equals the brief's); the weights file is byte-identical between be6afaf and 1c9a5e1. The TR-2 pure-Python parity and same-seed tests were not re-run beyond the listed files.

## Train / held-out separation
The three new scripts name no held-out path (tested by a source scan, `test_scripts_name_no_heldout_path`); `tr2_eval.refuse_h7_path` still rejects held-out paths; the starts used are the 40 development starts; sampled seeds 60000 to 60019 are the TR-2 development seeds, not held-out. H6 and H7 were not opened or run. In-sample dominance:
the 64 training combos are in-sample for TR-2; only the 16 V7 duels are out of sample, and I say "development" every time.

## Evaluation validity and confounds
Greedy rows (one deterministic game per condition at seed 10000) are the primary table; the sampled arm repeats conditions across 20 seeds and is descriptive. Bot behaviours are deterministic, so n is the number of start x seat cells; mirror rows duplicate. The be6afaf
engine runs spk2/spk3 files that were written for the candidate; this is a labelled bridge, not a historical result. All reverts are in-memory text edits whose label says "variant"; the "all-reverted" variant reproducing be6afaf exactly is the control that shows nothing else differs. No tuning against held-out was done. Failed and weak
results are reported as they are, including TR-2 losing most conditions against the weapon bots on the candidate. Confounds: 40 development starts (not the two tuning starts alone), nearest-figure targeting, the random stream shared by games with the same engine seed, bots that strike a downed body.

## Local inference performance
Not measured (no inference code changed; `agents/rl` byte-identical). Throughput of the evaluation harness incidental: about 7 to 17 games per second per process on this Mac with three processes running (measured).

## Replay and fallback
Fallbacks 0 and policy errors 0 in every row of every cell; none aborted; the labelled WAIT fallback path was not exercised.

## Training-run readiness
Not ready, and not asked: no retraining is proposed or run here. Note for the final re-measurement: after PT-7 part 2 repeat Table 5 with the guard hunk added, report the engine effect and the bot effect separately, and decide with Saad whether TR-2 stays a "pre-rules" checkpoint or is retrained (Saad's approval; not mine).

## Requested next action
Orchestrator: Gate 3; record N1 to N6; decide with Saad whether the TR-2 drop (N1) is acceptable for the final measurement plan. Not done by me: no full suite, no browser build, no held-out, no replay re-test.
