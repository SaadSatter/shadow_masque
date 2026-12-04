---
handoff_id: HO-TR-2-P-eval
task_id: TR-2-P
date: 2026-12-04 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/TR-2-P-eval.md@06401ff; docs/final/orchestration/reports/TR-2-P-qa.md@1a99099; docs/final/orchestration/proposals/TR-2-intervention.md@9dfa68c; docs/final/orchestration/reports/TR-2-P-ml-agent.md@9dfa68c
source_branch: gate/TR-2-P-eval
source_commit: 1a99099
reviewed_commit: 9dfa68cc2e9ba9a5f6bbf4859a47a152aef590be
verdict: ACCEPT WITH NOTES
scope: Gate 2 methodology review of the iteration-2 proposal (lurker opponent); read-only, no training, no H7, no code
next_action: orchestrator takes the recommendation and conditions E1-E7 to Saad; conditions are frozen into the TR-2-I and run briefs
student_decision_required: yes (lever, mix, thresholds, approvals: proposal section 9)
---

# TR-2-P: evaluation-specialist report (Gate 2, proposal review)

Status: done

## Work completed
Read QA's report first (ACCEPT WITH NOTES, N1-N4), then the proposal, the ML Agent report and the two scratch scripts and their output at 9dfa68c. I re-read `agents/versus_baseline.py` lines 140-200 and the encoder header at 9dfa68c to check N3 and the memory of the policy. I ran nothing: QA already reproduced both scripts exactly, and a third run would add no evidence. No training, no H7, no held-out file, no code, no weights touched. All numbers below are the proposal's or QA's; my own arithmetic is labelled.

## Paths
This report only (`docs/final/orchestration/reports/TR-2-P-eval.md`).

## Acceptance criteria -> evidence
| # | Question in the brief | Answer | Where |
| --- | --- | --- | --- |
| 1 | Does the lurker evidence support it as primary vs the three alternatives? | Supports the diagnosis, not the remedy. Lurker remains the best-isolated first choice (conditional, E1, E2) | A |
| 2 | Does the design isolate its effect (self-play 50 to 30, one seed)? | No. It cannot separate lurker from self-play share or seed. Claims must be limited accordingly | B |
| 3 | N3 | Agree with QA; the design reading is "learner initiates first contact", and the metrics must be built on that | C |
| 4 | Validation criteria sound? | Mostly; defects D1-D8 to fix before freezing | D |
| 5 | Corrected evaluation cost per N2 | about 22-28 min serial (baseline-4 collateral only), about 51-66 min if specialists are included; timed slice and Saad's quoted approval needed | E |
| 6 | Rollback | Missing; text proposed | F |
| 7 | #210 investigation questions | Answered point by point | G |

## A. Lurker evidence versus the three alternatives

What the evidence shows (observed, one checkpoint, development conditions): greedy TR-1 draws 78 of 80 games against a lurker on 40 of 40 starts, and baseline-4 itself draws 30 of 80 against it. What it does not show: that training against a lurker moves the greedy argmax.

- The 78 of 80 is close to a tautology given SD-1's controls: a seat that picks WAIT in no-figure states draws against any opponent that also waits (WAIT-only seat draws 6 of 6 vs baseline-4; greedy SEARCH argmax 0.12%). The check confirms the weakness is general, not confined to 4 starts. That is a useful finding and it is a diagnosis. It does not discriminate between interventions: the same 78/80 would be quoted for the first-sight reward and the entropy floor.
- The only evidence about the remedy is the sampled arm (47/111/2, a decisive replicate on 34 of 80 conditions): a gradient exists because T=1 sampling finds the lurker in about 29% of games. That is a necessary condition, not support for the argmax flipping.
- The choice among alternatives therefore rests on argument, which the proposal labels as such. The arguments are sound on three points: (i) the first-sight reward is paid mostly when the opponent walks into view (166 of 179 wins), so it rewards reactive play (4.1); (ii) it has no leverage on the 744 post-sighting standoffs; (iii) a state-independent entropy bonus does not prefer SEARCH over WAIT, and TR-XP shows sampling fixes only part of the draws (T4). The roamer rejection (4.2) rests on one hypothesis (waiting stays optimal against an approacher), strongly suggested by the WAIT-only control but untested; keep it labelled.
- Mechanism risk the proposal under-states (my analysis, hypothesis). The policy sees only its own observation plus `last_macro_*` flags (`agents/rl/encoder.py`), so in a no-figure state it cannot tell a lurker from baseline-4. Against baseline-4 and snapshots WAIT is rewarded (ambush); against the lurker SEARCH is. The optimum for such a policy is a mixture in those states, and greedy inference takes the argmax. Whether SEARCH overtakes WAIT depends on the weighted return gap, not on the mere presence of a lurker stratum. The lurker has 20% of episodes against 50% scripted opponents that reward waiting. A sampled-arm pass with a greedy fail is a plausible outcome. Risk 1 should say so and name the mix share as the dial.
- Not ruled out: the lurker could teach position-specific search that does not help at p04f and p11l. The paired start table (E1) will show it.

