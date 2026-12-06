---
handoff_id: HO-PT-456-ML-ml-agent
task_id: PT-456-ML
date: 2026-12-06 ET
from: ml-agent
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-456-ML.md@9758c39; reports/PT-5-qa.md@6938f37; reports/PT-6-qa.md@0294fd1; reports/PT-4-qa.md@5e40037
source_branch: ml/PT-456-ML
source_commit: 4568dbff5a10e0ce5e3db8bee5fe8a70dc24be36 (base; the work is this report only, no production change)
reviewed_commit: n/a
verdict: n/a
---

# PT-456-ML: ML Agent report (impact of PT-5(a), PT-6, PT-4(b) on TR-2 and on H7)

Status: done. Investigation only. No training, no optimiser step, no weights change, no `evaluation/heldout/**`, no H6/H7, no paid call. All numbers are scratch measurements on development scenarios with the sealed weights, on engine commit 4568dbf, before any of the three rule changes.

## Work completed
Played `ppo-scroll-run-3` (sha256 254690a8..6ebab, greedy and the SD-1 sampled arm at T=1.0) through `evaluation/tr2_eval.py` on the development conditions, with monkeypatched counters (`Game._enter`, `Duel._push`, `Duel.release_sword`, `Duel._fly_swords`; nothing changed in the repo). Counted gate crossings, pushes onto spikes and throws. Also ran the weapon baseline (the only controller that throws) against baseline-4. Then ran a crude scratch approximation of PT-5(a) and PT-6 by monkeypatch to see what a fixed policy does when its habit is removed. Those variants are not the real fixes (see limitations).

## Paths
- This report. Scratch (outside git): `/private/tmp/claude-501/s/244113509349/scratchpad/pt456/` (`measure.py`, `variant.py`, `agg*.py`, `tr.json`, `wpn.json`, `v_gate.json`, `v_spike.json`, `v_both.json`).
- Run as `uv run --frozen --all-extras python -I measure.py OUT tr BLOCKS` from the worktree at 4568dbf. Games, seeds and conditions are those of `tr2_eval` (GREEDY_SEED 10000; SAMPLED_SEEDS 60000..). Full suite not run (brief: targeted only).

## Games measured (TR-2 as the learner)
| Block | Games | Result as played today |
| --- | --- | --- |
| greedy-b4 (80 conditions) | 80 | 79 W, 1 L |
| greedy-spec (disguise and weapon baselines, 64 training combos) | 128 | 128 W |
| greedy-lurk | 80 | 68 W, 10 D, 2 L |
| sampled-problem (4 problem starts x 2 seats x 3 opponents x 20) | 480 | 461 W, 19 L |
| sampled-collateral (36 other starts, baseline-4, 20 reps) | 1,440 | 1,402 W, 33 L, 5 D |
| weapon baseline vs baseline-4 (80 conditions, both seats) | 160 | 72 + 70 wins, 18 time-up draws |

## 1. PT-5 (a): a move crossed by a closing gate stops at the last open cell
Detection: a rival's `_enter` whose path (same row, cells passed over plus target) holds a cell where `mech.gate_bars` is true at arrival. Each is a crossing the new rule would cut short.

| Block | Games with a crossing | Events | Who, how |
| --- | --- | --- | --- |
| greedy-b4 | 2 of 80 (V7-1/B, V7-7/B) | 2 | learner, `jump`, "over" the gate; none ended inside a gate |
| greedy-lurk | 1 of 80 (V7-1/B) | 1 | same |
| sampled-problem | **60 of 480**: every V7-1/B game (20 each vs b4, dis, wpn); no other problem start | 60 | learner, jump, (2,1,3) to (2,1,7) |
| sampled-collateral | 8 of 1,440 (V7-7/B 5, p14l 3) | 8 | learner, jump |
| greedy-spec | 0 | 0 | |
| weapon baseline vs b4 | 0 | 0 | |

