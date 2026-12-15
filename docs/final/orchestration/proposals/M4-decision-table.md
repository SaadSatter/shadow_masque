# M4-T: stalemate decision table, options A to G (ml-agent, read-only proposal)

Author: ML Agent (M4-T), 2026-12-03. Status: **proposal for Saad via the orchestrator; nothing here is approved or implemented.** Branch `ml/M4-T` from `experiment/scroll` at `852d1d7`. No code, weights, reward, architecture, action-interface or gameplay change; no training and no optimiser step; nothing read or run under `evaluation/heldout/**`; no H7. No performance claim: every number below is quoted from an earlier report with its conditions.

Sources (all read at the named commit): `reports/M4-ml-agent.md@55dd346` ("M4-R"), `proposals/M4-stalemate.md@55dd346` ("M4-P"), `reports/M4-eval.md@8e1e447` ("M4-E", findings E1 to E5), `backlog/ML_BACKLOG.md@55dd346` (ML-D2, D6, D7, D8, D11, S1, S10 to S12; the file is on `ml/M4`, not on this base), `proposals/E1-revised.md@f05a7ab` ("E1-R", sections 5 and 6, rules E1-2 and E1-3), decision #202 (D5: greedy primary and the only H7 mode, sampled not deployable; D7: stalemate = `draw:time_up`, aborts separate; "the 62% stalemate rate was measured on V7").

## 1. What is demonstrated and what is not (the ranking criterion)

| Statement | Status | Evidence |
| --- | --- | --- |
| On the run-1 weights at the run-1 line (`f08c1a8`), greedy draws 8 of 128 (24 of 384), all in two combos (pair 2, learner second, both seats), 0 losses | **Demonstrated, reproduced independently** | M4-R section 2.1; M4-E section 1 (own harness, own seeds) |
| That draw is a deterministic cycle: 4 feature vectors repeat from decision 40 of 173 (about 77 % of the game); rival not in sight; top-action probability 0.87 in draw games | **Demonstrated** (one game inspected, reproduced) | M4-R 2.1; M4-E section 1 (E3) |
| On the same weights and scenarios, sampling at T=1.0 draws 6 of 384 and loses 5 to 6; T=0.5 draws 8 to 14 and loses 1 to 2 (ranges over two seed sets); greedy draws 24 and loses 0. Points (W + D/2) within noise | **Demonstrated as a same-scenario gap; net benefit not demonstrated** | M4-R 3; M4-E section 3 (E4) |
| Run-1 curve: greedy eval 84 W / 716 D / 0 L over updates 200-300 while the sampled training win rate was 0.894 | Demonstrated as numbers; **not like-for-like** (8 fixed games on pairs 0 and 1 against the full 16-pair training mix) | M4-E section 2 (E2); recompute reproduced |
| The mid-run stall (updates about 157 to 290) had the same cycle mechanism | **Hypothesis** (no checkpoint from then exists) | M4-R 2.1 |
| The stall is a property of the pair, not only of the policy: baseline-4 against itself stalemates in 5 of 8 V7 starts (62 %) | **Demonstrated** (measured on V7 dev starts, scripted subjects) | E1-R M-A, section 6; #202 |
| Run-1 weights are flagged invalid for the scroll encoder; on the current line greedy is 112 / 0 / 16 of 128 with no stalemate, and sampling is worse (91 / 1 / 36; 90 / 0 / 38) | **Demonstrated as a caveat**; greedy reproduced by M4-E (28 / 0 / 4 for one seed), sampled rows not re-run | M4-R 2.7, 3; M4-E section 1 |
| A reward that favours victory over draw, entropy, last-seen memory or a pursuit macro would remove the stall | **Hypothesis** for each; no ablation exists | M4-R 2.3 to 2.6 |

The weakness to be addressed, in one line: **a deterministic argmax policy can sit in a fixed cycle that its own sampled form leaves, on one checkpoint, in two scenarios, against a baseline that also does not engage.** Everything else is a candidate cause or a candidate remedy.

## 2. Decision table

"Changes shipped" distinguishes: **gameplay** (engine rules or balance), **inference** (what the deployed policy does at play time), **weights/contract** (needs a retrained checkpoint or a new observation or macro contract). No option changes gameplay. Under #202 D5 the shipped mode is greedy and sampled is "not deployable", so A, B and C are eligible only as experimental diagnostics unless Saad reverses D5.

