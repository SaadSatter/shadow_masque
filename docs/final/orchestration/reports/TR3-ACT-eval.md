---
handoff_id: HO-TR3-ACT-eval-evaluation-specialist
task_id: TR3-ACT-eval
date: 2026-12-09 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/TR3-ACT-eval.md@ee8a14c; DECISION-292-TR3-2026-12-09.md@ee8a14c; reports/TR3-ACT-ml.md@b50bf5f; reports/TR3-KICKBOT-tech-lead.md@cea972c; reports/TR3-ACT-r1-ml.md@371df95; reports/TR3-ACT-qa.md@8220292 (gate/TR3-ACT-qa)
source_branch: gate/TR3-ACT-eval
source_commit: 371df95079656b623e3b693eddafe89a4f835589 (reviewed code; my files are the commit after it)
reviewed_commit: 371df95079656b623e3b693eddafe89a4f835589 (origin/ml/TR3-ACT; code 69c7b6a), base d312a56
verdict: ACCEPT WITH NOTES
scope: Gate 2 on the TR-3 vocabulary, encoder, kick bot baseline-kick-v1, KickMeter and the #292.2 mix
next_action: orchestrator Gate 3; Bug Fix on defect D1 (KickMeter disarms) inside the trainer-wiring task; no TR-3 training before Saad's approval of the frozen commit and configuration
student_decision_required: no
---

# TR3-ACT-eval: evaluation-specialist report

Status: done. No training, no optimiser step, no H7, no `--live`, `evaluation/heldout/**` not opened (a grep of my files for `heldout` returns nothing), `agents/rl/weights/**` untouched, `../sm-play-rc4`, `../sm-play-rc5` and servers untouched. All games are the 8 `TUNING_STARTS` ground pairs (the tuning split), never a held-out scenario. Production code, encoder, trainer and criteria are unedited.

## Work completed
Read the four reports and #292 at their commits, then ran independent probes on 371df95: engine-level early/middle/late flip-cancellation kicks (standing and running) and a TR-3 seat's real presses; a cause analysis for the missing middle presses; 800 kick-bot duels against five opponents with the meter; a 1,152-game byte comparison of every legacy controller against d312a56; a knowledge-boundary probe of the 12 new features, the TR-3 masks and the kick bot. Found one real defect (D1) in `KickMeter` and several things the numbers must be read with.

## Paths
New, all mine: `evaluation/tr3_act_eval.py` (harness), `evaluation/tr3_act_phases.py`, `tr3_act_legal.py`, `tr3_act_boundary.py`, `tr3_act_disarm.py`, `tr3_act_armed.py`, `tr3_act_subst.py`, `tr3_act_summarise.py`, `tests/test_eval_TR3_ACT.py` (14 pass, 1 strict xfail for D1), result files in `evaluation/results/tr3_act_eval/` (`parity_base.json`, `parity_head.json`, `matches*.json`, `grid.json`, `bot_asked.json`, `left.json`, `tr3seat_phases.json`, `boundary.json`, `legal.json`, `armed.json`, `summary.md`).

## Acceptance criteria → evidence
| # | Criterion (brief, #292.4) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Explicit early, middle and late flip-cancellation kicks, standing and running, for the kick bot and a TR-3 seat; why no middle presses | Met; cause found | section A |
| 2 | Kicker uses only legal actions and its own observation, independent probe | Met | section B |
| 3 | Kick bot vs TR-2, spk4, baseline-4, disguise, lurk: win rate with kick counts, seats swapped, several seeds; KickMeter 60-frame window reviewed | Met, with defect D1 | section C |
| 4 | TR-2 unchanged; legacy opponents identical vs d312a56 | Met | section D |
| 5 | No hidden information in the 12 new features or masks | Met | section E |

## A. Early, middle and late flip-cancellation kicks (#292.4, item 1)
**Engine, no controller** (`tr3_act_phases.grid`, `grid.json`): KICK pressed at every move frame of a standing flip (`JUMP_RIGHT`, 12 frames) and a running flip (`RUN_JUMP_RIGHT`, 8 frames), rival 1 to 6 cells ahead, only when the engine lists KICK. Thirds of the flight: early, mid, late.

