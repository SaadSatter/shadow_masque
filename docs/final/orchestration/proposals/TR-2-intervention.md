# TR-2-P: recommended intervention for training iteration 2 (ML Agent proposal, read-only; r1)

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

- **Does the learner have to initiate?** Yes, for first contact (N3). The lurker does not search, so the learner must initiate first contact. After the lurker sees the learner it follows, strikes or climbs as baseline-4 does, so it can close the distance from then on. A purely stationary opponent is a different design; section 6.2(b) uses a WAIT-only probe for that question.
- **Reinforces reactive combat?** The lurker reacts once it sees the learner (baseline-4 combat rules), so combat remains reactive on its side; the encounter is learner-initiated. Against baseline-4 and the specialists the learner's old behaviour stays available, so waiting is not punished there (limit, see risks).
- **Farmable?** No reward term is added. Time-ups score 0.
- **Higher entropy harm?** Not applicable (no entropy change).

### 5.1 Exact code needed (minimal; not done here; a TR-2-I brief would carry it)

1. New `agents/lurk_baseline.py` (about 20 lines): subclass `VersusBaseline`, `choose` returns `"WAIT"` when the parent returns `SEARCH`; `make_lurk_baseline()`. `agents/versus_baseline.py` is not edited.
2. `tools/rl/env.py`: add `"baseline-lurk"` to `SPECIALIST_KINDS` and one branch in `make_opponent` (about 4 lines).
3. `tools/rl/train.py`: add `"baseline-lurk"` to `OPPONENT_KINDS` (1 line). The `mix` log keys then include it only for a non-default mix (M5 rule); a test must show the default (no `--opponent-mix`) and TR-1's exact mix reproduce prior draws and logs.
4. Tests `tests/test_TR2_lurk.py`: lurker equals baseline-4 on every decision except where baseline-4 returns SEARCH; baseline-4 outcome hashes unchanged (the 36 unaffected starts, as ML-SD1-4 required); the opponent-mix draw sequence for TR-1's mix is unchanged. No infrastructure beyond that. Hidden-information: the lurker reads only its own observation, like baseline-4.

### 5.2 Run design (proposal for Saad)

