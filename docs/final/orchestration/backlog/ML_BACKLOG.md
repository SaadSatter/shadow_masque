# ML improvement backlog

Owner: ML Agent (`../agents/ml-agent.md` §3). Each entry: id, area, evidence (file@commit) or `speculative`, expected benefit, effort, risk, required validation (tuning/validation only, never H7), approval needed. Demonstrated and speculative entries are kept in separate tables. No entry is implemented without a brief.

Entries ML-SD1-n were added by task SD-1 (#207 item 4), branch `ml/SD-1`. Each carries the six fields #207 asks for: demonstrated weakness, evidence, intervention, retraining required, expected benefit and risks, validation criteria. The evidence root is `reports/sd1/` (scripts, derived data, `sd1_summary.json`) and `reports/SD-1-ml-agent.md`; all numbers are greedy replays of checkpoint `a6fac3c8...eb45` (scroll-run-2) on development scenarios at `experiment/scroll` 03ead03, seed 10,000, 248 games (see the report for denominators and labels). Nothing here is a performance claim, and no entry is authorised: every intervention needs a brief, and each one that changes the observation, action vocabulary, rewards, training or shipped inference needs Saad (#183, #189, #191, #192, #207).

**Revision SD-1-r1 (Evaluation Specialist E1 to E7, QA N1; documentation only).** Wording corrected, thresholds and minimum n added to ML-SD1-1 to 6, ML-SD1-7 to 9 moved to a watch list, and a recommended priority added. Unit of evidence: draws sit on about 4 of 40 directional starts (`p04`, `p11`, `V7-1`, `V7-5`); quote "4 of 40 starts (6 of 80 games)" and never use 80, 14 or 179 as sample sizes. Thresholds below are proposals to be fixed before any run is briefed; none is approved.

The rows below the line "SD-1 entries" use the labels observed / demonstrated cause / unverified hypothesis exactly as in the report.

## Demonstrated (ML-SD1-1 to 6; six fields each, validation with thresholds and minimum n)

| id | area | evidence | benefit | effort | risk | validation | approval |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ML-SD1-1 | policy weakness / exploration: the greedy policy almost never selects SEARCH (32 of 26,098 no-figure picks) | SD-1 report §4.1 | removes the "never sighted" stalemates | medium | see entry | see entry | Saad (methodology or inference change) |
| ML-SD1-2 | policy weakness: WAIT lock (a greedy fixed point) | SD-1 report §4.2, `sd1_fixedpoint.json` | removes the all-WAIT draws | medium | see entry | see entry | Saad (observation contract) |
| ML-SD1-3 | macro executor: BLEND turn-in-place loop and timeouts | SD-1 report §4.3 | removes the BLEND/turn draws; fewer wasted decisions | small | see entry | see entry | Saad (macro behaviour) and Tech Lead |
| ML-SD1-4 | opponent diversity / baseline: baseline-4 SEARCH never finds a stationary rival | SD-1 report §4.4, `sd1_controls.json` | training and evaluation opponents stop sharing the same blind spot | small | see entry | see entry | orchestrator, Tech Lead |
| ML-SD1-5 | combat: long mutual-sweep duels that end decisively (no draw comes from them) | SD-1 report §4.5 | shorter duels; low value on this evidence | medium | see entry | see entry | Saad (CQ-1 if the vocabulary changes) |
| ML-SD1-6 | self-play: logged stalemates cannot be replayed | SD-1 report §4.6, `sd1_logstats.json` | makes the next run diagnosable | small | see entry | see entry | orchestrator (logging only) |

### Recommended priority (Evaluation Specialist, Gate 2 at 70e60de; pending Saad)

This is a recommendation, not a decision. Saad decides the order and any intervention.

1. ML-SD1-1 (a), through the approved Option 1 experiment (greedy vs sampled, no retraining). (b) to (d) contingent on its result.
2. ML-SD1-6 (logging, no training), in parallel; cheapest and the only way to diagnose the self-play standoff before any retraining.
3. ML-SD1-4, as disclosure first: report the 4 shared-failure starts as their own stratum; do not edit baseline-4 (comparability).
4. ML-SD1-2, decided after Option 1.
5. ML-SD1-3: read-only diagnosis of why the leg is blocked first; no macro change until then.
6. ML-SD1-5: lowest; no draws come from it.

ML-SD1-7 to 9 are on the watch list below and do not compete in priority.

## Watch list (not backlog items; no weakness demonstrated)

ML-SD1-7 to 9 do not carry the six fields #207 asks for and are not ranked. They are kept as notes so nobody mistakes them for demonstrated weaknesses.

| id | area | idea | benefit | effort | risk | validation | approval |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ML-SD1-7 | policy | FLEE and CLIMB are never chosen (probability about 0 and 0.012), STRIKE is 94 % at one heart. One loss in 208 scripted-opponent games (V7-6 seat B; the 248 include 40 self-play games, whose 2 recorded seat-A losses are the same policy winning as seat B). The weakness is not demonstrated; the loss has several possible causes. | unknown | medium | a flee habit may lengthen games | dev-split stalemate share and loss count must not worsen | Saad |
| ML-SD1-8 | sword throw, disarm, recovery | The policy cannot THROW (no macro uses it, `agents/macros.py`). No disarm or lost-sword event occurred for the learner in 248 games; the weapon baseline threw in 4 of 64 training-start games (2 distinct starts), all learner wins. Nothing to fix is demonstrated. Expanding the vocabulary would need CQ-1. | unknown | large | contract change; #191 keeps RIG_TRAP masked | n/a | Saad |
| ML-SD1-9 | disguise | DISGUISE chosen in 9 of the 12 baseline-4 games where it was available; the learner broke each disguise by striking (9 of 9); it beat a disguised baseline in 76 of 84 games (40 of 44 against baseline-4, 36 of 40 against baseline-disguise). These are game counts over shared trajectories, not independent samples. No weakness shown; not exercised against a disguise that never breaks. | unknown | small | n/a | n/a | none |

## SD-1 entries (details)

### ML-SD1-1: the greedy policy almost never selects SEARCH, so a rival that does not come to it is never found

- **Demonstrated weakness (observed).** Every draw the checkpoint plays against the scripted opponents on development starts is a game in which it never sighted the rival in 3,600 frames: 6 of 80 distinct baseline-4 games on 4 of 40 starts (4 games on 2 training starts, 2 on V7; the independent unit is the start), repeated identically against baseline-disguise and baseline-weapon (same trace hashes), so 14 of 14 draw rows. In its 179 wins with a sighting, the opponent changed cell more than the learner before first sight in 166 (93 %; learner median 5 cell changes, opponent 22). On the 40 checkpoint-against-itself games, 38 draws, all never sighted.
- **Evidence.** `reports/SD-1-ml-agent.md` §4.1; `sd1_summary.json` (`locating`, `additions.first_sight_in_wins`, `additions.p_search_when_no_live_figure`, `macro_profile`); replays `T:p11l:A:b4`, `T:p04f:A:b4`, `V:V7-5:A:b4`, `S:p00f:A:self`. When no figure is in view (26,098 picks) the mask allows WAIT, BLEND, SEARCH, CLIMB and DISGUISE; the policy's mean probability is WAIT 0.41, BLEND 0.39, SEARCH 0.18, CLIMB 0.01, and SEARCH is the argmax in 32 picks (0.12 %). With a rival or guard in view, STRIKE is 0.88.
- **Demonstrated cause (partial).** Greedy takes the argmax, and SEARCH is the argmax in only 32 of 26,098 no-figure picks, so a greedy seat almost never selects SEARCH (this is not the same as not moving: BLEND is 29 % of those picks). The control `C2` (a WAIT-only seat against baseline-4) draws on all 6 starts, so baseline-4 does not find a stationary rival either (entry ML-SD1-4). Why training left SEARCH at 0.18 is an unverified hypothesis (no reward for sighting or covering ground; a hide-and-wait habit that pays against opponents that approach).
- **Intervention options.** (a) Sampled inference: SEARCH would be chosen at roughly one no-figure pick in five by arithmetic on mean probabilities (0.18). Caveats (E7): a mean, not a per-state rate; the net is asked every 4 decisions, so a sampled SEARCH can be overwritten before it reaches an exit; at T = 0.5 about 9 %; sampling adds noise where the policy is near-deterministic. A null or negative result would not refute the hypothesis. This is the Option 1 experiment under #207 and needs no retraining. It is not a shipped change. (b) Training changes (a draw or time penalty, a coverage or sighting shaping term, more opponents that do not approach): methodology, retraining required. (c) An observation feature for "decisions since a rival was last seen" or "rooms visited": contract change (CQ-1), retraining required. (d) An inference rule that forces SEARCH after N pickless decisions: production inference change, not authorised.
- **Retraining required.** (a) no; (b) yes; (c) yes; (d) no.
- **Expected benefit and risks.** (a) fewer never-sighted stalemates; risk: sampled play may lose some wins that greedy secures (the cost of the 70 % of picks that are not decisive); unverified. (b) risk: a draw penalty makes the training objective differ from the D = 0.5 evaluation metric (Evaluation Specialist note on TR-1A); (c) risk: a larger input interface; (d) risk: hides the learned behaviour.
- **Validation criteria (proposed thresholds, to be fixed before a run is briefed).** Development starts only (40 directional starts: 32 training, 8 V7; specialists as extra conditions; never H7). Report per start with `evaluation/e1_reporting.stalemate_table`; do not pool game counts. Minimum n: on each of the 4 draw starts at least 20 sampled games per arm (distinct seeds), plus every one of the 40 starts at least once per arm. Pass for intervention (a): the draw rate on each of the 4 draw starts is below 50 % of its greedy value (greedy is 100 %), so the never-sighted draw starts fall from 4 to at most 1 of 40; no more than 1 other start newly loses or draws; per-start win rate on previously won starts does not fall by more than 10 percentage points; the SEARCH share of sampled picks is reported. Reading rule: if the draws persist the baseline co-cause (ML-SD1-4) and the WAIT lock (ML-SD1-2) are next; a null does not justify a retrain alone.
- **Approval.** Saad for any of (a) as a shipped change, (b), (c), (d).

### ML-SD1-2: a WAIT lock is a fixed point of the greedy policy

- **Demonstrated weakness (observed).** In 3 of 80 distinct baseline-4 games (`T:p11l` seat A and B, `V7-5` seat A) the learner answers WAIT at every decision for the whole game (600 of 600 picks, one cell, 0 inputs other than WAIT). Checkpoint against itself: 9 of 40 games all-WAIT for the whole game, 6 more in the last 600 frames.
- **Evidence.** Report §4.2. `sd1_fixedpoint.json`: in `T:p11l:A:b4` the policy saw 1 distinct 251-feature input vector in 500 consecutive picks and chose WAIT each time. The median top probability in the draw games' last 600 frames is 0.571 (`sd1_summary.json` `logits`).
- **Demonstrated cause.** Same input vector, deterministic net, same argmax. The input stays the same because nothing moves and the only history features (`last_macro`, status, figure tracks) are unchanged.
- **Intervention.** History the policy can use to leave the lock: an observation feature for time without sighting or without change (CQ-1); or entropy kept above a floor in training so that sampled play is not near-greedy; or sampled inference (no retraining).
- **Retraining required.** Yes for the observation feature and the entropy floor; no for sampling.
- **Expected benefit and risks.** Removes the all-WAIT draws (3 of the 6 baseline-4 draws, and the lock in self-play). Risks: contract change; a lock can reappear at another input vector; entropy floor may cost win rate.
- **Validation criteria (proposed).** Development starts only, never H7. Minimum n: the 3 WAIT-lock draw starts (`T:p11l` both seats, `V7-5` seat A) with at least 20 sampled or retrained-policy games each; the 9 all-WAIT self-play games are a secondary check. Pass: games with 100 % WAIT picks in the last 600 frames fall to 0 on those 3 starts; at least 2 distinct input vectors per 100 consecutive picks (`sd1_fixedpoint.py`; the lock is 1 vector in 500); draws at the 3 starts below 50 % of the current rate; at most 1 additional start loses or draws among the other 37. A new lock at another vector counts as a failure. The entropy-floor option is a training method change (Saad).
- **Approval.** Saad.

### ML-SD1-3: BLEND turns in place and times out

- **Demonstrated weakness (observed).** `BLEND:timeout` is reported in 1,645 decisions across 69 of 248 games. In `T:p04f:A:b4` the learner issues 243 LEFT and 243 RIGHT in 3,600 frames over 4 cells, then repeats; 9 distinct input vectors in 98 picks. 3 of the 6 baseline-4 draws are BLEND-and-WAIT loops (`T:p04f` both seats, `V7-1` seat B); the other 3 are WAIT locks (ML-SD1-2).
- **Evidence.** Report §4.3; `sd1_summary.json` `macro_failure_decisions`, `loops_learner`; `sd1_fixedpoint.json`.
- **Demonstrated cause (partial).** The macro's code (`agents/macros.py` `_do_blend`: walk until blocked, pause, turn, leg done) and the trace show a leg that is blocked at once, so it turns, and the policy picks BLEND again. That the learner chooses BLEND again is the policy; that the leg cannot progress is the macro. Why the leg is blocked on these starts is unverified.
- **Intervention.** Macro executor change (a blocked BLEND returns "done" with a reason the policy sees, or walks the other way): Tech Lead area, changes gameplay-facing behaviour of both the baseline and the policy.
- **Retraining required.** No to implement; yes to recover the policy's behaviour if the macro's meaning changes materially.
- **Expected benefit and risks.** Fewer wasted decisions; risk: baseline behaviour also changes, which moves every measured number (history rows, E1) and needs Saad.
- **Validation criteria (proposed; criterion fixed per E5).** First a read-only diagnosis of why the BLEND leg is blocked on `T:p04f` and `V7-1` (no macro change before it). The earlier criterion "no change to the 80 outcome hashes outside those starts" is unachievable if BLEND semantics change at all, since every game with a BLEND decision moves. Instead, before the change, state which games' hashes may move (every game with at least one BLEND decision) and require every other game's hash to be identical. Development starts only, never H7; minimum n: all 80 baseline-4 games (40 starts, both seats). Pass: BLEND timeout decisions fall by at least 50 % from 1,645 (over the 248-game set); draws on `T:p04f` (both seats) and `V7-1` seat B go from 3 to 0; no previously won game becomes a draw or loss; the baseline change is disclosed and a pre-change baseline is kept as a comparison opponent.
- **Approval.** Saad (macro semantics), Tech Lead implements.

### ML-SD1-4: baseline-4 does not find a rival that stays still

- **Demonstrated weakness (observed, scripted opponent).** In all 6 draws the baseline's `SEARCH` ran for the whole game inside 2 rooms (273 to 285 cell changes). With baseline-4 in both seats the same 6 starts end by a win in 123 to 381 frames on 5 of 6; on V7-5 seat A baseline-4 against baseline-4 also times out. With a WAIT-only seat against baseline-4, 6 of 6 time out.
- **Evidence.** Report §4.4; `sd1_controls.json`; `sd1_summary.json` `additions.opp_macro_tail100_in_draws`.
- **Demonstrated cause (partial).** The control shows the stalemate needs a rival that does not approach; the baseline's search covering 2 rooms is observed. Why it does not go further is unverified (`agents/macros.py` `_do_search` and `SEARCH` timeouts of 80 decisions are candidates).
- **Intervention.** Fix or diversify the scripted search (Tech Lead), or add a roaming specialist to the opponent mix (opponent diversity). Also relevant for evaluation: draws against baseline-4 on these starts are shared failures.
- **Retraining required.** No for the fix; yes if the opponent mix changes.
- **Expected benefit and risks.** Honest measurement of the learner; risk: the baseline is a published reference (decisions in force), so changing it breaks comparability.
- **Validation criteria (proposed).** Preferred route is disclosure plus an additional roaming opponent, not an edit of baseline-4 (comparability). Limit of the evidence (E2): the WAIT-only control is identical to the learner only on the three WAIT-lock draws (state hashes equal); for the BLEND-loop draws it is an analogy. `V7-5` seat A (baseline-4 against baseline-4 within 1 cell, still a time-up) is an unexamined stalemate, unverified. If a revised or additional opponent is built: WAIT-only control on the 4 draw starts (both seats, 6 games) with at least 5 of 6 now ending decisively; baseline outcome hashes for the 36 unaffected starts unchanged (pass: 0 differing hashes); report the 4 shared-failure starts as their own stratum in every comparison from now on.
- **Approval.** Orchestrator and Saad for any change to a baseline.

### ML-SD1-5: long mutual-sweep duels that end decisively

- **Pattern (observed; not a demonstrated weakness: no combat time-up draw occurred, 0 of 14 draws against scripted opponents and 0 of 38 self-play draws, so these are long duels that end, not stalemates).** In 78 of 193 wins (and the one self-play decisive game `S:V7-1:A:self`) both seats issue 20 or more SWEEP inputs; 28 of 73 baseline-4 wins on 15 distinct starts. `T:p03l:A:b4`: frames 700 to 756 show both seats on the same two cells with 3 hearts each and a SWEEP from each every 18 frames; mutual-SWEEP rows run from frame 126 to 1530 (79 rows). Baseline-4 wins: median 640 frames, 90th percentile 2,019, maximum 2,121.
- **Evidence.** Report §4.5; `sd1_summary.json`; replay `T:p03l:A:b4 700 760`.
- **Demonstrated cause (partial).** Both seats run the same `_attack` rule (`agents/macros.py`: SWEEP when armed and the target is not in low stance); the policy chooses only STRIKE, not the blow. The rule is symmetric, so identical timing makes identical clashes. Why simultaneous sweeps do not hurt (duel resolution) was not examined: unverified.
- **Intervention.** Vary the attack choice (macro rule or a richer vocabulary: this is CQ-1 territory) or give the policy separate attack macros.
- **Retraining required.** Yes if the vocabulary changes.
- **Expected benefit and risks.** Shorter duels, fewer timeouts risk. Risks: contract change, a changed baseline if the rule is shared.
- **Validation criteria (proposed).** Development starts only, never H7; minimum n: all 80 baseline-4 games (28 of 73 wins on 15 starts carry the pattern). Pass: games with 20 or more mutual SWEEPs fall from 28 of 73 wins to at most half; the 90th percentile win length (2,019 frames now) does not rise; losses stay 0 on training starts and at most 1 on V7; a change to a shared rule moves baseline-4, so disclose it. Benefit is low on this evidence (no draws).
- **Approval.** Saad.

### ML-SD1-6: logged self-play stalemates cannot be replayed

- **Demonstrated weakness (observed).** In the run's log (`diag.stochastic_train.by_opponent`), 976 of 2,604 snapshot games timed out, 744 after sight and 232 without. The 50 % snapshot opponent weights were not saved, and `log.jsonl` holds no per-game seeds, starts or trace hashes, so none of these games can be re-created. The nearest proxy (the final checkpoint against itself, greedy, 40 games) did not reproduce the after-sight pattern: 38 draws, all never sighted, and 2 decisive games. The mechanism of the logged 744 is unverified.
- **Evidence.** Report §4.6; `sd1_logstats.json`.
- **Intervention.** Persist each snapshot's weights (or hash and file) per pool update and log per game: update, seed, start pair, seat, opponent id, snapshot id, trace hash, frames, outcome. `tools/rl` logging only.
- **Retraining required.** No to add the logging; the benefit appears in the next approved run.
- **Expected benefit and risks.** Self-play stalemates become diagnosable by replay. Risk: disk use; the change must not alter any sampled draw (tests that the opponent mix and RNG streams are unchanged).
- **Validation criteria (proposed).** No learning run (`max_iters=0` or `total_seconds=0` only). Minimum n: at least 10 logged games from a zero-update call. Pass: 10 of 10 logged games replay to the same trace hash from the logged seed, start, seat, opponent id and snapshot id; each snapshot's weights hash is stored and equals a re-hash of the file; a unit test shows the opponent mix and RNG streams are identical with and without the logging (0 differences over at least 1,000 draws).
- **Approval.** Orchestrator for the logging change; Saad for the run that uses it.