| flip | early | middle | late |
| --- | --- | --- | --- |
| standing, 12 frames | frames 1-4: KICK not legal (no early press exists) | frames 5-6 not legal; 7-8 legal, hits at distance 2, 3, 4 | 9-12 legal, hits at 3, 4 |
| running, 8 frames | 1-2 legal, hits at 2, 3, 4 | 3-5 legal, hits at 3-4, 3-5, 4-6 | 6-8 legal, hits at 5, 6 |

So mid and late presses exist and knock a rival down in both flips; early exists for the running flip only. Pinned by `test_engine_lists_kick_exactly_in_the_documented_windows` and `test_a_kick_pressed_at_each_phase_of_each_flip_knocks_a_rival_down`.

**Kick bot, asked at every legal frame** (`bot_asked_at`, `bot_asked.json`; the bot is handed its observation by hand, off the 6-frame cadence): every action legal; standing flip: 6/6 mid presses and 8/12 late; running: 6/6 early, 5/9 mid, 0/9 late (no late press at distance 2 to 4 because the late kick lands at 5 or 6); **25 of 25 KICKs pressed knocked the rival down**. The bot's press rule is correct at the middle; it presses and it lands.

**Why no middle presses in real duels** (cause, `left.json`): in 1,017 planner calls across 5 opponents x 32 starts x 3 seeds, the frames left in the move the flip is queued behind (`left`) were 0 in 897 calls, 6 in 90, 2 in 29, 3 in 1. `plan_flips` can only offer a middle press when `left` is 4 or 5 (standing) or 3 to 5 (running); duel decisions fall on move boundaries (the runner asks every 6 frames, moves are 6 or 12 frames), so it offered early 987 times, late 222 and middle 0. Presses taken: 289 early (running flip, flip frame 2 of 8) and 44 late (standing, frame 12 of 12); 0 middle. It is not legality (middle is legal, grid above), not the press rule (above) and not a planner bug: it is cadence phase-lock, as KICKBOT's report suspected. The standing flip's first legal frame is 7, so at 6-frame decisions it can only press at frame 12. #292.4 says this does not automatically require a redesign; I do not recommend one: a middle press would need the bot to be asked off-cadence, which is an engine/runner-level change, not a bot change. Consequence for TR-3 training (not a defect): no opponent in the pool ever shows the learner a middle-flip kick.

**TR-3 seat** (`tr3seat_phases.json`): 4 random, never-trained nets with a +3.0 KICK bias, 32 starts x 3 opponents each = 384 games: 101 KICKs sent: 87 standing frame 12/12, 10 running frame 8/8, 2 at 10/12, 2 running frame 2/8: 99 late, 2 early, **0 middle**. Same cause: the macro sends `JUMP_<dir>` at a decision and `KICK` at the first decision whose legal list has it, which is frame 12. A trained TR-3 seat can therefore reach early or middle only from a flip started by another macro, which the mask permits. This bounds what H7 can say about TR-3 kicks: the vocabulary expresses late standing kicks natively and middle kicks essentially not. A note, not a defect.

## B. Legality and own observation of the kicker (item 2)
Independent of QA's probe (`tr3_act_legal.py`, `legal.json`): kick bot vs the 5 opponents, 32 starts, 2 seeds = 320 games, 7,326 decisions: **0 illegal actions** (every action `WAIT` or in that decision's legal list), 222 KICKs sent, **0 sent outside a flip, 0 not in the legal list**, 0 invalid inputs, 0 fallbacks, 0 aborted games. `replaced_inputs` for the kicker's seat is 922: the engine's "latest press wins" counter (`pop/versus.py:854`, VERSUS_SPEC 2.1), a legal input superseded by a later one; legacy bots show the same counter. Tracking-dict probe (`boundary.json`): imports of `agents/kick_bot.py` are `agents.*` and `pop.seats` only (no engine, runner, random, time, network); every key it reads is in its own observation (`me`, `figures`, `tiles`, `state`, `swords`, `view`, `edges`, `room`, `kid`), nothing else. Deterministic: two runs of the same match set are identical (`matches.json` equals `matches_w60.json`, a separate run).