Conclusion on primary: acceptable as the first, single-factor, zero-contract-change intervention, with the claim limited to a pre-registered test of whether lurker exposure moves greedy behaviour. It is not demonstrated to beat the alternatives.

## B. Isolation, confounds and interpretation

One run, from scratch, one seed (0), a time cap that changes the update count, and a mix change that does two things at once: adds a lurker (20) and removes self-play (50 to 30). One run cannot separate these, and the 6.4 diagnostics are descriptive. Interpretation rules to write into the readiness record:

1. A pass is "the TR-2 mix is associated with the result in one replicate". It is not attributed to the lurker and is not a general result.
2. A fail is a result about this run, not about the lever, and is not retried or tuned (selection rule 6.5 already says so).
3. If Saad wants attribution, the clean control costs the same (about 85 min): self-play reduction without a lurker, e.g. `baseline=45,baseline-disguise=15,baseline-weapon=10,snapshot=30`. Seed variance would need two seeds per arm. Neither is proposed here; both are options for Saad.
4. The mix keeps scripted-combat exposure equal to TR-1 (50 points), so a combat regression cannot be blamed on less baseline exposure. That favours the chosen mix; keeping snapshot at 50 and shrinking the baselines trades one confound for another.
5. Provenance logging is on in TR-2 and off in TR-1; ML-SD1-6 says RNG, reward and opponent draws are unaffected. That is relied on here, not re-verified.

## C. N3 (agree with QA)

`agents/versus_baseline.py` at 9dfa68c: FOLLOW of tracked maybes, STRIKE with `suspects`, CLIMB toward an off-floor rival and the last-seen chase `STRIKE {"suspects": []}` all stay; only the final `return "SEARCH"` (line 195) changes. After first sight the lurker can walk to the learner. Consequences:
- "The learner must initiate" holds for first contact only. Metrics must be phrased as first-sighting initiation.
- The lurker can lose sight and then chase, so the stratum is not a pure stationary-opponent test. A stationary test needs a WAIT-only opponent, which the proposal does not include (D4).
- Correct the wording in sections 1 and 5 ("never walks toward the learner", "impossible") before the brief is frozen.

## D. Validation criteria soundness

Sound: the start as independent unit; seats and opponent types as conditions; fresh seeds; last weights only; floor and replay conditions; draws and losses reported separately; paired tables by start, never pooled; post-hoc labelling.

Defects:

