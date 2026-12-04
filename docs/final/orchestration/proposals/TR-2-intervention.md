# TR-2-P: recommended intervention for training iteration 2 (ML Agent proposal, read-only)

Author: ml-agent (claude-sonnet-5-5). Base: `experiment/scroll` 8e35b97 (includes ML-SD1-6). Inputs: decisions #206 to #210 (#210 at main c4c31e8), `TR-1-CONSOLIDATED-REPORT.md`, `reports/SD-1-ml-agent.md` and `backlog/ML_BACKLOG.md` at ef65746, `reports/TR-1A-eval.md@23535c0`, `reports/TR-XP-results.md@06a3a95`, `reports/ML-SD1-3-*` (21322d3, e3308b5), `reports/ML-SD1-6-*` (8e35b97).

Nothing here is authorised. No code, reward, observation, action or weight was changed, no training was run, no H7 or held-out file was read. Thresholds are proposals for Saad. Per #210 the observation contract, the BLEND executor and the action vocabulary are deferred, and the three levers are evaluated separately.

Labels: **demonstrated** (code read or a control), **observed** (replay or log), **hypothesis** (untested).

## 1. Recommendation in one paragraph

Recommend ONE primary intervention: **opponent diversity by one new scripted training opponent, the "lurker"** (`baseline-lurk`): baseline-4's rule set with its final fallback `SEARCH` replaced by `WAIT`. It fights exactly as baseline-4 does once a rival is in view, but never walks toward the learner. Baseline-4 stays untouched. No reward change, no observation or action change, no shipped inference or gameplay change. Train from scratch with the TR-1 command and one changed mix. A true "roamer" is not recommended (it approaches, section 4.2). The sighting reward and the entropy floor are kept as separate, unselected alternatives (4.1, 4.3); they are not bundled.

The reason is evidence from TR-1 and from two read-only checks I ran for this proposal (section 3): greedy TR-1 against a lurker draws 78 of 80 games, on all 40 starts. The weakness is general, not confined to 4 starts. It is just that baseline-4, which approaches, never exposes it. A lurker is the one opponent where a win requires the learner to initiate the encounter, with no reward shaping.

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

- **Does the learner have to initiate?** Yes by construction. The lurker never moves toward the learner; a win needs the learner to leave its position, find it and win. Wins from the lurker's approach are impossible.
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

Units per #209 and #210: the start (pair and order, 40 directional starts: 32 training, 8 V7) is the independent unit; seats and opponent types are conditions inside it; seeds are stochastic replicates. The four draw starts p04f, p11l, V7-1, V7-5 are fixed. These are post-hoc criteria informed by Option 1 and the lurker checks, and must be frozen before the run. Candidate under test: the run's last weights (section 6.5).

### 6.1 Primary: draw reduction on the four problem starts
- Greedy value in TR-1: p04f 2 of 2 seat conditions draw, p11l 2 of 2, V7-1 1 of 2, V7-5 1 of 2 (baseline-4).
- Rate per start, both seats equally weighted. Pass for a start: rate reduced by more than half (100% to below 50%; 50% to below 25%), which for greedy means 0 draws on both seats; for the sampled T=1 arm, at least 20 replicates per seat condition, fresh seeds not used in training, TR-XP, or checks (not 30000 to 30015, 40000 to 40031, 50000, 50001), pooled draw rate against greedy TR-1's value as above.
- Pass for the criterion: at least 3 of the 4 starts pass, in both arms. Greedy is the shipped default and is primary.
- Specialists (baseline-disguise, baseline-weapon) are separate conditions reported on the same starts, not pooled.

### 6.2 Exploration and stalemate metrics (reported per start and seat, W/D/L separate)
Lurker stratum (paired: the TR-1 checkpoint on the same 80 conditions is the table in section 3: greedy 2/78/0, sampled 47/111/2); SEARCH share of picks and SEARCH as argmax share when no figure is in view (TR-1: 0.12%); first-sighting frequency and frame; learner cell changes before first sight against the opponent's (TR-1 median 5 vs 22; this is the proactive-initiation measure: share of wins in which the learner covered at least as many cells as the opponent, TR-1 6 of 179 plus 7 equal); WAIT-lock count (games with 100% WAIT in the last 600 frames, and distinct input vectors per 100 picks; TR-1: 3 of 80 baseline-4 games; 1 vector in 500); draws by cause (never sighted / after sight). Proposed gate on the lurker stratum: greedy win share on lurker conditions at least 50% (TR-1 2.5%) and decisive on at least 30 of 40 starts; stated as a proposal. This stratum is in-distribution for TR-2 and is reported as such; the generalisation evidence is 6.1 on baseline-4.