So TR-2 does use PT-5-F1 in development: 71 events in 2,208 TR-2 games, all by TR-2 (the learner), all running or standing flips, never a run or a step, never ending inside a gate (F2 not seen). The opponent baselines never trigger it. It is concentrated: arena A room 2, the plate-to-gate flip from col 3 to col 7 (62 of 71), and room 6 (9 of 71). At V7-1/B it is in 100 percent of TR-2's games (60 of 60 sampled, plus the greedy game). Whether TR-2 "learned" it or merely falls into it cannot be told from this; it is the behaviour of the weights.

Under (a) the flip from (2,1,3) would stop at (2,1,4), beside the gate. Scratch approximation (gate truncation in `_enter`, nothing else), same games, greedy-b4 + sampled-problem:
- greedy-b4: 79 W 1 L becomes 77 W, 1 D, 2 L (V7-1/B draws, V7-7/B loses; V7-4/A loses as before). Mean frames 677 to 701.
- sampled-problem: 461 W 19 L becomes 456 W 24 L; V7-1/B non-wins 5 to 10 of 60; other starts unchanged; mean frames 680 to 737.
Truncation fired 62 times, so the V7-1/B and V7-7/B conditions are the ones that move.

## 2. PT-6: a push onto sprung spikes impales
Detection: `Duel._push` (used by hits R-V06 and blocks R-V05) that moves a rival onto a spike cell.

| Block | Pushed onto spikes, learner | Pushed onto spikes, opponent | All sprung? |
| --- | --- | --- | --- |
| greedy-b4 (80) | 4 games (hearts after hit: 3 x hp 2, 1 x hp 3) | 15 games | yes, 19 of 19 |
| greedy-spec (128) | 4 | 34 | yes |
| greedy-lurk (80) | 5 | 10 | yes |
| sampled-problem (480) | **165 games** (153 at hp 2) | 57 | yes |
| sampled-collateral (1,440) | 73 events in 61 games | 317 events in 310 games | yes |
| weapon baseline vs b4 (160) | wpn 46 events in 38 games | opp 54 in 44 | yes |

Spike cells involved: (5,2,3) 510 events, (4,2,6) 112, (2,2,2) 54, (2,2,7) 8. Pushes are common (greedy-b4: 174 on the opponent, 66 on the learner), and in 25 percent of greedy-b4 games a rival is pushed onto spikes.

I cannot show that TR-2 uses spikes deliberately. In the sampled arm it is pushed onto them in more games than it pushes the opponent (165 vs 57 in sampled-problem); I did not find why. Under impalement a push onto spikes decides the game.

Scratch approximation (impale in `_push`, nothing else), greedy-b4 + sampled-problem:
- greedy-b4: 79 W 1 L becomes 75 W 5 L (new losses at p11l A and B, V7-5/B, V7-6/A). Mean frames 677 to 581.
- sampled-problem: 461 W 19 L becomes **298 W 182 L**. Learner impaled 169 times, opponent 23. p11l (A and B) and V7-5/B go to 48 to 57 non-wins of 60 each.
Direction and size: for TR-2 the rule is not neutral; as the weights stand, a PT-6 impalement rule turns many dev wins into losses, because TR-2 is pushed onto the (5,2,3) spikes more often than it pushes the baseline. This is a measurement of a fixed policy under a changed rule with a non-adapting opponent, not a claim about any criterion. It strongly suggests the six TR-2-V criteria (see 5) cannot be assumed unchanged.

Combined variant (both): greedy-b4 73 W 1 D 6 L, sampled-problem 291 W 189 L.

## 3. PT-4 (b): thrown swords cross into linked rooms
TR-2 has no throw macro (`agents/macros.py:35`, `agents/rl/encoder.py:26`), so TR-2 never throws; zero throw events by the learner in 2,208 games. Thrown swords in TR-2's games come only from the weapon-baseline opponent:
- greedy-spec: 4 throws (all opp), 2 release at a room edge. sampled-problem: 16 throws, 3 stopped at the edge in flight. Other blocks: none. All 5 edge cases were TR-2 wins today. TR-2 was never killed by a thrown sword in these runs.
- weapon baseline vs b4 (all 80 conditions, both seats): 38 throws in 34 games; **20 of 38 (53 percent)** hit the room-edge rule (8 at release, 12 in flight; 4 more stopped by a wall or gate). Counterfactual continuation if linked rooms are crossed: 5, 9 or 19 more cells in the edge-stop cases, i.e. 3 to 10 more ticks at 2 cells a tick. So the weapon baseline's throw becomes a live weapon at room edges, which it is not today. The throw trigger (3 to 6 cells, same row, world distance) already counts cross-room targets.

