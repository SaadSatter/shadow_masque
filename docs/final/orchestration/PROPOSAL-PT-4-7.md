# Consolidated implementation proposal: PT-4, PT-5, PT-6, PT-7 (v2, orchestrator, 2026-12-09)

**Status: not approved.** Supersedes v1 (same file, commit history). Decisions in force: #247–#262. Sources (all on their branches): PT-4-qa 5e40037, PT-5-qa 6938f37, PT-6-qa 0294fd1, PT-RR, PT-456-ML 89056f8, PT-456-eval dc649e4, PT-7-TL b5eb8e2, PT-7-RR, PT-7-ML 6be53c1, PT-7-eval b658edf, PT-6R-RR, PT-6R-ML 2fa2ab4, PT-6R-eval faa4840. All impact numbers are scratch approximations on engine 4568dbf (pre-fix), development starts only, and must not be cited as results.

## 1. Rules

| Task | Rule | Decisions | Rows |
|---|---|---|---|
| PT-5 | A run, step or flip crossed by a gate that bars after planning stops at the last open cell, no damage. Every intermediate frame checked. Climb and push paths checked by the same test. | #249 | R-V22, R-C28 note; new R-V row |
| PT-6 | Duel only: any rival grounded on a spike cell dies (`died:spikes`), whatever the route (step, walk, run, land, fall, climb, push, recoil, standing when they spring), sprung or not. Airborne passage survives. Guards immune and spring spikes. Single-player R-C13 unchanged (frozen midterm). | #249, #258, #259 | R-C13 note, R-C15 note, R-D19, R-V01, R-V30; new R-V rows ×3 |
| PT-6b | Scripted baselines and the LLM player's instructions stop treating careful step as spike-safe. Correction only, no opponent optimisation; historical baselines and results preserved. | #262 | — |
| PT-4 | A thrown sword continues into linked rooms; flight stays filtered by `sees_figure` and the view. | #249 | R-V08 |
| PT-7a | Knocked-down body (rival or guard) takes no sword damage: lunges and thrown swords do nothing, including no push. No re-knockdown while down. | #248, #250, #259 | R-V12 |
| PT-7b | One 25% roll (`rng.randrange(4)==0`) per applied knockdown, kick or sweep, on a rival with a drawn sword; guaranteed kick disarm removed; order cancel → roll → drop_sword → counter. | #251 | R-V10, R-V11, new R-V49 |
| PT-7c | Guards: N hearts (see §4), standing sword combat (1 heart, push away from attacker, 12-frame invulnerability), same knockdown protection, non-disarmable; rig and loose-floor falls still down them; immune to spikes; may leave post when pushed and walk back if reachable (no teleport, no invisible barrier); turn and engage after being hit from behind. Hearts never in any observation or trace (`Guard.snapshot` is `vars(self)` — exclude). | #251, #254 | R-V16, R-V08, R-V30 |
| PT-7d | A downed rival cannot disarm by a queued stance change. | #254 | R-V07 |
| PT-7e | Protection window documented as 9 contact frames; counter unchanged. | #254 | R-V10/R-V11 |
| Docs | Guard spike immunity documented as an intentional, observable disguise clue (GDD, PT-9 panel). Struck disguised rival revealed (existing). | #262 | R-V18/R-V25 notes |