| Rank | Option | Evidence for the problem it targets | Expected benefit | Implementation cost | Risks | Required validation | Retrain? | Changes shipped? | Approval |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | **F. Greedy-and-sampled checkpoint logging per opponent and pair group** (M3 line; ML-D2) | Demonstrated: the run-1 log cannot tell a stalled greedy eval from a loss, cannot distinguish scenarios, and hid the greedy/sampled gap for 300 updates (M4-R section 1; ML-D2, ML-D11; M3-F is the accepted instrument per #202) | Makes a greedy stall visible during a run instead of after it; supplies the per-opponent counts that D, E and G need before any of them is justified. Fixes nothing by itself | S, already scoped as M3 / M3-F (one fixed seed, broad greedy checks every 25 updates, start order, time since rival last seen) | Low. Overhead must be measured (#202) | `max_iters=0` call; a test on a synthetic episode list; overhead timing | No | **No** (diagnostics only) | orchestrator |
| 2 | **A. Seeded sampling at inference** (T in a fixed pair, section 3) | Demonstrated cycle and demonstrated same-weights gap (section 1); sampling leaves the loop with probability about 0.13 per decision at top-probability 0.87 | Possible fewer draws. Measured: draws 24 (greedy) to 6 (T=1.0) to 8-14 (T=0.5) of 384, at a cost of 1 to 6 added losses; net points not distinguishable from greedy | S for a diagnostic (a seeded sampler, as M4 did in a scratch subclass); S to M for a deployable path (seed spec, replay test, trace recording) | Adds losses; worse on the invalid-weights current line (36 and 38 losses of 128); breaks "same input, same output" unless seeded; web and server must reproduce the RNG; **conflicts with #202 D5** if proposed for shipping; one checkpoint, two scenarios, in-sample dev starts | Section 3 experiment; replay-determinism tests; dev and validation only; never H7; re-measure on a scroll-line checkpoint before reading anything | No | **Inference** only if adopted; as an experiment: none | Saad (deployed policy, #196, #202 D5) |
| 3 | **C. Loop-breaking sampling** (sample for k decisions after a state repeats r times in the last w) | Targets the demonstrated cycle most precisely. Evidence it works: **none**. M4 tried one parameterisation and still drew all 8, and M4-E could not confirm the detector fired as intended (E4: "untested, not no effect") | In principle keeps greedy play outside the stall and avoids A's added losses elsewhere | S to M (extra per-seat state; the detector must key on the encoder feature hash, not position only) | Unproven; extra state in the controller; same determinism and D5 conflict as A | Debug the detector first (a synthetic 4-cycle test), then the section 3 experiment as an extra arm | No | **Inference** if adopted | Saad |
| 4 | **G. Observation or macro changes**: last-seen memory, clock or loop feature, a pursue macro (ML-S11, ML-S12, ML-D7, ML-D8) | Partly demonstrated: the limits exist (sight 4 columns; no walk-to-last-seen macro; nearest-target rule). That they cause the stall is hypothesis; the inspected stall had no rival in view for most decisions and 138 of 173 macros were `BLEND` (M4-R 2.1, 2.6) | Might remove the cause rather than the symptom | L | High: observation and macro contract (CQ-1), parity and hidden-information tests, retraining. Traps stay out (#191) | Own proposal; parity and leak tests; per-opponent logging first (rank 1) | **Yes** | **Weights/contract** | Saad (CQ-1) |
| 5 | **D. Entropy floor or schedule** (ML-S1) | Hypothesis, partly counter-indicated: entropy fell to 0.26 then 0.10 to 0.14, but the draw games show top-probability 0.87, so exploration remained and still did not break the argmax loop (M4-R 2.4) | Might keep the trained policy closer to its sampled behaviour | A run (about 85 min at two workers per M4-P; needs Saad's approval of that run) | Medium (methodology); not shown to matter | Per-opponent greedy and sampled logging (rank 1); validation only | **Yes** | Weights | Saad |
| 6 | **E. Reward for victory over draw** (small negative time-up terminal, ML-D6) | Hypothesis with partial counter-evidence: 0 losses and 24 draws is consistent with "avoid defeat", but the same policy wins 360 of 384 greedily and the loop sits where no information says where to go (M4-R 2.3) | Targets the incentive if the incentive is the cause | Run plus reward change | Medium to high: can teach reckless play; rewards fixed by #189; the H7 bar is frozen and a draw counts half a win | Validation A/B only after rank-1 logging; never H7 | **Yes** | Weights (and reward values) | Saad (#189) |
| 7 | **B. Epsilon-random action** | Same cycle as A. Measured **no effect**: e=0.1 gave 362 / 22 / 0 against greedy 360 / 24 / 0 (384 games); e=0.25 gave 120 / 8 / 0 (128 games, 4 seeds). One seed set; draws essentially unchanged | None measured | S | Low, unhelpful: uniform noise does not follow the policy's own probabilities | As A, if ever revived | No | Inference | Saad |

Ranking rule: how directly the option addresses a demonstrated weakness, then how little it commits. F ranks first because it addresses the demonstrated blind spot without changing the policy. A and C address the demonstrated cycle at inference; A has measured effects (mixed), C has none that can be trusted. G, D and E address hypothesised causes and all need a training run or a contract change. B was measured and did nothing.

Two cautions that apply to every row: (1) the measured table rests on two scenarios of one checkpoint on an obsolete line, against a baseline that is itself a stalemating partner (E1-R M-A); (2) a draw-free result is not a strength claim, because a draw counts half a win at H7 and the H7 rule is frozen (#185).

## 3. Controlled stochastic inference: experimental comparison only (not deployment)

Purpose: answer "does the same checkpoint stall less when sampled, and at what cost in losses", as E1-R section 5 and #202 D5 allow. It is never an inference-mode selection and never uses H7. It does not propose shipping A.

### 3.1 Checkpoint and conditions
- **Primary:** a scroll-line checkpoint (none exists yet: the shipped weights are flagged `INVALID_FOR_ENCODER`, #156, #179). Run only once one is exported and its SHA-256 is recorded. Choosing T from run-1 numbers is not allowed (M4-P section 4).
- **Optional retrospective arm (mechanism only):** run-1 weights at `f08c1a8`, extracted read-only, to confirm the sampler reproduces the M4 numbers before any new seed is spent. Labelled "obsolete line, not evidence for a scroll-line policy".
- **Scenarios (matched development conditions):** `env.TUNING_STARTS` x `env.COMBOS` (the 32 dev tuning combos) as the screen; the `validation_b.json` dev batch as a separate second table (read by the Evaluation Specialist's harness; the ML Agent does not edit it). Both are dev or validation, never H7. The tuning combos are trained-on, so a positive tuning result is in-sample and must be labelled so (M4-E).
- **Opponents:** baseline-4 first. baseline-disguise and baseline-weapon only as separate labelled tables. No pooled headline over opponents (E1-R section 4).
- **Same scenarios, same opponent, same frame limit (3,600) for every arm.** Greedy runs on exactly the conditions the sampled arms use (M4-E E2: like for like).

### 3.2 Arms and parameters (fixed in the experiment file before the first game, never tuned on results)
- Arm G: greedy argmax through the unmodified shipped path.
- Arm S1: sampled, T=1.0 (the training distribution).
- Arm S05: sampled, T=0.5.
- Optional arm L (only after a synthetic-cycle unit test shows the detector fires): loop-breaking sampling, parameters (r, w, k) fixed in the file.
- Two temperatures only, no sweep. A third is never added after seeing results.

### 3.3 Seeds
- Pre-fixed list: **episode seeds 30000 to 30015 (16 seeds)**, committed in the experiment file before any run. They are disjoint from the seeds already spent (M4: 10000 to 10011; M4-E: 20000 to 20011), from the trainer eval seed 900000, and are to be checked against the sealed seed key ids by the Evaluation Specialist (the ML Agent does not read held-out files).
- The list is not extended, replaced or sub-selected after results. A failed or aborted game is reported and stays in the denominator.
- Greedy is seed-independent against deterministic scripted opponents (M4-R); run it once per condition and report one condition, not 16 (E1-R rules E1-1, E1-2). Seeds are replicates **only** for the sampled arms, where the sampler consumes them.

### 3.4 Reporting (separate from greedy)
- Greedy and each sampled arm are separate tables. No pooled row, no "best of" row, no greedy and sampled in one percentage.
- Per condition first (start, subject seat, opponent): W / D (= `draw:time_up`) / L fractions over the 16 seeds; aborts in a separate column (#202 D7; E1-R rule E1-3). Then per start (cluster), then one interval over starts (exact or a 2,000-resample cluster bootstrap), labelled with the number of starts; below 8 starts print the table and no interval. Never an interval over rows or seeds.
- Headline questions, as descriptions with ranges: how many conditions that draw under greedy stop drawing under sampling, how many new losses appear and in which scenarios, mean game length. Points (W + D/2) are shown but not used to rank arms.
- State the number of conditions that carry the effect (M4: two), so 384 rows are not read as 384 trials.
- Header: machine, load, commit, weights SHA-256, scenario-file hash, seed list.
- Wording fixed in advance: "the same checkpoint draws N fewer and loses M more under sampling on these dev conditions". No adoption threshold is set here; adoption would be Saad's decision under a new protocol (#202 D5).

### 3.5 Seeded sampler specification (for an implementing brief; not implemented here)
- RNG: stdlib only. Per decision, `random.Random(int.from_bytes(hashlib.sha256(b"shadow-masque/sample/v1|" + episode_seed + seat + decision_index).digest()[:8], "big"))`, one draw per decision. **Stateless in the decision index**, so a replay can start from any decision, no draw in one seat shifts the other seat's stream, and nothing depends on call order elsewhere. Never `hash()` (string hashing is randomised per process), never the global `random`, never wall time (AGENTS.md).
- Decision index = count of `Net.act` calls for that seat in that episode (macro decisions, not frames). `PolicyMacro.reset(seed)` already receives the episode seed; the seat id would be passed in by the brief.
- Distribution: softmax of logits / T over the **masked-in** macros only (masked probability exactly 0), cumulative inverse transform in fixed slot order. The all-masked fallback keeps the existing `WAIT` rule. Default `T=None` selects the existing argmax path unchanged, bit for bit.
- Float determinism: identical results on the same Python build and platform; `math.exp` equality across platforms is not guaranteed, so a web build or server would need a documented tolerance or an integer-quantised sampler. Flagged, not tested.

### 3.6 Deterministic replay verification (every item must pass before any sampled row is read)
1. Same seed, same actions, run twice in one process: identical final-state hash and identical full trace.
2. Same, across two fresh processes, and on the pure-Python and numpy paths if both are used: identical, or the difference is reported and the arm is restricted to one path.
3. Different seeds give different traces on the stalling conditions (the sampler is live); a change only in a masked-out slot changes nothing.
4. Stream independence: turning sampling off in one seat leaves the other seat's choices unchanged for the same seed.
5. Replay without the policy: the recorded sampled macro per decision, fed back as actions, reproduces the trace ("same seed + same actions = identical trace"; M4-E E5).
6. Default off: the greedy arm through the new code is byte-identical to the sealed path (existing `tests/test_rl_*` unchanged, plus a trace-hash comparison).
7. Hidden information: the sampler reads only the seat's own logits and decision index; no new encoder input.
These would be a new `tests/test_<TASK>_*.py` under a later implementation brief; this task writes none.

### 3.7 Stop conditions
Do not run if no scroll-line checkpoint exists, if the seed list is not committed first, or if any item of 3.6 fails. Nothing under `evaluation/heldout/**` is read. H7 is never a source, selector or confirmer of an inference mode (#202 D5; E1-R sections 5 and 8).

## 4. Recommended order (proposal)

1. **F** is already under way (M3 / M3-F). Use its per-opponent, per-pair-group greedy and sampled logging as the instrument for everything below.
2. When a scroll-line checkpoint exists: the section 3 experiment on tuning, then validation, dev conditions. It needs an implementing brief for the sampler and its tests (the sampler is code on the deployed-policy path, even if only used for diagnostics), which needs Saad's approval.
3. Decide D, E or G only after rank-1 logging shows what actually stalls. G only through CQ-1 with its own proposal. Traps stay masked (#191).
4. Do not ship A, B or C: D5 says sampled is not deployable, and the evidence for them is one obsolete checkpoint.

## 5. Approvals needed

Saad: any inference change (A to C, and reversing D5), any retraining or reward change (D, E), the observation or macro contract (G), the implementing brief for the section 3 sampler. Orchestrator: F. This proposal is not a request for a run.