## C. Kick bot vs five opponents, seat-swapped (item 3)
5 opponents x 32 starts (8 pairs x 2 seats x 2 start orders) x 5 seeds (10000-10004) = 800 games; kicker's wins, losses, draws; 0 draws, 0 fallbacks, 0 aborted anywhere. Opponents as in the TR-3 pool: TR-2 greedy (`ai`), `baseline-weapon-spk4`, `baseline-4-spk1`, `baseline-disguise-spk1`, `lurk`. The seed barely changes a duel (the engine rng matters only for the disarm roll and guard behaviour): 16 of 160 start configurations changed result with the seed, so the independent sample is **32 starts per opponent**, not 160; I give Wilson 95 percent intervals on both and the 32 is the one to trust.

| opponent | W / L / D (160 rows) | kicker win rate, rows | kicker win rate, 32 starts | starts the seed changed |
| --- | --- | --- | --- | --- |
| TR-2 | 62 / 98 / 0 | 38.8% [31.5, 46.5] | 37.5% [22.9, 54.7] | 6 |
| spk4 | 70 / 90 / 0 | 43.8% [36.3, 51.5] | 43.8% [28.2, 60.7] | 2 |
| baseline-4 | 62 / 98 / 0 | 38.8% [31.5, 46.5] | 37.5% [22.9, 54.7] | 2 |
| disguise | 70 / 90 / 0 | 43.8% [36.3, 51.5] | 43.8% [28.2, 60.7] | 0 |
| lurk | 32 / 128 / 0 | 20.0% [14.5, 26.9] | 18.8% [8.9, 35.3] | 6 |

Kicks (all 160 rows per opponent; "knockdown" = the opposing rival, not a guard; meter as shipped, 60-frame window):

| opponent | kick attempts | rival knockdowns | knockdown / attempt | guard knockdowns | damage after kick | disarms (meter, see D1) |
| --- | --- | --- | --- | --- | --- | --- |
| TR-2 | 107 | 25 | 23.4% [16.4, 32.2] | 80 | 29 | 0 |
| spk4 | 100 | 10 | 10.0% [5.5, 17.4] | 90 | 20 | 0 |
| baseline-4 | 82 | 2 | 2.4% [0.7, 8.5] | 80 | 4 | 0 |
| disguise | 80 | 10 | 12.5% [6.9, 21.5] | 70 | 0 | 0 |
| lurk | 189 | 17 | 9.0% [5.7, 13.9] | 131 | 9 | 0 |

By kicker seat (A against B) the counts are close (full table in `summary.md`), so there is no seat effect worth a claim. Reading the table honestly:
- The kicker loses most duels to all five opponents (19 to 44 percent wins). It is a training-pool opponent, not a strong player, and I make no strength claim (KICKBOT said the same).
- Most of its kicks land on **guards** (guard knockdowns exceed rival knockdowns for every opponent); only 64 of the 558 kick attempts in the 800 games knocked down the other rival. The bot targets guards that show a tell (suspects), so against baselines that stay out of its row it mostly kicks guards. A learner meets a kick aimed at itself in roughly one duel in five against TR-2 and one in 16 against spk4 (22/160 and 10/160 games with a rival knockdown). If TR-3 is meant to learn to meet and use dive kicks, the 20 percent share supplies few kicks aimed at the rival. This is a pool-design observation for Saad and the ML Agent, not a defect.
- A rival knockdown is not a win by itself: the kicker won 18 of 22 such games against TR-2, 10 of 10 against spk4, 2 of 2 against baseline-4, **0 of 10 against disguise**, 6 of 16 against lurk. (Counts of games, mostly repeats of the same duels across seeds.)
- Kick success is not the same as win rate and the two are reported side by side as #292.4 asks.

