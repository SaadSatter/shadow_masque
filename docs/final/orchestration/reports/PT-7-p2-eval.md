---
handoff_id: HO-PT-7-p2-eval
task_id: PT-7-p2-eval
date: 2026-12-08
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/PT-7-p2-qa2-qa.md@c86474b (gate/PT-7-p2-qa2); docs/final/orchestration/reports/PT-7-p2-qa.md@09ba565 (gate/PT-7-p2-qa); docs/final/orchestration/tasks/PT-7-p2-eval.md (main)
source_branch: gate/PT-7-p2-eval
source_commit: base c86474b (engine 569169c, spk4 3412234); the report commit is returned in the final message
reviewed_commit: c86474b against 8babd41
verdict: ACCEPT WITH NOTES
---

# PT-7-p2-eval: evaluation-specialist report (Gate 2)

Status: done. ALL RESULTS ARE PROVISIONAL (development starts only; the final re-measurement on the integrated
commit comes later). `evaluation/heldout/**` was not opened, H7 was not run, nothing was trained, no `--live` call
was made. Every number is labelled with the engine and the bot name and version. Engine labels: `pre-8babd41` is
`pop/guards.py` and `pop/versus.py` exactly as at 8babd41 (before guard combat, read with `git show`);
`cand-c86474b` is the working tree at c86474b (engine files from 569169c). Bots: baseline-4-spk1, baseline-disguise-spk1,
baseline-weapon-spk1, -spk2, -spk3, -spk4 (versions spk1 to spk4). `lurk` is not merged, so it is not measured.

## Verdict
ACCEPT WITH NOTES. No leak, no determinism fault, no fallback, policy error or aborted game in 24,960 TR-2 games
(plus 160 probe games), the checkpoint loads with its SHA-256, the observation key paths and the legal-action
vocabulary gain nothing from guard hearts. Notes the orchestrator needs:
- N1 (main): guard combat gives TR-2 itself a new sweep-the-guard loop in sampled play. The loop is 2 distinct
  sampled episodes of 800 on 8babd41 and 9 of 800 on the candidate (about 0.25 percent to 1.1 percent); 22 of the
  28 candidate loop rows end as 3,600-frame draws. Greedy play shows none new. It is the same loop that QA found for
  spk2 and spk3, now reachable by the policy. spk4 fixes the bot side only (section 2).
- N2: effect on TR-2 results is small and positive in this table (greedy 0.402 to 0.438 over six bots). Spike,
  guard and stabbed deaths of TR-2 are essentially unchanged; guards now down the scripted bots more often.
- N3: the QA N2 question (spk4 lunging a risen disguised rival) never happened in the development starts and gives
  spk4 no information.
- N4: uniform takes are fewer (879 games with a take to 336) and later (median first frame 93 to 243), as expected.
- N5: the greedy seat gap is the known one-seed artifact; the sampled arm flips it.

## Work completed
Read both QA handoffs and the brief. Built `evaluation/pt7_p2_eval.py` (reuses `tr2_eval.play_game` and
`pt6_eval`/`pt7_p1_eval` unchanged; adds spk4, counts guard attacks, standing hits on a guard, hits by guards on
rivals, uniform takes, who downed a guard (by observing the tick), and the QA N2 event with ground truth; builds
engine variants from source text in memory), `evaluation/pt7_p2_probe.py` (hidden-info and determinism probe),
`tests/test_eval_pt7_p2_eval.py` (5 tests). No gameplay, encoder, trainer, bot or success-criterion file was edited
(`git diff 8babd41 c86474b -- agents/rl tools/rl pop/observation.py pop/interface.py pop/seats.py pop/versus_runner.py
pop/trace.py` is empty; weights SHA-256 254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab, `ppo-scroll-run-3`, TR-2).