## 2. Order and routing
1. **PT-5** (Bug Fix, from PT-5-qa defects) — independent.
2. **PT-6 + PT-6b** (Tech Lead) — engine rule, baselines, `agents/model_player.py` prompt, arena route tests.
3. **PT-4** (Tech Lead) — with three cross-room hidden-information tests.
4. **PT-7** (Tech Lead) — one task, after §4.
5. **PT-9 sync** (Tech Lead) — panel rule text to the final rules.
Each: failing tests first, rule rows, QA, Gate 2, full suite, Gate 3, PR unmerged until Saad.
6. **Re-measurement** (#262) on one integrated commit after all are accepted: TR-2, TR-1, baselines; development starts only; historical and revised-rule results in separate, labelled files.

## 3. Existing tests that must change (approval requested)
- `tests/test_swordplay.py::test_knocked_down_cannot_act_and_a_lunge_always_hits` (PT-7a)
- `tests/test_swordplay.py::test_dive_kick_disarms_and_knocks_down_without_a_heart` (PT-7b)
- Guard one-hit tests in `tests/test_guards.py`, `tests/test_disguise.py`, `tests/test_t24_kneel_takes_uniform.py` (PT-7c; exact list by the Tech Lead before editing)
- Seeded tests around kicks and sweeps, and baseline win-rate tests (`test_gate_t05_*`, `test_t44_baseline_weapon`, `test_t44c1_qa`, `test_versus_baseline`) — exact list first; changes only where the new rules change the expectation
- Duel tests that walk or step a rival onto spikes (PT-6; exact list first). **Not** `tests/test_rules.py` (frozen midterm, single-player).
- QA's own strict xfails for PT-4/5/6 (QA edits)
Rule: the Tech Lead lists each test and why before editing; any test not on the list needs a new approval.

## 4. Guard health recommendation
Evidence (PT-7-ML/eval): win rates do not separate 3 and 2 hearts. Both cut uniform acquisition well below today's one-hit guard (baseline-4: 22 → 6 at 3 hearts, 8 at 2; disguise baseline 24 → 6 / 10). 2 hearts gives shorter guard fights (TR-2 frames targeted 190 → 147) and slightly fewer hearts lost to guards.
**Orchestrator recommendation: 2 hearts**, because the disguise route is a core mechanic and 3 hearts makes it markedly rarer with no measured balance gain. The Evaluation Specialist recommended no number; this is my recommendation, not a measured result. Your decision.

## 5. ML and evaluation impact
- TR-2 relied on striking downed rivals (69% of hearts dealt). PT-7 alone: 532/10/10 → ~331/43/178 (3 hearts).
- Revised spikes with corrected baselines: TR-2 hardest block 461W/19L → 304W/176L; 134 of 176 losses at p11l/A, p11l/B, V7-5/B (investigation running, #262).
- PT-5: TR-2 exploited gate crossing at V7-1/B (60/60). PT-4: weapon baseline only.
- TR-2's development evidence predates R-V22a and PT-4..7. No TR-2-V claim on the new engine. TR-1 found and verified.
- References to recompute: baseline-4 symmetry, determinism replay, strongest baseline, draw/stalemate references. Recorded traces with kicks/sweeps on drawn rivals will not replay (extends #232).
- No retraining (#262). H7: candidate commit must descend from all fixes; disclosure 7 extended; not executed.

## 6. Remaining risks
1. TR-2 may be a markedly weaker rival on the final engine; the re-measurement will show by how much. Retraining is outside the current authorisation.
2. Interactions between PT-6 and PT-7 (pushes onto spikes after the no-push rule) are unmeasured together.
3. Stuck guard: a pushed guard that cannot return to post (16 TR-2 games) — repeated pauses are a weak visible tell; behaviour still unspecified (decision below).
4. New behavioural disguise clue: a figure standing on spikes is a real guard (accepted, #262).
5. Route traversal checked statically under all gate states and frame-by-frame for flips; dive-kick landings and climbs onto spikes not yet probed.
6. Draw-criterion gap in TR-2-V (no loss penalty on problem starts) — unresolved reading.
7. `agents/model_player.py` instructions must be fixed before any `--live` smoke.

## 7. Decisions requested
1. Approve the proposal and order (§1–§2).
2. Approve the existing-test changes under the §3 rule.
3. Guard hearts: 2 (recommended) or 3.
4. Keep the 25% roll.
5. Stuck guard: e.g. stays where it is and patrols from there, or keeps trying to walk back.
6. How the draw-criterion gap affects reading TR-2-V (can wait for the re-measurement).
