---
handoff_id: HO-TR3-PROPOSAL-ml-agent
task_id: TR3-PROPOSAL
date: 2026-12-08 ET
from: ml-agent
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/TR3-PROPOSAL.md@2b239dd; reports/PT-6-eval.md@2c11867 (gate/PT-6-eval); reports/PT-7-p1-eval.md@09f444a (gate/PT-7-p1-eval); reports/PT-6b-TR2-impact.md@990af17 (ml/PT-6b-TR2-impact); TR-2 run logs read-only at ../sm-run-88e9978/tools/rl/logs/scroll-run-3 (summary.json, log.jsonl, config.json, driver log)
source_branch: ml/TR3-PROPOSAL
source_commit: 8babd41 (experiment/scroll; base, report-only task)
reviewed_commit: n/a
verdict: n/a
scope: proposal for retraining the rival (TR-3) under the revised rules; nothing run
next_action: orchestrator takes section 8 to Saad; no implementation or run before his answers
student_decision_required: yes (section 8)
---

# TR3-PROPOSAL: ml-agent report

Status: done. Proposal only. No training of any size (not even a zero-update trainer call), no timing rollout, no H7, `evaluation/heldout/**` not opened, no `--live`, no weights written. The only things run were `git`, `ls`, and a read-only Python reader over the TR-2 `log.jsonl`. Everything in section 4 is read from logs; every forward number is labelled an estimate.

## 1. Facts this proposal rests on (from the three reports and the run logs)

| # | Fact | Source |
| --- | --- | --- |
| F1 | TR-2 (ppo-scroll-run-3, SHA-256 254690a8...6ebab) against the three spk1 bots, greedy, 80 conditions each: 0.804 vs historical bots and 0.692 vs spk1 bots on the PT-6 engine; on the PT-7-p1 candidate (1c9a5e1) 0.410 over five spk bots (164 W / 216 L / 20 D of 400), against 0.685 on be6afaf. Weapon bots worst: 0.312 (spk1), 0.338 (spk2), 0.362 (spk3) | PT-6-eval Table A; PT-7-p1-eval Table 1 |
| F2 | The PT-7 p1 drop is driven by the 25% disarm roll hunk (reverting it alone removes 117 of 216 losses, but 161 games become time-up draws); the protection and gate hunks change little. "A rule effect and a retraining question, not a bot or harness fault" | PT-7-p1-eval N1, Table 5 |
| F3 | The PT-6 spike rules and "a hit does not push a downed body" each cost TR-2 11 to 14 points. TR-2 dies on spikes mostly near the start (frame 39 to 81) on p02f, p04l, p11f (60% of its 562 spike deaths), then p08f, p11l, p03l with spk1 bots. spk1 bots win p11f and p02f from the same observation, so the deaths there are a failure to avoid, not a spawn disadvantage | PT-6-eval Table B |
| F4 | A large share of the historical bots' losses on the revised engine is the bot dying on spikes (129 of 240 games). Historical-bot win rates overstate TR-2; spk1 figures are the fair ones | PT-6-eval Table A |
| F5 | TR-2's macro expansion (`MacroExecutor`/`plan_path`) still plans a careful step onto spikes as safe. By #264.2/#267 TR-2 gets no hardcoded spike avoidance; the planner fix (spk1) is for scripted bots only. The learner can only avoid spikes by choosing macros differently in the state | PT-6b-TR2-impact sections 2, 4 |
| F6 | The trainer opponent kinds are `baseline, snapshot, baseline-disguise, baseline-weapon, baseline-lurk` (`tools/rl/train.py:80`, `tools/rl/env.py:145-160`). None of the spk bots (`baseline-4-spk1`, `baseline-disguise-spk1`, `baseline-weapon-spk1/2/3`) is wired for training. The trainer has no init-from-weights path (`TrainConfig`, `train.py:290` calls `ppo.init_params`) | code read at 8babd41; TR-2-intervention 5.2 |
| F7 | PT-7 part 2 (guard combat) is not on `experiment/scroll` at 8babd41. Guard deaths of TR-2 are already 443 of 8,400 on the candidate (lower bound, 126 on be6afaf); the guard-sweep loops (p03f, V7-7 B, V7-8 A) remain and are "part 2 territory" | PT-7-p1-eval N2, Table 4 |