**D1 [major, KickMeter, needs Bug Fix]: disarms are never counted in a runner-driven game.** `metered_episode_factory` replaces `Duel.drop_sword` on the Duel that exists when the factory returns. `VersusRunner` then calls `ep.reset(seed)` (`pop/versus_runner.py:314`), and `VersusEpisode.reset` builds a new Duel (`pop/versus.py:1503-1506`), so the patch is lost and `disarms_by_kick` and `disarms_other` stay 0 whatever happens. Reproduction: `uv run pytest tests/test_eval_TR3_ACT.py -q` runs a staged kick on an armed rival: without the reset the meter agrees with the engine (200 seeds: engine dropped 53, meter counted 53, 26.5 percent against the 25 percent roll); with the runner's reset the meter counts none (strict xfail `test_kickmeter_counts_disarms_after_the_runners_reset`, remove the mark when fixed). In the 800 real games, engine truth (`tr3_act_armed.py`, sword state before and after each kick knockdown): 64 rival knockdowns, victims holding a drawn sword in 44, and **6 disarmed during a kick**, while the meter reports 0. Knockdowns and damage are unaffected (they read `ep._duel` on every tick; `test_kickmeter_knockdowns_survive_the_reset...`). The column of zeros above is therefore an artefact, not a finding. Expected: `drop_sword` hooked on the live Duel after every reset (for example re-wrap in `tick` when `ep._duel` changed), plus a test that goes through `VersusRunner`. QA's and the ML Agent's "does not change the game" test does not exercise disarms. Training is unaffected (the meter is outside the reward); `agents/rl/tr3.py` is hashed into the freeze manifest, so the fix belongs in the trainer-wiring task, before the freeze is rebuilt.