| Item | Proposal |
| --- | --- |
| Init | **From scratch**, seed 0, as TR-1. Reasons: the matched comparison; the trainer has no init-from-weights path (new code); TR-1's collapsed entropy (0.33) and WAIT habit would make a fine-tune start where the lurker signal is weakest. Fine-tuning is an alternative, not recommended |
| Mix | `baseline=25,baseline-disguise=15,baseline-weapon=10,baseline-lurk=20,snapshot=30`. Only the 20 weight points taken from snapshot differ from TR-1 (25/15/10/50). Confound, stated: self-play falls from 50% to 30%. Self-play diagnostics (section 6.4) separate it from the lurker effect as far as one run can |
| Command | `uv run --frozen --extra play --extra train python -m tools.rl.train --out tools/rl/logs/scroll-run-3 --seed 0 --seconds 5100 --workers 2 --opponent-mix baseline=25,baseline-disguise=15,baseline-weapon=10,baseline-lurk=20,snapshot=30 --broad-eval-every 25 --broad-eval-seeds 1` (TR-1's command with only the mix changed; ML-SD1-6 provenance logging is on by default) |
| Runtime cap | 5,100 s, as TR-1 (course limit 5,400 s). Time-ups cost 3,600 frames; estimate (hypothesis): lurker games decided in about 30 to 70% of cases, so mean cost per episode rises roughly 10 to 15% and the lurker share is partly offset by fewer self-play time-ups; expect roughly 270 to 330 updates (TR-1: 324). The run stops on time, so the update count is not reproducible, as in TR-1 |
| Freeze commit | A new commit on `ml/TR-2-I` from 8e35b97 containing only section 5.1, reviewed through Gate 1 and Gate 2; the run SHA is recorded in the readiness record (as `READINESS-TR-1.md` did), in a clean worktree `sm-run-<sha7>`. Not yet created |
| Storage (N-2) | Needs 1 GB free (this machine: about 571 GiB free). ML-SD1-6 measured 0.42 MB per update plus about 700 bytes per game: about 125 to 140 MB for 300 to 330 updates, plus `log.jsonl` about 4 MB (TR-1: 3.9 MB). Well under the 500 MB budget (about 1,100 updates would be needed to reach it). Gzip after the run only, never prune |
| Provenance | Weights SHA-256; encoder version (unchanged, N_FEATURES from `agents/rl/encoder.py` at 8e35b97); action vocabulary and masking (unchanged; RIG_TRAP stays masked, #191); inference strategy (greedy, shipped default; sampled only as labelled experiments); macro executor version (unchanged, BLEND not touched); engine commit; opponent code commit including the lurker. No new versioning infrastructure (#209) |

## 6. Pre-registered validation (proposals for Saad; development starts only; never H7)

Units per #209 and #210: the start (pair and order; 40 directional starts: 32 training, 8 V7) is the independent unit; seats and opponent types are conditions inside it; seeds are evaluation replicates (not training replicates: there is one training seed). The four draw starts are fixed: p04f and p11l (training starts) and V7-1 and V7-5 (V7). V7 is a development set that earlier analysis has already seen (H7 is untouched), so every criterion below is a post-hoc proposal informed by Option 1, the lurker checks and V7. They must be frozen, with the seeds, before the run. Candidate under test: the run's last weights (6.5). Every comparison is a paired table by start against the TR-1 checkpoint `a6fac3c8...eb45` on identical seeds, never pooled game counts, with Wilson 95% intervals on every rate (E1, E5). At 20 games per seat condition a Wilson interval is about +-20 points near 50%, and a rate of 0 of 20 still has an upper bound of 16.1% (0 of 40: 8.8%). A difference smaller than the intervals is not reported as a result.

### 6.1 Primary: draw reduction on the four problem starts (E3)
- TR-1 baseline-4 draws, greedy: p04f 2 of 2 seat conditions, p11l 2 of 2, V7-1 1 of 2, V7-5 1 of 2.
- **Greedy arm (the shipped default): a paired outcome table, not a rate.** Greedy is deterministic per condition, so each start has about 2 games (two seats) per opponent and the engine seed decides it. Report for each of the four starts the W/D/L of both seats for TR-1 and TR-2 side by side, for baseline-4 and, separately, the two specialists (not pooled). A start counts as converted when both of its seat conditions are non-draws for TR-2 and at least one was a draw for TR-1. No rate and no p-value is computed from 2 games.
- **Sampled arm (T=1.0, SeededSampler; the statistical arm).** At least 20 replicates per seat condition, fresh seeds not used in training, TR-XP or the checks (not 30000 to 30015, 40000 to 40031, 50000, 50001), the same seeds for both checkpoints. **The matched control is sampled TR-1 on the same seeds** (D1), not greedy TR-1: TR-XP already shows that sampling alone resolves part of these draws (p04f 14 and 13 of 16 draws, V7-5 A 1 of 16, V7-1 B 8 of 16), so a comparison to greedy would credit sampling. Per start, both seats equally weighted, draw rate with Wilson interval for TR-2 and for sampled TR-1. A start passes when the TR-2 draw rate is below half of the sampled-TR-1 rate on that start. A start where sampled TR-1 has a draw rate under 20% has no headroom: it is reported and cannot count as a pass.
- **Criterion (D2).** At least 3 of the 4 starts pass in the sampled arm and at least 1 of those is a V7 start with headroom. Training starts (p04f, p11l) and V7 starts (V7-1, V7-5) are reported in separate rows, and a pass on the two training starts plus nothing else does not satisfy the criterion. Note for Saad: with TR-XP's numbers, V7-5 A (1 of 16) probably has no headroom, so V7-1 is the likely deciding V7 start.
- **Reading of the two arms together.** If the sampled arm passes and the greedy table converts fewer than 3 of the 4 starts, the result is "sampled behaviour changed, greedy argmax did not" (risk 1), not a pass of the shipped policy.
- Specialists (baseline-disguise, baseline-weapon) are separate conditions on the same starts, not pooled.

### 6.2 Exploration, initiation and stalemate metrics (E4)
All computed offline by the evaluation tool from the trusted game state (the policy never sees it), per start and seat, W/D/L separate, with the games' diagnostics replay (`diagnostics=True`).

**Initiation metrics (D4). The old metric (learner cell changes against the opponent's before first sight) measures movement, not initiation, and a learner that paces passes it; it is kept as a descriptive companion only (TR-1: median 5 vs 22).** The four replacement metrics:
- (a) **Distance-closing before first sight.** In games with a first sight, over the 60 frames before it, compare learner-driven closing with opponent-driven closing: `approach_learner = d(t0) - dist(learner(t1), opponent(t0))` and `approach_opponent = d(t0) - dist(learner(t0), opponent(t1))`, where `d` is the cell distance at the window start `t0` and `t1` is the frame of first sight. A game is learner-initiated when `approach_learner > approach_opponent`. Report the learner-initiated share, in wins and in all sighted games. TR-1's value on this definition is not yet known (the earlier figure used cell counts) and must be measured by the TR-2-I diagnostics tool on the same games as the control before the criteria are frozen. Games with no first sight are counted separately as never-sighted.
- (b) **WAIT-only opponent probe** (out of training distribution): the greedy checkpoint against a seat that only issues WAIT, on the 80 development conditions for TR-2 and TR-1. Baseline-4 draws 6 of 6 against such a seat (SD-1), so every sighting and any win is the learner's own initiation. Report first-sight rate and median first-sight frame and win share, per start. The WAIT-only opponent is a new evaluation reference: it must be disclosed in `MACROS.md` and frozen before the run (Gate 2).
- (c) **Distinct new cells covered** per game before first sight and per 600-frame no-figure stretch, so pacing between the same cells counts once.
- (d) **SEARCH share** of picks, and SEARCH as argmax share, after first sight and during no-figure stretches of 600 frames or more (TR-1 no-figure argmax: 0.12%). This is the detector for repetitive movement. No reward term is added, so there is no reward to exploit; pacing could only waste time, and (c) and (d) would show it.

**Proposed initiation criterion (post-hoc proposal).** (b) TR-2's greedy first-sight rate against WAIT-only exceeds TR-1's on at least 30 of 40 starts, and (a) TR-2's learner-initiated share of sighted games exceeds TR-1's with non-overlapping Wilson intervals. Both are paired tables by start. A pass on (b) alone with (c) unchanged would be movement without initiation and is reported as such.

**Lurker stratum: diagnostic only (D5).** TR-2 greedy and sampled on the lurker conditions against the TR-1 table (greedy 2/78/0 on n 80, sampled 47/111/2 on n 160). It is in-distribution for TR-2, so it shows the policy learned its training opponent, not that it generalised; it is not an acceptance gate and the former 50% win-share and 30-of-40 gate is withdrawn. (b) and 6.1 on baseline-4 are the out-of-distribution evidence.

**Stalemate metrics.** WAIT-lock count (games with 100% WAIT in the last 600 frames, and distinct input vectors per 100 picks; TR-1: 3 of 80 baseline-4 games, 1 vector in 500); draws by cause (never sighted / after sight); entropy and macro mix per window (entropy is reported but is not a gate; whether more entropy harms combat is answered only by 6.3).

### 6.3 Combat non-regression (greedy and sampled; E5, E6)
**Scope (D7).** The gate is **baseline-4**: 36 collateral starts x 2 seats x 20 replicates, TR-2 and sampled TR-1 on identical seeds. The specialists are covered on the greedy 248-game SD-1 set (which includes them on the 64 training combos) as paired tables, not in the 20-replicate sampled collateral. Adding them to the sampled collateral is an option with its own cost (6.5).
- **Losses (greedy, baseline-4):** training combos at most 1 of 64 (TR-1: 0); V7 at most 2 of 16 (TR-1: 1, V7-6 seat B). Wilson intervals reported.
- **Previously successful starts** (greedy win on both seats in TR-1): a start fails when its combined draw+loss rate on the sampled arm (n 40: 20 per seat) rises by 10 percentage points or more over the sampled-TR-1 control on the same seeds. At n 40 and rates of 5 to 10%, the SD of the difference is about 5 points, so one false fail among 36 starts is expected by chance; for that reason at most 1 start may fail and any failing start is shown with both Wilson intervals. Draws and losses are reported separately. No start is classified on one stochastic game (#210).
- **Win length** against baseline-4 (TR-1 mean 1,035 frames): median not more than 25% longer than sampled and greedy TR-1 on the same games.
- **Hearts lost per win** (D8): median not more than 25% above TR-1's value on the same games (the TR-1 value is measured by the same tool; not yet known). A learner that wins more slowly at higher cost without losing more is still reported as failing this item.
- In-run diagnostic (not a gate): stochastic training win rate against baseline-4 in the last 20 updates against TR-1's 0.917.

### 6.4 Self-play diagnostics (from the run's own output)
Per 25-update window: snapshot-game draw share (TR-1: 7.4% rising to 74%), after-sight against never-sighted share (TR-1: 744 of 976 after sight), entropy, macro mix (TR-1: BLEND 28% to 64%, SEARCH 19% to 5%). These are descriptive and cannot separate the lurker from the fall in self-play share (section 11). **Replay condition (ML-SD1-6): `python -m tools.rl.replay <run dir> --n 10` must replay at least 10 logged games, including snapshot games (`--only-snapshot --n 10`), to the same trace hashes; a replay that does not match stops all analysis of that run and is reported.** Also, once, the first real `ppo.update` check Gate 2 asked for (the stub was used in tests). Post-run: replay at least 10 of the late post-sighting self-play standoffs with `diagnostics=True` to read the mechanism that TR-1 could not.

### 6.5 Matched comparison, candidate selection and evaluation cost (E1, E7)
- **Controls.** The TR-1 checkpoint, same harness, conditions, seeds and code line: greedy 248-game SD-1 set (reproduces 60/4/0 and 13/2/1); sampled TR-1 on the same fresh seeds for 6.1 and 6.3 (D1); the WAIT-only probe for TR-1 (6.2b).
- **Confounds, stated up front:** one training seed (no between-run variance); the time cap makes the update count differ; the self-play share falls from 50% to 30% with the mix (section 11); provenance logging is on in TR-2 and was off in TR-1, relied on (ML-SD1-6) to touch no RNG, reward or opponent draw, not re-verified here.
- **Candidate selection:** the **last weights** only, as TR-1; no checkpoint chosen by score. A run that fails the completion floor (at least 100 updates, 50,000 decisions, integrity) or the replay condition is a result, not a retry. No selection among arms after seeing results. Nothing is written to `agents/rl/weights/**`; shipping a TR-2 policy is a separate Saad decision after H7 (which runs once for one frozen candidate, #192).
- **Evaluation cost (E7), corrected.** Measured per-game times: 0.30 s (48.3 s per 160 games, ML Agent), 0.39 s (62.3 s per 160, QA, load average about 7) and 0.43 s (34.3 s per 80, the timed slice below, load average 8 to 10). The earlier "0.1 to 0.3 s per game, 10 to 15 minutes" is withdrawn. Serial, one process, counts from the formulas above:

| Block | Games | At 0.30 s | At 0.39 s | At 0.43 s |
| --- | --- | --- | --- | --- |
| 6.1 sampled TR-2: 4 starts x 2 seats x 3 opponents x 20 | 480 | 2.4 min | 3.1 | 3.4 |
| 6.1 sampled TR-1 control, same seeds | 480 | 2.4 | 3.1 | 3.4 |
| 6.3 sampled collateral, baseline-4 only: 36 starts x 2 x 20 x 2 checkpoints | 2,880 | 14.4 | 18.7 | 20.6 |
| 6.2b WAIT-only probe, greedy, 80 conditions x 2 checkpoints | 160 | 0.8 | 1.0 | 1.1 |
| Lurker stratum, TR-2 only: greedy 80 + sampled 160 | 240 | 1.2 | 1.6 | 1.7 |
| Greedy 248-game SD-1 set, TR-2 | 248 | 1.2 | 1.6 | 1.8 |
| **Total, baseline-4 collateral** | **4,488** | **about 22 min** | **about 29 min** | **about 32 min** |
| Option: sampled collateral also over both specialists | +5,760 | +28.8 | +37.4 | +41.3 |
| Total with specialists | 10,248 | about 51 min | about 67 min | about 73 min |

These are projections from per-game times that differ by 40% between measurements and by machine load; the diagnostics replay adds an unmeasured overhead. All blocks are independent and deterministic, so splitting across workers changes no result. Every total exceeds the 10-minute rule (#208), so the evaluation needs Saad's quoted approval (section 9) after a timed slice on a quiet machine; the slice below only checks the per-game figure.
- **Timed slice (run for this revision, read-only, no optimiser step).** The `lurk_sampled.py` loop on one seed (50000) over the 80 development baseline-4 conditions, TR-1 checkpoint hash verified by the harness, repo at `137868c`, harness `sd1_replay.py@ef65746` with only its ROOT line changed: sampled T=1 vs lurker W/D/L 22/56/2 (n 80), decisive replicate on 24 of 80 conditions, 34.3 s wall (35.5 s including uv startup), 0.43 s per game, load average 8 to 10 at the time (7.7 afterwards). It is a timing check, not an extra result: it is a one-seed subset of the 160-game table in section 3 and is not added to it.

## 7. Risks of the recommendation

1. **Signal may not transfer to the greedy argmax** (hypothesis, mechanism per Gate 2). The policy sees only its own observation plus the `last_macro_*` flags (`agents/rl/encoder.py`), so in a no-figure state it cannot tell a lurker from baseline-4 or a snapshot. Against baseline-4 and snapshots WAIT is rewarded (ambush); against the lurker SEARCH is. The best policy for such a state is a mixture, and greedy inference takes the argmax of it. Whether SEARCH overtakes WAIT depends on the weighted return gap between the two, not on the presence of a lurker stratum; the lurker has 20% of episodes against 50% scripted opponents that reward waiting. **The mix share (20) is the dial.** A pass in the sampled arm with a fail in the greedy table is a plausible outcome (6.1, last bullet). Sampled TR-1 finds the lurker in about 29% of games, so there is gradient, which is a necessary condition only.
2. **Lost ambush advantage.** A learner that always searches may take hearts it avoided by waiting. Section 6.3 gates losses, win length, hearts lost per win and previously successful starts.
3. **Run time.** Unfound-lurker games are 3,600 frames; fewer updates than TR-1 are possible (estimate, section 5.2).
4. **Self-play standoffs after sight are not targeted.** The lurker may leave them unchanged; the replay logging is what lets TR-2 diagnose them (ML-SD1-6 condition).
5. **Single training seed.** A pass is one pre-registered replicate, not a general result. A second seed needs its own approval and about 85 minutes.
6. **Confound with self-play share (5.2, section 11).**
7. **A new scripted opponent is a new comparison reference.** It does not alter baseline-4 or any published number. The lurker, and the WAIT-only probe used in 6.2b, must be disclosed in `MACROS.md` and frozen before any evaluation table includes them.
8. **Position-specific learning (not ruled out).** The lurker could teach search that is specific to the training starts and does not help at p04f, p11l, V7-1 or V7-5. The paired start table (6.1) shows it.
9. **Post-hoc criteria.** V7 has been seen by the analysis that produced these criteria. Passing V7 is evidence against overfitting the training starts but is not independent confirmation; only H7 is independent.

## 8. Shipped gameplay and inference

None change. The lurker is a training-time opponent only. Greedy stays the shipped default (#210); the shipped weights are unchanged; the observation, action vocabulary and masks are identical; RIG_TRAP stays masked.

## 9. What needs Saad

(1) Which lever (this proposal recommends the lurker; alternatives 4.1 and 4.3 are separate runs); (2) the mix and scratch-versus-init choice; (3) the thresholds in section 6, which are post-hoc proposals; (4) separate approvals for the implementation brief (TR-2-I), the training run, and the evaluation run over 10 minutes (quote 22 to 32 minutes for baseline-4 collateral, or 51 to 73 minutes with specialists in the sampled collateral, after a timed slice on a quiet machine); (5) **optional: a self-play-only control** (section 11): same command with the mix `baseline=45,baseline-disguise=15,baseline-weapon=10,snapshot=30` (self-play cut to 30% with no lurker). Cost: about 85 minutes of training (5,100 s, 2 workers, as TR-2) plus about 19 to 27 minutes of evaluation (3,768 games: 6.1 both arms, 6.3 baseline-4, WAIT-only probe and the greedy set; no lurker stratum), about 105 to 112 minutes in total, and about 125 to 140 MB of run output. It separates the lurker from the self-play reduction as far as one seed can; two seeds per arm would be needed for variance and are not proposed. (6) Whether specialists are in the sampled collateral (6.3, E6: the proposal says no, the option costs 29 to 41 extra minutes). Training iteration 2, shipped policy replacement and H7 remain unauthorised (#210).

## 10. Rollback

Nothing is written to `agents/rl/weights/**`; the TR-1 weights remain shipped and are the control. TR-2-I lives on the unmerged branch `ml/TR-2-I`, so abandoning it needs no change on `main`. A run that fails the completion floor, the replay condition or the combat non-regression criteria is recorded as a result with its run directory (gzip only, never prune), is not retried and is not tuned, and thresholds are not changed after seeing data. Shipping any TR-2 policy is a separate Saad decision after H7, which runs once for one final frozen candidate (#192).

## 11. How to read a result (E2)

- One run, one training seed (0), from scratch, with a time cap that changes the update count, and a mix that makes two changes at once: it adds a lurker (20 points) and removes self-play (50 to 30). One run cannot separate them, and the 6.4 diagnostics are descriptive.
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
| 7 | Frozen implementation commit | 5.2 (Freeze commit row) | not yet created: a commit on `ml/TR-2-I` after TR-2-I passes Gates 1 and 2 |
| 8 | Replay logging and storage estimates | 5.2 (Storage row), 6.4 | 0.42 MB per update plus about 700 bytes per game, about 125 to 140 MB; 10-game replay condition |
| 9 | Exploration and stalemate metrics | 6.2 | revised per E4; thresholds are post-hoc proposals |
| 10 | Combat non-regression criteria | 6.3 | revised per E5, E6 |
| 11 | Self-play diagnostics | 6.4, 11 | descriptive; cannot separate the self-play share |
| 12 | Matched comparison against TR-1 | 6.1, 6.5 | sampled TR-1 control on identical seeds; paired by start |
| 13 | Candidate-selection rules | 6.5, 10 | last weights only; a fail is a result, not a retry |
| 14 | Independent QA and Evaluation Specialist verdicts | not in this file | QA ACCEPT WITH NOTES (`reports/TR-2-P-qa.md@1a99099`); Gate 2 ACCEPT WITH NOTES (`reports/TR-2-P-eval.md@137868c`); both pending on this r1 (Gate 2 re-review of section 6 and this table is requested at the TR-2-I gate) |

Also required by the same directive: the four investigation questions are answered in sections 4 and 5 (roamer reinforcing reactive combat: 4.2; farmable reward: 4.1 and 5; entropy harm: 4.3; initiation not movement alone: 4.1 and 6.2), with the answers to the first and last revised by 6.2 and the N3 wording.
