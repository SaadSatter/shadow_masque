---
handoff_id: HO-SD-1-ml-agent
task_id: SD-1
date: 2026-12-03 ET
from: ml-agent
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/SD-1.md@fb2f3b73de940cf749f09cba7172b1a6f4c56192 (origin/main); DECISIONS-2026-11-28.md #207@fb2f3b7; reports/TR-1A-training-report.md@d007e7ca8ab5d898e8f879c836214208645290c8 (ml/TR-1A); reports/TR-1A-eval.md@23535c0 (gate/TR-1A-eval, its section 8 Step 1); RUN-scroll-run-2-record.md@fb2f3b7 (main)
source_branch: ml/SD-1
source_commit: 22de077b23b3c409bee6368d71b9445d7ee511e6
reviewed_commit: n/a
verdict: n/a
scope: stalemate and failure diagnosis of the scroll-run-2 checkpoint by deterministic greedy replay on development scenarios (#207 item 2); backlog additions (#207 item 4). No model, reward, inference, gameplay or production code change; no training; no sampled inference; no H7.
next_action: QA reproduces the commands in section 2 and checks the numbers against `reports/sd1/*.json`; Evaluation Specialist reviews the labels in section 4 and the backlog entries
student_decision_required: no (the backlog entries carry approval needs for Saad; none is decided here)
---

# SD-1: stalemate and failure diagnosis by replay (ml-agent)

Status: done

Labels used throughout: **observed** (read from a replay or a log), **demonstrated cause** (shown by a control, by code that was read, or by an input-identity check), **unverified hypothesis** (an explanation nobody tested). "Greedy" is the shipped inference (argmax over allowed macros). Nothing here is a performance claim. Win, draw and loss counts are descriptions of the listed conditions; the checkpoint is not compared with the shipped policy.

## 0. Findings in short

1. **Every draw the checkpoint plays against the scripted opponents on development starts is a never-sighted draw** (observed): 6 of 80 distinct baseline-4 games (the independent unit is about 4 of 40 directional starts: `p04`, `p11`, `V7-1`, `V7-5`; 80 and 14 are not sample sizes), the same 4 repeated identically against baseline-disguise and baseline-weapon. The rival is not sighted once in 3,600 frames.
2. **Greedy almost never selects SEARCH** (observed; this is distinct from not moving, since the policy walks through BLEND in 29 % of no-figure picks): when no figure is in view (26,098 picks) SEARCH is the argmax in 32 picks (0.12 %) although its mean probability is 0.18. WAIT (70 %) and BLEND (29 %) take the rest. In 179 wins with a sighting the opponent covered more cells than the learner before first sight in 166 (93 %).
3. **Two loop shapes** (demonstrated): a WAIT lock (500 consecutive picks saw one input vector and chose WAIT each time) and a BLEND turn-in-place loop (243 LEFT and 243 RIGHT in 3,600 frames; 9 distinct input vectors in 98 picks).
4. **The baseline is a second cause, not only the policy** (demonstrated by control): baseline-4 against a WAIT-only seat draws 6 of 6; baseline-4 against baseline-4 wins 5 of 6 of the same starts in 123 to 381 frames. Baseline-4's own SEARCH stays inside 2 rooms in all 6 draws.
5. **Long mutual-sweep duels that end decisively** (observed; cause partly demonstrated; no combat time-up draw occurred, so these are not stalemates): 78 of 193 wins and the self-play game `S:V7-1:A:self` have 20 or more SWEEP inputs from both seats; the policy picks only STRIKE, the attack rule is the shared macro executor.
6. **Sword throwing, disarming, recovery:** no weakness shown. The policy cannot throw (no macro does). The learner never lost its sword in 248 games. The weapon baseline threw in 4 games (2 starts), all learner wins.
7. **Disguise:** no weakness shown; the learner used it 9 times in 80 baseline-4 games and beat a disguised baseline in 76 of 84 games (game counts over shared trajectories, not independent samples).
8. **Legal actions and scores:** 0 policy errors, 0 fallbacks, 0 decisions with no legal input in 248 games. The policy is near-deterministic when a figure is in view (median top probability 0.9986) and diffuse when none is (median 0.617, never 0.99 or above); draws sit in the diffuse region (median 0.571; 76 % of picks below 0.9).
9. **Logged self-play stalemates are not reproduced** (observed): 976 of 2,604 logged snapshot games timed out (744 after sight). The final checkpoint against itself, greedy, gives 38 draws and 2 decisive games in 40, all draws never sighted. The snapshots were not saved, so the logged games cannot be re-created. The mechanism is unverified.

Six improvement opportunities went to `backlog/ML_BACKLOG.md` as ML-SD1-1 to ML-SD1-6 (demonstrated) and three as ML-SD1-7 to ML-SD1-9 (speculative).

## 1. Provenance and integrity

- Branch `ml/SD-1` from `experiment/scroll` 03ead03f4a9d267d2037b72a09c7d9b6f2982d4a. Brief and decision #207 read at origin/main fb2f3b7.
- Checkpoint `/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-run-03ead03/tools/rl/logs/scroll-run-2/weights.json`: SHA-256 **a6fac3c8596ffc8031bcb8a313953685cbcd9d5bba3fe4b438e8f2ee4b89eb45**, recomputed before any use with `shasum -a 256` and again by every script (`file_sha256`, `load_net`). Equal to the run record. Not modified, copied or committed. `log.jsonl` SHA-256 e9962095a5939879f56145efeaccc765084201a6904204ac4eace30d0662429b (read-only for `sd1_logstats.py`).
- Seed 10,000 for every game (the seed TR-1A's `dev_compare.py` used). Greedy inference; `copy_mode="json"`, `threaded=False`, as the trainer and TR-1A ran them.
- **The wrappers do not change a game.** The recording wrappers (`RecNet`, `RecPolicy`) subclass `Net` and `PolicyMacro` inside the script; the production files are untouched (`git diff 03ead03 -- agents tools pop evaluation tests` is empty on this branch; the only changes are under `docs/final/orchestration/`). Check: the 80 baseline-4 games here have the same final-state hash, result and frame count as TR-1A's `dev_compare_results.json` for scroll-run-2: **80 of 80 identical** (`check_vs_tr1a.py`). Determinism: the single-game `one` replays gave the same state and trace hashes as the batch run (`T:p04f:A:b4`, `T:p03l:A:b4`, `V:V7-6:B:b4`).
- No H7, no file under `evaluation/heldout/`, no training, no optimiser step, no sampled inference, no paid call, no network. V7 is `evaluation/scenarios/validation_b.json` (tuning split, as TR-1A used it).

## 2. What was run and how to reproduce

Conditions (248 games, learner = the checkpoint, greedy):

| Set | Opponent | Starts | Games |
| --- | --- | --- | --- |
| `train/b4` | baseline-4 (`make_baseline`) | the 32 distinct training/tuning starts x 2 seats (TR-1A's 64) | 64 |
| `train/dis` | baseline-disguise | same 64 | 64 |
| `train/wpn` | baseline-weapon | same 64 | 64 |
| `V7/b4` | baseline-4 | 8 V7 starts x 2 seats | 16 |
| `selfplay/self` | the checkpoint itself (proxy, see 4.6) | 16 start pairs x 2 orders | 32 |
| `V7/self` | the checkpoint itself (proxy) | 8 V7 starts | 8 |

Denominators and independence: on the 32 training starts the two seat orders gave the same result in 32 of 32 (they are real, distinct executions that agree), so the effective unit on those sets is 32 starts. Games against the three opponents share trajectories where the rival is never met (the 4 training draws have the same trace hash against baseline-4, baseline-disguise and baseline-weapon), so they are not three independent samples.

Scripts in `docs/final/orchestration/reports/sd1/` (run from the repository root of a checkout at 03ead03; `uv run --frozen --extra play --extra train python`):

| Script | Command | Output |
| --- | --- | --- |
| `sd1_replay.py` | `... sd1_replay.py all docs/final/orchestration/reports/sd1` | `sd1_games.json` (per-game derived data, tail traces of non-wins), `sd1_picks.json` (per-pick probabilities; 3.5 MB, regenerated by this command, not committed) |
| `sd1_replay.py` | `... sd1_replay.py one "<CONDITION_ID>" [FROM TO]` | prints hashes and a per-decision trace (frame, both seats' room and world cell, hearts, sword, inputs, macro and status, sighting flag, top probability) |
| `sd1_analyze.py` | `python3 .../sd1_analyze.py docs/final/orchestration/reports/sd1` | `sd1_summary.json` (needs `sd1_picks.json`) |
| `sd1_controls.py` | `... sd1_controls.py OUT.json` | `sd1_controls.json` (scripted controls, no checkpoint) |
| `sd1_fixedpoint.py` | `... sd1_fixedpoint.py OUT.json` | `sd1_fixedpoint.json` (input vector hashes per pick) |
| `sd1_logstats.py` | `python3 .../sd1_logstats.py <log.jsonl> OUT.json` | `sd1_logstats.json` (the run's own counters) |
| `check_vs_tr1a.py` | `python3 .../check_vs_tr1a.py <TR-1A dev_compare_results.json> sd1_games.json` | 80 of 80 identical |

**Runtime (measured).** Final full replay: 85.4 s (248 games, one worker, wall clock). The development iterations of that script took 78.7 s, 67.6 s and 202.2 s (the last on a busy machine); controls 6.7 s; the fixed-point check about 10 s; analysis scripts under 5 s each. Cumulative wall time of all game runs in this session is about 7.5 minutes, below the 10 minute limit; a re-run of everything is about 100 s.

Condition ids: `T:<pair><f|l>:<seat>:<b4|dis|wpn>` (training start pair index and which start the learner takes: `f` first, `l` last), `V:<V7 start>:<seat>:b4`, `S:<pair or V7 start>:A:self`. Every reference below has seed 10,000.

## 3. Outcomes (observed; descriptive)

| Set | Games | W / D / L | Draws never sighted | Mean frames: wins | Policy errors, fallbacks |
| --- | --- | --- | --- | --- | --- |
| `train/b4` | 64 | 60 / 4 / 0 | 4 of 4 | 1,035 | 0, 0 |
| `train/dis` | 64 | 60 / 4 / 0 | 4 of 4 | 1,002 | 0, 0 |
| `train/wpn` | 64 | 60 / 4 / 0 | 4 of 4 | 1,040 | 0, 0 |
| `V7/b4` | 16 | 13 / 2 / 1 | 2 of 2 | 661 | 0, 0 |
| `selfplay/self` | 32 | 0 / 32 / 0 | 32 of 32 | n/a | 0, 0 |
| `V7/self` | 8 | 0 / 6 / 2 | 6 of 6 | n/a | 0, 0 |

(For `self` rows W/D/L is seat A's result; seat A and B are the same policy.) The training-start and V7 baseline-4 rows equal TR-1A's table (60/4/0 and 13/2/1).

## 4. Failure patterns

Each pattern lists replays (scenario, seat, seed, frame range, trace hash prefix, command), frequency with denominator, evidence, and the improvement opportunity. `STATE` and `TRACE` are the first 16 hex characters of the final-state and decision-trace hashes (full values in `sd1_games.json`). Commands abbreviate `uv run --frozen --extra play --extra train python docs/final/orchestration/reports/sd1/sd1_replay.py` as `REPLAY`.

### 4.1 Failure to locate the rival

**Observed.**

- 6 of 80 distinct baseline-4 games are draws, and in every one the learner's sighting flag (an undisguised rival in its window) is never set in 3,600 frames; same 4 + 2 = 6 trajectories repeat against the specialists (14 draw rows of 14, all never sighted). No figure of any kind is in view in the last 600 frames of the draws (0 of 3,222 picks; over the whole draw games 12 of 19,142 picks had a figure in view, none a rival), so FOLLOW and STRIKE, which need a live figure, are masked and the learner chooses among WAIT, BLEND, SEARCH, CLIMB and DISGUISE. In the last 600 frames the two rivals stand a median 17 to 21 cells apart (columns plus 4 x rows) with no hearts changing.
- Where the learner did sight the rival, first sight came at a median frame 327 on the training starts (90th percentile 924, 64 baseline-4 games, 8 never sighted) and 111 on V7 (16 games, 4 never sighted). Of the 12 never-sighted baseline-4 games, 6 are draws and 6 are wins; over all 248 games 14 wins have no sighting, and in 7 of those 14 the opponent disguised at some point (a disguised rival is labelled `guard` in the observation by design, so the flag misses it; the other 7 are unexplained).
- Who closes the distance: in the 179 wins that have a sighting (baseline-4, -disguise, -weapon), the opponent changed cell more often than the learner before first sight in 166 (93 %), the learner more often in 6, equal in 7. Median cell changes before first sight: learner 5, opponent 22. Median distance at first sight 2 columns (`sd1_summary.json` `additions.first_sight_in_wins`).
- In the draws the learner stays in 1 to 2 rooms (rooms visited: 1, 1, 1, 2, 2, 2 for the six baseline-4 draws) and the opponent in 2.
- Sight consistency: in 8,774 decisions where the rival stood on the learner's world row within 4 columns, the learner's flag was set in 8,514 (97.0 %). The 260 others are not explained (hypothesis: the rival was disguised or behind a wall; not checked).

**Policy scores (observed).** At the 26,098 picks with no figure in view, mean probabilities: WAIT 0.412, BLEND 0.394, SEARCH 0.181, CLIMB 0.012, DISGUISE 0.001; argmax: WAIT 18,347, BLEND 7,687, SEARCH 32, DISGUISE 32. SEARCH has a median probability of 0.24 (99th percentile 0.38, maximum 0.59) and is never the argmax in the draws' tails (mean probability there 0.17). So greedy almost never selects SEARCH (32 of 26,098 no-figure picks); a sampled seat would pick SEARCH at about one pick in five (expected 1,005 of the 5,164 baseline-4 no-figure picks). **Caveats on that figure (Evaluation Specialist E7):** it is arithmetic on mean no-figure probabilities (0.18), not a per-state sampling rate; the net is asked only every 4 decisions (24 frames), so a sampled SEARCH can be replaced by WAIT or BLEND before it reaches an exit; at T = 0.5 the same arithmetic gives roughly 9 % of no-figure picks, about half of T = 1.0; sampling also adds noise where the policy is near-deterministic. It is not a sampled run: **unverified hypothesis** that sampling would resolve the draws.

**Demonstrated cause (partial).** Greedy takes the argmax; SEARCH is not the argmax (above). The remaining cause is in 4.4: baseline-4 does not find a rival that stays put.

**Replays.**

| Replay | Frames | STATE / TRACE | Command |
| --- | --- | --- | --- |
| `T:p11l:A:b4` and seat B (`T:p11l:B:b4`) | 0 to 3,600 (WAIT from the first pick) | b46d4e03b95a9866 / b00217227917775b (A); 81c4b772036cd711 / 07133fd87e945725 (B) | `REPLAY one "T:p11l:A:b4" 3000 3600` |
| `V:V7-5:A:b4` | 0 to 3,600 | 24c4424ffa87f1ee / 7c6f0980e7b8f5fb | `REPLAY one "V:V7-5:A:b4" 3000 3600` |
| `T:p04f:A:b4` and B | 0 to 3,600 | 04522bd64f04a3b9 / 1321fd0697f5a884 (A); 3c5f51c44a27f84c / 44d50e86440d9918 (B) | `REPLAY one "T:p04f:A:b4" 3000 3100` |
| `V:V7-1:B:b4` | 0 to 3,600 | a757c92ebcc319a8 / 76dd4b6e3593bf16 | `REPLAY one "V:V7-1:B:b4" 3000 3600` |

Starts: `p04f` is pair `tr-GG5` (ground-ground, `(3,2,1,+1)` against `(6,2,6,-1)`, learner takes the first); `p11l` is `tr-GL4` (ground-ledge, `(6,2,6,-1)` against `(1,1,5,+1)`, learner takes the last). These are the two starts TR-1A flagged ("pairs 4 and 11"); V7-1 seat B and V7-5 seat A are the two V7 conditions. They are the same 4 + 2 draws the Evaluation Specialist named in TR-1A section 5 and 2.6; here they are all never-sighted.

**Improvement opportunity.** ML-SD1-1 (search never chosen). Options: sampled inference (no retraining; the Option 1 experiment), a draw or coverage term (retrain; methodology), a sighting-history observation feature (contract change), an inference rule (not authorised).

### 4.2 Repeated actions: the WAIT lock

**Observed.** 3 of 6 baseline-4 draws are all-WAIT: `T:p11l` seat A and B and `V7-5` seat A (600 of 600 learner picks WAIT; one cell; the opponent still searches). In self-play: 9 of 40 games all-WAIT the whole game (4 of 32 on training starts, 5 of 8 on V7), 6 more all-WAIT in the last 600 frames.

**Demonstrated cause.** `sd1_fixedpoint.json`: in `T:p11l:A:b4`, 500 consecutive picks (after the first 100) saw **1 distinct 251-feature input vector**, and the policy chose WAIT for it each time; a deterministic net on an unchanged input returns the same argmax. The inputs do not change because nothing moves and the history features (`last_macro` WAIT, status, figure tracks) are unchanged. Median top probability in draw tails is 0.571 (about 0.5 to 0.6), so WAIT wins by a margin of a few percentage points over BLEND and SEARCH: the lock is fragile in probability terms and rigid under argmax (**hypothesis**, not tested: sampling would leave it).

**Replay.** As in 4.1 (`T:p11l:A:b4`, `V:V7-5:A:b4`). Self-play: `S:p00f:A:self` (state 8999f23e56d0df57, trace 6f010dbe684bf449, 288 learner-seat picks, 14 distinct vectors, each mapped to one choice); `S:V7-3:A:self`, `S:V7-4:A:self`, `S:V7-5:A:self`, `S:V7-7:A:self`, `S:V7-8:A:self` are all-WAIT for 3,600 frames.

**Improvement opportunity.** ML-SD1-2.

### 4.3 Movement loops: BLEND turns in place

**Observed.** `BLEND:timeout` appears at 1,645 decisions in 69 of 248 games. 3 of 6 baseline-4 draws are BLEND/WAIT loops (`T:p04f` seat A and B, `V7-1` seat B): in `T:p04f:A:b4` the learner issues 243 LEFT and 243 RIGHT, 12 STEP_LEFT, 12 STEP_RIGHT and 90 WAIT in 3,600 frames over 4 cells; the picks alternate BLEND and WAIT with period 2 (match 0.95); the policy saw 9 distinct input vectors in 98 picks, each mapped to one choice. Among self-play games, 17 of 40 draws only ever pick WAIT and BLEND. Over all 248 games the learner's path repeats with period 2 to 40 decisions (match at least 0.9) in 6 of 6 baseline-4 draws but also in 33 of 73 baseline-4 wins: a repeating path alone does not separate failures from wins; what separates them is the lack of a sighting.

**Demonstrated cause (partial).** The BLEND executor (`agents/macros.py` `_do_blend`: walk until blocked, pause, turn, report the leg done) is observed to run the "turn" branch repeatedly at the same cell (the inputs above); that the policy then picks BLEND again is the policy. Why the leg cannot walk on these starts is **unverified**.

**Replay.** `T:p04f:A:b4` frames 3,000 to 3,100 (the BLEND macro alternates `running` and `failed: timeout`; the trace shows STEP/WAIT/turn inputs and the opponent turning LEFT/RIGHT in two cells); `V:V7-1:B:b4`.

**Improvement opportunity.** ML-SD1-3 (macro executor; Tech Lead and Saad).

### 4.4 The scripted opponent as a cause: defensive stalemates against a rival that hides

**Observed.** In all 6 draws baseline-4 spends the whole game in `SEARCH` (95 of the last 100 decisions `running`, 5 `failed: timeout`; `V7-5` seat A: 96 `SEARCH`, 4 `FOLLOW`) inside 2 rooms, with 273 to 285 cell changes, mostly alternating LEFT and RIGHT (about 280 to 300 of each in 3,600 frames).

**Demonstrated by control** (`sd1_controls.py`, `sd1_controls.json`; scripted seats, no checkpoint): on the 6 draw starts,

| Control | Result |
| --- | --- |
| C1: baseline-4 in both seats | 5 wins in 123, 123, 183, 183 and 381 frames; `V7-5` seat A also draws (minimum distance 1) |
| C2: a WAIT-only seat against baseline-4 | 6 of 6 draws (3,600 frames; minimum distance 12 to 27) |

Limit of the control (E2): the WAIT-only seat is the learner exactly only on the three WAIT-lock draws: the state hashes of the learner's games on `T:p11l:A:b4` (`b46d4e03b95a9866`), `V:V7-5:A:b4` (`24c4424ffa87f1ee`) and `T:p11l:B:b4` (`81c4b772036cd711`) equal the C2 hashes for those starts (Evaluation Specialist check at 70e60de), so on those draws the checkpoint's game is bit-identical to a seat that only waits. For the BLEND-loop draws (`T:p04f` both seats, `V7-1` seat B) C2 is an analogy (a seat shuffling inside 4 cells), not a replica.

So the learner's draws need a rival that does not come, and baseline-4 does not find a rival that stays still (6 of 6). In its wins the learner uses exactly this: it waits, and the opponent arrives (4.1). The mutual-hiding draws are therefore the policy's search habit combined with the baseline's search limit; the checkpoint cannot be said to "fail to find" a baseline that itself does not find it.

`V7-5` seat A is different: baseline-4 against baseline-4 also draws although the two come within 1 column, so that start has a second cause: a combat-or-geometry stalemate that nobody has examined (**unverified**). For the learner's own game on that start the draw is never-sighted; for the scripted pair it is not, so "all 14 draws are never-sighted draws" does not make that start fully explained.

**Improvement opportunity.** ML-SD1-4 (route to Tech Lead and the orchestrator; baseline-4 is a published reference).

### 4.5 Long mutual-sweep duels (all end decisively)

**Observed.** (Heading corrected, E3: no draw comes from this pattern; the 20-SWEEP threshold is a convention.) 78 of 193 wins (40 %) have 20 or more SWEEP inputs from each seat; 28 of 73 baseline-4 wins, on 15 distinct starts; the largest is 82 sweeps each. Wins against baseline-4: median 640 frames, 90th percentile 2,019, maximum 2,121 (9 wins above 2,000). In `T:p03l:A:b4` frames 700 to 756 show both seats on the same two cells with 3 hearts each and a SWEEP from each every 18 frames (rows 702, 720, 738, 756); mutual-SWEEP rows run from frame 126 to 1,530 (79 rows), the game ends in a win at 1,611. In the one long decisive self-play game `S:V7-1:A:self` each seat issues 87 SWEEP inputs over 1,701 frames, standing at distance 1 for the last 600 frames (hearts lost 2 each). No combat-only time-up draw occurred: all 14 draws against scripted opponents and all 38 self-play draws are never-sighted draws.

**Demonstrated cause (partial).** The policy picks only the macro STRIKE; the blow is chosen by `agents/macros.py` `_attack`, which sweeps whenever the seat is armed and the target's stance is not low (code read). Both seats run the same rule, and the clash timing is identical in the trace. Why two simultaneous sweeps do not hurt (duel resolution) was not examined: **unverified**.

**Replay.** `REPLAY one "T:p03l:A:b4" 700 760` (state 04d84d9a8e50ff47, trace 78130b786ee0a1e5); `REPLAY one "S:V7-1:A:self" 1000 1701` (4036bdc97579808a / 81b668039dc35e88).

**Improvement opportunity.** ML-SD1-5.

### 4.6 Self-play stalemates (logged) and the proxy

**Observed (the run's own log, `sd1_logstats.json`).** Snapshot games: 2,604; 949 wins, 679 losses, 976 draws, of which 744 were time-ups after a sighting and 232 without; window shares of draws (all snapshot games, 50-update windows): 7.4 % (updates 1 to 50), 52 % (251 to 300), 74 % (updates 301 to 324). Against the baselines the draw share stays at 3.4 % (46 of 1,348), 2.3 % and 3.4 %.

**Observed (proxy).** The logged games used lagged snapshot opponents whose weights were not saved; per-game seeds, starts and trace hashes are not in `log.jsonl`. The nearest re-creation is the final checkpoint against itself, greedy, on the same starts: 38 of 40 draws, all never sighted (none "after sight"), 2 decisive (`S:V7-1:A:self` after a sighting at frame 24, `S:V7-6:A:self` after one at frame 408). That differs from the logged mix (76 % of logged draws came after a sighting), and the logged games were stochastic (sampled), so the proxy does not explain them. **Unverified hypothesis**: the logged standoffs depend on sampled behaviour or on the lagged opponent; neither can be replayed from what was saved.

**Improvement opportunity.** ML-SD1-6 (logging; no training).

### 4.7 Sword throwing, disarming and weapon recovery

- **Throwing (observed).** The checkpoint issues THROW in 0 of 248 games. It cannot: no macro in `agents/macros.py` emits THROW (the weapon baseline's executor does). `RIG_TRAP` stays masked (#191).
- **Disarm and loss (observed).** Over 248 games the learner's sword state never became "none" (0 lost, 0 recovered, 0 games ended unarmed, sampled at each runner decision). The baseline-weapon opponent lost and recovered its sword 4 times (4 throws in 64 specialist games, on 2 distinct starts `T:p10l` and `T:p13f`, both seats); the learner won all four.
- **Recovery of a floor sword.** Swords were visible on the floor to the learner in 2 of 64 baseline-weapon games (both on `T:p13f`) and in none elsewhere; the learner issued TAKE 32 times in 248 games, every one a uniform (disguise) take, none a sword take (TAKE count equals disguise gains, 32 and 32).
- **No weakness is demonstrated.** Thrown-sword and floor-sword situations arise in too few games (2 starts) for any statement beyond this. `T:p13f:A:wpn` has the throw at frame 108 (`REPLAY one "T:p13f:A:wpn" 90 140`).

### 4.8 Disguise-related behaviour

- **Observed.** The learner chose DISGUISE 9 times in 80 baseline-4 games (10 in 64 baseline-disguise, 8 in 64 baseline-weapon, 5 in 40 self-play games). DISGUISE was allowed (a downed figure in view and the seat not disguised) at 148 baseline-4 picks in 12 games, chosen in 9 of those games. Each disguise was broken by the learner striking afterwards (9 of 9; disguise share of time 2.8 %).
- **Against a disguising opponent.** The baseline disguised itself in 44 of 80 baseline-4 games (the baseline takes uniforms) and in 40 of 64 baseline-disguise games. The learner won 40 of the 44 and 36 of the 40; the other 8 are the never-sighted draws. A disguised rival appears as a `guard` figure, so the learner treats it as the nearest figure and strikes (STRIKE and FOLLOW picks need a live figure, not a rival label).
- **No weakness demonstrated** on these starts; the checkpoint was not tested against a disguise that stays unbroken for long (unverified). ML-SD1-9 (speculative).

### 4.9 Legal-action availability and action-score distributions

- **Legal actions (observed).** Decisions with no legal input: 0.0 % in all four opponent groups. Policy errors 0, fallbacks 0 in 248 games. The macro mask: with no live figure in view (51.6 % to 53.2 % of decisions against baselines, 96.8 % in self-play) only WAIT, BLEND, SEARCH, CLIMB (+ DISGUISE) are allowed, so FOLLOW, STRIKE and FLEE are masked exactly when no figure is visible; that mask is not what keeps the learner from searching (SEARCH and CLIMB are always allowed). FLEE and CLIMB are never the argmax in 28,846 picks (mean probability at the no-figure picks: FLEE 0.000, CLIMB 0.012).
- **Distribution of the top probability (`ptop`), all 28,846 learner picks.**

| Subset | Picks | Median `ptop` | 10th to 90th percentile | `ptop` at least 0.99 | `ptop` below 0.9 |
| --- | --- | --- | --- | --- | --- |
| all | 28,846 | 0.634 | 0.498 to 0.981 | 6.9 % | 70.7 % |
| a live figure in view | 2,748 | 0.9986 | 0.819 to 0.9998 | 72.5 % | 14.0 % |
| no live figure in view | 26,098 | 0.617 | 0.488 to 0.969 | 0.0 % | 76.6 % |
| wins, last 600 frames | 3,693 | 0.928 | 0.537 to 0.9998 | 31.7 % | 48.6 % |
| draws, last 600 frames | 3,222 | 0.571 | 0.498 to 0.969 | 0.0 % | 75.6 % |
| self-play proxy | 13,616 | 0.634 | 0.476 to 0.975 | 0.3 % | 74.4 % |

At one heart with a live figure in view (107 picks), STRIKE has mean probability 0.944 and FOLLOW 0.056; FLEE 0.000 (`macro_profile`). So the policy is almost deterministic when something is in view and spread over WAIT, BLEND and SEARCH when nothing is; the draws live in the second region.
- **Hypothesis for the experiment (unverified).** Because the no-figure region is diffuse (SEARCH 0.18, WAIT 0.41, BLEND 0.39), sampled inference would behave differently from greedy exactly where the draws are; the in-view region would change little. The experiment under #207 tests that; nothing here is a sampled result.

### 4.10 The one loss

`V:V7-6:B:b4` (693 frames, state d129dc1d217ed910, trace f26cc9b410325db7; `REPLAY one "V:V7-6:B:b4" 470 693`): the learner waited (81 of 90 picks WAIT) while baseline-4 came through 5 rooms; first sight at frame 504 at distance 2; the opponent's sword was already drawn at frame 474 and the learner's still sheathed (it drew at frame 486); the learner lunged and swept, lost 2 hearts and then the game against a baseline that lost 1. One loss in 208 scripted-opponent games (the 248 include 40 self-play games, where the 2 recorded seat-A losses are the same policy winning as seat B), on one start, so no pattern; with the first sight 24 frames after the opponent's `SWEEP` it fits the "wait and let it come" habit (hypothesis). FLEE was allowed (a figure was in view) and had probability 0.000 at one heart. ML-SD1-7 (speculative).

## 5. Limitations

- Development scenarios only: the 32 training starts the learner trained on, plus 8 V7 starts. Nothing here is out-of-distribution evidence.
- One game per condition (deterministic); the effective unit on training starts is the start (32), on V7 the start (8). Intervals are not computed; counts are descriptive.
- Self-play is a proxy and does not reproduce the logged mechanism (4.6).
- "Never sighted" uses the learner's own sighting flag (undisguised rival in its window); a disguised opponent is not counted.
- The classification of a draw into a coarse pattern (`pattern` in `sd1_games.json`) is an analysis convention, not a rule; all draws fall in one class.
- Hypotheses about sampled behaviour use arithmetic on probabilities only. No sampled game was run.
- Recording ran in the same process as the game; wall times are machine-dependent.

## Work completed

Read the brief, decision #207 and the two TR-1A reports. Verified the checkpoint hash. Replayed 248 games greedily on development scenarios with analysis-side recorders, checked that the recorders change nothing (80 of 80 hashes equal to TR-1A), added two scripted controls and a fixed-point check, extracted the run's own self-play counters, wrote the backlog entries.

## Paths

- Report: `docs/final/orchestration/reports/SD-1-ml-agent.md`
- Scripts and derived data: `docs/final/orchestration/reports/sd1/` (`sd1_replay.py`, `sd1_analyze.py`, `sd1_controls.py`, `sd1_fixedpoint.py`, `sd1_logstats.py`, `check_vs_tr1a.py`; `sd1_games.json`, `sd1_summary.json`, `sd1_controls.json`, `sd1_fixedpoint.json`, `sd1_logstats.json`)
- Backlog: `docs/final/orchestration/backlog/ML_BACKLOG.md` (new on this branch; `main` has the empty template at the same path, so the branch version is a superset; the integrator keeps the branch table rows)

## Acceptance criteria → evidence

| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Checkpoint SHA-256 verified before use; read-only | yes | section 1; every script checks it |
| 2 | Deterministic, reproducible replays on development scenarios; greedy as shipped | yes | sections 2, 3; 248 games; 80 of 80 equal TR-1A hashes |
| 3 | Failure to locate the rival | yes | 4.1, 4.4 |
| 4 | Repeated actions and movement loops | yes | 4.2, 4.3 |
| 5 | Defensive and combat stalemates | yes | 4.4, 4.5, 4.6 |
| 6 | Sword throwing, disarming, weapon recovery | yes (no weakness shown) | 4.7 |
| 7 | Disguise-related behaviour | yes (no weakness shown) | 4.8 |
| 8 | Legal-action availability and action-score distributions | yes | 4.9 |
| 9 | Every claim labelled observed / demonstrated cause / unverified hypothesis | yes | section 4 (labels in the text) |
| 10 | Per pattern: replay references, frequency with denominator, evidence, improvement | yes | section 4 |
| 11 | Backlog entries with weakness, evidence, intervention, retraining yes/no, benefit and risks, validation criteria | yes | `backlog/ML_BACKLOG.md` ML-SD1-1 to ML-SD1-9 |
| 12 | No model, reward, inference, gameplay or production code change; no training; no sampled inference; no H7 | yes | section 1; diff limited to `docs/final/orchestration/` |
| 13 | Runtime measured; stop if over 10 minutes of game time | yes | section 2: about 7.5 minutes cumulative, 85.4 s for the final full run |
| 14 | Scripts and derived data under `reports/sd1/`; no images | yes | Paths |

## Tests run

```
uv run --frozen --all-extras pytest -q -rfs
3 failed, 3278 passed, 33 skipped, 6 xfailed, 21 warnings in 920.82s (0:15:20)
FAILED tests/test_eval_suite.py::test_a_real_heldout_run_is_claimed_once_per_frozen_policy
FAILED tests/test_qa_T08_probes.py::test_the_ledger_is_not_bypassed_by_seed_key_scenario_subset_trials_or_seed_base
FAILED tests/test_qa_T08_probes.py::test_the_ledger_line_is_written_before_the_first_trial
```

Run once, at commit 22de077 (docs-only change on top of `experiment/scroll` 03ead03; I edited this report and the backlog while it ran, which no test reads). The 3 failures are tests that call the evaluation CLI with `--split heldout` and a temporary ledger; the first two get exit code 2 where 0 is expected, the third does not see its `KeyboardInterrupt`. **I did not investigate them**: the held-out path is outside my write set and I must not open `evaluation/heldout/**`. The branch differs from 03ead03 only under `docs/final/orchestration/` (`git diff 03ead03 --stat` shows 12 files, all docs), so these failures were not introduced by this task; I did not re-run them at 03ead03, so "already failing there" is unverified. Hypothesis, unverified: the held-out files are not present in this worktree. QA should run the three tests in a checkout where they are expected to pass and say whether they fail at 03ead03. The 33 skips are the usual missing-original-level and PIL skips shown in the `-rfs` list.

## Findings

No defect in production code was found by this task. Observations that other owners should see:

- [major, not mine] baseline-4's `SEARCH` does not find a rival that stays put (6 of 6, 4.4): Tech Lead and orchestrator (ML-SD1-4).
- [minor, not mine] `BLEND` turns in place on two starts and times out (4.3): macro executor, Tech Lead (ML-SD1-3).
- [observation] logged self-play games cannot be replayed (4.6): `tools/rl` logging (ML-SD1-6).

## Known limitations

See section 5.

## Unresolved findings

The mechanism of the logged self-play after-sight stalemates; why simultaneous sweeps do not damage; why baseline-4's search stays in 2 rooms; why BLEND cannot walk on `T:p04f`; the 260 in-range rows with no sighting flag. All unverified.

## Requested next action

QA: reproduce the three commands that matter and compare to the committed files: `check_vs_tr1a.py` (expect 80 of 80), `REPLAY one "T:p11l:A:b4" 3000 3600` (expect state b46d4e03b95a9866, trace b00217227917775b), and `sd1_controls.py` (expect 6 draws for C2). Check the denominators in section 3 and 4 against `sd1_games.json` and `sd1_summary.json` (the latter needs `sd1_picks.json`, regenerated by `sd1_replay.py all`). Evaluation Specialist: review the labels (4.1, 4.4, 4.6) and whether ML-SD1-1's intervention (a) can be tested by the Option 1 experiment as scoped. Read this report at the commit that adds it on `ml/SD-1`.

## Student decision required

None. For Saad's later decision, not decided here: the backlog interventions marked "Saad" (draw or coverage shaping, observation features, macro semantics, vocabulary) and ML-SD1-4's baseline change.