Games (80 development conditions = 64 training combos and 16 V7 duels, 40 distinct starts, both seats; greedy arm
engine seed 10000, sampled arm seeds 60000 upward):
- `pre-8babd41` and `cand-c86474b`, 6 bots each, greedy plus 10 sampled seeds: 5,280 games per engine.
- Six in-memory reverts on the candidate, 6 bots, greedy plus 4 sampled seeds: 2,400 games per variant.
- Reproducibility: the two main cells were run twice; all 5,280 final-state hashes agree per engine (0 differences).
- Check on the harness: `pre-8babd41` greedy against the three spk1 bots, spk2 and spk3 gives 39/35/6, 44/30/6, 25/53/2,
  27/49/4, 29/49/2, exactly the "candidate" cells of PT-7-p1-eval, so engine, bots and harness reproduce across sessions.

## Paths
- `evaluation/pt7_p2_eval.py`, `evaluation/pt7_p2_probe.py` (new)
- `tests/test_eval_pt7_p2_eval.py` (new)
- this report
- Scratch (not committed): `/private/tmp/claude-501/s/244113509349/scratchpad/ev2/{base,none,all-reverted,no-hearts,no-turn,no-push,no-stagger,no-walkback}.jsonl`, `an*.py`. Row-file SHA-256 prefixes (rows hold wall time, so a rerun differs byte for byte; compare `state_hash`): base e5315c94, none eb1afc1e, all-reverted cf4429e7, no-hearts eb8fa758, no-turn 5ee6ca06, no-push e2a08471, no-stagger baa1f051, no-walkback 9dbfb3c6.
- Regenerate: `uv run --all-extras python -m evaluation.pt7_p2_eval run --engine LABEL --variant none|base|no-hearts|no-turn|no-push|no-stagger|no-walkback|all-reverted --bots b4s1,diss1,wpns1,wpns2,wpns3,wpns4 --reps 10 --out FILE` (resumable, about 8 minutes per 1,000 games under load), then `report|loops|combat|perstart|paired FILE`.

## Acceptance criteria -> evidence
| # | Brief item | Met | Evidence |
| --- | --- | --- | --- |
| 1 | TR-2 aggregate and per start vs 6 bots, pre vs candidate; W/L/D, spike and guard deaths, draws, seat asymmetry, uniform takes | yes | Tables 1 to 3 |
| 2 | Guard loops (TR-2 or any bot), TR-2 repeated sweeps | yes | Table 4, N1 |
| 3 | Attribution by in-memory revert; spk3 to spk4 | yes | Table 5 |
| 4 | Hidden info, determinism, checkpoint | yes | Leak findings, Determinism |
| 5 | QA N2: spk4 lunging a risen disguised rival | yes | Table 6 |

## Table 1: TR-2 (greedy arm, 80 games per cell) against each bot, pre-guard-combat vs candidate
Every cell: 0 fallbacks, 0 policy errors, 0 aborted. Wilson 95 percent on games. Mirror starts make n smaller than it looks, so the intervals are optimistic.

| Bot (version) | 8babd41 W/L/D | win rate [Wilson] | candidate W/L/D | win rate [Wilson] | TR-2 spike / guard / stabbed deaths (cand; 8babd41) | time-up draws (cand; 8babd41) | bot deaths by guard (cand; 8babd41) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| baseline-4-spk1 | 39/35/6 | 0.487 [0.381, 0.595] | 42/31/7 | 0.525 [0.417, 0.631] | 15 / 4 / 12; 15 / 4 / 16 | 7; 6 | 7; 4 |
| baseline-disguise-spk1 | 44/30/6 | 0.550 [0.441, 0.654] | 41/30/9 | 0.512 [0.405, 0.619] | 14 / 4 / 12; 12 / 4 / 14 | 9; 6 | 7; 10 |
| baseline-weapon-spk1 | 25/53/2 | 0.312 [0.222, 0.421] | 34/46/0 | 0.425 [0.323, 0.534] | 13 / 4 / 29; 13 / 4 / 36 | 0; 2 | 3; 0 |
| baseline-weapon-spk2 | 27/49/4 | 0.338 [0.243, 0.446] | 29/47/4 | 0.362 [0.266, 0.472] | 13 / 3 / 31; 13 / 3 / 33 | 4; 4 | 5; 1 |
| baseline-weapon-spk3 | 29/49/2 | 0.362 [0.266, 0.472] | 32/46/2 | 0.400 [0.300, 0.510] | 13 / 3 / 30; 13 / 3 / 33 | 2; 2 | 5; 1 |
| baseline-weapon-spk4 | 29/51/0 | 0.362 [0.266, 0.472] | 32/48/0 | 0.400 [0.300, 0.510] | 15 / 3 / 30; 15 / 3 / 33 | 0; 0 | 7; 3 |
| all six | 193/267/20 | 0.402 [0.359, 0.447] | 210/248/22 | 0.438 [0.394, 0.482] | 83 / 21 / 144; 81 / 21 / 165 | 22; 20 | 34; 19 |

