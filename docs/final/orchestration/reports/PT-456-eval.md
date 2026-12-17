---
handoff_id: HO-PT-456-eval-evaluation-specialist
task_id: PT-456-eval
date: 2026-12-06 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-456-eval.md@ba9d970; reports/PT-456-ML.md@89056f8; reports/PT-4-qa.md@5e40037; reports/PT-5-qa.md@6938f37; reports/PT-6-qa.md@0294fd1
source_branch: gate/PT-456-eval
source_commit: 89056f8 (base; report-only, no production, test or evaluation-tool change)
reviewed_commit: 89056f8 (engine identical to 4568dbf; the only difference is the ML report)
verdict: ACCEPT WITH NOTES
scope: Gate 2 assessment of the PT-4/5/6 rule choices (#249) for TR-2, the TR-2-V criteria, the H7 assumptions and the PT-4 hidden-information boundary
next_action: Orchestrator takes the implementation request to Saad with sections 3 to 6 below; Tech Lead and Bug Fix need the three PT-4 tests named in section 5
student_decision_required: yes
---

# PT-456-eval: Evaluation Specialist report

Status: done. No training, no optimiser step, no weights change, no `evaluation/heldout/**` file opened, no H6/H7 execution, no paid call. All runs are policy forward passes on development scenarios (`evaluation/tr2_eval.py` conditions, V7 = `validation_b`, a development set) on the engine at 4568dbf, that is **before** any of the three rule changes. The fixes are not implemented yet; every "under the rule" number below is a monkeypatch approximation and says so.

## Work completed
1. Re-ran the ML Agent's scratch scripts at 4568dbf (`measure.py`, `variant.py`) from my own worktree. Every number reproduces, game by game (section 1).
2. Extended the measurement in one direction the ML report could not take: the TR-1 control checkpoint (the TR-2-V comparison arm) is on this disk, so I ran it through the same scratch variants (section 3).
3. Checked the baseline-4 symmetry reference determinism that the H7 package left as an assumption (section 6).
4. Read the PT-4 flight and observation code for the sees_figure boundary (section 5).
5. Assessed what of TR-2 and TR-2-V can still be cited, what to re-measure, and the H7 disclosure change.

## Paths
- This report only. Scratch (outside git): `/private/tmp/claude-501/s/244113509349/scratchpad/ev/` (`cmp.py`, `vagg.py`, `t1agg.py`, `symdet.py`, `variant2.py`, `measure2.py`; the ML scripts are in `.../pt456/`).
- Engine, encoder, trainer, weights, H7 files: not touched.

## 1. Independent check of the ML Agent's measurements
Command (each block, from the worktree): `uv run --frozen --all-extras python -I .../pt456/measure.py OUT tr <blocks>` and `... OUT wpn`. The comparison key is the game id; I compared result, frame count and every event counter.

| Block | Games | Identical to the ML trace and counters |
| --- | --- | --- |
| greedy-b4, greedy-spec, greedy-lurk | 288 | 288 |
| sampled-problem | 480 | 480 |
| sampled-collateral | 1,440 | 1,440 |
| weapon baseline vs baseline-4 (both seats) | 160 | 160 |

All 2,368 games reproduce exactly (same engine, same seeds, deterministic). So the ML counts stand as measurements: gate crossings in 71 TR-2 games (greedy 3, sampled-problem 60, collateral 8), learner pushed onto spikes in 13 greedy games, 165 sampled-problem games, 61 collateral games; 38 weapon-baseline throws in 34 games, 8 stopped at release by the room edge, 12 in flight.

Variant check (PT-5(a) truncation, PT-6 impale, both), same games, TR-2 weights:

| Variant | greedy-b4 (80) | sampled-problem (480) | Matches ML |
| --- | --- | --- | --- |
| none | 79 W 1 L | 461 W 19 L | yes |
| gate | 77 W 1 D 2 L | 456 W 24 L | yes |
| spike | 75 W 5 L | 298 W 182 L | yes (learner impaled 4 + 165; ML's "opponent 23" is 14 in greedy plus 9 in sampled, pooled) |
| both | 73 W 1 D 6 L | 291 W 189 L | yes |

Two points the ML report did not state, from the same data:
- **The PT-6 effect is structural, not diffuse.** In the sampled-problem block the learner is pushed onto spikes in 48 of 60 games at p11l/A, 57 of 60 at p11l/B and 48 of 60 at V7-5/B, and almost nowhere else (V7-1/A 10, p04f/A 2). Those three start-and-seat conditions go from about 0 non-wins to 48 to 57 of 60. In the 80 greedy conditions the effect is 4 conditions (5 percent): p11l A and B, V7-5/B, V7-6/A. The "19 to 182" figure is inflated by the sampled block sitting on the four problem starts (20 replicates each); it is a statement about a few starts (probably one spike cell, (5,2,3), where TR-2 stands and baseline-4 hits), not about TR-2 in general. Collateral starts (36 starts, 1,440 games): 61 games with a learner push.
- Gate crossing is also structural: 60 of 60 games at V7-1/B (and 9 of the 71 events at room 6).

## 2. Can TR-2's development results and the TR-2-V criteria still be cited?
- **The sealed weights, their provenance and the training record: yes, unchanged** (`254690a8...6ebab`, run 3 at 88e9978). None of the three rules touches observation, encoder (`encoder_valid` stays true), action interface or weights.
- **Any win/draw/loss, length, hearts or criterion number: only with a label.** Every TR-2-V number, the TR-1 control values, SD-1 and TR-2-I development numbers were produced before R-V22a (f1b3c13) and, after this change, before PT-4/5/6 as well. Permitted wording: "measured on engine 4568dbf (before R-V22a was in the TR-2-V runs, before PT-4/5/6), TR-2 sealed weights, development starts". Not permitted: "TR-2 meets/passes the six criteria" for the shipped engine; any comparison of a post-fix number with a pre-fix number; any sentence that carries a TR-2-V figure into H7 or into the final claims without that label.
- **PT2_IMPACT's conclusion does not extend to PT-4/5/6.** That record showed no result changes under R-V22a. Here the scratch approximation changes results in 4 to 6 of 80 greedy conditions and in hundreds of sampled games. "Unchanged aggregates" cannot be repeated.
- The six criteria were not evaluated here and none is claimed to hold or fail.

## 3. What PT-6 and PT-5(a) do to the control: the TR-1 arm
TR-1 is `ppo-scroll-run-2` (`a6fac3c8596ffc8031bcb8a313953685cbcd9d5bba3fe4b438e8f2ee4b89eb45`, verified by `shasum` here). It is **not** in the repository's weights directory (PT-2-eval and PT2_IMPACT record that its location was unknown). It is at `/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-run-03ead03/tools/rl/logs/scroll-run-2/weights.json` (summary: commit 03ead03, seed 0, 324 updates, `checkpoint_chosen_by_score: false`). It loads through `E.load_checkpoint` with that hash. That removes the blocker named in PT-2-eval and PT2_IMPACT.

Same scratch variants, same games (greedy-b4 80, sampled-problem 480), TR-1 versus TR-2:

| | TR-1 none | TR-1 spike | TR-1 gate | TR-2 none | TR-2 spike | TR-2 gate |
| --- | --- | --- | --- | --- | --- | --- |
| greedy-b4 (train 64 / V7 16) | 60W 4D / 13W 2D 1L | same as none | same as none | 64W / 15W 1L | **62W 2L / 13W 3L** | 64W / 13W 1D 2L |
| sampled-problem W / D / L | 242 / 228 / 10 | 229 / 226 / 25 | 236 / 225 / 19 | 461 / 0 / 19 | **298 / 0 / 182** | 456 / 0 / 24 |
| learner pushed onto spikes (games) | 18 | 18 | 21 | 165 | 165 | 167 |

Reading, with the limits in section 7:
- The control is barely affected by PT-6 (18 games, losses 10 to 25) and affected by PT-5(a) at V7-1/B in the same way (it also flips there). The candidate is hit hard by PT-6. The comparison "TR-2 against TR-1" is therefore not stable across the rule change: draws became wins for TR-2 on the problem starts, but under the PT-6 approximation they become losses at p11l and V7-5/B. By raw score on the problem block TR-2 would go from 0.96 to 0.62 against TR-1 0.71 (draw counted half). I label this an approximation of one fixed policy against a non-adapting opponent, not a ranking.
- **Two of the six criteria would move on the greedy block alone**, by the same approximation: greedy baseline-4 losses allowed "at most 1 of 64 and 2 of 16" (`LOSSES_TRAIN, LOSSES_V7 = 1, 2`) would be 2 of 64 and 3 of 16 under PT-6. Draw halving on the problem starts, the new-failing-starts count (+10 points draw+loss on previously successful starts) and the paired hearts/length criteria are also exposed; none is computed here.
- **Criterion validity note (method, not a change request).** The draw-halving criterion rewards fewer draws on the headroom starts and nothing on those starts penalises losses (the loss cap is only on the greedy block; the new-failure rule only covers previously successful starts). A policy that turns draws into losses on p11l or V7-5 would pass that criterion. Under the old engine the question did not arise (0 draws, 19 losses of 480). It should be named when the criteria are re-read on the new engine. I do not edit success criteria.

## 4. What must be re-measured on the fixed engine (development starts only)
A re-measurement is a new run on one commit C' that contains the real fixes plus R-V22a (not the scratch). It involves no training. Plan, in `tr2_eval` terms:
1. **TR-2 and TR-1 on the same C'**, same seeds (greedy 10,000; sampled 60,000 to 60,019), blocks: greedy-b4, greedy-spec, greedy-lurk, greedy-wait (discovery probe), sampled-problem, sampled-collateral, sampled-lurk. The controls cannot be reused (their conditions change too).
2. Event counters from `measure.py` kept as a diagnostic (gate end-inside, learner/opponent impalements, throws), because the sampled problem block makes a few starts dominate and the report must say which starts moved.
3. Per-start tables beside pooled ones (start is the unit; the D2 qualifier travels with every pooled interval).
4. Confirm the real fixes against the scratch approximations: specifically the PT-5(a) rule on a standing flip versus a running flip, and whether the PT-6 impalement applies to blocks as well as hits (QA PT6-F1 lists both; the scratch applied it to any push).
5. Replays: recorded T44 and TR-2 traces will not reproduce (already accepted for R-V22a, #232); this extends that acceptance and should be recorded as such, not hidden.
- Compute: TR-2 full battery about 6 minutes in total on this machine (measured: 288 games 42 s, 480 games 60 s, 1,440 games 201 s). TR-1 is slower because it draws and plays to 3,600 frames: 560 games took 311 s with three parallel jobs on a loaded machine; the full TR-1 battery is estimated at 20 to 30 minutes if split into blocks run in parallel. No single block should exceed 10 minutes; if the orchestrator wants one run over 10 minutes it needs Saad's quoted approval (#208). These are runtime estimates, not a measured TR-1 full battery.
- Whether to re-run, and whether a changed result means the sealed weights are still the candidate, are Saad's decisions.

## 5. PT-4 (b) and the hidden-information boundary
Read at 4568dbf (`pop/versus.py:488-503, 1040-1062, 1277-1285`). The change is the room-edge test in `release_sword` and `_fly_swords` (`start[0] == thrower.kid.room`, `nxt[0] != sword["cell"][0]`).
- The in-flight sword is observed only when `duel.sees_figure(seat, f["cell"])` (inside the window, within 4 columns and 1 row of the seat's own rival) and `view.local` is not None. A sword in a linked room is in the continuous window by `view.local`, and the 4-column test is on world distance (`world.to_world`), so it survives the move across a room edge as long as the filter is kept. The `flying` records carry no owner, so the observation does not say who threw. No new field.
- A landed sword follows `sees`: it can now rest in the next room's columns and appear when inside the window. This reveals a throw line and direction only, as a landed sword does today. I found no path that tells a disguised rival from a guard (the owner is not in the observation; `swords` are sorted by row, col, flying only).
- Encoder: nearest sword with flag, dx, dy and a count capped at 3 (`agents/rl/encoder.py:165-172`). No schema or dimension change; the values the net sees change only for the 5 development games of TR-2 against the weapon opponent that the ML report counted, 20 of the weapon baseline's 38 throws (8 stop at the edge at release, 12 in flight). I re-counted these and they match.
- **Exposure, not leak.** A thrown sword moves 2 cells per tick and is seen for at most about 2 ticks inside 4 columns (QA F2: 1 tick for the AI). After PT-4 a sword can travel the whole row until a wall, gate or body, so a rival can be hit by a sword that was never inside its sight. That is the consequence of #160 plus #249, not a boundary breach, but it must be disclosed: TR-2 never saw such throws in training (no weapon opponent crossing edges) and cannot see them coming. The weapon baseline's effective throw range is 3 to 4 cells, because its target comes from `obs` and figures beyond 4 columns are not observed (`THROW_MAX = 6` is never reached), so it has no information the policy lacks.
- **Required tests for the fix (I may not write production tests for unimplemented code; Tech Lead / Bug Fix to add, Evaluation to re-check at the fix sha):**
  1. a flying sword in the adjacent room more than 4 columns or more than 1 row from the seat is absent from `obs["swords"]`, and appears at 4 columns;
  2. the observation of a seat is identical (byte for byte) whether the sword's owner was a disguised rival or a guard stab, and whether the thrower is in or out of sight (the existing `test_thrown_sword_looks_the_same_...` pattern across a room edge);
  3. the viewport `local` coordinates of a cross-room sword equal those a non-edge sword would have at the same world offset, and a sword that rests in a linked room not in the window is not in `obs`.
  Plus the usual `RULE_SOURCE_MAP` row and a failing test first.
- Verdict on the boundary: **no leak** at the current code; the invariant to hold is the unchanged `sees_figure` plus `view.local` filter on `duel.flying`.

## 6. H7: assumptions and disclosure changes (described; no H7 file edited)
- **Candidate commit.** C must descend from f1b3c13 and from the PT-4, PT-5 and PT-6 fix commits, and the frozen-commit record must say so. Both arms (candidate and baseline-4 reference) are on C.
- **Disclosure 7 must be extended**, after "rule change after development evidence (#234)": PT-4 (swords cross linked rooms), PT-5(a) (a move crossed by a closing gate stops at the last open cell) and PT-6 (a push onto sprung spikes impales) change dynamics after TR-2 was trained and after the development evidence. Weights, observation, encoder and action interface are unchanged. Say: development numbers (including TR-2-V) were produced before these rules and before R-V22a; development and H7 numbers are not comparable; the scratch measurement shows the sealed policy is exposed to impalement at specific starts (p11l, V7-5) and that the control is not, so the candidate-versus-control picture from development does not transfer. Add that the real fixes were not measured on H7 starts and that H7 is not read for this purpose.
- **What can and cannot be said about H7 risk.** The H7 rule (FAIL if the Wilson upper bound of score/16 is below 0.5; ACCEPT needs lower bound at least 0.25, at least 4 wins, W minus L at least the reference) is unchanged and the denominator remains 16. Whether the 8 unseen H7 starts put TR-2 next to a spike cell is not knowable without opening them, which is forbidden here. From development, 4 of 80 greedy conditions flip under impalement, so an expected effect on 16 H7 games is small in expectation but with a heavy tail at specific starts; I do not turn that into a probability.
- **Symmetry reference.** The H7 package left it as an assumption that baseline-4 against itself is deterministic, so the two reads of a start are one game. I replayed baseline-4 against itself twice on 40 development starts, seed 0: 40 of 40 identical (17 A wins, 18 B wins, 5 draws). Confirmed on development starts. Under PT-6 the reference W minus L is still 0 by the same construction.
- Disclosure 5 (stalemate reference from H7's own reference games) and the 62 percent V7 figure still must not be reused; recompute on C if cited.
- Disclosure 4 (training-budget confound) gains: the sealed policy was never trained against impalement, gate truncation, or edge-crossing thrown swords, and no retraining is proposed here. If Saad chooses to train again (his decision, not asked here), the sealed candidate is no longer the final candidate and H7 stays unrun; one claim, one final frozen candidate (#192).
- Authorisation element 13 (single claim timing) is unaffected.

## Leak findings
None found. Probed by reading and by re-count: the `sees_figure` and `view.local` filters on `duel.flying` and `duel.swords`; owner and kind fields in `obs["swords"]`; sort keys for list-order leaks; the weapon baseline's throw gate (target from `obs`; effective range 3 to 4); the encoder's sword inputs. The PT-4 change is not implemented, so the cross-room case is untested by design and the three tests in section 5 are the gate for it.

## Baseline fairness
Scripted baselines see the same observation and legal list as the policy. The weapon baseline is the only controller that throws (TR-2 has no throw macro, `agents/macros.py:35`, `encoder.py:26`), and PT-4 strengthens only it. Its `THROW_MAX = 6` exceeds the figure-sight limit of 4, so the real range is 3 to 4 cells (reading, not measured per throw). Baseline-4 never throws and never retreats from spikes; it is pushed onto them as the opponent (317 events in collateral) with no benefit to it. No new asymmetry; disclose that the baselines do not adapt to PT-6.

## Reward and training method
Not touched; nothing was trained. The sealed weights were exported as last weights (`checkpoint_chosen_by_score: false` in the run summaries I read for TR-1; the TR-2 summary lives in the run directory, not re-read here). The new rules were not in the training environment. A retrained policy would need the real fixes in `tools/rl/env.py`'s engine and is a decision for Saad.

## Checkpoint reproducibility
TR-2: `agents/rl/weights/ppo-scroll-run-3.json` loads with `254690a8...6ebab` (my runs used `load_checkpoint` with that hash; a wrong or missing hash is refused). TR-1: `a6fac3c8...eb45` verified. The 2,368 reproduced games are bit-identical to the ML Agent's, so same weights and seed give the same traces. Parity of the pure-Python and numpy forward passes was not re-run (no weights change).

## Train / held-out separation
Unchanged and not touched. I read no `evaluation/heldout/**` file and no H6/H7 number; the V7 set (`evaluation/scenarios/validation_b.json`) is a development set already seen by earlier analysis. The scratch scripts import `tools.rl.env` start lists only (via `tr2_eval`). No tuning against any held-out scenario.

## Evaluation validity and confounds
- One training seed per arm; two arms; development starts only (40 starts: 32 training, 8 V7).
- The sampled block is 4 starts by 20 replicates by 3 opponents; the same few starts produce most of the effect, and replicates of one start are not independent. Counts are descriptive. Intervals were not computed for the scratch results: they would overstate precision.
- The variants are monkeypatches: PT-5(a) truncation in `_enter` only (no in-flight animation, no claims); PT-6 impales any push onto a spike cell (hits and blocks, sprung or not); PT-4 not simulated. The real fixes may differ.
- Opponents do not adapt; neither policy is retrained.
- "Learner pushed onto spikes" and "learner loses" are not the same event; under impalement the policy would also have acted differently.
- TR-1 is run on the same variants, but its game lengths and starts differ, so the control comparison is a measurement of two fixed policies.

## Local inference performance
Not remeasured: no inference, encoder or weights change. Observed throughput only: TR-2 greedy 288 games in 42 s and 1,440 sampled games in 201 s on this machine (Darwin, shared, load about 4 to 5), which is the whole game loop including baselines, so decision latency is bounded well below the 6-frame cadence in aggregate. Label: measured aggregate, not a per-decision latency. The last per-decision numbers on file predate this task.

## Replay and fallback
No replay was run as new evidence. After the fixes, recorded traces that cross a gate, a spike push or a throw at a room edge will not reproduce; this extends the loss accepted in #232 and should be stated, not hidden. The fallback path (`"source": "fallback"`) is not touched by the three rules; policy errors and fallback counts were not inspected in the 2,368 games (the scratch scripts do not record them). Not re-tested.

## Training-run readiness
Not ready for any training or H7 claim until: (1) the real fixes exist on one commit; (2) the re-measurement in section 4 has been run on that commit for both arms; (3) Saad decides what a changed TR-2-V picture means for the sealed candidate. No training is proposed. Estimated wall time of the re-measurement: about 6 minutes for TR-2 and 20 to 30 minutes for TR-1 (the TR-1 figure is an estimate); each block under 10 minutes.

## Acceptance criteria to evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Independently check the ML measurements at 4568dbf | Met | section 1: 2,368 of 2,368 games identical; variants reproduce |
| 2 | Can TR-2 results and TR-2-V criteria still be cited | Met | section 2: labelled and only as pre-fix; no criterion claimed |
| 3 | What to re-measure on the fixed engine, development starts only | Met | section 4 (both arms; TR-1 location found) |
| 4 | H7 assumptions and disclosure changes, no H7 edit | Met | section 6 |
| 5 | PT-4 hidden-information effect, sees_figure filter must hold | Met by reading; cross-room case untestable until implemented | section 5; three tests required for the fix |
| 6 | No training, heldout, H7 execution | Met | none touched |

## Tests run
```
No pytest run (report-only; the brief asks for measurement scripts, which are scratch outside git).
uv run --frozen --all-extras python -I .../pt456/measure.py ...   -> 288, 480, 1440, 160 games, all identical to the ML Agent's trace and counters
uv run --frozen --all-extras python -I .../ev/variant2.py ... (TR-1 and TR-2, none/spike/gate)  -> tables in sections 1 and 3
uv run --frozen --all-extras python -I .../ev/symdet.py -> "starts 40 replays identical 40 differ 0"
```

## Findings
- **[major, design consequence] PT-6 affects the candidate and not the control (scratch approximation).** Reproduced in section 3: TR-2 greedy losses 1 to 5 of 80 (train 2 of 64, V7 3 of 16, against the caps of 1 and 2); TR-2 sampled-problem losses 19 to 182; TR-1 10 to 25. Structural at p11l and V7-5/B. Not a defect and not mine to tune; it decides how TR-2-V and H7 evidence can be read. Reproduction: `variant2.py` with `W`/`SHA` set to each checkpoint and mode `spike`.
- **[minor, method] the draw-halving criterion has no loss penalty on the problem starts** (section 3). The criteria were not changed.
- **[minor, resolved information] TR-1 checkpoint location** (PT-2-eval and PT2_IMPACT flagged it unknown): sm-run-03ead03, hash verified. It is outside the repository; the re-measurement must name the path and hash.
- **[minor] PT-4: exposure to throws from outside sight** (section 5). Not a leak.
- **[note] H7 package assumption confirmed**: baseline-4 against itself is deterministic on 40 development starts.
- No leak reproduced. No defect handoff to Bug Fix is raised, because nothing is implemented yet; the PT-4 tests are a request for the implementers.

## Known limitations
- Everything under a changed rule is a scratch monkeypatch, not the Bug Fix or Tech Lead's code, and the PT-4 behaviour was not simulated.
- One seed per arm. Opponents do not adapt. No intervals on the scratch results. Per-decision inference latency not remeasured. Browser build not checked. Full pytest suite not run.
- TR-1's full battery under the variants was not run (only greedy-b4 and sampled-problem).

## Unresolved findings
The design consequence of PT-6 for TR-2-V and H7 (above); the three PT-4 tests to be written by the implementers.

## Requested next action
Orchestrator: when asking Saad for implementation approval, quote section 3 (PT-6 hits the candidate, not the control; structural at p11l and V7-5/B), section 4 (re-measurement plan; TR-1 path and hash) and section 6 (disclosure 7 text). Tech Lead / Bug Fix: implement #249 with a `RULE_SOURCE_MAP` row and failing tests first, and add the three PT-4 observation tests in section 5. Evaluation Specialist: re-check at the fix sha (tests 1 to 3, a comparison of the real fix with the scratch numbers in sections 1 and 3, then the section 4 re-measurement if Saad approves it).

## Student decision required
For Saad's information, not answered here: (a) whether to re-measure TR-1 and TR-2 on the fixed engine before any H7 authorisation, (b) whether the sealed TR-2 stays the H7 candidate on an engine where PT-6 changes its development results at specific starts, or whether to train again (which would make H7 wait for a new final candidate, #192). The orchestrator should also ask whether the draw-criterion note in section 3 changes how TR-2-V is read.
