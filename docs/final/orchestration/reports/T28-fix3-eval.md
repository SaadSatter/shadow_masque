---
handoff_id: HO-T28-fix3-eval-evaluation-specialist
task_id: T28-fix3-eval
date: 2026-11-30 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/T28-fix3-eval.md@2c5dd3b; reports/T28-fix3-tech-lead.md@4013125; reports/T28-fix3-qa.md@235ee76; reports/T28-eval.md@19b3c6f; decisions #160-#162
source_branch: gate/T28-fix3-eval
source_commit: see the commit that adds this file (branch tip)
reviewed_commit: 235ee76 (code c142c75, tests d51337f)
verdict: ACCEPT WITH NOTES
---

# T28-fix3-eval: evaluation-specialist report (short Gate 2)

Status: done. No production code, test, encoder, trainer or criterion changed. No training, no H6, no paid call. Added only `evaluation/t28fix3/` and this report. I did not run the full suite (QA's run at d51337f stands: 1 failed (timing flake), 2450 passed, 29 skipped, 6 xfailed); I re-ran four relevant test files, below.

## Work completed
- Item 1: re-ran the sword probes on the reviewed tree and a new N1 comparison on this tree and on a `git archive 43784bb` tree (pre-T28).
- Item 2: re-ran the `evaluation/t28` harness on 235ee76 (tuning starts only, seat-swapped, 10 seeds, scripted only), once with the baseline's `SIGHT = 5` as shipped and once with both baseline `SIGHT` constants patched to 4 in memory (no file edited).
- Item 3: read the flaky test and re-ran it.

## Paths
New: `evaluation/t28fix3/` (`fix3_S5_mirror.json`, `fix3_S5_base_rand.json`, `fix3_S4_mirror.json`, `fix3_S4_base_rand.json`, `sight4_compare.py`, `n1_sword_tell.py`, `show.py`), this report.

## Acceptance criteria to evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | No figure-identifying leak after #160/#161; QA-N1 weighed, checked on 43784bb | Yes | Leak findings |
| 2 | Baseline `SIGHT = 5` vs guard sight 4, with numbers | Yes | Baseline fairness table |
| 3 | Timing flake noted | Yes | Findings |

## Tests run
```
uv run --frozen --all-extras pytest -q tests/test_t28_fix3.py tests/test_t28_fix3_qa.py tests/test_qa_T22_probes.py tests/test_guards.py
87 passed, 1 xfailed in 20.61s
```
The xfail is QA's strict N1 case. Scripted comparisons: `evaluation/t19_compare.py mirror|base_rand 10 vary` (32 combos x 10 seeds = 320 duels each), run 4 times (below). `evaluation/t28/guard5.py` and `throw.py` re-run on this tree.

## Findings

### Leak findings (item 1)
1. **#160 (flying swords).** `evaluation/t28/throw.py` on this tree: the other seat armed and 5 to 8 columns away throws; B's `figures` is empty throughout. B's list still shows a `flying: True` sword for a frame or two at gaps 6 to 8 (gap 5: one flying frame, then a landed sword). Reading the code and QA's probe (flying entries listed exactly when `sees_figure` holds; 4 gaps, both seats, every frame), the flying sword that appears is one that has travelled into B's 4 column window: it is the sword in flight inside B's figure sight, not the thrower. So the #158 weakness (B learning from beyond sight that someone threw, and which way) is closed for the flight; B now learns only about a sword that has already come near it. A sword that has landed stays on the window by #158 (Saad's choice). I confirm entries carry only `row, col, flying` (QA test), no owner and no height.
2. **#161 (guard sight 4).** Same predicate as figures, for both seats and for suspicion (QA test, A and B, 1 and 4 in sight, 5 and 6 not). I found no distance at which a seat can tell a disguised rival from a guard that it could not tell before. No figure-identifying leak.
3. **QA-N1, weighed.** `evaluation/t28fix3/n1_sword_tell.py`: B throws at a disguised A versus at a guard post at the same column, B's `swords` compared for 40 frames per gap 2 to 8.

| Tree | Gaps with a difference | Detail |
| --- | --- | --- |
| 235ee76 (this line) | 4 only | frame 2: flying at col 3 (disguised) vs landed at col 3 (guard); at frame 39 the sword rests at col 4 (disguised) vs col 3 (guard), 38 of 40 frames differ |
| 43784bb (pre-T28) | 4 and 5 | same pattern |

So the tell is **pre-existing** and T28 narrowed it (gap 5 no longer differs; I did not isolate why, only that it does not). It is not caused by #160/#161. It is a real distinguishing signal: a thrown sword resting one column further after hitting a disguised rival than after downing a guard, plus "in flight" for one frame. Exploitability: B must have thrown its own sword (losing it) at a figure exactly 4 columns away; and the hit itself is already visible to both seats (R-V16 knock-down vs rival hit, per QA). So it adds a little to what the outcome already shows, only after the throw has been spent. **Severity: minor. It does not block integration into `experiment/scroll`.** Suggest a ticket for the Tech Lead (make a thrown sword settle identically for a hit rival and a downed guard) and keep QA's strict xfail so a fix is noticed. I am not proposing the fix; it is a rule matter for Saad.
4. Not re-probed: N3/N4, trap ownership and server boundary (unchanged by this task, covered by QA's passing probes in the suite).

### Baseline fairness (item 2): `SIGHT = 5` vs engine guard sight 4
`agents/versus_baseline.py:31` and `agents/macros.py:43` still use 5, as the Tech Lead left them. The baseline uses it as its model of a guard's sight when it avoids and flees: it keeps clear of the 5th cell, which no guard can now use. It reads only its own observation either way; no hidden information is involved, so this is competence and not fairness. Numbers (tuning starts, seat-swapped, 10 seeds, 320 duels per row, `vary` seeds, no seed key, exploratory not a strength claim, no fallbacks, no aborts, no draws):

| Condition | Baseline SIGHT | Wins / losses (first-named seat) | By seat | Mean frames |
| --- | --- | --- | --- | --- |
| mirror, 19b3c6f (T28-eval) | 5, guard 5 | 160 / 160 | A 80-80, B 80-80 | 402.2 |
| mirror, 235ee76 | 5, guard 4 | 160 / 160 | A 80-80, B 80-80 | 387.6 |
| mirror, 235ee76 | 4, guard 4 (patched in memory) | 160 / 160 | A 80-80, B 80-80 | 481.5 |
| base vs random, 19b3c6f | 5, guard 5 | 303 / 17 (94.7 %) | A 153-7, B 150-10 | 285.9 |
| base vs random, 235ee76 | 5, guard 4 | 303 / 17 (94.7 %) | A 153-7, B 150-10 | 283.8 |
| base vs random, 235ee76 | 4, guard 4 (patched) | 310 / 10 (96.9 %) | A 155-5, B 155-5 | 301.1 |

Reading: with the shipped `SIGHT = 5` the sight change has no measurable effect on the baseline against random (identical 303 of 320; frames 285.9 to 283.8). The mirror stays split evenly by seat. Aligning the baseline to 4 moves base-vs-random from 303 to 310 wins (Wilson 95 % about [91.7, 96.6] to [94.3, 98.3] for 320 duels; the intervals overlap and the 320 duels are 32 combos x 10 seeds, not independent) and lengthens mirror duels by about 24 % (387.6 to 481.5 frames); the mirror winner still depends only on the start pair (14 distinct final states). I read it as a small possible gain against a random opponent, not a demonstrated one. The "blind window" (guard sees a rival that cannot see it): `guard5.py` now reports 0 of 30,200 and 0 of 15,179 guard-sight frames (mirror, base-vs-random); the 2.3 % and 3.5 % of 19b3c6f are retired, as the Tech Lead said. **Recommendation: leave the baseline at 5 for now.** It is not weakened, nothing regressed, and changing it is a baseline change that would alter every later comparison; if Saad wants the baseline to match the engine, change both constants together and re-run this harness (about 30 s). The disclosure in `MACROS.md` should say plainly that the baseline's own sight constant (5) is one cell above the engine's guard sight (4); the Tech Lead's MACROS edit says FLEE text is sight 4, which does not match the constant in code. A one-line fix to the doc or the constant, no gate needed beyond Gate 3.

### Timing flake (item 3, QA-N2)
`tests/test_qa_T22_probes.py::test_server_ai_seat_gets_only_seat_b_and_a_slow_policy_is_a_logged_fallback_never_sent[ai]` measures wall-clock `advance()` against a bound of half the injected 0.30 s delay (0.15 s); it failed at 0.160 s once under full-suite load and passes alone. It passed in my run of the file (87 passed with the other three files). Unrelated to #160/#161. It is a test-hygiene item (wall-clock bound in a loaded suite); not an engine or AI defect. Raising the bound toward the delay (for example 0.25 s, still below the 0.30 s injected delay) would keep the property tested; I did not edit the test.

## Reward and training method
Not touched; no training run.

## Checkpoint reproducibility
Not applicable: no weights changed; PPO is invalid on this line (#111, #156).

## Train / held-out separation
Unchanged. Only `TUNING_STARTS` run. H6 not read or run.

## Evaluation validity and confounds
Tuning starts only (8 pairs); the baseline is deterministic given the observation, so seeds add nothing in the mirror and 320 duels are not 320 independent trials; the random opponent never disguises on purpose; baseline vs random is not a pre-registered metric. PPO was not run, so none of this says anything about the hypothesis. The patched-SIGHT run changes only two in-memory constants through `sight4_compare.py`.

## Local inference performance
Not measured (PPO not run). Baseline wall time was 12 to 19 s per 320 duels in these runs (this host, not otherwise recorded; includes the simulation).

## Replay fidelity and fallback
Not re-run. Not affected by a change to an observation filter and a sight constant; the runner/hook parity check of T28-eval (8 of 8) was not repeated here.

## Known limitations
N1 cause not fixed or explained further; why gap 5 stopped differing was not isolated. Seat-swap and determinism beyond the harness above were not probed. No live server or browser.

## Unresolved findings
- N1 (pre-existing sword-resting tell; minor; narrowed by T28).
- Baseline `SIGHT = 5` vs MACROS.md text that says sight 4 (doc or constant to align; Saad's choice).
- QA-N2 timing bound.
- `docs/final/VERSUS_SPEC.md` R-V14 still says 5 (the Tech Lead's open question; the rule map is the live record).

## Requested next action
Orchestrator: Gate 3. Nothing here blocks integration into `experiment/scroll`.

Leak findings: none that identify a figure; N1 sword resting cell is a pre-existing minor tell, narrowed (gaps 4 and 5 before, 4 only now).
Baseline fairness: same observation and macros; `SIGHT = 5` is conservative by one cell, no measured effect on scripted results (303 of 320 vs random before and after).
Reward and training method: untouched.
Checkpoint reproducibility: not applicable.
Train / held-out separation: unchanged; H6 not run.
Evaluation validity and confounds: as above.
Local inference performance: not measured.

## Student decision required
none