Paired by game (greedy, 80 per bot): the changes are scattered. Weapon bots lose more games to TR-2 (loss to win against weapon-spk1: 10, win to loss 2; spk2: 2 and 2; spk3: 5 and 2; spk4: 5 and 2). Against the two spk1 baselines the flips cancel and a few wins become draws (baseline-disguise-spk1: 5 win to draw, 3 win to loss, 2 loss to win).
Sampled arm (10 seeds, 4,800 games per engine): 8babd41 2186W/2507L/107D (0.455 [0.441, 0.470]); candidate 2431W/2274L/95D (0.506 [0.492, 0.521]); TR-2 deaths by spikes 920 to 923, by guard 237 to 240, by stabbing 1342 to 1099; bot deaths by guard 252 to 362.
Reading: TR-2 does not die more to guards or spikes under guard combat; the bots do die to guards more (the guard now fights back after being hit), and the sampled win rate moves up by 5 points. No claim of strength follows: TR-2 was trained before this rule, so a retraining question is open (PT-7-p1-eval N1 stands).

## Table 2: guard hits, one-heart hits and time-up draws (extended metric; `evaluation/monitors.py` counts only downed/knocked_down)
All arms (5,280 games per engine), counted by wrapping `Duel._hit_guard` and `Duel._hit`, not by reading hearts from observations.

| Measure | 8babd41 | candidate |
| --- | --- | --- |
| Standing hits on a guard (one heart each) | 0 (no hearts) | 2,750 (0.52 per game) |
| Hits on TR-2 by a guard (events, incl. non-fatal) | 1,342 in 755 games | 1,361 in 776 games |
| Hits on the bot by a guard | 3,238 in 2,416 games | 3,793 in 2,529 games |
| Time-up draws, all arms | 127 | 117 |
| Time-up draws with more than 30 guard attacks | 11 | 28 |
| Time-up draws where TR-2 downed one guard 5 or more times | 5 | 22 |

Draws fall overall (127 to 117) but loop-type draws rise (11 to 28 with more than 30 guard attacks): the reduction is in non-loop draws, most likely duels that now end sooner.

## Table 3: seat asymmetry and uniform takes
| | 8babd41 | candidate |
| --- | --- | --- |
| Greedy win rate, TR-2 seat A / seat B (240 each) | 0.350 / 0.454 | 0.404 / 0.471 |
| Sampled win rate, seat A / seat B (2,400 each) | 0.478 / 0.433 | 0.536 / 0.477 |
| Games with a uniform take, all arms (of 5,280) | 879 | 336 |
| Median frame of the first take | 93 | 243 |
| Takes by TR-2 / by the bot | 15 / 881 | 6 / 330 |
| Games with a take, greedy (of 480) | 76 | 33 |

The greedy seat gap is the same direction on both engines and the sampled arm reverses it: one fixed seed (10000), not a seat effect (as PT-7-p1-eval N4). Takes are fewer and later, as expected: a downed guard now needs a second hit, and the guard gets back up.

## Table 4: guard loops
A "loop" is a game in which one guard is downed 20 or more times by the same seat, or with more than 30 guard attacks. Per bot (880 games each; guard attacks over 30 / time-up draws):

| Bot | 8babd41 | candidate |
| --- | --- | --- |
| baseline-4-spk1 | 3 / 36 | 8 / 32 |
| baseline-disguise-spk1 | 8 / 40 | 5 / 37 |
| baseline-weapon-spk1 | 3 / 12 | 9 / 12 |
| baseline-weapon-spk2 | 17 / 18 | 17 / 15 |
| baseline-weapon-spk3 | 10 / 12 | 12 / 12 |
| baseline-weapon-spk4 | 0 / 9 | 4 / 9 |

