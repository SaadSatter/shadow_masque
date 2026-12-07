---
handoff_id: HO-PT-6R-eval-evaluation-specialist
task_id: PT-6R-eval
date: 2026-12-06 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-6R-eval.md@5b1c7a8; reports/PT-6R-ML.md@2fa2ab4; reports/PT-6R-RR-rules-reviewer.md@5b1c7a8; reports/PT-456-eval.md@dc649e4 (context)
source_branch: gate/PT-6R-eval
source_commit: 2fa2ab4 (base; report plus scratch scripts under docs/final/evaluation/pt6r/, no production, test or tool change)
reviewed_commit: 2fa2ab4 (engine measured is 4568dbf with a monkeypatch model, not a real fix)
verdict: ACCEPT WITH NOTES
scope: Gate 2 assessment of the revised spike rules (#258, #259, #260: R-V-new-1 to -3) for TR-2, TR-1 and the scripted baselines: re-measurement sample, route traversal, F2 baseline inflation, disguise tell, H7 implications
next_action: Orchestrator takes sections 3, 4, 6 and 7 to Saad (baseline change needs his approval; re-measurement plan; H7 disclosure). Tech Lead needs the baseline change list (section 4) and the two tests in section 5
student_decision_required: yes
---

# PT-6R-eval: Evaluation Specialist report

Status: done. No training, no optimiser step, no weights change, no `evaluation/heldout/**` file opened, no H6/H7 execution, no paid call. Every number is a policy forward pass on development starts (32 training starts, V7 = `validation_b`) on engine 4568dbf with a scratch monkeypatch of the rule (the ML Agent's `model.py`, unchanged; plus one scratch baseline patch of mine, labelled below). Nothing here is a criterion result and nothing is a claim about the shipped engine.

## Work completed
1. Re-ran a sample of the ML scratch measurements from the same scratch harness (section 1): 5 of its 10 TR block-and-mode cells (none and r1g shown) and 2 of 5 baseline controllers; every number reproduces exactly.
2. Tested route traversal beyond the static graph (gate states) and per-frame grounded versus airborne (section 2).
3. Measured the F2 effect: the same games with a baseline whose planner treats a careful step onto spikes as death (scratch patch), which shows how much of the TR and baseline-reference results is inflated by the baselines stepping to their death (section 3). Described the baseline change and the references to recompute (section 4).
4. Probed the guard-spring disguise tell (section 5) and wrote the H7 implications (section 7).

## Paths
- This report. Scripts and logs committed under `docs/final/evaluation/pt6r/`: `cmp.py` and `cmp.log` (reproduction check), `reach2.py` and `reach2.log` (gate-state reachability), `probe_flip.py` and `probe_flip.log` (per-frame trace), `tell.py` and `tell.log` (guard tell), `run_bf.py`, `bf.sh`, `agg_bf.py` and `agg_bf.txt` (step-aware baseline run), `go.sh`.
- Scratch (outside git): `/private/tmp/claude-501/s/244113509349/scratchpad/ev6/` (per-game JSON: `bf_r1g_tr2.json`, `bf_r1g_tr1.json`, `bf_r1g_base.json`, `bf_none_tr2.json`, and the sample re-runs). The ML harness is at `.../pt6r/` and was not edited. Scripts use that absolute path; they are evidence, not a supported tool.
- TR-1 weights `/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-run-03ead03/tools/rl/logs/scroll-run-2/weights.json` (sha256 `a6fac3c8...eb45`, enforced by `load_checkpoint`; the run exits on a mismatch). TR-2 `agents/rl/weights/ppo-scroll-run-3.json` (`254690a8...6ebab`, same enforcement).

## 1. Independent re-run of the ML measurements
Command (per block, from the extracted engine at 4568dbf): `uv run --frozen --all-extras python -I .../pt6r/run.py OUT MODE tr2|tr1|base BLOCKS`. Compared per game on every common key (result, frames, per-death route, role and cell, spike frames).

| Cell re-run | Games | Result |
| --- | --- | --- |
| TR-2 greedy-b4, `none` and `r1g` | 80 + 80 | all rows identical; 79W 1L and 70W 10L, 259.5 frames |
| TR-1 greedy-b4, `none` and `r1g` | 80 + 80 | identical; 73W 6D 1L and 75W 2D 3L |
| TR-2 greedy-lurk, `r1g` | 80 | identical; 59W 4D 17L |
| baseline-4 and wait-only baselines, `r1g` (both seats) | 320 | identical; 72W 16D 72L and 94W 18D 48L |

So the ML tables are reproduced exactly (deterministic engine and seeds), for the cells I sampled. I did not re-run the 1,440-game collateral blocks or the sampled blocks under the unchanged baseline. They were re-run under the step-aware baseline (section 3) and the unchanged rows there match the ML table where the two overlap (TR-2 sampled-problem 385W 95L; TR-1 problem 429W 27D 24L, per-game files re-read).
The ML numbers stand as measurements of the scratch model. The model itself is a monkeypatch, not the real fix (section 8).

## 2. Route traversal beyond the static graph, and grounded versus airborne
**Gate and plate states.** The ML reachability used initial mechanics only. I repeated it for all four gate configurations (the two arena gates `(2,1,5)` and `(6,2,4)` each open or closed, a bound on what plate presses can do) over all 24 start pairs (16 training, 8 V7), one rival, no guards, no opponent, rule `r1`.
Result: all 24 pairs connected in both directions in all four configurations (`reach2.log`). No new one-way or broken pair. Limits: cumulative plate or loose-floor sequences, guard blocking and a second body standing in a corridor are not modelled; the graph is cell-level. This is a bound, not a proof.

**Per-frame, jump and flip.** I traced 208 moves (every spike cell, start 1 to 4 columns either side, all jump, run-jump, walk and step actions, rule `r1g`) frame by frame (`probe_flip.log`).
- Crossings of a spike cell by jump or run-jump: 24, all alive, none dead. In every one the rival's recorded cell is never the spike cell between start and landing.
- Grounded on a spike cell before the move end: 0 of 208. The engine does not move a rival through intermediate cells: it keeps the start cell (or the first run-up cell) for the whole flight and sets the landing cell at the end, with `_airborne` true for 6 of 13 frames (jump) or 10 of 13 (run-jump).
- Moves that end on the spike cell: 30, all dead, by every action (walk, step, jump, run-jump).
So under this model "airborne over the spike" is satisfied by construction: the position is a teleport, not a trajectory. The ML claim that jump-over edges survive is confirmed, and the reason is the position model. For the real fix this means the per-frame occupancy check can never fire mid-flight, provided the check reads the rival's cell at tick end. It also means a jump-kick (dive kick) whose landing is a spike cell kills, since it lands by `_enter(..., "jump")`; I did not probe a dive kick or a climb onto a spike ledge. The ML Agent notes that no climb death occurred in about 12,000 games (F4), so those paths are covered only by hand-built tests that the reviewer asked for.

## 3. Spike deaths, exploration, route completion, combat and win rate (#260), with F2 quantified
The ML tables (its sections 1, 3 and 6) are reproduced and are not repeated in full. This is what the reproduced numbers show, plus the missing control: the same games with the opponent's planner made step-aware (scratch patch `RoomView._enter`: a careful step or climb onto a spike cell is DEAD, which `macros.py` inherits; 2,208 games per TR checkpoint, 800 baseline games, `r1g`).

| TR-2, block | engine as is (`none`) | new rule, baselines unchanged (ML `r1g`) | new rule, step-aware baseline |
| --- | --- | --- | --- |
| greedy-b4 (80) | 79W 1L | 70W 10L, 260 frames | **74W 2D 4L**, 646 frames |
| greedy-spec (128) | 128W | 116W 2D 10L | 120W 4D 4L |
| greedy-lurk (80) | 68W 10D 2L | 59W 4D 17L | 64W 14D 2L |
| sampled-problem (480) | 461W 19L | 385W 95L | **304W 176L** |
| sampled-collateral (1,440) | 1,402W 5D 33L | 1,265W 2D 173L | 1,355W 21D 64L |

| TR-1 (control), block | `none` | new rule, baselines unchanged | new rule, step-aware baseline |
| --- | --- | --- | --- |
| greedy-b4 (80) | 73W 6D 1L | 75W 2D 3L | 63W 14D 3L |
| greedy-spec (128) | 120W 8D | 124W 4L | 104W 20D 4L |
| sampled-problem (480) | 242W 228D 10L | 429W 27D 24L | 335W 103D 42L |
| sampled-collateral (1,440) | 1,379W 25D 36L | 1,329W 15D 96L | 1,321W 49D 70L |

Reading:
- **F2 is large and confirmed.** Under the unchanged baselines the opponent dies by a careful step in 240 of 480 TR-2 problem games and 249 of 480 TR-1 problem games. Making only that one planner fact correct moves TR-2's problem block from 385W 95L to 304W 176L, and TR-1's wins from 429 to 335 with draws back from 27 to 103. TR-1's apparent gain from the new rule (242 to 429 wins) is the opponent suiciding, and is mostly gone. Mean game length goes back from 235 to 548 frames (TR-2 problem).
- **TR-2's real exposure is the push.** With the step-aware opponent, TR-2's spike deaths in the problem block are 154 learner pushes and 0 steps (opponent: 13 pushes, 1 landing). Losses are structural: 48 of 60 at V7-5/B, 44 at p11l/B, 42 at p11l/A (3 start-and-seat conditions, 134 of 176 losses), then V7-1/A 13, V7-5/A 11, p04f 12. Same starts as the push-only variant in PT-456-eval (p11l, V7-5): the new rule did not create that exposure, it keeps it. TR-1 has 23 learner pushes and 5 landing deaths in the same block, 42 losses.
- **Greedy loss caps.** The existing criterion caps are "at most 1 of 64 training and 2 of 16 V7 losses against baseline-4 greedy" (`LOSSES_TRAIN, LOSSES_V7 = 1, 2`). By this scratch model TR-2 has train/V7 losses: engine as is 0 / 1; new rule with the unchanged baseline 6 / 4; new rule with the step-aware baseline 2 / 2 (train over the cap by 1). TR-1: 0 / 1, 2 / 1, 2 / 1. This is an approximation on development starts. It is not an evaluation of the criterion and I do not edit criteria.
- **Exploration and discovery.** Sighting under the step-aware opponent (problem block): TR-2 479 of 480 games, TR-1 406 of 480 (ML, unchanged baselines: 0.46 and 0.44). The fall to about 0.45 in the ML table is the opponent dying before the rivals meet; with a correct opponent, sighting is back to the old level. So the discovery and initiation criteria of TR-2-V were not changed by the rule; they were distorted by F2. They must be re-measured with the baseline fixed, not read from the ML table.
- **Route completion and combat.** "Decisive" games (a kill, not time-up) and hearts lost in the ML table fall because the opponent dies. I did not recompute the hearts and combat rows under the step-aware opponent; sword-combat performance under the new rule is measured only in the games that reach a fight, and the table above does not separate those. State this as not measured.
- **Scripted baselines against baseline-4** (160 games per controller, `r1g`; unchanged vs step-aware): baseline-4 72/16/72 vs 66/28/66; disguise 72/16/72 vs 70/24/66; weapon 70/18/72 vs 70/24/66; lurk 108W 38D 14L vs 96W 50D 14L; **wait-only 94W 18D 48L vs 34W 46D 80L**. The lurk and wait controllers gain wins under the new rule only because baseline-4 suicides. Spike deaths (both seats, 160 games) fall from 116 to 64 (baseline-4) and from 106 to 50 (wait-only).

## 4. F2: what baseline changes are needed (described, not implemented; needs Saad's approval)
1. `agents/baseline.py:164` `_enter`: `how in ("run", "jump")` must include `"step"` (and `"climb"` where the climb lands on a spike cell). `agents/macros.py:189` `_enter` calls it through `super()`, so the macro planner follows. The scratch patch did exactly this, and nothing else; the baseline then plans a jump over spikes, or does not cross.
2. `agents/baseline.py:122` (run-up on spikes is DEAD) already covers the run-up case. Check `_fall` and `_hang_drop`: landings on spikes are already DEAD.
3. Hit pushes: baseline-4 does not avoid standing so that a push or a recoil sends it onto spikes, and TR-2 does not either. After the step fix the asymmetry is in the starts (p11l, V7-5), not in the baseline's competence. Whether the baseline should avoid fighting with its back to a spike cell is a design question (it would make the reference stronger and is a change to what the hypothesis compares against). Not described as needed; name it as a decision for Saad.
4. `agents/model_player.py:40` (LLM prompt): says the careful step "never triggers death by spikes". Under #258 this is false. Any LLM-seat prompt, `docs/final/MACROS.md` and the PT-9 instruction text must be corrected before a paid smoke run or a screenshot of the prompt is cited. I did not edit it.
5. The planner is shared by baseline-4, disguise, weapon, lurk and wait-only controllers (they reuse its movement), so one change fixes all five. TR-2 and TR-1 are not changed (encoder reads no spike field, `agents/rl/encoder.py` has no spike reference); both policies still step onto spikes: TR-2 24 problem-block learner step deaths (unchanged baselines), TR-1 14. Whether that should be disclosed as "the policy never learned that a careful step kills" is a note for the claim text.

**References that must be recomputed (on one commit C' with the real fixes and the baseline change):**
- Every TR-2-V number (the six criteria inputs), the TR-1 control values, SD-1 and TR-2-I development values (already flagged by PT-456-eval for R-V22a and PT-4/5/6; the spike rule and F2 are a further change).
- baseline-4 against baseline-4: 58 spike deaths per seat unchanged vs 32 step-aware (160 games). The symmetry reference W minus L = 0 holds by construction in both; it must still be recomputed for disclosure 5 and for the stalemate reference.
- The wait-only, lurk and discovery-probe results (greedy-wait, sampled-lurk): they were inflated by the suiciding opponent (94W to 34W for wait).
- The greedy loss caps and the draw-halving, new-failing-start and paired hearts or length criteria: not computed here.
- PT-456-eval's PT-6 push-only table (TR-2 298W 182L problem block): the push-only variant is superseded by this rule; keep it only as history.
- Replay: recorded traces that cross a spike row will not reproduce (extends #232; to be stated, not hidden).

## 5. Disguise tells: guards springing spikes (R-V-new-3)
- Measured (`tell.log`): guards patrol columns 1 to 8 of row 2 in rooms 4 and 5 and **cross the spike cells** (4,2,6) and (5,2,3). In 3,000 idle frames a patrolling guard stands on a spike cell for 328 frames per room (11 percent). Without R-V-new-3 spikes were sprung 0 frames; with it 1,558 per room (52 percent). So R-V-new-3 removes the old tell (sprung spikes with no rival near a "guard"), as the reviewer says, and changes the sprung time as the ML report observed, with no outcome effect on these policies.
- **New residual tell, caused by the lethal rule and not by R-V-new-3:** a figure that stands or walks on a spike cell is a real guard with certainty (a rival there dies, #258). A figure that stops short of a spike cell on a patrol row, or crosses by jumping or flipping, is a rival. Guards patrolling across spike cells makes the first half visible to any seat that watches a patrol; the second is existing behavioural tell territory (R-V18 lists the motions a guard can show; a jump over spikes is not one). The reviewer classed the first as a behavioural tell to document. I agree it is not a leak of hidden state, because it uses only figures the seat is shown. Under a strict disguise-integrity reading it is a new, measurable tell and should go in the disguise disclosure; it cannot be closed without letting rivals survive on spikes or stopping guards from patrolling over them (both rule changes, not mine).
- Not tested: whether TR-2 or a baseline uses the tell (the encoder has no spike field and no figure-on-spike feature; baselines use tile geometry only), so no measured effect on results. A leak test for the guard-spring choice (observation of a seat with a disguised rival beside spikes equals one with a real guard there) is a Tech Lead test, not written here.

## 6. Hidden information and fairness checks in scope
No new observation field; `spikes_sprung` is existing observed state. R-V-new-1 and -2 touch no seat input. The encoder, the action mask and the weights are untouched, so `encoder_valid` is unchanged. No leak found (see "Leak findings").

## 7. H7 implications, combined with PT-4, PT-5, PT-7 (described; no H7 file read or edited)
- **Candidate and reference arms must both be on one frozen commit C** containing R-V22a, PT-4, PT-5(a), the R-V-new spike rule, PT-7, **and the baseline change** (section 4). The baseline-4 reference arm is half of H7's decision rule (W minus L at least the reference), so an un-fixed baseline would pollute the reference as well as the candidate: with the step suicide, baseline-4 would "win" against its mirror opponent by the opponent dying, and the symmetry reference only holds because both seats suicide equally.
- **Disclosure 7 text** (extends PT-456-eval section 6): add "spikes kill on any rival occupancy, including careful steps, climbs and pushes (#258 to #260); guards are immune and spring spikes", and add that development evidence (TR-2-V, TR-1 control, baseline references) predates it and that the scripted opponents were found to treat a careful step as safe (F2): "development win/draw/loss against baseline-4 includes games the opponent lost by stepping onto spikes (240 of 480 in the problem block)". Add that the sealed weights never saw lethal spikes in training and still take careful steps onto spikes (24 TR-2 problem-block deaths with the unchanged baseline).
- **Cumulative picture.** Separately each rule moved results at specific starts (PT-456-eval: PT-6 push at p11l and V7-5, PT-5(a) at V7-1/B, PT-4 throw exposure for the weapon opponent). Together with PT-7 (hearts, protected hits, guard changes) the sealed policy is further from its training environment than any single report states. The ML report does not model PT-4/5/7 together with the spike rule; I did not either. Two things matter for H7: the effect on TR-2 is concentrated in two or three start-and-seat conditions in the development set (p11l, V7-5), and which 8 H7 starts sit near a spike cell is not knowable without opening them, which is forbidden. So the risk on 16 H7 games is a heavy tail at specific starts, not a diffuse shift. I do not turn it into a probability.
- **H7 rule.** The Wilson bound rule and denominator 16 are unchanged. The draw outcome matters: with a step-aware reference, draws come back (TR-1 problem 27 to 103, TR-2 collateral 2 to 21), and the score counts draws as half.
- **Claim wording.** "TR-2 meets the criteria" and any development comparison against the pre-rule numbers: not permitted. "On development starts, engine 4568dbf plus a scratch model of the new rule, a fixed policy against a non-adapting scripted opponent": permitted with the label.
- No retraining is proposed or measured. If Saad chooses to retrain, the sealed candidate stops being final and H7 stays unrun (#192). Training-run readiness is below.

## 8. Acceptance criteria to evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Independently re-run a sample of the scratch measurements | Met | section 1 (5 TR cells = 400 games and 2 baseline controllers = 320 games: identical) |
| 2 | Spike deaths, exploration, route completion, combat, win rates for TR-2, TR-1 and baselines | Met, with one gap | section 3; hearts and combat under the step-aware opponent not recomputed |
| 3 | Route traversal from both spawns in both directions beyond the static graph (gates, plates, per-frame airborne) | Met (bounded) | section 2: 24 of 24 pairs, 4 gate configs; 208 traced moves |
| 4 | F2 baseline changes and references to recompute | Met | sections 3 and 4 |
| 5 | Disguise-tell check for guards springing spikes | Met | section 5 |
| 6 | Combined H7 implications with PT-4/5/7 | Met (by description) | section 7 |
| 7 | No training, held-out or H7 | Met | none touched |

## Tests run
```
uv run --frozen --all-extras python -I .../pt6r/run.py OUT {none|r1g} {tr1|tr2|base} BLOCKS   (7 re-runs, 400 games; see cmp.log)
uv run --frozen --all-extras python -I .../ev6/run_bf.py ...   (step-aware baseline; 2,208 + 2,208 + 800 games)
uv run --frozen --all-extras python -I .../ev6/reach2.py ; probe_flip.py ; tell.py
```
Results are in the committed `*.log` and `agg_bf.txt` files. No repository test suite was run: no production, test or tool file changed.

## Findings
- **[major] E1. F2 confirmed and sized.** `agents/baseline.py:164` and the macros planner treat a careful step onto spikes as safe, so under #258 the scripted opponent dies by step in 240 of 480 (TR-2) and 249 of 480 (TR-1) problem games, inflating TR-1's apparent gain and TR-2's problem-block record (385W 95L vs 304W 176L with the planner corrected). Reproduce: `run_bf.py` vs `run.py`, section 3. Expected: baselines avoid the step. Action: Tech Lead after Saad's approval, then re-measure.
- **[major] E2. The TR-2-V picture changes under the corrected opponent in the other direction.** With a competent opponent TR-2's exposure is pushes onto spikes at p11l and V7-5 (134 of 176 problem-block losses), and the greedy loss caps would be exceeded on the training starts by this approximation (2 vs cap 1). Evidence only, not a criterion result.
- **[minor] E3. `agents/model_player.py:40` prompt says a careful step never triggers death by spikes.** False under #258. Not a code run issue now (no live call), but must be fixed before any `--live` smoke.
- **[minor] E4. New residual disguise tell:** a figure on a spike cell is a guard; guards patrol over spike cells in rooms 4 and 5 (328 frames in 3,000). Reproduce: `tell.py`. Document in the disguise disclosure; no rule change proposed.
- **[minor] E5. ML section 6 sighting figures (0.46 to 0.56) are not a property of the rule.** They fall because the opponent dies; with the step-aware planner sighting is 479 of 480 (TR-2). Do not cite the ML sighting row.
- Unverified: any claim about the real fix, the push no-op rule for protected hits (#259, not modelled), PT-4, PT-5, PT-7 interactions.

## Known limitations
- Scratch model of the rules and of the baseline change; the real fix and real baseline patch may differ (for example the baseline may route differently, and the real jump-over planning may add costs).
- Fixed policies against non-adapting opponents; one training seed per arm; four problem starts replicated 20 times: replicates of one start are not independent and I computed no intervals (they would overstate precision).
- #259 "no push by a protected hit on a downed rival" not modelled: push deaths may be overstated for the final engine.
- Gate and plate bound is cell-level, one rival, no guards. Dive-kick landing and climb-onto-spike not probed.
- Hearts and combat under the step-aware opponent not recomputed.
- Wall times: the 2,208-game TR runs took 167 to 250 s each on a shared machine.

## Unresolved findings
E1 to E5 await Saad (baseline change, recompute plan) and the Tech Lead (baseline, prompt text, leak test).

## Requested next action
Orchestrator: take sections 3, 4 and 7 to Saad: (a) approve the one-line baseline change (and the docs and prompt text) before any re-measurement; (b) decide the re-measurement on C' (TR-2 and TR-1, same seeds, blocks as in PT-456-eval section 4 plus greedy-wait, per-start tables); (c) decide how E4 is disclosed. Tech Lead: baseline change (section 4 items 1 to 4) with a test that a careful step onto spikes is planned as DEAD, and the leak test for guard-spring. Read this report at the sha you record, `docs/final/evaluation/pt6r/` for the data.

## Student decision required
Yes (as relayed by the orchestrator, not mine to write): approve the baseline change before re-measurement; whether baseline-4 should avoid push-onto-spike positions (a design choice); how the E4 tell and the F2 inflation are disclosed. No Student decision is written here.

---
Leak findings: none found. Probed: the observation fields touched by the rule (`spikes_sprung`, figures, sort keys), the encoder (no spike field), the baselines' inputs (tile geometry only), the model prompt (E3 is a misstatement, not a leak). E4 is a behavioural tell from visible figures, not hidden state.
Baseline fairness: not fair as it stands for the new rule. Baselines treat a careful step as safe (E1); both seats of baseline-vs-baseline suffer equally, so the symmetry reference holds, but every baseline-as-opponent result is inflated. Disclose and fix before re-measuring.
Reward and training method: not touched; the new rule was not in the training environment. No training proposed.
Checkpoint reproducibility: TR-2 and TR-1 load only with their recorded hashes (`load_checkpoint` enforced in every run); 400 TR games and 320 baseline games bit-identical to the ML Agent's. Pure-Python versus numpy parity not re-run (no change).
Train / held-out separation: no `evaluation/heldout/**` file opened; V7 is a development set; no tuning against any held-out scenario.
Evaluation validity and confounds: development starts only; four problem starts dominate the sampled blocks; scratch monkeypatches; fixed policy versus non-adapting opponent; no intervals; E1 distorts every opponent-based figure until the baseline is changed.
Local inference performance: not remeasured (no inference change). Measured throughput only: TR-2 2,208 games in 167 s and TR-1 in 250 s on a loaded shared Darwin machine, the whole game loop, an aggregate not a per-decision latency.
Replay and fallback: no replay run as evidence. Traces crossing a spike row will not reproduce after the fix (extends #232). The `"source": "fallback"` path is untouched; fallback counts were not recorded in these scripts.
Training-run readiness: not ready. Needs the real fixes and the baseline change on one commit, the re-measurement on it for both arms, and Saad's reading of the changed TR-2-V picture (section 3). No training is proposed; a full re-measurement is about 6 minutes for TR-2 and 20 to 30 minutes for TR-1 split into blocks of under 10 minutes each (estimated from the runs above).