## 2. Section (1): what to train on, and from what

### 2.1 Which rules

TR-3 should be trained on the final rules, because F2 and F7 show that rules still being changed decide the outcome of the games the policy learns from. Part 2 changes how guards fight, which alters what the learner experiences in rooms with guards (443 TR-2 guard deaths already). A policy trained on pre-part-2 rules has to be re-measured on the final engine anyway.

Two options, for Saad (section 8, D1):

- **X. Wait for the rule freeze, one run.** All code work starts now (section 3 below, no run). The run starts the day the engine is frozen. Cleaner artefact, and one set of rules in the evidence. The risk is calendar (section 6).
- **Y. Hedged: run A now on the present engine, then fine-tune on the final engine.** Gives a TR-3 candidate even if part 2 slips. Costs two runs, needs new code (init-from-weights, section 2.2), and the final artefact is a warm-started policy rather than a matched-recipe one. If part 2 turns out to change little for a duel with the rival, run A may be usable as it is after re-measurement; if not, it is an interim artefact.

My recommendation: **X if the rule freeze is expected within two days of the go decision, Y otherwise.** I do not know the part-2 date; the orchestrator does.

### 2.2 From scratch or warm start from TR-2

| | From scratch (recommended primary) | Warm start from TR-2 |
| --- | --- | --- |
| What it is | The TR-2 recipe, seed 0, on the final engine with the opponents of section 3. One factor group changes (engine and opponent planner), so the comparison to TR-2 is interpretable | New loader reads `ppo-scroll-run-3.json` into the numpy params (the file is `sm-ppo-mlp-1`, 251-64-64-9, plain lists), then the same PPO |
| New code | none for the trainer | `--init-weights PATH --init-sha256 HASH` (about 30 lines, refuses a wrong hash, test that a zero-update run re-exports the same weights); disclosed change, needs Saad |
| Evidence for | TR-2 reached train win rate near 1.0 against its mix by about update 200 (about 530 s) and ran to 3,018 updates in 5,108 s, so a full scratch run is affordable | Starts from a competent policy (0.975 on the old engine, F1). Cheaper if the policy only needs to learn the roll and the new spike rule |
| Evidence against | None specific | TR-2's entropy had collapsed to 0.124 at the last update (initial 1.52) and was still falling (0.47 at update 1000, 0.26 at 2000). The proposal that built TR-2 gave the same reason to avoid fine-tuning TR-1 ("collapsed entropy would make a fine-tune start where the signal is weakest", TR-2-intervention 5.2). The reward landscape changes (disarm, spikes), and a low-entropy policy adapts slowly. I have no measurement of this; it is a hypothesis |
| Interpretability | Matched to TR-2: the difference is the engine and opponents | Confounded with the TR-2 init |

Recommendation: **scratch as the primary run (A).** If Saad wants a hedge and the compute is free, run a warm start (B) concurrently as a labelled experiment (section 4.3); both are judged by the same pre-registered tool. Neither is chosen by score (`checkpoint_chosen_by_score: false` stays): the last weights of the run are the candidate; if both runs exist, choosing between them is a post-hoc comparison on development starts and must be labelled so, with the choice recorded before H7.

## 3. Section (2): opponents

The point of the opponent change is F4 and F6: against the historical bots the learner is rewarded for games the bot loses to spikes, so the signal about how to avoid dying is weak. In the TR-2 log the training win rate against the mix is already 1.0 from about update 200 on, which is evidence that the historical mix stopped being a hard teacher on the old engine; on the revised engine, with the spk1 bots, TR-2 wins 0.69, so the mix would stay informative.

**Proposed mix (same proportions as TR-2, one-for-one substitution, so only the opponent behaviour changes):**

| TR-2 kind | weight | TR-3 kind | New code |
| --- | --- | --- | --- |
| baseline | 25 | baseline-4-spk1 | wire in `tools/rl/env.py:make_opponent` and `train.py:OPPONENT_KINDS` (existing class `agents/spike_aware.py`) |
| baseline-disguise | 15 | baseline-disguise-spk1 | wire |
| baseline-weapon | 10 | baseline-weapon-spk3 | wire (`agents/hold_aware.py`; it removes rival knockdown chains, which would otherwise give long degenerate training games) |
| baseline-lurk | 20 | baseline-lurk-spk1 | **new**: a lurker on the spike-aware executor (the current lurker is a subclass of the historical baseline-4 and still steps onto spikes). Small subclass plus a differential test against baseline-4-spk1 (equal except SEARCH answered by WAIT), as TR-2-I did |
| snapshot | 30 | snapshot | none (self-play pool of 6, every 5 updates) |