The bot rows mix the bot with TR-2: a loop in which TR-2 alone sweeps the guard is counted under every bot that plays the same TR-2 game (the bot never meets the guard). Isolating the seat that downs the guard:
- TR-2 sweeps one guard 20 or more times: 8babd41 5 rows, 2 distinct sampled (start, seat, seed) episodes (V7-5 A 60002, V7-7 A 60001), both draws; candidate 28 rows, 9 distinct episodes of 800 (p13l A seeds 60002, 60003, 60009 and B 60007, V7-3 B 60003, p08l A 60005, V7-5 A 60002, V7-7 A 60001 and 60004). Result: 22 draws, 6 losses. All are sampled arm; none in the greedy arm. Rate per distinct sampled episode: 2/800 to 9/800 (0.25 to 1.1 percent), Wilson for 9 of 800 about [0.6, 2.1] percent. A typical loop: 3,600 frames, 170 guard attacks (about one per 21 frames), the guard downed 84 times.
- TR-2 downs a guard 5 or more times (not necessarily a loop): 145 to 169 games of 5,280. V7-5 B and V7-7 B (54 and 66 games, TR-2 sweeping the guard on a V7 duel) are the same on both engines, so this part is not new.
- A bot downs a guard 5 or more times: 130 to 120 games (8babd41 to candidate: spk2 32 to 33, spk3 32 to 31, spk4 0 to 0, the three spk1 bots together 66 to 56).
- spk4: 0 games with a guard downed 5 or more times by spk4, against 31 to 33 for spk2 and spk3 (candidate) (QA found 0 of 156 with more than 30 guard attacks; here 4 of 880 candidate games exceed 30, all TR-2 loops, not spk4).
So guard loops are not a bot-only problem: the policy itself falls into the loop in about one sampled episode in a hundred. Whether that matters is a Gate 3 and Saad call (a rule or monitor change, or retraining, or accept). I have not tuned anything against it.

## Table 5: attribution by in-memory revert (diagnostic only; greedy 480 plus 4 sampled seeds x 6 bots = 1,920; engine files not edited)
Engine final-state hash identity is the strongest check, per game over 2,400 games.

