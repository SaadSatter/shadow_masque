---
handoff_id: HO-T28-eval-evaluation-specialist
task_id: T28-eval
date: 2026-11-30 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/T28-eval.md@1828c2c; reports/T28-qa.md@5215a8a; reports/T28-tech-lead.md@038789a; reports/T28-fix1-tech-lead.md@2bcbb05; reports/T28-fix2-tech-lead.md@d64336b; decisions #152-#159 (DECISIONS-2026-11-28.md@1828c2c)
source_branch: gate/T28-eval
source_commit: b956c6b72635ee9bf894f404c930646533087b13
reviewed_commit: 5215a8a (code d64336b + QA tests cb8d6a1)
verdict: ACCEPT WITH NOTES
---

# T28-eval: evaluation-specialist report (Gate 2)

Status: done. No production file, test, encoder, trainer or success criterion was changed. No training, no H6 run, no paid call. Only new files under `evaluation/t28/` (scripts and results) and this report were added.

## Work completed

- Read the three Tech Lead reports, the QA report and decisions #152-#159; branched `gate/T28-eval` from 5215a8a.
- Probed the knowledge boundary on the reviewed code (item 1), traced QA-1 (item 2), measured the guard-5 / seat-4 sight gap (item 3), ran seat-swapped scripted comparisons on the tuning starts on both the pre-scroll tree (43784bb) and 5215a8a (item 4), and re-ran the 21 skipped tests with the conftest bypassed to see why each is skipped (item 5).
- Full suite on a clean committed tree (b956c6b): result below.

## Paths

New: `evaluation/t28/` (`README.md`, `guard5.py`, `qa1.py`, `throw.py`, `replay.py`, `parity.py`, `pre_mirror.json`, `post_mirror.json`, `pre_base_rand.json`, `post_base_rand.json`), this report. The pre-scroll tree was a `git archive 43784bb` in the scratchpad, never committed. The scripts import only existing code.

## Acceptance criteria -> evidence

| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Hidden info and server boundary under #154/#157/#158; N1, N3, N4 | Yes, with notes | "Leak findings" below; QA's 18 probes pass in the suite and I added a sword-throw probe |
| 2 | QA-1 R-V23 two-jumpers: defect against R-V23 as restated? | No defect; map wording stale | "QA-1" below |
| 3 | Guard sight 5 vs seat sight 4, with numbers, no rule change | Reported | "Guard sight" below |
| 4 | Scripted baseline on the window, seat-swapped, multi-seed, vs pre-scroll | Yes | "Evaluation validity" below, `evaluation/t28/*.json` |
| 5 | The 21 skips correctly scoped | Partly: 19 of 21 correct, 2 over-scoped | "The 21 skips" below |

## Tests run

```
uv run --frozen --all-extras pytest -q -rfs -p no:cacheprovider      (HEAD b956c6b, git status clean, foreground to completion)
2423 passed, 31 skipped, 5 xfailed, 2 warnings in 344.58s (0:05:44)
```
Same counts as QA's run at cb8d6a1, so my added files change nothing in the suite. Skips by cause: 21 T28-line skips; 6 original Level 1 not fetched; 2 images not bundled; 1 `yaml` missing; 1 `PIL` missing. (An earlier run of mine was killed part-way because I added files mid-run; the number above is the clean rerun.) Other commands: `evaluation/t19_compare.py mirror|base_rand 10 vary` on both trees (32 s total), `evaluation/t28/*.py` (each a few seconds), and the 8 skipped test files run with `--noconftest` to see why they fail.

## Findings

Reproduced:

- [minor, new] E-1: `docs/final/MACROS.md` "What the baseline remembers" was not updated for T28. The baseline now keeps `seen_cells` (every world cell it has had in its window, with the decision last seen) and `rival_seen` (the other rival's last world cell, chased for up to 30 decisions: `agents/macros.py:57-83`, `PURSUE_FOR = 30`), and the "rooms visited" row is no longer the SEARCH memory. All of it is own observations (`view` and `figures`), so it is fair, but the disclosure table is the document Gate 2 asked for and it is now incomplete. Needs a Tech Lead doc edit; I did not edit it (outside my paths).
- [minor, new] E-2: the two numpy-vs-pure-Python parity tests (`test_rl_policy.py::test_pure_python_logits_equal_the_numpy_forward_pass_on_200_observations`, `test_gate_w3_qa_T07_rl.py::test_parity_holds_over_200_observations_collected_across_several_seeds`) are skipped as "shipped PPO result pinned", but they fail only on their sample-size assert (`n >= 200`, actual 186, because scrolling-line duels end sooner). The numerics hold: `evaluation/t28/parity.py` gives n=186, worst difference 4.86e-17 (limit 1e-9). Parity of the net is not a one-room property, so these two should be re-scoped (lower the minimum or add seeds) rather than skipped. Not blocking: PPO is not used on this line.
- [info, confirms QA] N1 refined, see "Leak findings": flying swords also follow the window rule (#158 extension), not only loose ones.

Unverified concerns: none beyond "Known limitations".

## Leak findings

Probed, with reproduction in `evaluation/t28/`:

1. Disguise identity (#157): I did not re-derive QA's 1500-pair sight probe and gap 1-8 byte-identity probe; both pass in the suite, and the mutation QA ran (4 to 5) makes them fail. I added one independent check (throw probe, below). Guard, rival and disguised rival are shown by the same predicate `Duel.sees_figure` (`pop/versus.py:488`) at 4 columns and 1 row; I found no distance at which a seat can tell a disguised rival from a guard that it could not tell before.
2. N1, loose and flying swords (#158): reproduced. `evaluation/t28/throw.py`: the other seat A, armed, 5 to 8 columns from B (unseen, `figures == []`), throws; B's observation lists a `flying: True` sword on the window for 3 to 5 frames moving toward B, then a loose sword. So a seat learns from beyond figure sight that someone armed threw a sword and which way it travelled. Guards never throw in this engine (`release_sword` is rival-only), so this tells B that the unseen thrower is the other rival, not a guard. It does not identify a figure B can see (a thrower within 4 columns is a figure and the throw breaks its disguise, R-V21), and the same data was visible to the whole room before. It is the consequence of #158 chosen by Saad, now also for flying swords: `obs["swords"]` carries `flying` (`pop/versus.py:1262-1266`), which the decision did not mention. Rate: minor, Saad's call whether flying swords should follow the figure rule instead. The thrower also gets nothing back (it cannot see B), so it is not asymmetric information, but the sword can hit a seat that never saw the thrower (gameplay, not a leak).
3. N3, `view` and `edges`: no new leak. `view` is the seat's own window position and `edges` its own scroll limits; a seat that walks to the right wall learns the world's right edge, as on screen. QA's probe shows no world-size or layout key in 300 ticks of both seats; `Match._state_message` and `WebGame.payload` carry no world, origin, rig or seed text (test passes). I did not run a live network client.
4. N4, hang tell (strict xfail GATE-T01-QA2): still present, but only when the observer is within 4 columns and 1 row; before T28 the whole room could see it. The xfail is kept and still xfails in the suite. Exposure shrank; the tell itself is unchanged.
5. Trap ownership and the other seat's observation: QA's probes (B's rig on each of 180 cells leaves A's observation and legal list byte-equal; RIG refused identically; B's observation independent of A beyond sight) pass in the suite. I did not repeat them.
6. FLEE (QA item 4, #159): agree with QA that FLEE reading only `obs["figures"]` is the correct boundary. See "Guard sight" for the play consequence.

## Guard sight 5 vs seat sight 4 (no rule change proposed)

R-V14 guard sight is 5 cells (`pop/guards.py:27`, same room and row, in front). Figure sight for a seat is 4 columns (R-V43). So only at exactly 5 cells in front does a guard see a seat that cannot see it. Measured with `evaluation/t28/guard5.py` (patches `Duel.guard_sees` to count, no behaviour change), scripted baseline vs baseline and baseline vs random, 32 tuning combos x 10 seeds (320 duels each):

| Condition | Frames a guard sees a rival | of which the rival could not see the guard | Duels with at least one such frame |
| --- | --- | --- | --- |
| baseline vs baseline | 29,360 | 680 (2.3 %) | 120 of 320 (37.5 %) |
| baseline vs random | 15,778 | 560 (3.5 %) | 85 of 320 (26.6 %) |

Every one of these frames is at the 5-cell edge; a guard that chases closes to 4 within a few frames, so the blind window is short. Not measured: hearts lost during such frames (the counter only sees guard sight, not damage). Interpretation: a minor, bounded advantage to guards, present for both seats equally, and larger than zero in about a third of duels; the baseline does not account for it (FLEE ends `clear` when the guard is not in `figures`). Saad may want to know; it is not a leak.

## QA-1 (R-V23 two jumpers)

Not a defect against R-V23 as restated. `evaluation/t28/qa1.py` instruments the settle search and shows `_nearest_free` is never called in this scenario. What happens: guards at room 2 cols 1-9 are within 4 columns and 1 row of A's take-off (A on room 1 col 9 sees room 2 col 0 to 3), so they are in figure sight and block the move (R-V39, as restated: "a body inside the mover's window stops a move"; R-V43: blocking uses `sees_figure`). A's jump runs only as far as the cell before the first visible guard and ends on (2,0,0) in 12 frames; B (room 3 col 0) is blocked at once by the guard at room 2 col 9 and stays. There is no settle, so there are no coincident settle cells; the old test's premise ("both would settle in col 3") can no longer be built with guards that either mover can see, and QA's xfail is the old assertion against a scenario that no longer reaches the rule. Two observations for the Tech Lead: (a) the R-V23 row in `docs/RULE_SOURCE_MAP.md` still says "the room it arrived in" and describes bodies "in another room"; R-V39 states it replaces "own room", but R-V23 itself is stale and the `_settle_arrivals` docstring says "the room it arrived in" too; (b) a settle now needs a body the mover cannot see (5 or more columns away) at the landing cell, which a jump of up to about 4 columns seldom reaches, so the "two settle cells coincide" rule is close to unreachable and effectively untested; a fresh scenario (a guard walking into the landing cell mid-flight, out of sight at take-off) would be needed to test it. Neither blocks Gate 2. Outcome asymmetry (A moves, B does not) reveals nothing either seat could not see.

## Baseline fairness

Same observation and macro affordances as the PPO seat (own `obs`, own legal list). The re-tuned baseline reads `view` (allowed by #154) and keeps memory of its own earlier observations (E-1: not yet in `MACROS.md`). It is not weakened: it beats a random controller 303 of 320 duels (94.7 %), see "Evaluation validity". The PPO rival keeps encoder history only; the memory asymmetry remains and must be named in any future comparison. Not examined: nearest-figure targeting beyond what the T28 reports describe; the baseline's single-seed competence tests (QA N7) are covered by the multi-seed runs below.

## Reward and training method

Not applicable to this task: no training, trainer and reward unchanged on this line (`git diff 43784bb..5215a8a` touches no `tools/rl/` or `agents/rl/`; I read the Tech Lead's and QA's scope lists, and the diff stat for docs shows only `RL_POLICY.md` +9 lines for the "not valid on this line" note). The shipped weights (ppo-run-1) were trained on the one-room arena; decision #156 marks them not valid here and #111 says no retraining.

## Checkpoint reproducibility

Not re-checked on this line: no weights were produced or changed. The non-skipped shipped-weights tests pass in the suite; I did not separately inspect which of them covers the SHA-256 load check.

## Train / held-out separation

Unchanged: nothing under `evaluation/heldout/` or `tools/rl/` was touched or read by me. I ran only tuning starts (`env.TUNING_STARTS`, 8 pairs x 4 seat/order combos). H6 was not run (#156).

## Evaluation validity and confounds

Seat-swapped scripted comparisons (`evaluation/t19_compare.py`, unchanged, run on both trees: pre-scroll 43784bb and 5215a8a), tuning starts only, 32 combos (8 start pairs x 2 seats x 2 start orders) x 10 engine seeds, fresh controllers per duel, no fallbacks, no aborts. No `seed_key` was used (the secret seed key (#24) belongs to the formal suite and these are exploratory tuning runs): numbers are not a strength claim.

| Condition | Tree | Duels | Wins / losses (first-named seat) | Mean frames | Aborted, fallbacks |
| --- | --- | --- | --- | --- | --- |
| baseline vs baseline (mirror) | pre-scroll | 320 | 160 / 160 (A 80-80, B 80-80) | 738.4 | 0, 0 |
| baseline vs baseline (mirror) | T28 | 320 | 160 / 160 (A 80-80, B 80-80) | 402.2 | 0, 0 |
| baseline vs random | pre-scroll | 320 | 299 / 21 (A 150-10, B 149-11) | 304.1 | 0, 0 |
| baseline vs random | T28 | 320 | 303 / 17 (A 153-7, B 150-10) | 285.9 | 0, 0 |

- Mirror: the outcome tracks the start pair only (the baseline is deterministic, so seeds do not change it: 14 distinct final states of 32 combos on both trees); the winner is split evenly by seat. Duels are about 46 % shorter on the scrolling line (738 to 402 frames), no draws, no time-ups. Not explained by any run of mine; probable cause is the baseline now heading for a remembered rival across the window.
- Baseline vs random: 94.7 % (Wilson 95 % [91.7 %, 96.6 %], n = 320) now against 93.4 % ([90.2 %, 95.6 %]) before. The intervals overlap, and the 320 duels are 32 combos x 10 seeds, not independent, so I read this as "no regression", not as an improvement. No seat bias (A 153/160, B 150/160).
- Replay and path fidelity: `evaluation/t28/replay.py`, scripted baseline on both seats at the default start, seeds 0 to 7, 3,600-frame cap: runner path and the game hook (`modes.step_ai_seat`) give the same final snapshot in 8 of 8 (every duel ends at frame 183, `won:A`). That is one start, a short duel and a deterministic baseline, so it is weak evidence (8 identical results of one scenario); I did not test other starts.
- Confounds: tuning starts only (8 pairs); the baseline is deterministic given the observation, so seeds add nothing in the mirror; the random opponent never disguises or strikes on purpose; 10 seeds of a deterministic controller are not 10 independent trials. The policy under evaluation (PPO) was not run, so nothing here says anything about the hypothesis (PPO vs baseline). The H6 and the formal `tools/eval/run_versus_suite.py` were not run; no pre-registered threshold was touched.

## The 21 skips (item 5)

Counted in the suite: 4 (`test_eval_T22_parity`) + 6 (`test_eval_T22fix2_boundary`) + 3 (`test_qa_T22fix1_probes`) + 2 (`test_t22fix1_modes`) = 15 pinned T22 traces, and 3 (`test_eval_t19`) + 1 (`test_rl_policy`) + 1 (`test_gate_w3_qa_T07_rl`) + 1 (`test_eval_T07run1_rerun`) = 6 shipped-PPO: 21. They are listed by exact test id in `tests/conftest.py` (not by pattern), skip with a reason naming #111/#156/#159, and no test function was deleted.

I re-ran those 8 files with `--noconftest` on 5215a8a. What each does:
- All 15 T22 tests fail on a real divergence (`assert {...} == {...}` between the runner's final snapshot and the game hook's, or input lists), not on a constant, and they involve the shipped PPO as the seat under test, which is not valid here (#156). So the skip is correctly scoped and not hiding a regression of the baseline path: my own `replay.py` runs the same runner-vs-hook comparison with the baseline and finds the paths identical in 8 of 8 (above). The cause named in the skip text (runner skips a seat with no legal input, the game path submits and is refused) I did not independently verify.
- `test_eval_t19` (3) fail on shipped-PPO results (win counts, an index error on an empty list): correctly scoped.
- `test_eval_T07run1_rerun` (1): fails on `wins` against the pinned ppo-run-1 summary: correctly scoped.
- `test_rl_policy` parity and `test_gate_w3_qa_T07_rl` parity (2): over-scoped (E-2). They fail only the `n >= 200` assertion; the numerics hold.
Scope of the skip: `conftest.py` is under `tests/`, so it applies wherever the tests run, not only to this line. If this branch is ever merged to a branch that keeps the one-room arena, those skips would hide real checks there; it should live on the experiment line only.

## Known limitations

- PPO is invalid on this line (#111, #156): no PPO number, no H6, no PPO-vs-baseline comparison, no inference latency (the stdlib policy was not run on scrolling observations; baseline cost is only inferable from the harness: 320 duels of about 400 frames in about 25 s including the simulation, wall clock, estimated).
- Mirror and random comparisons use one deterministic controller; they are plumbing and no-regression checks, not strength claims.
- The baseline-vs-random win rate is not a pre-registered metric.
- I did not run a live server/network client, a browser, or the formal `tools/eval` suite with a seed key.
- The R-V23 settle path and the guard-5 damage are not quantified further (see above).

## Unresolved findings

E-1 (MACROS.md memory table), E-2 (two parity tests over-scoped), flying swords on the window (N1 extension, Saad's call), the stale R-V23 row in the rule map, and QA-1 (strict xfail kept; its premise is unreachable now).

## Requested next action

Orchestrator: Gate 3 on `gate/T28-eval` (this report's commit follows b956c6b). Suggested routing, all for the Tech Lead and none blocking: update `docs/final/MACROS.md` memory table (E-1) and the R-V23 row/docstring; re-scope the two parity tests (E-2); decide with Saad whether flying swords follow #158 or #157, and whether the guard-5 / seat-4 gap needs a design response.
Student decision required: see below.

Leak findings: none that identify a figure; two notes: flying/loose swords are visible beyond figure sight (N1, shown to reveal that the unseen thrower is the other rival), hang tell kept only inside sight (N4). Probed items 1-6 above.
Baseline fairness: same observation and macros as the PPO seat; memory use disclosed in code but not yet in `MACROS.md` (E-1); beats random 94.7 % vs 93.4 % before (overlapping intervals).
Reward and training method: unchanged, not touched; no training run.
Checkpoint reproducibility: not re-checked, no weights changed; PPO invalid on this line.
Train / held-out separation: unchanged; only `TUNING_STARTS` run; H6 not read or run.
Evaluation validity and confounds: seat-swapped scripted runs on both trees, 320 duels each; no seed key, not strength claims; PPO not evaluated; see above.
Local inference performance: not measured (PPO not run on this line); baseline about 25 s per 320 duels (estimated, host not recorded, includes simulation).
Replay and fallback: runner path equals game hook for the baseline, 8 of 8 on one start (3,600-frame cap, all end at 183); fallbacks 0 and aborts 0 in all 1,280 duels I ran; the labelled WAIT fallback itself was not exercised here.
Training-run readiness: not ready. PPO retraining on the scrolling line needs Saad's go (#111); the observation changed (`view`, 10 x 3 window, 4-column sight), so the encoder and checkpoint would be new work, and the T22 parity traces need a new pin. Wall-time estimate: not made; the previous run was about 85 minutes on the one-room arena and this line has a larger observation, so it would be longer.

## Student decision required

None from me. For Saad (information, not for me to answer): whether flying swords should follow the 4-column figure rule or the window rule (#158); whether the guard's 5-cell sight against the seat's 4-cell sight needs a design response (guard sees a blind seat in about a third of duels, 2 to 4 % of guard-sight frames).