Observation and encoder: the observation schema and the encoder dimension do not change. `obs["swords"]` already lists flying swords that pass `duel.sees_figure` (4 columns, 1 row, R-V44) and landed swords inside the seat's window (`pop/versus.py:1277`, `pop/display_view.py:135`), and the encoder reads only the nearest sword (present flag, dx, dy, count capped at 3; `agents/rl/encoder.py:165-172`; `flying` is a tie-break). What changes is the values: a flight that today stops at the edge would continue, so a flying sword is visible more ticks inside the 4-column sight, a sword may rest in the adjacent room's columns (inside the 11-column window), and a thrown sword can now hit a seat on the far side of a room edge. Across 160 weapon-baseline games only 20 throws are affected, and in TR-2's own 608 development games with a weapon opponent about 5. The tie-break and `count` input are the only places a landed sword in the other room's columns would show; both are already used for swords in the window. Hidden-information check by reading: flight is filtered by `sees_figure` and `view.local`, so no cell outside the seat's window or sight reaches `obs`; the change must keep both filters (not tested here; the Tech Lead's fix needs a test that an unseen flying sword never appears). The ML Agent does not request an observation, action or encoder change.

Expected effect on TR-2: negligible in my sample (5 affected games, all wins), but the weapon opponent becomes more dangerous at room edges, and TR-2 has never been trained against it.

## 4. Does TR-2 exploit the current behaviour?
- PT-5: yes, concentrated and large at V7-1/B (every game). Not a learned throw or a trap; a consequence of the plate and gate geometry on arena A room 2 and its flip habit.
- PT-6: TR-2 is the victim more often than the beneficiary (sampled arm); no exploit by TR-2.
- PT-4: no (no throw macro). The exposure is as the target of weapon-baseline throws.

## 5. The six TR-2-V criteria (qualitative; none is claimed to hold or fail)
Criteria in `evaluation/tr2_eval.py:64-80`: discovery (27 of 36 starts and 6 of 8 V7 starts sight more than TR-1), learner-initiated share 0.385, draw halving on the problem starts (headroom rule, at least one V7 start), at most 2 new failing starts, greedy baseline-4 losses at most 1 of 64 and 2 of 16, combat (hearts, length).
- PT-5(a): V7-1 is a problem start and V7-1/B is the exploiting condition; the draw criterion, the new-failure count and the V7 loss cap (today 1 of 16 loss, scratch variant 2 losses plus a draw) can all move at V7-1/B and V7-7/B. Discovery and initiation are measured before contact, so by reading they are unaffected, but the gate flip changes how the learner reaches its opponent at V7-1/B, so sighting and approach at that start are not safe to assume.
- PT-6: the largest exposure. Loss caps (1 of 64 training, 2 of 16 V7), new failing starts and paired-win hearts/length can change a lot; scratch greedy-b4 losses go from 1 to 5 in the same 80 conditions. Draw halving on problem starts can also change as p04f, V7-1, V7-5 are impaled.
- PT-4: by reading, negligible for the criteria in dev, since TR-2's own throws are zero and affected games are rare.
The control (TR-1) numbers were measured on the old engine; a comparison needs both arms re-measured on the changed engine with the same tool. This is a recommendation, not something I ran.

