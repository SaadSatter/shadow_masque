---
handoff_id: HO-T44-evaluation-specialist
task_id: T44
date: 2026-12-03 (ET)
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/T44-qa.md@d984ab2 ; docs/final/orchestration/reports/T44-tech-lead.md@cbc6c9d ; docs/final/orchestration/tasks/T44.md@edb0bde
source_branch: gate/T44-eval
source_commit: d984ab2 (base; the evidence scripts and this report are committed on top)
reviewed_commit: d984ab2
verdict: ACCEPT WITH NOTES
scope: Gate 2 of baseline-weapon (diversity, fairness, hidden information, determinism, fallback, arena seed-independence). Dev starts only.
next_action: Gate 3. Decide whether the post-throw "never recovers the sword" mode (M1) is acceptable for the pool or goes to Bug Fix.
student_decision_required: no
---

# T44: evaluation-specialist report (Gate 2)

Status: done. Report only; no engine, baseline or test-suite change. No `evaluation/heldout/**`, no H7, no training, no full suite (#190).

## Work completed
Played `baseline-weapon` (weap), baseline-4 (b4) and baseline-disguise (disg) through the real `VersusRunner`, full scenario duration, seed 0, on every start in `tuning.json`, `tuning_ledge.json` and `validation_b.json` (V7 both seats; tuning starts in their own subject seat, the `-B` starts being the seat-swapped mirrors). Two opponents per start: the start's own stand-in (wait or decoy) and baseline-4. 94 conditions per controller, 282 runs. Measured armed frames (own observation), DRAW, THROW, DOWN (kneel), SWEEP, LUNGE counts, final hearts, outcome, input-trace hash and final-state hash. Repeated the weapon runs with `ARM_RANGE` set to 5 (N1). Investigated arena seed-independence directly. Re-ran the T44 and QA targeted tests.

## Paths
Created: `docs/final/evaluation/t44/{div.py,an.py,arena.py,rnd.py,rows.json}` (harness, analysis, the 282 raw rows) and this report. Nothing else touched.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Diverse, not dominant (#194) | Met, with a caveat (M1) | Section "Diversity" |
| 2 | Same observation and affordances, own seat only | Met | Section "Fairness" |
| 3 | Deterministic, replays | Met | Section "Determinism" |
| 4 | Fallback labelled | Met (inherited) | Section "Fallback" |
| 5 | Arena seed-independence investigated | Met | Section "Arena" |
| 6 | No heldout, H7, training | Met | not read, not run |

## Diversity (the central question)
Traces that differ from baseline-4 over the 94 conditions (trace hash = hash of the seat's input list; every trace difference is also a final-state difference):

| pair | vs stand-in (47) | vs baseline-4 (47) |
| --- | --- | --- |
| weapon vs baseline-4 | 10 | 10 |
| disguise vs baseline-4 | 13 | 7 |
| weapon vs disguise | 21 | 17 |

So baseline-weapon departs from baseline-4 in 20 of 94 conditions (21%); baseline-disguise, the already accepted T43 specialist, does so in 20 of 94 (21%). On this measure the two specialists are equally distinct from baseline-4, and weapon is distinct from disguise in 38 of 94 conditions. The differences are in different places: disguise diverges on B2 (8 of 12 tuning starts, 3 of 4 ledge) and F5, weapon on D1, F5 (all 4 ledge starts), B2-a/c and V7 (5 of 32). Many of the 94 are mirror pairs (a start and its `-B`); they behave identically for a symmetric controller, so the number of independent divergent situations is about 13 (D1-b, D1-c, B2-a, B2-c, F5-a, F5-c, F5La, F5Lb, V7-1, V7-4, V7-5, V7-6, V7-7), not 20.

Aggregate behaviour (sums over 47 conditions):

| opp | ctrl | armed frames | THROW | DOWN | SWEEP | LUNGE | hearts taken off rival |
| --- | --- | --- | --- | --- | --- | --- | --- |
| stand-in | b4 | 6350 | 0 | 1 | 13 | 114 | 97 |
| stand-in | disg | 6410 | 0 | 0 | 13 | 116 | 94 |
| stand-in | weap | 5888 | 10 | 9 | 286 | 99 | 92 |
| b4 | b4 | 59304 | 0 | 15 | 2027 | 42 | 26 |
| b4 | disg | 62727 | 0 | 17 | 2034 | 49 | 27 |
| b4 | weap | 47493 | 11 | 20 | 2248 | 42 | 28 |

Outcomes (won:A / won:B / time_up), vs stand-in: b4 23/15/9, disg 18/15/14, weap 21/15/11; vs baseline-4: b4 10/12/25, disg 9/12/26, weap 12/14/21. Combat outcomes are not dominated either way, which suits the brief.

What the diversity consists of:
- The ONLY thing that makes the weapon baseline diverge from baseline-4 on a dev start is a throw. All 20 divergent rows are exactly the 20 rows with THROW > 0 (10 rows each side of the opponent split). Retrieval (FOLLOW with `fetch`) never fires on a dev start unless the seat had just thrown; the "pick up a lost sword" behaviour is visible only on the synthetic start the Tech Lead built (no dev scenario file has a loose sword, as disclosed). Sweeping while disarmed is a consequence of a throw.
- Throws: 20 rows, 1 throw each except F5Lb vs baseline-4 (2). Baseline-4 and baseline-disguise throw 0 times in all 94.
- Armed time: weapon is armed for less time than baseline-4 (vs baseline-4: 47,493 vs 59,304 frames, -20%), the opposite of the "fights armed" label, because a thrown sword leaves the seat disarmed until retrieved and 5 of the 20 throw runs never retrieve it (M1). Per throw-run: armed 668 vs 1113 (B2-a), 40 vs 581 (D1-c).
- Pickups: 20 kneels in weapon vs 15 in baseline-4 against baseline-4; in the 20 throw runs 13 had at least one kneel per throw and 7 did not.
- ARM_RANGE: setting it to 5 (baseline-4's value) changes 0 of the 94 weapon traces. N1 is confirmed on all dev starts: sight is 4 columns, so a draw "from 8 cells" is indistinguishable from 5. The MACROS.md and module text still describe it as a difference.

Verdict on diversity: sufficient for a pool whose purpose is "a third distinct opponent", and equal to the accepted disguise baseline on the same measure. It is thin in kind: one behaviour (a throw, at 3 to 4 cells on an unblockable target) separates it from baseline-4, and in a full duel it fires in about one run in five. The pool member is distinct but not a rich "weapon specialist". N2 (3 of 16 V7 runs) is confirmed as a lower-bound view of the same fact (V7 here: 5 of 32 over both seats and both opponents).

## Findings
| id | sev | finding |
| --- | --- | --- |
| M1 | major (behaviour, not a gate failure) | After a throw the seat sometimes never gets its sword back and spends the match disarmed. Reproduced: 5 of 20 throw runs end with armed = 5 frames (the draw before the throw): `tuning F5-c` vs stand-in (43 sweeps, draw:time_up), `tuning_ledge F5La` vs stand-in (227 sweeps, time_up) and vs baseline-4 (72 sweeps, won:B for baseline-4), `validation_b V7-5` vs baseline-4 (time_up, baseline-4 armed 3,537 frames), `V7-7` seat B vs baseline-4 (506 sweeps, time_up). Trace on F5-c (`docs/final/evaluation/t44/stuck.py`): the thrown sword rests under the unarmed stand-in; the seat will not kneel with a standing figure in the way, sweeps, the rival is knocked down and pushed, stands up again over the sword, repeat for 400+ frames. This is the disclosed "sword under a standing rival" limitation (tech-lead report, Known limitations; QA N3) but it is more frequent than disclosed (a quarter of throw runs) and it makes `baseline-weapon` stop being a sword fighter exactly when it uses its signature move. Two more throw runs end in a loss at once (`D1-c` vs baseline-4, hearts 0 vs 2, armed 40 frames; mirror `D1-c-B`), where baseline-4 drew. The brief asks for diversity, not strength, so this does not fail the gate; it is a quality note the orchestrator should weigh. Fix, if wanted (Bug Fix, not me): fetch also when the figure over the sword is knocked-down or after N failed attempts, or throw only when the seat can see the landing cell is clear. |
| N1 | minor | `ARM_RANGE = 8` inert, confirmed on all 94 conditions. Documentation says it is a difference. |
| N2 | minor | Divergence is throw-only (above). |
| N5 | note | Throw rows 20; independent situations about 13. Anything quoted as "20 of 94" counts mirror starts twice. |
| N6 | note | 5 skips in QA's targeted run are missing optional packages (yaml, PIL, pygame) in this venv, not T44 tests; not re-itemised. The full-environment suite should run them. |

No leak found (below). No defect handoff: M1 is a behaviour limitation within the brief ("diversity, not dominance"), disclosed in kind, and the orchestrator decides whether it goes to Bug Fix.

## Fairness and hidden information
Leak findings: none found. Probed: (1) read `agents/weapon_baseline.py` in full: it imports `agents.baseline`, `agents.macros`, `agents.versus_baseline` and `pop.seats.WAIT` only; no engine, duel, repository or seed. (2) It reads `obs["tiles"]`, `me`, `figures` (kind, row, col, facing, posture, stance, armed, all in `FIGURE_KEYS`, `pop/versus.py:55`), `swords` and `legal`: all in the seat's own observation. The R-V08 block test uses the target's stance/facing/armed, which any seat sees. The `kind == "rival"` test uses the visible label exactly as baseline-4 does; it does not see through disguise. (3) QA's tests (junk keys `_seed`, `_other`, `_trap_owner`, `_game_state`, `_rooms` injected: identical inputs) and the Tech Lead's key-spy and import allowlist: re-run, pass. (4) It uses the same executor affordances and the same raw inputs a human has (DRAW, THROW, DOWN, SWEEP); legal list is respected (`"THROW" in ctx.legal`, `"DRAW" in ctx.legal`; QA fuzzed illegal legal lists). (5) `fetch` is a scripted-only executor parameter on the existing FOLLOW name, not reachable by the PPO policy or any seat interface; the macro vocabulary is byte-identical. I agree with QA ruling 1 and add one disclosure for Saad: scripted baselines now have a capability (fetch) that the PPO action space cannot express. The policy can still press DOWN over a sword through its own vocabulary only in the same ways it could before; the asymmetry is in the opponent, and is documented in MACROS.md. It is a fairness note for comparisons ("PPO vs weapon baseline"), not a leak.
Baseline fairness: same observation and macro affordances as baseline-4; no memory beyond baseline-4's own bookkeeping plus a throws-per-match counter (disclosed in the module). Not deliberately weak, but M1 shows a competence gap after its own throw.

## Determinism and replay
Same seed, same actions give the same trace: QA's determinism tests (both seats, reused controller) pass; the committed `evidence/T44/episodes.json` replays exactly (`test_committed_episodes_replay_exactly`, pass). My 282 runs were each a single execution; the 94-condition weapon rerun with `ARM_RANGE = 5` reproduced all 94 weapon traces exactly, which is a second independent execution of the same code path (0 differences). A replay is not counted as new evidence.

## Fallback labelling
The controller is a `MacroController(kind="scripted")`; an inference or controller error is handled by the runner and by `ModeRival` in `agents/modes.py` as a labelled `"source": "fallback"` with WAIT or no input, never hidden and never replaced by baseline-4 (module docstring, T22). T44 changes none of that path (`git diff 07a141e..d984ab2` touches `agents/modes.py` by 4 registration lines). No weapon-specific fallback test exists; I did not add one. In my 282 runs no run reported an abort or fallback (every outcome was `won:*` or `draw:time_up`). Not independently exercised: forced exception in `decide` for this controller (inherited behaviour, covered in T22 tests).

## Arena: why do arena duels give one hash across seeds?
Finding: a property of the engine, and expected. Reproduced and explained.
- `Duel.rng = random.Random(seed)` (`pop/versus.py:426`) is consumed in exactly one place, `Duel.drop_sword` (`pop/versus.py:992`: a dropped sword rests 1 or 2 cells away, R-V07). `drop_sword` is called only from `_contacts` at lines 1128 and 1141: a disarm by a stance change during an attacker's windup. The seed does not otherwise reach positions, guard scripts, timing or the snapshot.
- Instrumented `drop_sword`: 0 calls in every scripted run I tried. Arena, seeds 0-5, 3600 frames: b4/b4, weapon/b4, weapon/weapon, disguise/b4, wait/wait each give exactly 1 distinct final hash over the 6 seeds; also 0 calls and 1 hash for a pair of seeded random-input controllers (ctrl seeds 7, 8) on the arena, and for b4/b4 on F5-c and F5-a and weapon/b4 on V7-4 and V7-5 over 8 seeds. (Disguise/b4 shares baseline-4's hash in the arena (inferred, not verified: the disguise baseline departs from baseline-4 only in disguise situations, which the arena start lacks). weapon/b4 and weapon/weapon share one hash, different from b4/b4 and also won:A; I did not trace why (not investigated; the weapon baseline does differ from baseline-4 in the arena, with 0 drops, so the difference is not RNG-related).)
- Positive control: two seeded random controllers on the one-room start F5-c, 10 controller seeds x 4 engine seeds: controller seed 2 produced exactly 1 `drop_sword` call and 2 distinct hashes across the 4 engine seeds; the other 9 produced 0 calls and 1 hash. So the engine seed matters exactly when a sword is knocked away.
- Why scripted bots never trigger it: baseline-4 and the specialists do not change stance during an attacker's windup, so no disarm. A thrown sword (R-V08) lands deterministically.
- Does it limit evaluation? Yes, for scripted opponents and for any deterministic policy (greedy PPO is the same): a seed sweep against a scripted opponent is one trial replicated, not n trials. Reported counts "over seeds 0..N" for scripted-vs-scripted, or greedy-policy-vs-scripted, are pseudo-replication and their Wilson intervals are too narrow. Independent variation then comes only from (a) different starts, (b) seat swaps (not the same trial: the arena is asymmetric), (c) a sampling policy, and (d) a rival that actually disarms. The secret `seed_key` (#24) then changes nothing for scripted opponents. The H7 and any comparison design should count starts x seats as the unit, and say so. I did not change the engine (out of scope); whether to add variation (e.g. opponent-side randomised start offsets in an evaluation-owned scenario, or a stochastic baseline) is Saad's design call. Related consequence: because the R-V07 disarm path is never reached by any scripted opponent, the "retrieve a knocked-away sword" behaviour is exercised only by the weapon baseline's own throws and by the synthetic start.

## Tests run
```
PYTHONPATH=. uv run pytest -q tests/test_t44_baseline_weapon.py tests/test_t44_evidence.py tests/test_t44_qa.py
48 passed in 12.45s
```
Measurement scripts (not tests) in `docs/final/evaluation/t44/`: `div.py` (282 runs, about 100 s), `an.py`, `arena.py`, `rnd.py`. Full suite not run (#190). Browser and Pyodide load: QA's evidence (`browser-baseline-weapon.png`), not repeated.

## Known limitations
Seed 0 only (seed does not change scripted play, see above). Stand-in opponents are WAIT or decoy and mirror starts duplicate conditions. Not measured: win rate against the PPO policy, local inference latency (scripted, no inference), reward and training (none), held-out separation (not touched; `tools/rl/` not read or changed). No ML or training content in this task, so those Gate 2 items are n/a.

## Unresolved findings
M1 (decision for orchestrator), N1 (documentation overstates the draw range), N2.

## Requested next action
Orchestrator: Gate 3. Optionally route M1 to the Bug Fix Agent; if left, record that baseline-weapon is thrown-sword-fragile and not a continuous sword fighter, and correct the ARM_RANGE sentence in MACROS.md. Record in the evaluation design that scripted-opponent seeds are not independent trials.

## Student decision required
None. (Design call for Saad, not a student decision: whether evaluation needs an opponent source of real variation, given seed-independence.)

Leak findings: none found (own-observation only; junk-key injection and key-spy tests re-run, pass; `fetch` is a scripted-only parameter of FOLLOW, noted as a scripted/PPO affordance asymmetry).
Baseline fairness: same observation and macros as baseline-4; competent except M1 (disarmed after its own throw in 5 of 20 throw runs).
Reward and training method: n/a (scripted).
Checkpoint reproducibility: n/a.
Train / held-out separation: n/a; held-out set and `tools/rl/` untouched.
Evaluation validity and confounds: 94 dev conditions per controller, seed 0, mirror starts counted twice; scripted-vs-scripted seeds are not independent (engine RNG reached only by disarm, R-V07); stand-in opponents are passive.
Local inference performance: n/a (scripted, no inference; not measured).
Replay and fallback: replay exact (committed evidence, 94-run rerun); fallback path inherited and unchanged, no run in 282 aborted or fell back.
Training-run readiness: n/a for this task (no training).