Disclosed consequences: (a) it is a change of the training opponent distribution, a methodology change for Saad (D2); (b) evaluation must not reuse only the training opponents (section 7): spk2 is held out of training on purpose, and the historical bots stay as a secondary row; (c) default behaviour for the existing kinds must stay byte-identical (golden test of the plan and the draws, as TR-2-I did).

**Optional emphasis (D3), not recommended without Saad's reading:** weapon opponents are 10% of the TR-2 mix, yet the weapon bots are where TR-2 loses most on the candidate (0.31 to 0.36, TR-2 stabbed 33 to 36 times of 80). Raising baseline-weapon-spk3 from 10 to 20 and taking 10 from baseline-4-spk1 (25 to 15) is a demonstrated-deficiency response, but it is untested, it is a second mix change inside one run, and it confounds the comparison with TR-2. I would keep the TR-2 proportions for run A and use the emphasis only in a second run if A shows the weapon gap persisting.

**Not proposed:** training against TR-2 as a frozen opponent (a policy tuned to the old rules is not a clean teacher); the full spk2 in the mix (kept for evaluation); a different self-play fraction (TR-2-I already noted that 30% self-play was a confound vs TR-1).

## 4. Section (4): wall-clock and compute, from past logs on this machine

### 4.1 Measured (TR-2, the run that exists)
Apple M4, 10 cores, 24 GB; `uv run ... python -m tools.rl.train --seed 0 --seconds 5100 --workers 2` from `sm-run-88e9978` at 88e9978, 2026-12-05 04:53:49Z to 06:19:04Z (driver log: elapsed 5,115 s, exit 0).

| Measure | Value (from `summary.json`, `log.jsonl`) |
| --- | --- |
| Updates / episodes / steps | 3,018 / 48,288 / 2,082,275 |
| Wall | 5,107.9 s (stopped: `time_cap`); policy errors 0; pure-Python final check 128 / 128 wins vs baseline (tuning starts, not a strength claim) |
| Per update | 1.69 s mean (about 2.7 s for the first 100 updates, 1.4 s in the later ones); 0.106 s per episode wall at 2 workers |
| Elapsed at update 100 / 500 / 1,000 / 2,000 | 269 s / 1,270 s / 2,197 s / 3,604 s |
| Entropy at update 100 / 1,000 / 2,000 / 3,018 | 0.85 / 0.47 / 0.26 / 0.12 |
| Run directory size | 637 MB (provenance logging on: `games.jsonl`, `snapshots`) |

Caveat the orchestrator should see: the TR-2 proposal predicted "270 to 330 updates (TR-1: 324)" for this run; the run did 3,018, ten times more, and `ppo-run-1`'s own summary says 1,568 updates in 4,812.6 s. Per-update cost depends strongly on game length (a time-up game is 3,600 frames; the logged mean was 800 to 2,200 frames), so planning from an update count is unreliable. The TR-1 figure of 324 is as quoted in that proposal; I did not open a TR-1 log.

### 4.2 Estimate for TR-3 (labelled estimate, not measured)
The cap stays 5,100 s (course limit 5,400 s), so a run is about 85 to 86 minutes of wall clock plus setup and the final check (the run took 5,115 s end to end). The number of updates is the uncertain part: the revised engine has more time-up draws (321 of 8,400 TR-2 games on the candidate vs 41 on be6afaf) and a policy learning the roll will have long games early. A reasonable planning range is **1,200 to 3,000 updates** inside the cap (about 1x to 2.5x the per-update cost of TR-2). The wall-clock cost is the same either way because the run stops on time. A fixed-iteration stop is a different design and not proposed.

Run A needs the machine for about 90 minutes; the evaluation after it is separate (section 7: PT-6-eval measured 15,120 games and PT-7-p1-eval 33,600 in single-process steps under 10 minutes each at 7 to 17 games per second, so a full re-measurement of TR-3 and a TR-2 control is roughly 1 to 2 hours of wall clock, an estimate from those rates).