- **D1 (6.1) mismatched control for the sampled arm.** The sampled arm is compared to greedy TR-1's draw rate, but sampled TR-1 already resolves part of this (TR-XP: p04f 14 and 13 of 16 draws, V7-5 A 1 of 16, V7-1 B 8 of 16). Comparing sampled TR-2 to greedy TR-1 credits sampling itself. The matched control for a sampled arm is sampled TR-1 on the same fresh seeds.
- **D2 (6.1) pass can be met in-distribution.** p04f and p11l are training starts; only V7-1 and V7-5 test generalisation. "At least 3 of 4" can pass on the two training starts plus one V7. Report training and V7 starts separately and require at least one V7 start to pass. V7 is a development set the analysis has already seen (H7 is untouched), so criteria informed by it are post-hoc.
- **D3 (6.1) tiny n in the greedy arm.** Greedy is deterministic per condition, so each start has about 2 games (two seats). "Rate below 50% / 25%" collapses to zero draws on both seats for the starts that draw on both, and one engine seed decides a start. Treat greedy 6.1 as a paired outcome table, not a rate. Wilson intervals are required (they are not promised in the proposal); at n 20 per seat condition they are about +-20 points near 50%.
- **D4 (6.2) the proactive-initiation metric measures movement, not initiation.** "Learner cell changes at least equal to the opponent's before first sight" counts cells; a learner that paces passes it. #210 asks exactly whether initiation improves, not movement alone. Replace or supplement, computed offline from trusted state (the policy never sees it): (a) in wins, who closed the distance over the 60 frames before first sight; (b) first-sight rate and frame, and win share, against a WAIT-only opponent (out of training distribution; baseline-4 draws 6 of 6 against it, so any greedy win is the learner's own initiation); (c) distinct new cells covered, so pacing counts once; (d) SEARCH share after first sight and during no-figure stretches over 600 frames, to catch repetitive movement. Keep the cell-count metric as a descriptive companion (TR-1: 5 vs 22).
- **D5 (6.2) the lurker-stratum gate (win share at least 50%, decisive on 30 of 40 starts) is in-distribution.** It shows the policy learned the training opponent, not generalisation, and is not a #210 number. Keep it as a diagnostic, not the acceptance gate; D4(b) is the out-of-distribution check.
- **D6 (6.3) draw and loss thresholds are noisy.** A 10-point rise on 40 games is 4 games; the difference of two arms has SD about 5 points at 5-10% rates, so 36 starts will throw some false fails. "At most 1 may fail" is reasonable only when read with Wilson intervals and identical seeds for TR-1 and TR-2.
- **D7 (6.3) specialists.** The 6.3 header says "baseline-4 and specialists", but the cost line counts one opponent. Settle which.
- **D8 hearts lost per win** is "reported" with no limit. A learner can win slower at higher cost without a loss; give it a stated limit.
- Entropy: "not applicable" is right for the intervention, but report entropy and macro mix per window anyway (6.4). Whether higher entropy harms combat is answered only by 6.3.
- Repetitive-movement exploit: no reward term is added, so no reward exploit exists; pacing can only waste time. D4(c)/(d) detect it.

## E. Corrected evaluation cost (N2)

Measured: 0.30 s/game (ML Agent, 48.3 s / 160) to 0.39 s/game (QA under load, 62.3 s / 160). The proposal's 0.1-0.3 s and "10 to 15 minutes" are low. My arithmetic, serial, one process, counts per the proposal's formulas:

| Block | Games | At 0.30 s | At 0.39 s |
| --- | --- | --- | --- |
| 6.1 sampled, 4 starts x 2 seats x 3 opponents x 20, TR-2 | 480 | 2.4 min | 3.1 min |
| 6.1 sampled, same, TR-1 sampled control (needed by D1; the proposal counts one arm) | 480 | 2.4 | 3.1 |
| 6.3 collateral, baseline-4 only, 36 x 2 x 20 x 2 checkpoints | 2,880 | 14.4 | 18.7 |
| Lurker stratum, TR-2 only (TR-1 numbers exist): greedy 80 + sampled 160 | 240 | 1.2 | 1.6 |
| Greedy 248-game SD-1 set, TR-2 (about 100 s, proposal) | 248 | 1.7 | 1.7 |
| Total, baseline-4 collateral only | 4,328 | about 22 min | about 28 min |
| If 6.3 collateral also covers both specialists (D7): extra | +5,760 | +28.8 | +37.4 |
| Total, specialists included | 10,088 | about 51 min | about 66 min |