### 6.3 Combat non-regression (greedy and sampled, baseline-4 and specialists)
- Losses (greedy, baseline-4): training combos at most 1 of 64 (TR-1: 0); V7 at most 2 of 16 (TR-1: 1, V7-6 seat B).
- Previously successful starts (greedy win on both seats in TR-1): a start fails if its combined draw+loss rate rises by 10 percentage points or more on the sampled arm (at least 20 replicates per seat condition, TR-1 checkpoint run on the same seeds as the matched control); not classified on one stochastic game (#210). At most 1 such start may fail. Draws and losses reported separately.
- Win length against baseline-4 (TR-1 mean 1,035 frames): median not more than 25% longer; hearts lost per win reported.
- In-run diagnostic (not a gate): stochastic training win rate against baseline-4 in the last 20 updates compared with TR-1's 0.917.

### 6.4 Self-play diagnostics (from the run's own output)
Per 25-update window: snapshot-game draw share (TR-1: 7.4% rising to 74%), after-sight against never-sighted share (TR-1: 744 of 976 after sight), entropy, macro mix (TR-1: BLEND 28% to 64%, SEARCH 19% to 5%). **Replay condition (ML-SD1-6): `python -m tools.rl.replay <run dir> --n 10` must replay at least 10 logged games, including snapshot games (`--only-snapshot --n 10`), to the same trace hashes; a replay that does not match stops all analysis of that run and is reported.** Also, once, the first real `ppo.update` check Gate 2 asked for (the stub was used in tests). Post-run: replay at least 10 of the late post-sighting self-play standoffs with `diagnostics=True` to read the mechanism that TR-1 could not.

### 6.5 Matched comparison and candidate selection
- Control: the TR-1 checkpoint `a6fac3c8...eb45`, same harness, same conditions, same seeds, same code line. Greedy 248-game SD-1 set (reproduces 60/4/0, 13/2/1); the lurker stratum; sampled T=1 arms for 6.1 and 6.3. Report as a paired table by start, never pooled game counts (E1).
- Confounds stated up front: one training seed (no between-run variance; seeds of the sampled arm are replicates of evaluation, not of training); the time cap makes the update count differ; the self-play share changes with the mix; provenance logging is on in TR-2 (it was not in TR-1) but touches no RNG, reward or opponent draw (ML-SD1-6 verified).
- Candidate selection: the **last weights** only, as TR-1; no checkpoint chosen by score. A run that fails the completion floor (at least 100 updates, 50,000 decisions, integrity) or the replay condition is a result, not a retry. No selection among arms after seeing results. Nothing is written to `agents/rl/weights/**` and shipping a TR-2 policy is a separate Saad decision.
- Evaluation cost (projection to replace with a timed slice): greedy sets about 100 s per 248 games; sampled arms about 0.1 to 0.3 s per game; 4 problem starts x 2 seats x 3 opponents x 20 = 480 games; collateral 36 starts x 2 seats x 20 x 2 checkpoints = 2,880 games. Total roughly 10 to 15 minutes: above the 10-minute rule of #208, so that evaluation needs Saad's quoted approval and a measured estimate first.

## 7. Risks of the recommendation

1. **Signal may not transfer to the greedy argmax** (hypothesis). Sampled TR-1 finds the lurker in 29% of games, so there is gradient, but SEARCH must overtake WAIT in no-figure states. If not, the lurker stratum may improve in sampled but not greedy play.
2. **Lost ambush advantage.** A learner that always searches may take hearts it avoided by waiting. Section 6.3 gates losses, win length and previously successful starts.
3. **Run time.** Unfound-lurker games are 3,600 frames; fewer updates than TR-1 are possible (estimate, section 5.2).
4. **Self-play standoffs after sight are not targeted.** The lurker may leave them unchanged; the replay logging is what lets TR-2 diagnose them (ML-SD1-6 condition).
5. **Single training seed.** A pass is one pre-registered replicate, not a general result. A second seed needs its own approval and about 85 minutes.
6. **Confound with self-play share (5.2).**
7. **A new scripted opponent is a new comparison reference.** It does not alter baseline-4 or any published number.

## 8. Shipped gameplay and inference

None change. The lurker is a training-time opponent only. Greedy stays the shipped default (#210); the shipped weights are unchanged; the observation, action vocabulary and masks are identical; RIG_TRAP stays masked.

## 9. What needs Saad

(1) Which lever (this proposal recommends the lurker; alternatives 4.1 and 4.3 are separate runs); (2) the mix and scratch-versus-init choice; (3) the thresholds in section 6; (4) separate approvals for the implementation brief (TR-2-I), the training run, and the evaluation run over 10 minutes. Training iteration 2, shipped policy replacement and H7 remain unauthorised (#210).