| Variant | Greedy W/L/D | Sampled W/L/D | time-up | TR-2 loops (20 or more) | bot guard deaths | final state = candidate | final state = 8babd41 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 8babd41 (pre) | 193/267/20 | 888/1018/14 | 34 | 5 | 96 | 1632 / 2400 | 2400 / 2400 |
| candidate | 210/248/22 | 1028/876/16 | 38 | 18 | 168 | 2400 / 2400 | 1632 / 2400 |
| no-hearts (guard knocked out by the first hit) | 193/267/20 | 888/1018/14 | 34 | 5 | 96 | 1632 | 2400 |
| all-reverted (no hearts, no turn) | 193/267/20 | 888/1018/14 | 34 | 5 | 96 | 1632 | 2400 |
| no-turn (#278 knockdown turns a guard) | 210/248/22 | 1028/876/16 | 38 | 18 | 168 | 2400 | 1632 |
| no-walkback (#278) | 210/248/22 | 1028/876/16 | 38 | 18 | 168 | 2400 | 1632 |
| no-push | 173/293/14 | 1033/868/19 | 33 | 9 | 125 | 1711 | 1632 |
| no-stagger | 208/253/19 | 1043/856/21 | 40 | 21 | 197 | 1898 | 1632 |

Reading:
- The hearts rule is the whole change: reverting only the two `_hit_guard` call sites reproduces 8babd41 in every one of 2,400 games, and the full revert of the PT-7-p2 behaviour does too (this also validates the in-memory revert as equivalent to the old engine).
- The #278 turn on knockdown and the walk-back to post change no game at all in these 2,400 (final states identical to the candidate).
- The one-cell push and the 12-frame stagger do move results: removing the push cuts TR-2 loops from 18 to 9 and greedy wins from 210 to 173; removing the stagger leaves results close but more bot guard deaths. These are diagnostics, not a rule proposal.
- spk3 to spk4 on the candidate (same TR-2, same engine): greedy 32/46/2 to 32/48/0, sampled 383/407/10 to 401/390/9 (800 each); time-up 12 to 9, all of spk4's remaining time-up draws are TR-2 loops. spk4 does not change who wins; it removes the bot-side loop (QA qa2 table: 27 versus 41 draws on its harness).

## Table 6: QA N2, spk4 lunges a risen guard that might be a disguised rival
Counted by wrapping spk4's executor (`LungeAwareWeaponExecutor._attack`): each decision where spk3's choice was SWEEP and spk4 chose a lunge or stance change, with the target classified by ground truth read from the duel (which the bot cannot see).
- Candidate, 880 spk4 games (greedy and sampled): 125 decisions in 55 games; 125 on a real guard, 0 on a disguised rival, 0 on an undisguised rival. On 8babd41 the same 125, 125, 0, 0.
- The opponent of spk4 in these games is TR-2, which took a uniform in 6 of 5,280 candidate games, so the case is essentially not exercised. QA could not exercise it at game level either.
- Information: the spk4 decision is a function of its own observation (`kind`, `posture`, the cells it saw knocked down); `kind == "guard"` is also what a disguised rival shows (R-V18), so the rule treats them alike and cannot tell them apart. `test_spk4_source_reads_no_private_state` (QA) passes, and the probe shows the legal vocabulary and observation key paths unchanged. No identification of a disguise follows. The behavioural side effect is that a disguised TR-2 that has been knocked down and risen would be lunged rather than swept. No evidence it occurs; no action needed.

## Tests run
```
uv run --all-extras pytest -q -p no:cacheprovider tests/test_eval_pt7_p2_eval.py tests/test_eval_pt7_p1_eval.py
9 passed in 0.46s
```
No full suite run (a Tech Lead suite ran in parallel; my files are measurement scripts and one small test file only). Harness runs: 24,960 TR-2 games and 160 probe games, 0 fallbacks, 0 policy errors, 0 aborted.

## Findings
[note] N1 as above: TR-2 sampled-play guard loop, 2 to 9 distinct episodes of 800. Reproduction: `uv run --all-extras python -m evaluation.pt7_p2_eval run --engine cand --variant none --bots b4s1 --reps 10 --out F` then filter rows with `gkd_by_tr2_max >= 20` (for example `train/p13l/A/b4s1/S1/60002`, 3,600 frames, 170 guard attacks, 84 guard downs). The same row on `--variant base` is a win or loss at about frame 500 to 570. Cause by revert: the hearts rule (all-reverted removes all 18 candidate loop rows in the 2,400-game set); the push is half of it (18 to 9).
[note] N2 the new loops are mostly bot-independent: when the other seat never meets the guard, the same TR-2 loop repeats under every bot (same seed, same state trace), so per-bot tables over-count it; use the distinct-episode count. One exception: V7-7 A seed 60004 loops (63 downs, draw) or not (23, loss) depending on the bot.
[note] N3 Wilson intervals overlap everywhere in Table 1; per-cell differences are not individually significant except weapon-spk1 (0.312 to 0.425 greedy) and the aggregate sampled 0.455 to 0.506.
[note] N4 M1 (QA): `Guard.snapshot()["invulnerable"]` is evaluator-only; the probe confirms it never reaches an observation.
No defect found in the production code under review. No handoff to the Bug Fix Agent.

## Leak findings
None found. Probed:
- Source scan: `_hearts`, `_stagger`, `_displaced`, `GUARD_HEARTS`, `take_hit` appear only in `pop/guards.py`, `pop/versus.py` and tests/evaluation; `play.py` has only `episode_hearts` for the rival hit points that were already public. `git diff 8babd41 c86474b` over `agents/rl tools/rl pop/observation.py pop/interface.py pop/seats.py pop/versus_runner.py pop/trace.py` is empty.
- Runtime: over the 80 development conditions (7,644 decisions, both seats, spk4 vs baseline-4-spk1) the observation key-path set on the candidate (73 paths, digest 2519888cc77e08c8) is a strict subset of the one on 8babd41 (76, digest 6f4a4e316afe9e24); the 3 paths only in the older run are `/suspicion[]/{col,level,row}`, which depend on what happens in the games and are not guard-combat fields. No path contains "heart", "stagger" or "displaced". The legal-action vocabulary (21 actions) has the same digest on both engines (ac6fcbba70946296); the candidate has no tuple the older engine lacks.
- Seat observations never carry guard hearts, so hearts cannot reach the encoder. (QA's two snapshot tests, M1 and the byte-equal snapshot test cover the evaluator side.)

## Determinism and replay
Both main cells repeated: 5,280 of 5,280 final-state hashes equal per engine. The probe plays every condition twice: 0 nondeterministic pairs and 0 aborted in 80 conditions on each engine. The all-reverted and no-hearts variants reproduce the old engine hash in all 2,400 games. Replay of a two-seat trace was not re-run (no recorded trace file in scope; the runner and `pop/trace.py` are byte-identical to 8babd41).

## Baseline fairness
spk4 has the same observation and macro affordances as spk3 and spk1 (it subclasses the spk3 executor, reads only its own observation, adds one lunge rule). It is a change for a guard that rises with a heart left, not a handicap; spk2 and spk3 remain in the table unchanged. Memory (a per-cell "seen knocked down" set) is the same as spk3's. No new disclosure needed beyond `MACROS.md`.

## Reward and training method
No training done. `agents/rl/**`, `tools/rl/**` and the weights are byte-identical to 8babd41 (checked by diff and by weights SHA-256). TR-2 was trained before guard combat, so these measurements are of a policy that has never seen a guard with two hearts. Open question for Saad: whether TR-2's guard behaviour (N1) is a reason to retrain after the final rule set.

## Checkpoint reproducibility
`T.load_checkpoint` loaded `ppo-scroll-run-3` with SHA-256 254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab in every run; it refuses any other hash. Not re-trained and not re-verified for same-seed weights (out of scope here).

## Train / held-out separation
The new scripts name no held-out path (`tests/test_eval_pt7_p2_eval.py` scans for `heldout/` and `H7_PATH`); the held-out set and H7 were not opened; only the 80 development conditions were used. Nothing was tuned against any result in this report.

## Evaluation validity and confounds
- 6 of 6 bots against one TR-2 policy on 40 development starts; greedy n=80 per cell with fixed seed 10000 (mirror starts duplicate), sampled arm 10 seeds (reps 4 for the revert table).
- A loop in which only TR-2 meets the guard repeats under every bot (N2): per-bot loop counts overstate the number of independent events; distinct-episode counts are given.
- Counting hits through wrappers sees `_hit` calls with reason `died:guard`, which includes non-fatal hits and hits on a hit-invulnerable body filtered out; `guard_hits` rows are events, not hearts lost. Rival hearts lost per game are in each row (`hearts_lost`) and were not analysed further.
- Attribution of a guard knockdown to a seat is by "the attack that resolved this tick"; 3 of 10,560 rows have an unattributed knockdown (both seats or none).
- The in-memory reverts are diagnostics: they do not say what a different rule should be.
- Provisional: later engine and bot changes will need a re-measurement on the integrated commit.

## Local inference performance
Not measured in this task (no inference or encoder change; `agents/rl/**` byte-identical). Wall time per game in the harness was about 0.07 s on this machine under load.

## Replay and fallback
Fallbacks 0, policy errors 0, aborted 0 in 24,960 games and 160 probe games. The labelled fallback was not triggered, so it was not exercised here.

## Training-run readiness
Not ready, and not asked: the final rule set (guard combat and its bots) is not yet integrated. Retraining is a separate approval; I recommend measuring the TR-2 guard loop (N1) on the integrated commit before Saad decides whether to retrain.

## Unresolved findings
N1 (a decision, not a defect). Nothing blocking.

## Requested next action
Orchestrator: Gate 3 with N1 shown to Saad. Final re-measurement on the integrated commit, same command line; spk4 as a new baseline is acceptable from this gate (no leak, no loop of its own).

## Student decision required
None.