Both totals exceed the 10-minute rule (#208). These are projections: a timed slice of 100-200 games on a quiet machine must replace them before Saad is asked to quote an approval. The blocks are independent and deterministic, so splitting across workers changes no result.

## F. Rollback (absent from the proposal; recommended text)

Nothing is written to `agents/rl/weights/**`; the TR-1 weights stay shipped and are the control. TR-2-I lives on the unmerged `ml/TR-2-I`; abandoning it needs no change on main. A run that fails the completion floor, the replay condition or the combat non-regression criteria is recorded as a result with its run directory (gzip only, never prune), not retried and not tuned, and thresholds are not changed after seeing data. Shipping any TR-2 policy is a separate Saad decision after H7, which runs once for one final frozen candidate (#192) and is not touched here.

## G. The four #210 investigation questions
The directive text is not in the repo (QA N1); I used the brief's wording.

1. Does a roaming opponent simply approach and reinforce reactive combat? Strongly suggested yes (166 of 179 wins; WAIT-only wins vs baseline-4); untested. The lurker is the opposite design. Agree.
2. Can exploration rewards be exploited by repetitive movement or repeated sightings? The first-sight reward pays once per episode, so repetition earns nothing after the first; its real flaw is passive payment. The lurker run adds no reward, so no exploit. Detection metrics: D4(c)/(d).
3. Does increased entropy harm combat competence? Not tested, not proposed. 6.3 would measure it. The 4.3 argument (median top probability 0.9986 with a figure in view) is a hypothesis.
4. Does it improve proactive initiation rather than movement alone? Not measurable with the cell-count metric as written (D4); fixable before freezing.

## Findings
No blocker. No leak, held-out or hidden-information issue in scope: only a training opponent is added, it reads only its own observation (as baseline-4), the encoder is untouched, and H7 and held-out files are not read (QA verified the diff).

- [major, methodology, fix before freezing] D1, D2, D3 (6.1 control and pass rule); D4 (initiation metric measures movement).
- [minor] D5-D8; N2 cost figures (E); N3 wording; risk 1 should state the memoryless-mixture mechanism (A); rollback and Wilson intervals missing (F, D3).
- QA N1 stands: I could not count 14 readiness items or confirm the four questions against the directive. The orchestrator must check.
- Nothing for the Bug Fix Agent.

## Conditions for the TR-2-I and run briefs
- E1: paired table by start against the TR-1 checkpoint, never pooled game counts, with Wilson intervals.
- E2: readiness record states that a pass is one-seed and mix-associated, not attributed to the lurker, and a fail is not retried.
- E3: fix 6.1 per D1-D3.
- E4: initiation metric per D4; lurker-stratum gate demoted to a diagnostic (D5).
- E5: Wilson intervals and identical seeds in 6.3 (D6, D8).
- E6: decide whether specialists are in collateral (D7).
- E7: corrected cost, a timed slice and a quoted approval before any evaluation over 10 minutes.

## Gate 2 headings
Leak findings: none found. Probed: the lurker `choose` source (own observation only, as baseline-4), diff scope (QA), absence of held-out and H7 reads in both scripts. No code change exists to leak through.
Baseline fairness: baseline-4 unchanged. The lurker is a new training-time reference with baseline-4's observation, macros and combat competence; not deliberately weak (it beats baseline-4 34 of 80). If it or a WAIT-only probe appears in an evaluation table, disclose it in `MACROS.md` and freeze it before the run.
Reward and training method: unchanged from TR-1 (terminal dominates; shaping 0.1 per heart, 0.05 disguise; gamma 0.995; ent 0.01). Last weights only. Mix differs; self-play share confound stated (B).
Checkpoint reproducibility: TR-1 hash `a6fac3c8...eb45` verified by QA. The TR-2 run stops on time, so update count is not reproducible (as TR-1). No run was made by me.
Train / held-out separation: nothing reads H7 or `evaluation/heldout/`. V7 is a development set already seen by analysis; criteria informed by it are post-hoc (D2). H7 runs once for one frozen candidate (#192).
Evaluation validity and confounds: see B and D. One seed, mix confound, two tuning starts, nearest-figure targeting. Criteria must be frozen before the run.
Local inference performance: not measured (no inference change; the lurker is training-only). Evaluation cost in E is estimated from measured per-game times (0.30 and 0.39 s/game, machine loaded).
Replay and fallback: the 10-game replay condition including snapshot games is a correct stop condition. No fallback path changes.
Training-run readiness: not ready: conditions E1-E7, the 14-item readiness record (N1), a created and gated freeze commit on `ml/TR-2-I`, and Saad's quoted approvals are missing. Estimated wall time when ready: 5,100 s training plus about 22-66 min evaluation (projection, serial).

## Tests run
None. No code, test or run in this review. The suite was not run; no production file differs from 8e35b97.

## Known limitations
No re-run of the scratch scripts (QA reproduced them exactly). Directive text unavailable (N1). The mechanism argument in A is analysis, not a test. Cost totals are arithmetic on measured per-game times and the proposal's game counts.

## Unresolved findings
D1-D4 and E1-E7 for the ML Agent's amended proposal or the TR-2-I brief. N1 for the orchestrator.

## Requested next action
Orchestrator: take the recommendation and E1-E7 to Saad; if he approves the lever, have the ML Agent amend 5.2, 6.1, 6.2, 6.3, 6.5 and the risks before the freeze commit. Evaluation Specialist: re-review the amended section 6 and the readiness record at the TR-2-I gate.

## Student decision required
Saad: the lever, the mix (and whether to fund a self-play-only control or a second seed), the thresholds, and the approvals in proposal section 9.