## 6. H7 implications
- C, the one commit both arms run on, must descend from the three fixes as well as f1b3c13 (R-V22a). H7 plays the candidate and its baseline-4 symmetry reference on one commit; both arms see the same engine.
- Disclosure 7 of `H7-authorisation-package.md` (rule change after development evidence, #234) needs extending: PT-4, PT-5 and PT-6 change dynamics (gate crossing, spike impalement, sword flight) after TR-2 was trained (88e9978, run 3) and after the TR-2-V development evidence; weights, observation schema, encoder and action interface unchanged (encoder_valid stays true). Add the dev measurement above, with its limits, and the statement that TR-2-V evidence predates these rules.
- The TR-2-V evidence and `docs/final/PT2_IMPACT.md` style impact analysis should be repeated on C's engine, development starts only, before authorisation; the PT2_IMPACT analysis only covered R-V22a. Whether a new V7 or full TR-2-V run is needed is for the Evaluation Specialist and Saad; it is a new run and I did not do it.
- The frozen-commit record must state C descends from the fixes; element 1 (C, F pending) is unchanged in form.
- No sealed H7 file, protocol, `h7_decision.py` or `stats.py` change is implied by any of the three rules. If the evidence is re-run, the TR-1 control must be re-measured too, since its conditions also change.

## Acceptance criteria to evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Count gate crossings after slam, alive-on-sprung-spikes after push, throws in development games | Met | sections 1 to 3, with block sizes |
| 2 | Weapon baseline throws counted | Met | section 3 |
| 3 | Expected effect on TR-2 dev results and the six criteria, qualitative | Met | sections 1, 2, 5 (scratch variants are measurements of a fixed policy, not claims) |
| 4 | Observation, encoder, action-space changes, PT-4 quantified | Met | section 3: none to schema or encoder; values change for about 53 percent of weapon-baseline throws, about 5 TR-2 dev games |
| 5 | H7 implications | Met | section 6 |
| 6 | No training, weights, heldout, H7 | Met | none touched; only a report committed |

## Tests run
No repository test run: only scratch scripts via `uv run --frozen --all-extras python -I` (no learning step; policy forward passes only). Full suite not run (brief: read-only, targeted only).

## Findings
- **[major, design consequence] PT-6 would flip many TR-2 development results.** Reproduced by scratch variant: sampled-problem 19 to 182 non-wins of 480; greedy-b4 1 to 5 losses of 80. Not a defect; Saad already chose it (#249). The Evaluation Specialist should see it before H7 authorisation.
- **[minor] PT-5 is used by TR-2 at V7-1/B in 100 percent of games** (62 of 71 events); (a) will change that start.
- **[minor] PT-4 (b) mostly strengthens the weapon baseline** (20 of 38 throws affected).
- No unverified claim about the real fixes: the scratch variants are monkeypatches, not the Bug Fix agents' code.

## Known limitations
- Scratch variants apply the rules by monkeypatch and are approximations: PT-5(a) truncates in `_enter` only (run, step and jump) and cannot represent the 12-frame in-flight animation or claims; PT-6 impales on any push that lands on a spike cell (blocks and hits); PT-4 (b) was only counted (counterfactual continuation ignoring bodies), not simulated. The real behaviour may differ.
- Opponents do not adapt; TR-2 is not retrained. The variants show the policy as sealed, not any retrained policy.
- Draw rates and the criterion thresholds need the TR-1 control; I did not re-run it, so no criterion is evaluated.
- Events counted once per rival move or push; "learner is pushed onto spikes" and "learner loses" are different events (a push can be survived by a policy that, under impalement, would have acted otherwise).
- Development scenarios only; none of H6/H7 or `evaluation/heldout/**` was opened.

## Unresolved findings
None of mine need a fix. The three rules are Saad's choices (#249).

## Requested next action
QA: verify the counts by rerunning `measure.py` at 4568dbf (scratch dir above; deterministic). Orchestrator: route to the Evaluation Specialist, so Gate 2 considers (a) re-measuring TR-2-V and TR-1 on the changed engine and (b) the extension of H7 disclosure 7, before any H7 authorisation. C must descend from PT-4, PT-5, PT-6 and f1b3c13.

## Student decision required
None new. For Saad's information: under PT-6 the sealed TR-2 loses many development games it wins today. Whether to proceed to H7 with the sealed weights on the changed engine, or to train again, is his decision and not asked here.