**KickMeter 60-frame window, review and recommendation.** Total damage after the 64 rival knockdowns by window (`matches_w12/30/60/120/600.json`, same games): 12 frames 6, 30 frames 22, 60 frames 62, 120 frames 80, 600 frames 93. The knockdown lasts 10 frames and protects for 9 (R-V12), so hearts lost inside 12 frames are hazards only. The curve keeps rising and has no knee at 60; at 60 it holds two thirds of everything that ever follows, much of it unrelated fighting. The meter counts any heart the victim loses, not damage the kicker caused, and records no source. Recommend: report 30 frames as the direct follow-up number and 60 as a secondary one (the meter's window is a module constant, `KICK_DAMAGE_WINDOW`, which I varied only in my harness), call the quantity "hearts the victim lost within N frames of a kick knockdown", not "damage caused", and add the victim's drawn-sword flag at knockdown (44 of 64 here) so disarm opportunities are countable. Not applied; I may not edit it.

## D. TR-2 and legacy opponents unchanged (item 4)
- `git diff --name-only d312a56 371df95` over `agents pop tools render server web evaluation .github ci pyproject.toml uv.lock docs/RULE_SOURCE_MAP.md play.py evaluate.py` lists exactly `agents/kick_bot.py`, `agents/modes.py`, `agents/rl/tr3.py`. Encoder, policy, sampling, macros, `pop/*`, `tools/rl/*` are byte-identical. TR-2 weights `agents/rl/weights/ppo-scroll-run-3.json` sha-256 `254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab`, the recorded TR-2 hash.
- Behaviour: `tr3_act_eval parity` ran the same 1,152 games on a `git archive` of d312a56 (`/tmp`, imports confirmed to find neither `agents.kick_bot` nor `agents.rl.tr3`) and on 371df95: 9 focal controllers (TR-2 greedy, baseline-4-spk1, disguise-spk1, weapon-spk1, spk2, spk3, spk4, lurk, baseline) x 4 opponents (baseline-4-spk1, spk4, disguise-spk1, lurk) x 32 starts, seed 10000. Per game: outcome JSON, frames, a SHA-256 chain over every observation hash, legal-list hash, input and source, and the final snapshot hash. **1,152 of 1,152 identical**; both output files have sha-256 `f3c46501cc04cc44e2c523c7eddf0e4dfa4af1563d005916297aa3fe9fbd5940`. Outcomes: 567 B wins, 521 A wins, 64 draws. This is the standard set on one seed (these controllers are greedy, so the seed matters little); it is stronger than the file diff because `agents/modes.py` changed (one `Mode` row, one factory branch, two renames) and every legacy name still resolves to the same behaviour. `test_the_recorded_legacy_parity_is_identical_to_the_base` pins the recorded files.
- Not run on the base: the kick bot (it does not exist there).

## E. Knowledge boundary of the 12 new features and masks (item 5)
The 12 = 2 `last_macro_THROW/KICK` + 10 (`me_flip_phase`, `me_flipping`, `me_kicking`, `me_kick_legal`, `me_throw_legal`, `tgt_same_row`, `tgt_ahead_dist`, `tgt_in_kick_zone`, `tgt_in_throw_zone`, `tgt_wall_between`); 263 = 251 + 12.
- Static: `agents/rl/tr3.py` imports `agents.macros`, `agents.rl.encoder`, `agents.rl.policy`, `agents.kick_bot` (lazy, in `resolve_kick_opponent`, training-opponent factory only), `pop.seats`; no engine, runner, random, time or network.
- Dynamic (`boundary.json`, tracking dicts over real duels): the encoder reads `edges`, `figures` (`armed col facing kind motion posture row stance`), `me` (`armed col disguised facing hp knocked_down_frames max_hp motion posture row stance`), `suspicion`, `swords`, `tiles`, `view`; the TR-3 mask reads only `figures`, `me` (`col disguised motion posture row`) and `tiles`, plus `legal` by membership. All are fields of the seat's own observation. No other seat's hearts, seed, outcome, minutes, ids or trap ownership.
- The new target features use the nearest live figure by position with no use of `kind`, and the engine labels a disguised rival `"guard"` in the observation (`pop/versus.py:1432`), so a figure's identity is not recoverable from them; the KICK mask's launch precondition (any live figure in the row within 4 columns, no wall) does not distinguish a rival from a guard either.
- Indirect leaks looked for: list order (the engine sorts figures on every observed field, `pop/versus.py:1458`), entity ids (none read), error text and logs (not read), the reward-shaping view (`KickMeter` reads the Duel but nothing under `agents/rl` or `tools/rl` imports it; QA's test asserts the trainer files never mention it; the tracking probe shows no seat code touches it). None found.
- QA's poisoned-observation test (extra keys added, identical features and actions) is consistent with this.

## Leak findings
none found. Probed: imports of `tr3.py` and `kick_bot.py` (AST); every observation key read by the encoder, the TR-3 mask and the kick bot over real duels; labelling of disguised figures; list-order and id dependence; the meter's reach (evaluation-only, not imported by trainer files). Reproduction of the probe: `uv run --frozen --all-extras python -m evaluation.tr3_act_boundary`.

## Baseline fairness
Not changed by this task for the four legacy scripted opponents (identical behaviour, section D). The new bot is spk4 plus a flip and kick, same observation and legal list as the learner, no engine access (section B, E); its R-V10 hit model is a restatement the bot owns and `test_the_hit_model_agrees_with_the_engine` guards. Asymmetry to disclose in `MACROS.md` when written: the kick bot can press KICK at any decision whose legal list has it, while the TR-3 macro presses only late (section A), so a TR-3 seat is structurally less able to time a kick than the bot is.

## Reward and training method
Unchanged: no file under `tools/rl/` edited (diff above); knockdown reward 0 and no shaping, as #292.3. The mix `TR3_MIX` 15/11/15/14/20/25 (sum 100) is #292.2 with the rounding stated by the ML Agent (checked by QA); it is a constant that no trainer consumes yet, so the realised draw cannot be verified (QA N5). Pre-snapshot redistribution is the existing rule (kicker 26.67 percent early). Not verified by me: trainer wiring (`SPECIALIST_KINDS`, `validate_sampling`, `tr3_criteria.OPPONENTS`) does not exist yet.

## Checkpoint reproducibility
Not applicable: no TR-3 checkpoint exists. The TR-2 weights hash is unchanged and `load_net_tr3` refuses TR-2 weights, `load_net` refuses TR-3 nets (QA's test, passes).

## Train / held-out separation
No `evaluation/heldout/**` access by me; all evaluation here uses `TUNING_STARTS`. Nothing under `tools/rl/` changed. The TR-3 opponent kicker is training-only; the ML Agent notes it must not become an H7 opponent, and I concur (a held-out cell would need its own out-of-sample kicker).

## Evaluation validity and confounds
Tuning-split starts only (8 pairs), greedy controllers (seed barely matters: effective n is 32 per opponent, section C), one duel per start/seat/order, kicker's wins counted by `won:<seat>`; the "lurk" controller is `make_lurk_baseline` (the pool's `baseline-lurk-spk1` kind). The meter's damage number includes damage from any source. The kicker's win rate is a property of one scripted bot on the tuning split, not of TR-3. No TR-3 policy has been evaluated against anything; the TR-3 seat runs above use untrained random nets and say nothing about strength.

## Local inference performance
Not measured (not in the brief; the TR-3 policy has no trained weights). Estimated only for the harness: 320 kick-bot games took seconds in a pure-Python run, no per-decision timing taken.

## Replay and fallback
Same-seed determinism holds (two separate full runs of the 800-game set produce identical JSON; parity files identical across two commits). 0 fallbacks and 0 aborted games in all 800 + 320 + 384 + 1,152 duels. A TR-3 seat's stock executor substituted 677 illegal-now inputs with `WAIT` in 384 games; by macro: `STRIKE` DRAW to WAIT 537, `SEARCH` UP to SHEATHE 88, `STRIKE` 26 and `CLIMB` 26 UP to SHEATHE; none from the new THROW or KICK macros (`tr3_act_subst.py`). This is the existing TR-2 executor mechanism (re-validation against the legal list, labelled in the counter), not a leak. Replay of a trace to its final snapshot was not re-run by me (unchanged engine).

## Training-run readiness
Not ready, for reasons that are not this task's defects: (1) trainer wiring is not built (TR3-ACT section 5, QA N5): `env.SPECIALIST_KINDS`/`make_opponent`, `validate_sampling`, `tr3_criteria.OPPONENTS`, evaluator loaders, snapshot probe widths; (2) D1 should be fixed in the same task, before the freeze manifest hashes `agents/rl/tr3.py`; (3) the TR-2 control must be re-run on the RC4 engine (TR3-ACT section 5); (4) Saad's explicit approval of the frozen commit and configuration (#292). Wall time: cannot estimate until the wiring exists. Nothing here blocks Gate 3 on 371df95 as an increment.

## Tests run
```
uv run --frozen --all-extras python -m pytest tests/test_eval_TR3_ACT.py -q   (the venv python)
14 passed, 1 xfailed in 2.37s
```
Full suite not re-run by me (QA ran it on this commit: 4427 passed, 71 skipped, 49 xfailed); my additions are one new test file and `evaluation/tr3_act_*.py` helper modules, which touch no existing file. Note QA's N4: untracked files under `evaluation/` make the three real-held-out CLI tests refuse a dirty tree; my files are committed, so a run from the committed branch is clean.

## Findings
- D1 [major] `agents/rl/tr3.py` `metered_episode_factory`: KickMeter never counts disarms in runner-driven games (details and reproduction in section C). Defect handoff for the Bug Fix Agent:
  - Where: `agents/rl/tr3.py:371-389`. Expected: `disarms_by_kick` and `disarms_other` equal the engine's `drop_sword` calls in a `VersusRunner` game. Actual: 0 (engine: 6 kick disarms in 64 knockdowns across the 800 games). Test: `tests/test_eval_TR3_ACT.py::test_kickmeter_counts_disarms_after_the_runners_reset` (strict xfail). Not for production edit by me.
- N1 [note] Middle-flip kicks never occur in duels, by the kick bot or a TR-3 seat; cause is the 6-frame decision cadence, not legality or the bot's rule (section A). No bot redesign recommended.
- N2 [note] The kicker mostly kicks guards; against TR-2 it knocks down the other rival in 22 of 160 games. The 20 percent kicker share gives the learner few kicks aimed at itself (pool design, for Saad and the ML Agent).
- N3 [note] KickMeter window: no knee at 60 frames; report 30 and 60, rename the quantity, add a victim-armed flag (section C).
- N4 [note] Third narrowing (`tests/test_tr3_kickbot.py`) and the `modes.py` renames flagged by QA N1/N2: I checked the diff, behaviour is unchanged (section D), and I have no objection; the decision is Saad's.
- N5 [note] Disclosed asymmetry: the kicker can press at any legal decision, the TR-3 macro only late (section A).
Reproduced failures: D1 only. Unverified concerns: none beyond those named as not run.

## Known limitations
One seed set (10000-10004) on the tuning split; parity on one seed; no TR-3 trained policy exists so nothing about TR-3 strength; inference latency not measured; disarm events counted from engine state by my own script, not by the meter.

## Unresolved findings
D1 (open, for Bug Fix).

## Requested next action
Orchestrator: Gate 3 on 371df95 with this report; route D1 to the Bug Fix Agent together with the trainer-wiring brief; ask Saad about N2 (kicker share and what the pool should teach) and N4. Read `docs/final/orchestration/reports/TR3-ACT-eval.md` on `gate/TR3-ACT-eval`.

## Student decision required
none