### 4.3 Concurrency (D4)
The machine has 10 cores and TR-2 used 2 workers (plus the main process). Running A and B at the same time with 2 workers each would use about 6 processes. I expect it to fit, but the TR-2 run saw load averages of about 4 to 6 while running, and the repository rule is one full test suite at a time. Wall-clock interference is unmeasured, so a concurrent B is an estimate until a first measurement exists. Changing `--workers` changes episode ordering and therefore the trajectory (the trainer fixes ordering per worker count), so A must keep `--workers 2` to stay matched with TR-2. This is for Saad to allow.

### 4.4 Cost before the run (no training)
The code work in section 5 needs only unit tests plus, if Saad allows it, a timing check (rollouts with a fixed or random policy, no optimiser step; the ML Agent procedure F6 permits `max_iters=0`). I have not run it; it is part of the implementation brief, not this proposal.

## 5. Section (3): reward and curriculum

**Recommendation: none.** Reward (terminal plus shaping +0.1 per heart dealt, -0.1 per heart lost, +0.05 for disguise), the 8 tuning starts and 32 combinations, the network, PPO settings, encoder (251 features), the 9-slot vocabulary with `RIG_TRAP` masked, and 6-frame cadence all stay as in TR-2. Reasons:

1. One change group (engine plus opponents) keeps the TR-2 versus TR-3 comparison interpretable.
2. The measured failures are in outcomes the existing reward already prices: a spike death is a terminal -1; a stabbing loss is -1 plus -0.1 per heart. I found no evidence that shaping is the cause of F1, F3. Whether the learner can assign the spike death to the macro choice is the real question (next point), not the reward magnitude.
3. The roll decides games that would otherwise be time-up draws (PT-7-p1-eval Table 5). Draws are scored 0, so a policy that learns to pursue disarm-then-stab outcomes is rewarded by the terminal. No draw penalty is proposed (TR-2-I excluded one for the D = 0.5 mismatch; nothing here changes that).

**The one real risk, stated plainly (F5).** The learner's macro expansion still plans a careful step onto spikes. TR-3 can only learn to avoid p02f, p04l, p11f by choosing macros that do not route over the spike tiles in that state; the window includes spike tiles (150 tile features), so it is learnable, but credit is delayed and the 8 tuning starts include only some of the spike starts. If the spike starts remain failures after run A, the proposed options are: (i) accept and disclose; (ii) a TR-3-specific executor that does not plan a careful step onto spikes, which is a TR-2/TR-3 expansion change that #264.2 and #267 forbid without Saad's explicit approval, and under which the policy would be trained against that executor (PT-6b-TR2-impact section 2). I do not propose (ii) now. It is D5.

