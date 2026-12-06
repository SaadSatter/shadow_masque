# TR-2-P: recommended intervention for training iteration 2 (ML Agent proposal; r2)

> **Measured under the previous combat rule (before R-V22a, #228).** Every number, threshold and result in this document was produced before the airborne-lunge rule R-V22a (#228, #229). Historical text and numbers are unchanged; see `docs/final/PT2_IMPACT.md`.

r2 (2026-12-04, task TR-2-I): the lurker, the WAIT-only seat and the criteria tool are implemented on `ml/TR-2-I` (frozen implementation commit 88e9978, section 5.2). Section 6 is rewritten with every threshold numerically final from the TR-1 control measured by the tool (Gate 2 N1 to N3, QA F1 to F3, decision #211): acceptance measures discovery of the rival, decisive outcomes and combat non-regression, not SEARCH frequency. Also changed: 5.1 (code done), 5.2 (command, freeze, runtime), 9 item 5 (F1 corrected), 12. Sections 1 to 4 and 7 to 11 are otherwise as r1. Still nothing is authorised: no training, no H7, no shipped change.

r1 (2026-12-04): revised from 9dfa68c to apply Gate 2 conditions E1 to E7 (`reports/TR-2-P-eval.md@137868c`) and QA notes N1 to N4 (`reports/TR-2-P-qa.md@1a99099`). Changed: 1 and 5 (N3 wording), 5.2 (cost, self-play-only control option), 6.1 to 6.5 (rewritten), 7 (risk 1, new risk), 8, 9, and new sections 10 (rollback), 11 (how to read a result), 12 (14-item readiness table). Sections 2 to 4 are unchanged. All thresholds remain post-hoc proposals for Saad.

Author: ml-agent (claude-sonnet-5-5). Base: `experiment/scroll` 8e35b97 (includes ML-SD1-6). Inputs: decisions #206 to #210 (#210 at main c4c31e8), `TR-1-CONSOLIDATED-REPORT.md`, `reports/SD-1-ml-agent.md` and `backlog/ML_BACKLOG.md` at ef65746, `reports/TR-1A-eval.md@23535c0`, `reports/TR-XP-results.md@06a3a95`, `reports/ML-SD1-3-*` (21322d3, e3308b5), `reports/ML-SD1-6-*` (8e35b97).

Nothing here is authorised. No code, reward, observation, action or weight was changed, no training was run, no H7 or held-out file was read. Thresholds are proposals for Saad. Per #210 the observation contract, the BLEND executor and the action vocabulary are deferred, and the three levers are evaluated separately.

Labels: **demonstrated** (code read or a control), **observed** (replay or log), **hypothesis** (untested).

## 1. Recommendation in one paragraph

Recommend ONE primary intervention: **opponent diversity by one new scripted training opponent, the "lurker"** (`baseline-lurk`): baseline-4's rule set with its final fallback `SEARCH` replaced by `WAIT`. It fights exactly as baseline-4 does once a rival is in view or has been seen (it keeps FOLLOW of tracked maybes, the STRIKE chase of a last-seen rival and CLIMB toward an off-floor rival, `agents/versus_baseline.py` lines 146 to 189); only the final no-information fallback changes, so it does not go looking for a rival it has not found. Baseline-4 stays untouched. No reward change, no observation or action change, no shipped inference or gameplay change. Train from scratch with the TR-1 command and one changed mix. A true "roamer" is not recommended (it approaches, section 4.2). The sighting reward and the entropy floor are kept as separate, unselected alternatives (4.1, 4.3); they are not bundled.

The reason is evidence from TR-1 and from two read-only checks I ran for this proposal (section 3): greedy TR-1 against a lurker draws 78 of 80 games, on all 40 starts. The weakness is general, not confined to 4 starts. It is just that baseline-4, which approaches, never exposes it. A lurker is the one opponent where first contact requires the learner to initiate it, with no reward shaping. After first sight the lurker can approach and chase, so the design tests first-contact initiation, not a stationary target.

## 2. Evidence for the weakness (file@sha; demonstrated vs hypothesis)

| Fact | Label | Source |
| --- | --- | --- |
| Every greedy draw vs scripted opponents is never-sighted; draws on 4 of 40 starts (p04f, p11l, V7-1, V7-5) | observed | SD-1 report 4.1 @ef65746 |
| Greedy picks SEARCH as argmax in 32 of 26,098 no-figure picks (mean probability 0.18; WAIT 0.41, BLEND 0.39) | observed | SD-1 4.1 |
| In 166 of 179 wins with a sighting the opponent changed cell more than the learner before first sight (median 5 vs 22) | observed | SD-1 4.1 |
| WAIT lock: 1 distinct input vector in 500 picks, same argmax each time; game bit-identical to a WAIT-only seat on 3 draws | demonstrated | SD-1 4.2, 4.4 (E2 check) |
| Baseline-4 does not find a stationary rival (WAIT-only seat draws 6 of 6) | demonstrated by control | `sd1_controls.json` |
| Why training left SEARCH at 0.18 (no reward for finding, hiding pays against approachers) | hypothesis | SD-1 ML-SD1-1 |
| Terminal reward +1/-1/0; shaping +-0.1 per heart, +0.05 uniform; gamma 0.995; entropy coefficient 0.01 constant; no time penalty | demonstrated | `tools/rl/env.py`, `tools/rl/train.py` @8e35b97; TR-1A-eval section 4 |
| Entropy fell 1.40 to 0.33 over the run | observed | TR-1 report section 3 |
| Self-play: 976 of 2,604 snapshot games timed out (744 after a sighting); per-window time-up share 7.4% to 74% | observed; cause unverified | SD-1 4.6, TR-1 section 7 |
| Sampled inference (T=1) resolved V7-5 seat A (1 of 16 draws) and halved V7-1 B, but not T4 (p04f, 14 and 13 of 16 draws); added sampled losses | observed, preliminary | TR-XP-results sections 3 and 7 |
| The BLEND turn loop is an executor cadence property; removing it changes no draw | demonstrated | ML-SD1-3-eval @e3308b5 (deferred by #210) |

Consequences for choosing: (a) the draws that remain after sampling (T4) are not a probability problem, so a lever that only raises policy entropy is expected to be partial (hypothesis, from TR-XP); (b) the self-play standoffs happen mostly after a sighting, so a sighting reward has no leverage there (observed); (c) the objective gives a draw exactly 0, equal to D = 0.5 in evaluation, so any draw or time penalty creates a metric mismatch (TR-1A-eval 4).

## 3. Read-only checks run for this proposal (no training; runtime 64.8 s and 48.3 s)

Scripts and output: `reports/tr2p/lurk_check.py`, `lurk_sampled.py`, `lurk_checks.out`. Scratch lurker class inside the script (not repo code). Harness `sd1_replay.py@ef65746` (only its ROOT line changed). Checkpoint SHA-256 `a6fac3c8...eb45`. Development conditions only: 64 training combos + 16 V7 (80 conditions). No H7.

| Seat under test | Opponent | W / D / L | Note |
| --- | --- | --- | --- |
| TR-1 checkpoint, greedy, seed 10,000 | lurker | 2 / 78 / 0 (n 80) | draws on 40 of 40 starts; observed |
| baseline-4 | lurker | 16 / 30 / 34 (n 80) | lurker is not a pushover: it beats baseline-4 in 34 of 80 |
| TR-1 checkpoint, sampled T=1.0, seeds 50,000 and 50,001 | lurker | 47 / 111 / 2 (n 160) | at least one decisive replicate on 34 of 80 conditions |

Reading (observed, one checkpoint): (1) the greedy shipped policy essentially never finds a rival that does not come, on any start; (2) the sampled policy finds the lurker in about 29% of games, so a training signal exists from the first updates (the reward is sparse, not absent). It does not show that training would move the greedy argmax: that is the hypothesis the run tests. These games are unpaired with any TR-2 result and are not evidence of strength.

## 4. Candidates, each evaluated separately

### 4.1 Exploration / first-sighting reward (alternative, not selected)

- Targets: the never-sighted draws (hypothesis: no reward for finding).
- Exact change: add `first_sight: float = 0.0` to `RewardConfig` (default off, existing tests unchanged); proposed value 0.1 (one heart dealt), paid once per episode to a seat the first decision its own observation holds an undisguised rival figure. Needs `--first-sight` CLI or config edit, a per-seat flag in `_Shaper`, and a test. About 30 lines.
- Farming: once per episode, so repeated sightings and repetitive movement earn nothing after the first. Maximum added return per game 0.1 (discounted).
- Weakness (by design): it is paid also when the opponent walks into view while the learner waits. Against baseline-4 that is 93% of sightings in wins (SD-1), so it rewards the existing reactive behaviour as much as exploration. Making it pay only for learner-initiated sightings needs the rival's trusted position (training-only view, as hearts already are): a displacement comparison before first sight, more code and a rule that is harder to interpret.
- No leverage on the 744 post-sighting self-play standoffs.
- Metric mismatch: a sighted draw gets +0.1 against 0 for an unsighted one. Small, but a reward change Saad must approve.
- Does it raise proactive initiation, not just movement? Unproven; the passive-payment flaw points to "not necessarily".
- Verdict: not primary. Keep as a labelled fallback only if the lurker run fails the floor for lack of signal (separate approval, separate run).

### 4.2 Separate roaming opponent, baseline-4 preserved (alternative, not selected in its roaming form)

- A roamer (a scripted seat that patrols or walks toward the rival) approaches. Evidence that approaching opponents reinforce the existing behaviour: in 166 of 179 wins the opponent closed the distance, and a WAIT-only seat wins by waiting against baseline-4. So against a roamer, waiting stays optimal (hypothesis, strongly suggested). It would reinforce reactive combat, as #210 worries. It also resembles baseline-4, which already runs SEARCH.
- The variant that applies pressure is the opposite design: the lurker (recommended in section 5). It is opponent diversity, so it stays within this lever, and it needs no reward.
- A roaming specialist remains useful for evaluation (ML-SD1-4 disclosure, a stratum for the shared-failure starts) but not as the training primary.

### 4.3 Entropy floor or schedule (alternative, not selected)

- Targets: entropy collapse (1.40 to 0.33; hypothesis for the mirror-match standoffs).
- Exact change: today `ent = 0.01` is a `TrainConfig` field with no CLI flag. A floor needs an adaptive coefficient in the train loop, for example `ent_t = 0.01 + 0.05 * max(0, 0.8 - H_prev)` (a proposal; 0.8 is near the update-100 value), logged per update. About 15 lines plus a test; default reproduces the sealed behaviour.
- Does it help the shipped greedy policy? Greedy ignores entropy. SEARCH becomes the argmax only if it beats WAIT (0.18 against 0.41 at the end of TR-1). A uniform entropy bonus gives no preference for SEARCH over WAIT. TR-XP shows that raising the SEARCH probability to its mean value (sampling) fixed only part of the draws (observed, preliminary).
- Combat harm: with a figure in view the policy is near-deterministic (median top probability 0.9986) and wins. A state-independent entropy bonus pushes against that; the harm is a hypothesis, measurable as a lower stochastic training win rate. A floor limited to no-figure states needs a per-sample flag in the batch: more code.
- Verdict: not primary; a weak mechanism for the shipped (greedy) behaviour.

### 4.4 Deferred by #210 (listed, not proposed)

WAIT-lock history feature (observation contract, CQ-1), BLEND executor Option A, vocabulary changes. A draw or time penalty is excluded here for the D = 0.5 mismatch (section 2c).

## 5. Recommended design: the lurker

Why it is interpretable: one factor changes (the opponent distribution). Reward, encoder, action vocabulary, masks, network, PPO settings, inference and gameplay are identical to TR-1.

- **Does the learner have to initiate?** Yes, for first contact (N3). The lurker does not search, so the learner must initiate first contact. After the lurker sees the learner it follows, strikes or climbs as baseline-4 does, so it can close the distance from then on. A purely stationary opponent is a different design; section 6.2 (D1) uses a WAIT-only probe for that question.
- **Reinforces reactive combat?** The lurker reacts once it sees the learner (baseline-4 combat rules), so combat remains reactive on its side; the encounter is learner-initiated. Against baseline-4 and the specialists the learner's old behaviour stays available, so waiting is not punished there (limit, see risks).
- **Farmable?** No reward term is added. Time-ups score 0.
- **Higher entropy harm?** Not applicable (no entropy change).

### 5.1 Code (done on `ml/TR-2-I`, frozen at 88e9978)

1. `agents/lurk_baseline.py`: `LurkBaseline(VersusBaseline)` returns `WAIT` where baseline-4 returns `SEARCH`; `make_lurk_baseline()`; `make_wait_only()` (the WAIT-only evaluation seat, which did not exist as a macro seat). `agents/versus_baseline.py` is not edited (test: identical to its 8e35b97 text).
2. `tools/rl/env.py`: `baseline-lurk` in `SPECIALIST_KINDS` and one branch in `make_opponent`. `tools/rl/train.py`: `baseline-lurk` appended to `OPPONENT_KINDS`.
3. `evaluation/tr2_eval.py`: the criteria tool (section 6). `docs/final/MACROS.md` discloses the lurker and the WAIT-only seat.
4. Tests `tests/test_TR2I_lurk.py`, `tests/test_TR2I_eval.py`: lurker equals baseline-4 on every decision except SEARCH to WAIT; baseline-4 outcome hashes (6 starts) equal the values computed at 8e35b97; the default config's draws and TR-1's mix's draws equal values computed at 8e35b97; the TR-2 mix draws the lurker at about 20%; criteria functions on hand-made rows; real games on a random-init net.
5. **Disclosed change to existing tests:** four one-line assertions that enumerated the kinds or the counter keys (`test_M2_opponent_sampling.py` twice, `test_M2_qa_independent.py`, `test_M5_opponents.py`) now include `baseline-lurk`. Behavioural effect: a non-default mix logs one more counter key, `baseline-lurk`, with value 0 for TR-1's mix. Draws, seeds and every other logged value are unchanged (golden test). The default config logs the same keys as before.

### 5.2 Run design (proposal for Saad)

| Item | Proposal |
| --- | --- |
| Init | **From scratch**, seed 0, as TR-1. Reasons: the matched comparison; the trainer has no init-from-weights path (new code); TR-1's collapsed entropy (0.33) and WAIT habit would make a fine-tune start where the lurker signal is weakest. Fine-tuning is an alternative, not recommended |
| Mix | `baseline=25,baseline-disguise=15,baseline-weapon=10,baseline-lurk=20,snapshot=30`. Only the 20 weight points taken from snapshot differ from TR-1 (25/15/10/50). Confound, stated: self-play falls from 50% to 30%. Self-play diagnostics (section 6.5) separate it from the lurker effect as far as one run can |
| Command | from `sm-run-88e9978`: `uv run --frozen --extra play --extra train python -m tools.rl.train --out tools/rl/logs/scroll-run-3 --seed 0 --seconds 5100 --workers 2 --opponent-mix baseline=25,baseline-disguise=15,baseline-weapon=10,baseline-lurk=20,snapshot=30 --broad-eval-every 25 --broad-eval-seeds 1` (TR-1's command with only the mix changed; ML-SD1-6 provenance logging is on by default) |
| Runtime cap | 5,100 s, as TR-1 (course limit 5,400 s). Time-ups cost 3,600 frames; estimate (hypothesis): lurker games decided in about 30 to 70% of cases, so mean cost per episode rises roughly 10 to 15% and the lurker share is partly offset by fewer self-play time-ups; expect roughly 270 to 330 updates (TR-1: 324). The run stops on time, so the update count is not reproducible, as in TR-1 |
| Freeze commit | **88e997892c84c115f67f1aa3f7e8a492e594d3c9** (`ml/TR-2-I`), the last commit that changes code; later commits on the branch change only documents. The measurement ran at 89a8e6c, whose only difference is the tool's location; 232 games re-run at 88e9978 (greedy-b4, greedy-wait, 72 collateral) match every state hash, first sight, class and hearts value. Gates 1 and 2 may require a fix commit, in which case the frozen commit becomes that commit and the measurement below is re-run on it (the tool is deterministic). The run uses a clean worktree `sm-run-88e9978` (`git worktree add ../sm-run-88e9978 88e997892c84c115f67f1aa3f7e8a492e594d3c9`; check `git rev-parse HEAD` and `git status` clean before starting) and records the SHA in the readiness record, as `READINESS-TR-1.md` did |
| Storage (N-2) | Needs 1 GB free (this machine: about 571 GiB free). ML-SD1-6 measured 0.42 MB per update plus about 700 bytes per game: about 125 to 140 MB for 300 to 330 updates, plus `log.jsonl` about 4 MB (TR-1: 3.9 MB). Well under the 500 MB budget (about 1,100 updates would be needed to reach it). Gzip after the run only, never prune |
| Provenance | Weights SHA-256; encoder version (unchanged, N_FEATURES from `agents/rl/encoder.py` at 8e35b97); action vocabulary and masking (unchanged; RIG_TRAP stays masked, #191); inference strategy (greedy, shipped default; sampled only as labelled experiments); macro executor version (unchanged, BLEND not touched); engine commit; opponent code commit including the lurker. No new versioning infrastructure (#209) |

## 6. Pre-registered validation (r2: every threshold numerically final; proposals for Saad; development starts only; never H7)

Tool: `evaluation/tr2_eval.py` at the frozen commit (section 5.2); blocks, seeds and thresholds are constants in that file, so a number below and the number the tool applies cannot differ. It plays the checkpoint on the existing `VersusRunner` (json copy mode, unthreaded, deterministic clock; the same harness settings as SD-1, whose greedy baseline-4 table it reproduces exactly: 73 W, 6 D, 1 L), reads positions, hearts and the first sight from the engine snapshot and from the seat's own observation, and never feeds anything back to the policy. It trains nothing, writes no weights and refuses held-out paths (tests).

Units (#209, #210): the start (pair and order; 40 directional starts: 32 training, 8 V7) is the independent unit; the seat and the opponent type are conditions inside it; seeds are evaluation replicates (one training seed). V7 is a development set the earlier analysis has seen (H7 is untouched), so every criterion is a post-hoc proposal informed by Option 1, the lurker checks and V7, set from the TR-1 control measured below **before any TR-2 row exists**. Candidate under test: the run's last weights. Every comparison is against the TR-1 checkpoint `a6fac3c8...eb45` on identical seeds. Frozen seeds: greedy 10,000 (as TR-1A and SD-1); sampled (T = 1.0, `SeededSampler`) 60,000 to 60,019, which are not in training, TR-XR/XF/XP (30000 to 30015, 40000 to 40031, 50000, 50001) or the checks. A rate near 0 or 1 at n 40 has a Wilson interval of about +-10 to 15 points; a pass with overlapping intervals is a point estimate, not a separated result, and is labelled so (Gate 2 N2a).

### 6.1 Definitions (Gate 2 N1, QA F3)
- **First sight** = the first decision at which the seat's own observation holds a figure with `kind == "rival"` (an undisguised rival; a guard or a disguised rival does not count). Frame = frame count at that decision.
- **Learner-initiated first contact** (`initiation_class`): `t1` = first-sight frame, `t0 = max(0, t1 - 60)`, `d0` = distance at `t0`, distance = columns + 4 x rows on one world plane (`pop.window.build_world`; rooms are placed on that plane, so a cross-room pair has a defined distance; a pair with an unplaced room is `undefined`, 0 of 1,296 measured games). `approach_learner = d0 - dist(learner(t1), opponent(t0))` (opponent held where it was), `approach_opponent = d0 - dist(learner(t0), opponent(t1))` (learner held where it was). **Tie rule:** equal values, including both zero and a sight at frame 0, are class `tie` and are not learner-initiated. Classes are reported separately: learner, opponent, tie, undefined, never sighted. The frame-0 position is read from the freshly built episode.
- **Unaided end:** a win with no sight of the rival (the WAIT-only seat died on its own). A start with an unaided end in the control is not testable for discovery.
- **Paired win:** the same game id (start, seat, opponent, seed) won by both checkpoints.

### 6.2 Discovery criteria (the acceptance test is finding the rival, not SEARCH frequency)
- **D1. WAIT-only probe** (greedy, seed 10,000, 80 conditions, 40 starts; the seat never moves, so every sight is the learner's own). TR-1 sights it in 2 of 80 games (V7-1 B at frame 24, V7-6 A at frame 408); 8 of its 10 wins are unaided (p02f, p03f, p05l, p06l end in 46 to 86 frames), so **36 starts are testable (28 training, 8 V7)**; the 4 unaided starts are excluded and reported. A start improves when TR-2 sights more of its two seat conditions than TR-1 (0 to 2). **Pass: at least 27 of the 36 testable starts improve (75%), at least 6 of them V7 (of 8).** Training and V7 are reported in separate rows; median first-sight frame on jointly sighted games, and found-wins (win with a sight) against unaided wins, are reported, not gated.
- **D2. Learner-initiated share** among sighted games against baseline-4 in the sampled arm (problem starts at 20 replicates plus collateral starts at 20 replicates: 1,600 games per checkpoint in the full run). TR-1 on the first 448 of those games: 103 of 362 sighted = **28.5%** (Wilson 24.1 to 33.3; ties 10, never sighted 86; greedy 8 of 68 = 11.8%). **Pass: TR-2 share at least 38.5% (TR-1 + 10 points) and its Wilson lower bound above TR-1's upper bound on the full 1,600 games.** The share is computed on sighted games, which selects on the outcome of initiation, so never-sighted games are shown beside it. Passing D1 alone (movement or a lucky sight) without D2 is not a pass of the discovery claim.

### 6.3 Decisive outcomes (draw reduction)
- **Problem starts, sampled arm, baseline-4:** 20 replicates per seat condition, matched control = sampled TR-1 on the same seeds (D1 of Gate 2: sampling alone resolves part of these draws). Start draw rate = mean of its two seat rates. TR-1 control (measured, 20 replicates x 2 seats): **p04f 0.925 (37 of 40), p11l 0.625 (25), V7-1 0.225 (9; seat A 0, seat B 9), V7-5 0.075 (3)**. Headroom = control rate at least 0.20, so **p04f, p11l and V7-1 have headroom and V7-5 has none** (it cannot pass and is reported). A start passes when the TR-2 rate is below half the control rate (p04f < 0.4625, p11l < 0.3125, V7-1 < 0.1125). **Pass: at least 3 starts pass, one of them V7: with three headroom starts, all three must pass, V7-1 included.** If a different control measurement left fewer than 3 headroom starts the verdict would be "not testable", stated before reading TR-2; with the measured control it is testable. V7-1 is the only V7 start with headroom, and its control rate sits just above the cut, so a pass there is a weak (marginal) result and is labelled so.
- **Greedy table (shipped default):** paired W/D/L per start and seat for TR-1 and TR-2 side by side on the four problem starts, baseline-4 and, separately, the two specialists (`greedy-spec`, 128 games; TR-1: 120/8/0). No rate or p-value from 2 games. If the sampled criterion passes and fewer than 3 of the 4 greedy starts convert (both seats non-draw), the reading is "sampled behaviour changed, greedy argmax did not".
- Specialists: the sampled problem block includes baseline-disguise and baseline-weapon (TR-1: p04f 0.90 and 0.90, p11l 0.725 and 0.625, V7-1 0.225 both, V7-5 0.075 both); they are separate rows and are not in the pass rule.
- **Lurker stratum, diagnostic only** (greedy 80, sampled 160 at seeds 60,000 and 60,001; TR-2 only): TR-1 greedy 2/78/0, sampled 53/104/3. It is in-distribution for TR-2 and not an acceptance gate.

### 6.4 Combat non-regression (gate: baseline-4)
- **Greedy losses:** training combos at most 1 of 64, V7 at most 2 of 16 (TR-1: 0 and 1).
- **Previously successful starts** (TR-1 greedy wins both seats: **35 starts**, all in the 36 collateral starts): a start fails when its sampled draw + loss rate (both seats equal, 20 replicates each, same seeds) rises by 10 points or more over sampled TR-1. **At most 2 failing starts** (changed from r1's 1: at n 40 and TR-1's own 4.9% draw+loss rate the difference has SD about 5 points, so each start fails by chance with probability about 2.5%, about 0.9 expected over 35 starts, and the chance of 2 or more is about 23%; allowing 2 cuts that to about 6%; these are estimates). Every failing start is listed with its draws and losses.
- **Hearts lost and win length on paired wins** (Gate 2 N3): over paired wins in the sampled baseline-4 arm and the greedy table. TR-1 measured on 448 sampled games: 357 wins, **mean hearts lost 0.57, share losing 2 or more hearts 9.8%, mean win length 979 frames** (collateral alone 0.50, 6.9%, 837; greedy 0.45, 4.1%, 969). The two halves of the collateral replicates differ by 0.02 hearts in the mean and 6 points in the share at n about 140, so noise at the full run's n (about 1,400 paired wins) is a few points at most. **Fail if** the paired mean hearts lost rises by 0.15 or more, **or** the paired share losing 2 or more hearts rises by 5 points or more, **or** the paired mean win length exceeds 1.25 x TR-1's. The mean and the share are both reported with Wilson intervals on the share. Wins are conditional on winning, so losses and draws are reported beside them. Few wins per start: these are pooled over paired games only, not classified per start.
- In-run diagnostic (not a gate): stochastic training win rate against baseline-4 in the last 20 updates against TR-1's 0.917.

**Overall reading.** The tool prints six verdicts: discovery_wait_only (D1), learner_initiated_share (D2), draws_problem_starts, greedy_losses, previously_successful_starts, hearts_and_length. "TR-2 meets the pre-registered criteria" needs all six to pass; any fail is a result about this run, not a retry. No threshold changes after data (section 10).

### 6.5 Self-play diagnostics (from the run's own output; unchanged from r1)
Per 25-update window: snapshot-game draw share (TR-1: 7.4% rising to 74%), after-sight against never-sighted share (TR-1: 744 of 976 after sight), entropy, macro mix (TR-1: BLEND 28% to 64%, SEARCH 19% to 5%). Descriptive; they cannot separate the lurker from the fall in self-play share (section 11). **Replay condition (ML-SD1-6): `python -m tools.rl.replay <run dir> --n 10` must replay at least 10 logged games, including snapshot games (`--only-snapshot --n 10`), to the same trace hashes; a mismatch stops all analysis of that run and is reported.** Also, once, the first real `ppo.update` check Gate 2 asked for. Post-run: replay at least 10 late post-sighting self-play standoffs with `diagnostics=True`.

### 6.6 Matched comparison, counts, timed slice and cost (E1, E7, QA F2)
- **Controls and candidate.** Same tool, harness, conditions and seeds for TR-1 and TR-2; last weights only; no checkpoint chosen by score. Confounds as in section 11: one training seed, the time cap makes the update count differ, self-play falls from 50% to 30%, provenance logging is on in TR-2 and was off in TR-1 (ML-SD1-6 claims it touches no RNG, reward or draw; not re-verified here).
- **Game counts per checkpoint (tool blocks):** greedy-b4 80, greedy-wait 80, greedy-spec 128, sampled-problem 480 (4 starts x 2 seats x 3 opponents x 20), sampled-collateral 1,440 (36 starts x 2 seats x 20) = **2,208**; TR-2 only: greedy-lurk 80, sampled-lurk 160 = 240. **Total 4,656 games.** Already measured for TR-1 (below): 1,056 of its 2,208 (all but 1,152 collateral games), plus its 240 lurker games.
- **Timed slice (this task; read-only, no optimiser step; the measurement itself).** 1,296 TR-1 games (greedy-b4 80, greedy-wait 80, greedy-lurk 80, greedy-spec 128, sampled-problem 480, sampled-collateral 288 at 4 replicates, sampled-lurk 160), run from commit 89a8e6c (the same code; the tool was then moved to `evaluation/`) in seven tool invocations, serial. **Sum of in-game wall time 558 s (9.3 minutes); the earlier 928-game subset took 317 s wall clock at load average 13 falling to 4.** The wall clock of the second run is not usable (the machine suspended during it: elapsed 14,513 s), so the in-game sum is the figure. Load average ranged 4 to 22, so this is **not a quiet-machine slice** (QA F2 stays open; a quiet machine may be faster). Measured seconds per game by block: greedy-b4 0.18, greedy-wait 0.87, greedy-lurk 0.62, greedy-spec 0.37, sampled-problem 0.57 (long 3,600-frame draws), sampled-collateral 0.14, sampled-lurk 0.39. The first 928-game run (frame-0 fix commit 5d816cc) and this run gave identical outcome counts and initiation figures for the shared blocks, and the greedy baseline-4 table equals SD-1's (73/6/1).
- **Projected evaluation cost** (blocks x those per-game seconds, serial, same load): one checkpoint's 2,208 games about 610 s (10.2 min); TR-2 adds 112 s for the lurker blocks: about 722 s. Remaining to run: TR-1's 1,152 collateral games about 165 s plus TR-2 about 722 s = **about 887 s (14.8 min)**; the whole matched protocol including what is measured about 22 min. This exceeds the 10-minute cap (#208), so it needs Saad's quoted approval (section 9). All blocks are independent and deterministic, so splitting across processes changes no result. The earlier r1 projection of 22 to 32 min for baseline-4 collateral used 0.30 to 0.43 s per game for every game; collateral games are in fact cheap (0.14 s).
- **Measured TR-1 baseline values the criteria use** (full table in `reports/TR-2-I-ml-agent.md`): see 6.2 to 6.4.

## 7. Risks of the recommendation

1. **Signal may not transfer to the greedy argmax** (hypothesis, mechanism per Gate 2). The policy sees only its own observation plus the `last_macro_*` flags (`agents/rl/encoder.py`), so in a no-figure state it cannot tell a lurker from baseline-4 or a snapshot. Against baseline-4 and snapshots WAIT is rewarded (ambush); against the lurker SEARCH is. The best policy for such a state is a mixture, and greedy inference takes the argmax of it. Whether SEARCH overtakes WAIT depends on the weighted return gap between the two, not on the presence of a lurker stratum; the lurker has 20% of episodes against 50% scripted opponents that reward waiting. **The mix share (20) is the dial.** A pass in the sampled arm with a fail in the greedy table is a plausible outcome (6.3, greedy table bullet). Sampled TR-1 finds the lurker in about 29% of games, so there is gradient, which is a necessary condition only.
2. **Lost ambush advantage.** A learner that always searches may take hearts it avoided by waiting. Section 6.4 gates losses, win length, hearts lost per win and previously successful starts.
3. **Run time.** Unfound-lurker games are 3,600 frames; fewer updates than TR-1 are possible (estimate, section 5.2).
4. **Self-play standoffs after sight are not targeted.** The lurker may leave them unchanged; the replay logging is what lets TR-2 diagnose them (ML-SD1-6 condition).
5. **Single training seed.** A pass is one pre-registered replicate, not a general result. A second seed needs its own approval and about 85 minutes.
6. **Confound with self-play share (5.2, section 11).**
7. **A new scripted opponent is a new comparison reference.** It does not alter baseline-4 or any published number. The lurker, and the WAIT-only probe used in 6.2 (D1), are disclosed in `MACROS.md` (TR-2-I) and frozen at 88e9978; any evaluation table that includes them says so.
8. **Position-specific learning (not ruled out).** The lurker could teach search that is specific to the training starts and does not help at p04f, p11l, V7-1 or V7-5. The per-start tables (6.2, 6.3) show it.
9. **Post-hoc criteria.** V7 has been seen by the analysis that produced these criteria. Passing V7 is evidence against overfitting the training starts but is not independent confirmation; only H7 is independent.

## 8. Shipped gameplay and inference

None change. The lurker is a training-time opponent only. Greedy stays the shipped default (#210); the shipped weights are unchanged; the observation, action vocabulary and masks are identical; RIG_TRAP stays masked.

## 9. What needs Saad

(1) Which lever (this proposal recommends the lurker; alternatives 4.1 and 4.3 are separate runs); (2) the mix and scratch-versus-init choice; (3) the thresholds in section 6, which are post-hoc proposals; (4) separate approvals for the implementation brief (TR-2-I), the training run, and the evaluation run over 10 minutes (quote: the remaining matched protocol, 3,600 games, about 15 minutes at the measured per-game times, about 22 minutes for the whole protocol; measured at load 4 to 22, not on a quiet machine); (5) **optional: a self-play-only control** (section 11): same command with the mix `baseline=45,baseline-disguise=15,baseline-weapon=10,snapshot=30` (self-play cut to 30% with no lurker). Cost (corrected, QA F1): about 85 minutes of training (5,100 s, 2 workers) plus its evaluation, the five blocks of section 6.6 without the lurker blocks: 2,208 games, about 610 s (10.2 min) at the measured per-game times, TR-1's control rows being shared with the main run; about 95 minutes in total and about 125 to 140 MB of run output. It separates the lurker from the self-play reduction as far as one seed can; two seeds per arm would be needed for variance and are not proposed. (6) Whether specialists are in the sampled collateral (6.4, E6: the proposal says no; the specialists stay in the greedy set and the sampled problem block; adding them to the 1,440-game collateral block would add 2,880 games per checkpoint, about 6.9 minutes each at 0.14 s per game, an estimate). Training iteration 2, shipped policy replacement and H7 remain unauthorised (#210).

## 10. Rollback

Nothing is written to `agents/rl/weights/**`; the TR-1 weights remain shipped and are the control. TR-2-I lives on the unmerged branch `ml/TR-2-I`, so abandoning it needs no change on `main`. A run that fails the completion floor, the replay condition or the combat non-regression criteria is recorded as a result with its run directory (gzip only, never prune), is not retried and is not tuned, and thresholds are not changed after seeing data. Shipping any TR-2 policy is a separate Saad decision after H7, which runs once for one final frozen candidate (#192).

## 11. How to read a result (E2)

- One run, one training seed (0), from scratch, with a time cap that changes the update count, and a mix that makes two changes at once: it adds a lurker (20 points) and removes self-play (50 to 30). One run cannot separate them, and the 6.5 diagnostics are descriptive.
- A pass is "the TR-2 mix is associated with the result in one replicate". It is not attributed to the lurker and is not a general result.
- A fail is a result about this run, not about the lever. It is not retried or tuned.
- Attribution needs the self-play-only control (section 9 item 5). Seed variance needs two seeds per arm. Neither is proposed here.
- The mix keeps scripted-combat exposure equal to TR-1 (50 points), so a combat regression cannot be blamed on less baseline exposure. Keeping snapshot at 50 and shrinking the baselines would trade one confound for another.
- Nothing in this proposal claims that the intervention works; every threshold is a post-hoc proposal.

## 12. Readiness checklist: the 14 contents required by #210

The wording of the 14 items is the Gate 2 brief's transcription of #210 (`tasks/TR-2-P-eval.md@9cb730f`; the pasted directive itself is not in the repo, QA N1, so the orchestrator should check the count and grouping). Where the brief lists several things in one phrase, they are grouped as one item.

| # | #210 item | Section | State |
| --- | --- | --- | --- |
| 1 | Recommended intervention and alternatives | 1, 4.1 to 4.4, 5 | in the proposal; Saad decides |
| 2 | Evidence | 2, 3 | in the proposal; QA reproduced the figures exactly; Gate 2 judged it supports the diagnosis, not the remedy |
| 3 | Exact reward or training-configuration changes | 5, 5.1 | no reward change; one new opponent kind and one changed mix; code listed, not written |
| 4 | Scratch versus initialise from TR-1 | 5.2 (Init row) | from scratch; reasons stated |
| 5 | Opponent distribution | 5.2 (Mix row), 11 | `baseline=25,baseline-disguise=15,baseline-weapon=10,baseline-lurk=20,snapshot=30` |
| 6 | Exact command, seed, worker count, runtime cap | 5.2 (Command, Runtime cap rows) | seed 0, 2 workers, 5,100 s |
| 7 | Frozen implementation commit | 5.2 (Freeze commit row) | 88e997892c84c115f67f1aa3f7e8a492e594d3c9 on `ml/TR-2-I`; Gates 1 and 2 of TR-2-I pending |
| 8 | Replay logging and storage estimates | 5.2 (Storage row), 6.5 | 0.42 MB per update plus about 700 bytes per game, about 125 to 140 MB; 10-game replay condition |
| 9 | Exploration and stalemate metrics | 6.1, 6.2, 6.5 | r2: discovery of the rival (D1, D2) with numeric thresholds; stalemate shown as draws and the self-play window diagnostics; post-hoc proposals |
| 10 | Combat non-regression criteria | 6.4 | r2: numeric (losses, 2 failing starts, hearts mean or share, win length) |
| 11 | Self-play diagnostics | 6.5, 11 | descriptive; cannot separate the self-play share |
| 12 | Matched comparison against TR-1 | 6.3, 6.6 | sampled TR-1 control on identical seeds; 4,656 games; measured per-game times; TR-1 values measured |
| 13 | Candidate-selection rules | 6.6, 10 | last weights only; a fail is a result, not a retry |
| 14 | Independent QA and Evaluation Specialist verdicts | not in this file | QA ACCEPT WITH NOTES (`reports/TR-2-P-qa.md@1a99099`); Gate 2 ACCEPT WITH NOTES (`reports/TR-2-P-eval.md@137868c`); both pending on this r1 (Gate 2 re-review of section 6 and this table is requested at the TR-2-I gate) |

Also required by the same directive: the four investigation questions are answered in sections 4 and 5 (roamer reinforcing reactive combat: 4.2; farmable reward: 4.1 and 5; entropy harm: 4.3; initiation not movement alone: 4.1 and 6.1 to 6.2), with the answers to the first and last revised by 6.2 and the N3 wording.
