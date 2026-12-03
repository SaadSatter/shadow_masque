---
handoff_id: HO-T43-eval
task_id: T43
date: 2026-12-03 (ET)
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/T43-tech-lead.md@da00e71, docs/final/orchestration/reports/T43-qa.md@91aaa92, docs/final/orchestration/reports/T43-qa-defects.md@91aaa92, docs/final/orchestration/reports/T43-c1-bug-fix.md@a518c71, docs/final/orchestration/reports/T43-c1-qa.md@ec1267c
source_branch: gate/T43-eval
source_commit: ec1267c
reviewed_commit: ec1267c
verdict: ACCEPT WITH NOTES
---

# T43: evaluation-specialist report (Gate 2)

Status: done. Verdict **ACCEPT WITH NOTES**, judged on diversity not dominance (#194). `baseline-disguise` is a real, distinct, fair and deterministic opponent, but its distinctness is narrow: it differs from baseline-4 on 8 of 31 dev starts and is identical on the other 23. Do not describe it as "stronger" or as a broadly different player.

## Work completed
Read the brief and the five consumed handoffs, the module (135 lines) and its tests. Re-ran the T43 and web-build tests at ec1267c. Ran two independent sweeps (scratch scripts, not committed): every tuning and validation-b start for both controllers (31 starts, 900 frames, seats swapped by the `-B` starts), and head-to-head runs of the specialist against baseline-4 on dev starts, seats swapped, plus six arena duels per seat. No held-out scenario (H6, H7), no `evaluation/heldout/**`, no training, no network, no full suite (#190).

## Paths
Report only. No source, tests or evidence changed. Scratch scripts: the session scratchpad (not committed).

## Gate 2 checks

### Environment and baseline fairness
Same `VersusRunner`, engine, observation, macros and executor as baseline-4. `git diff aa2c0dd ec1267c` shows no change under `pop/`, `agents/versus_baseline.py`, `agents/macros.py`, `agents/baseline.py`, `evaluation/`, `agents/rl/`, `tools/rl/`. It is labelled `scripted` (`make_disguise_baseline`). No memory or compute asymmetry beyond baseline-4's own (`tracker`, `rival_seen`, a `legs` counter). Competent, not weakened: it inherits baseline-4's uniform, strike and avoid rules and changes only the disguised branch and the lone-guard heart threshold (2 versus 3).

### Observation and action boundary, hidden information
Module imports only `agents.macros` and `agents.versus_baseline`. It reads `obs["me"]`, `figures`, `suspicion` and `legal`; the `kind == "rival"` label is the one the observation already gives a seat. Nothing reads a disguise identity, trap ownership, seed or other seat's data. QA's deep key spy (seats A and B, 120 decisions) and the Tech Lead's imports and published-keys tests support this; I re-ran them (below) and read the source: no finding. The threshold constants (CALM 35, FOLLOW_CALM 20) are the bot's own; the B2 line (50, #58) is not changed.

### Determinism and replay
Same seed twice gives the same input-trace and final-snapshot hashes (`test_same_seed_twice_is_identical...`, passes). `test_committed_episodes_replay_exactly` replays the committed `evidence/T43/episodes.json` to the same hashes. Replays are not new evidence. No `time`, global `random` or dict-order dependence found in the module.

### Fallback labelling
The specialist adds no fallback path of its own. Malformed or empty legal lists return an existing legal action or `WAIT` without crashing (QA test). Runner-level fallback is unchanged and labelled `source: "fallback"` (`pop/seats.py:132`, `pop/versus_runner.py:302`). Across my 12 arena runs and 31 start runs the specialist seat logged 0 fallbacks.

### Behaviour distinct from baseline-4 (measured, tuning and validation-b starts, 900 frames, vs the start's forced stand-in; "dis" is the share of frames disguised)
| start | baseline-4 | baseline-disguise |
| --- | --- | --- |
| B2-b (and B2-b-B) | dis 0.89, max suspicion 88, won | dis 0.90, max suspicion 24, won |
| B2-c (and B2-c-B) | dis 0.88, max 72, TAKE at 42, won | dis 0.89, max 0, TAKE at 90, won |
| F5-b | dis 0.00, lost (B won) | dis 0.71, TAKE at 78, won |
| F5-b-B | dis 0.00, lost | dis 0.71, TAKE at 78, won |
| V7-3 | dis 0.78, TAKE 132, won | dis 0.84, TAKE 132, **no result in 900 frames** |
| V7-8 | dis 0.58, max 16 | dis 0.58, max **42** (higher) |
| 23 other starts (all D1, B2-a, I3, F5-a/c, V7-1,2,4,5,6,7) | identical trace | identical trace |

Reading: the disguise-specialist style shows where suspicion is the contest (B2: peak suspicion cut from 72 and 88 to 0 and 24, always under the 50 line) and in one start where baseline-4 never takes the uniform (F5-b). It takes the uniform later than baseline-4 on B2-c (90 versus 42) and does not take it earlier anywhere; "early uniform" is not a measured distinction (the Tech Lead says as much). Combat profile: draws from disguise only against a labelled rival or a moving guard-looking suspect, never on a merely standing guard; baseline-4 does the latter.

Counter-findings, reported as they are: V7-3 (the specialist never finds the rival; baseline-4 strikes at 793 and wins, a regression the Tech Lead disclosed) and V7-8 (suspicion peaks higher than baseline-4, not lower, so "keeps suspicion low" is not universal).

### Seat-swapped results on dev starts, and head-to-head
Seat swap holds on every B2, D1, I3 and F5 start: outcomes and traces mirror. Head-to-head, specialist against baseline-4 (one run per start and seat, 1,200 frames, seeds fixed, no intervals because n is 1; this is a diversity probe, not a strength estimate):
- D1-b: no result, both seats. B2-b and B2-c: `draw:time_up`, both seats (neither seat reaches a strike; the specialist disguised 0.06 to 0.12 on seat A).
- F5-b: specialist seat A no result, seat B won. I3-b: specialist seat A lost, seat B won.
Six arena duels per seat (`arena_episode`, seeds 0 to 5): identical final snapshot hash in all twelve and seat A wins every time. The arena duel ignores the seed here and the specialist is indistinguishable from baseline-4 (share disguised 0, no uniform taken before the fight ends). So in the full arena duel it adds no diversity.

### Evidence in `evidence/T43/`
`episodes.json` (input lists and hashes for B2-b, D1-b, V7-3 and a synthetic strike start, both controllers) and `summary.txt` match my independent numbers for B2-b and V7-3. Honest caveats: two of the four committed episodes (D1-b, synthetic strike) are identical for both controllers, so they demonstrate replay, not distinctness; the V7-3 episode shows the regression above (the specialist ends disguised with no outcome). Tuning and validation-b only; I found no read of held-out data (grep: only comments saying so).

### Training, held-out separation, checkpoints, PPO checks
Not applicable: scripted opponent, no weights, no trainer, no latency-bound inference. Local decision cost is baseline-4's (scripted; not separately measured by me).

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Distinct behaviour vs baseline-4 (disguise, timing, combat) | yes, narrowly | 8 of 31 starts differ; B2 suspicion, F5-b uniform, no strike on standing guards |
| 2 | Fair: own observation only | yes | source read, imports test, QA deep key spy |
| 3 | Deterministic and replayable | yes | hash-equal repeats, committed episodes replay |
| 4 | Fallback labelled | yes | runner-level, unchanged; 0 specialist fallbacks |
| 5 | Dev starts only, no H6/H7 | yes | no heldout read |
| 6 | Seat-swapped results | yes | all `-B` starts mirror |
| 7 | Evidence committed | yes, with caveats | above |

## Tests run
```
uv run --frozen pytest -q tests/test_t43_baseline_disguise.py tests/test_t43_evidence.py tests/test_t43_qa.py tests/test_web_build.py -p no:cacheprovider
49 passed, 1 skipped in 68.44s (0:01:08)
```
The skip is PIL missing (pre-existing, per QA). Full suite not run (#190); QA's earlier full run at da00e71 was 2823 passed. Browser/Pyodide not exercised (QA could not either).

## Findings
- [minor] V7-3: specialist produces no result in 900 frames where baseline-4 wins; V7-8: higher peak suspicion (42 versus 16). The pool-diversity purpose (#194) tolerates this, but anyone quoting "better at keeping the disguise" must limit it to B2 and F5-b.
- [minor] Distinctness is narrow: 23 of 31 dev starts and all six-seed arena duels are identical to baseline-4. If the opponent pool needs a visibly different style in the full duel, a further change (not this task) is needed; I am not proposing success criteria.
- [minor] Evidence: two of four committed episodes are identical for both controllers; add a start where they differ (F5-b) if the episodes are meant to show distinctness.
- [minor] Head-to-head n is 1 per start and seat; no strength claim is made or supportable.
- [cosmetic] The Tech Lead's "takes a uniform early" claim is not supported (later on B2-c, equal elsewhere).
- Carried from QA: no real browser run of `?play=baseline-disguise`; `evaluation/controllers.py` has no entry (ML Agent M2 uses `make_disguise_baseline()`).

## Known limitations
Dev starts only (by instruction); no held-out run; n small; I did not tune against anything.

## Student decision required
None.