**Curriculum:** none. A spike-start emphasis (oversampling p02f, p04l, p11f in the start cycle) is a possible curriculum, but the start cycle over 32 combinations is part of the comparability with TR-2 and the tuning starts are an owner decision (#44). Not proposed; mentioned so it is not rediscovered as new.

**Two speculative levers, kept visibly separate from the evidence above (all `speculative`):** a larger entropy coefficient to keep exploration against the roll (TR-2's 0.01 let entropy fall to 0.12); a frozen TR-2 as one self-play opponent. No measurement supports either; neither is in the proposed run.

## 6. Section (5): risk to the G4 date and the fallback

G4 is described in the brief as one week away. The older `STATUS.md` (2026-12-02 block) said Friday 2026-12-11; I have not verified the current date, and the orchestrator should use whichever it holds. Time budget below is in working-day estimates, not measurements.

| Step | Estimate | Dependency |
| --- | --- | --- |
| Opponent wiring, new lurk-spk1, tests (default-config golden, differential, hidden-info source scan) | 0.5 to 1 day | brief, Saad D2; can run before the rule freeze |
| Pre-registered criteria tool, extending `evaluation/pt7_p1_eval.py` (Evaluation Specialist) | 0.5 day | after the engine freeze for the numbers, before TR-3 rows |
| TR-2 control re-measure on the final engine | 1 to 2 h wall | rule freeze |
| Run A (and B) | about 1.5 h each; 3 h if sequential | Saad's approval of the exact run; rule freeze |
| Evaluation (TR-3 and control, dev starts) | 1 to 2 h wall plus reading | after A |
| QA Gate 1, Evaluation Gate 2, Gate 3 | about 1 day | |
| Integration: new weights file, `RIVAL_*` pin, web bundle, docs, tests, rollback note | 0.5 day | gates |

Total from approval about 3 to 4 working days if the engine is frozen by about day 1 to 2. That fits a one-week G4 only if the rule freeze is early and nothing fails a gate; there is no slack for a second QA-Bug Fix cycle and one retrain. The run itself is cheap; the gates and integration dominate.

**Hard rule:** the TR-3 weights are a new versioned artefact (`ppo-scroll-run-4` or similar, new file, new SHA-256). TR-2 weights and pipeline are never overwritten; `RIVAL_*` moves only after the gates and Saad's approval, and rollback is the existing `INT-I-rollback.md` pattern pointing back at 254690a8...6ebab.

**Proposed go/no-go dates (for the orchestrator to set):** (a) if the engine is not frozen by the date from which the 3 to 4 days no longer fit before G4, run A on the present engine (option Y) or stop; (b) if TR-3 has not passed Gate 2 by the day before G4's code freeze, do not integrate it.

**Fallback (disclosure, no code):** ship TR-2 as is, with these disclosures already supported by evidence: trained before the revised rules (spike rules, downed-body protection, disarm roll); 0.410 greedy win rate over five spk bots on the PT-7-p1 candidate engine against 0.685 before (dev starts, 400 games); weakest against weapon bots (0.31 to 0.36); no H7 result; does not set traps. The scripted baseline remains the in-game fallback rival (#217). The TR-2 numbers must be re-measured on the final engine, which is also the control for TR-3, so the work is not wasted either way. Additional fallback: ship TR-3 only if it passes and say TR-2 is retained for rollback.

## 7. Section (6): evaluation plan (development starts only; H7 untouched)

No H6/H7 file is opened or run. Per the PT-7-p1-eval note, "after PT-7 part 2 repeat Table 5 with the guard hunk added, report the engine effect and the bot effect separately" is done on the final engine before any TR-3 row exists, so the control is fixed first.

1. **Control first:** TR-2 re-measured on the final engine over the 80 development conditions (40 starts, both seats; greedy seed 10,000; sampled seeds 60,000 to 60,019) against: baseline-4-spk1, disguise-spk1, weapon-spk1, weapon-spk2, weapon-spk3, plus a secondary row against the historical bots and the lurk and WAIT-only seats. This is the TR-3 baseline, measured before any TR-3 game.
2. **Pre-registered criteria, written by the Evaluation Specialist before TR-3 rows (my proposed form, numbers to be set from the control, not from TR-3):** (i) aggregate greedy win rate over the five spk bots above the control by a margin whose Wilson interval does not overlap it (with the caveat that three bots play nearly the same game, so true n is about 40); (ii) no more losses than the control on the training starts; (iii) TR-3 deaths by spikes below half of TR-2's (candidate: 66 of 400 greedy games); (iv) TR-3 not worse than the control against each opponent class (weapon bots are the weak class, so reported separately); (v) time-up draw count not above the control's (guards against a stalemate policy); (vi) seat symmetry reported, not gated. These resemble the TR-2-I structure (the tool prints one verdict per criterion; any fail is a result, not a retry).
3. **Opponent separation (important):** spk2 is not in the training mix, the historical bots are not in it, and V7 duels (16) are not training starts. Results are reported as in-sample (training opponents and tuning starts) and out-of-sample (spk2, historical bots, V7) in separate rows; the training-win-rate column from the trainer log is never used as evidence.
4. **Hidden information and determinism:** the existing `evaluation/pt7_p1_probe.py` pattern: key paths and legal-action digests unchanged (76 key paths, 21-action vocabulary), same-seed replay, source scan that no new opponent kind reads engine state, a test that every new opponent kind consumes only its own seat's observation and legal list.
5. **Training integrity:** `policy_errors` 0, no `weights.failed.json`, last weights (not chosen by score), the in-run broad-eval curve reported but not a gate, entropy and mix logged. `python -m tools.rl.completion <run>` for the completion verdict.
6. **Claims:** development starts, labelled "pre H7"; no strength claim. H7: the one-claim ledger rule (E1-D6, #202, #203) means the final frozen candidate is chosen by the orchestrator and Saad before H7 and the existing H7 package names TR-2; it needs a new package if TR-3 becomes the candidate. The #274 amendment is untouched here.
7. **Regression guard on TR-2 artefacts:** SHA-256 check of `ppo-scroll-run-3.json` is retained in `load_net`; the TR-3 file is a different path and hash.

## 8. Section (7): decisions for Saad (not answered here)

| ID | Question | My recommendation |
| --- | --- | --- |
| D1 | Option X (wait for the rule freeze, one run) or Y (run on the present engine, fine-tune after)? Or do not retrain and ship TR-2 with disclosure? | X if freeze is within 2 days of go; Y otherwise; do not retrain if the freeze would leave less than 3 working days before G4 |
| D2 | Approve the opponent change (spk bots replace historical bots in the training mix, TR-2 proportions, new `baseline-lurk-spk1`)? A methodology change | Yes, one-for-one substitution |
| D3 | Emphasise weapon opponents (10 to 20) in run A? | No for A; reconsider after A |
| D4 | Allow a concurrent warm-start run B (new `--init-weights` code, a disclosed trainer change), and run it with 2 workers beside A? | Optional; only if compute is idle; A is the primary |
| D5 | Is a learner-side spike-avoiding executor ever allowed (#264.2/#267)? | No, unless A fails the spike criterion and you decide so |
| D6 | The exact run approval: the command, seed 0, `--workers 2`, `--seconds 5100`, output path, output weights file name, the freeze commit, and who writes `agents/rl/weights/**` (a brief must name it). No run until then | The approval brief names all of these |
| D7 | Whether the mix and criteria in sections 3 and 7 are accepted before the control is measured (they should be fixed before any TR-3 row) | Yes |
| D8 | The go/no-go dates in section 6 | The orchestrator proposes them once the part 2 date is known |

## 9. Constraints respected
Observation contract (251 features), macro vocabulary (9 slots), `RIG_TRAP` masked (#191), reward values, the 8 tuning starts and the training methodology are unchanged in the proposed run A. The only methodology changes are the ones listed in D2 and (optionally) D4. TR-2's weights and pipeline are preserved. No hidden-information change: every proposed opponent plays through its own seat's observation and legal list.

## Acceptance criteria to evidence
| # | Brief item | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | What to train on; warm start vs scratch | Yes | section 2 |
| 2 | Opponents (spk1/spk3, self-play mix) | Yes | section 3 |
| 3 | Reward and curriculum changes with reasons | Yes (none proposed) | section 5 |
| 4 | Wall-clock and compute from past logs on this machine | Yes | section 4 (measured TR-2; estimates labelled) |
| 5 | G4 risk and fallback (ship TR-2 with disclosure) | Yes | section 6 |
| 6 | Evaluation plan, dev starts only, #274 untouched | Yes | section 7 |
| 7 | Decisions for Saad | Yes | section 8 |

## Tests run
None. No code, test or weights file changed; this report is the only file added. The full suite is not needed for a document-only change and was not run.

## Findings
- [minor, for the orchestrator] `TR-2-intervention.md` predicted 270 to 330 updates for the TR-2 run; the run did 3,018. Do not size a TR-3 run from that document; use section 4.
- [minor] The log value "TR-1: 324 updates" in that proposal and `RL_POLICY.md`'s ppo-run-1 row (1,568 updates) refer to different runs; I did not open the TR-1 log, so I cannot confirm the 324.
- [minor] Neither the cost of the new opponents' inference per episode nor the mean game length under the final engine has been measured; both are estimates.
- No findings on hidden information or the observation contract (nothing changed).

## Known limitations
All estimates in sections 4.2, 4.3 and 6 are estimates. I did not measure a spike-aware bot's cost as a training opponent, did not run a zero-update trainer call, and did not look at the part-2 branch (not on the base). The PT-6-eval and PT-7-p1-eval numbers are pre-part-2 and provisional by their own labelling.

## Unresolved findings
None.

## Requested next action
Orchestrator: take section 8 (D1 to D8) to Saad, set the go/no-go dates from the part 2 date, and, if Saad approves, brief an implementation task (opponent wiring and tests, no run) and a separate exact-run approval brief. Read this file at the sha the receiver records.

## Student decision required
Yes: section 8. Not answered here.
