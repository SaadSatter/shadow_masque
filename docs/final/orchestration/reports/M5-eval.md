---
handoff_id: HO-M5-eval
task_id: M5
date: 2026-12-03
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: reports/M5-ml-agent.md@d8fd778; reports/M5-qa.md@282859b (branch gate/M5-qa); reports/T43-eval.md@07a141e; reports/T44-c1-eval.md@f04df58; proposals/E1-revised.md@f05a7ab; tasks/M5-eval.md (origin/main b57d8f0)
source_branch: gate/M5-eval
source_commit: 282859b
reviewed_commit: 282859b (code identical to d8fd778 plus QA's tests)
verdict: ACCEPT WITH NOTES
scope: M5 opponent distribution (baseline-disguise / baseline-weapon in training mixes), no-snapshot rule, zero-update measurements
next_action: orchestrator Gate 3; Saad to rule on the distribution and the no-snapshot rule (recommendations below, nothing ruled)
student_decision_required: yes (mix weights; substitute versus renormalise-and-log)
---

# M5: evaluation-specialist report (Gate 2)

Status: done. No training, no optimiser step, no H7, no held-out read, no paid call, no full suite. Scratch output only in the session scratchpad; only this report is committed.

## Work completed
Read the two consumed M5 reports, the T43 and T44-c1 evaluation reports and E1-revised, then read `tools/rl/m5_measure.py`, `train._plan` and `env.make_opponent`. Re-ran the whole `m5_measure` (not a spot-check; 3 minutes, update-0 network, zero updates) and compared every figure with the ml-agent's. Computed the per-update variance of the mix analytically. Ran the M5 and leak tests.

## Paths
`docs/final/orchestration/reports/M5-eval.md` only. Scratch: `measure.json`, `out.txt` in the session scratchpad (not committed).

## Acceptance criteria -> evidence
| # | Item in the brief | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Divergence method and numbers | reproduced; method sound; bounded evidence | Full re-run gives identical figures: disguise 256 games, state differs 46.09 %, outcome 7.81 %, input diverges 46.88 % (n 120, median decision 42.5, range 8-170); weapon state 21.09 %, outcome 3.91 %, input 21.09 % (n 54, median 40, range 12-348). Groups (ground-ground / ground-ledge / ledge-ledge, state): disguise 57.8 / 31.3 / 37.5, weapon 18.8 / 28.1 / 18.8. Learner W/D/L vs baseline-4 26/0/230, vs disguise 30/0/226, vs weapon 26/2/228. Macro shares as reported (BLEND 2.4 vs 0.6 %, FOLLOW 2.7 vs 1.7 %). Paired design (same seed and learner stream) isolates the opponent |
| 2 | Useful diversity beyond V7's limited divergence | yes on training starts, with a stated limit | See "Diversity" |
| 3 | Effective per-update frequencies, about 18 % without a weapon opponent | confirmed (18.5 %) | 0.9^16 = 0.1853; no disguise 7.4 %; neither specialist 1.0 % (0.75^16); snapshot never absent |
| 4 | No-snapshot rule vs logged renormalisation | recommendation below | Re-run: 47 of 1,600 episodes substituted over 100 updates; played 28.0 / 14.5 / 8.7 / 48.8 %, drawn 25.1 / 14.5 / 8.7 / 51.8 % (equal to ml-agent and QA) |
| 5 | Per-opponent attribution | present, thin per update | `diag.stochastic_train.by_opponent` has cells for both specialists (tests pass); greedy eval stays vs baseline-4 |
| 6 | Observation / action boundaries | unchanged | `git diff 0fef4a5..d8fd778` touches no `agents/rl`, no `pop` (QA); `specialist_opponent` returns `{"kind": ...}` only; `make_opponent` builds a fresh controller per episode; specialists use observed fields only (T43/T44 evaluated the same code); N_FEATURES 251 asserted by QA tests |
| 7 | Throughput | reproduced | s/episode baseline-4 0.0888, disguise 0.0893, weapon 0.0933, snapshot 0.1218 (8 episodes); frames 794.6 / 773.8 / 829.6. Expected cost per episode with a pool: 0.25*0.0888 + 0.15*0.0893 + 0.10*0.0933 + 0.50*0.1218 = 0.1058 s, against 0.1053 s for the sealed 50/50. No cost. Measured, update-0 learner, one process, this machine |
| 8 | Recommended distribution | below | |
| 9 | M4-FA G2 `paired_table` | noted, not wired | below |

## Diversity: do the specialists add anything beyond V7's limited divergence
- V7 evidence (E1-P, M-C): 0 of 16 V7 duel starts differ for disguise; 4 of 16 by hash and 1 of 16 by outcome for weapon. On training starts the picture differs: against a PPO-like learner on all 64 training combos the specialists change the final state in 46 % (disguise) and 21 % (weapon) of paired games, and the outcome in 7.8 % and 3.9 %. So on training starts the specialists are not inert; the V7 figure is a property of V7's starts and scripted subjects, not of training (E1-P itself says so).
- Divergence is mostly early: the first different opponent input is at a median of about decision 40 for both, so the specialists change the opening, not only rare late events.
- Limits. (a) The learner is the update-0 network; it loses 88 % of games in about 800 frames, so rates are a lower bound for situations a trained learner reaches and may differ in kind (a learner that disguises or arms itself creates the events the specialists react to). (b) State difference is not training signal: only 4 to 8 percent of paired games change outcome. (c) Weapon divergence is throw-only (T44-c1); disguise divergence is B2/F5-type events plus more BLEND (T43). (d) Seeds do not vary scripted play (T44), so each specialist is one deterministic opponent per start and seat; diversity is across starts, not within one.
- Expected volume over the 100-update completion floor (computed estimate): weapon about 160 +/- 12 episodes, about 34 differing in state from baseline-4 and about 6 in outcome; disguise about 240 +/- 14, about 113 differing in state and about 19 in outcome. Roughly 140 of 1,600 episodes (about 9 %) are play baseline-4 would not produce. A small but non-zero signal.
- Verdict on usefulness: justified as diversity of experience (#194), not as strength. No outcome benefit is claimed and none can be measured without a trained policy.

## Effective frequencies and the 18 %
Per update, 16 episodes (computed, binomial, pool present): baseline-4 4.0 +/- 1.73, disguise 2.4 +/- 1.43, weapon 1.6 +/- 1.20, snapshot 8.0 +/- 2.0. No weapon opponent in 18.5 % of updates, none in three consecutive updates 0.6 %, neither specialist in 1.0 %. The 25 / 15 / 10 / 50 split is a long-run share (ml-agent's 9,600-episode test is within 2 points), not a per-update guarantee. Consequence for reporting: any per-update by-opponent number for the weapon seat rests on 0 to 5 episodes; use windows of at least 10 updates (about 16 weapon episodes) before reading a specialist cell.

## No-snapshot rule: substitute versus renormalise-and-log (recommendation, not a ruling)
Facts: updates 1-5 (80 episodes, 5 % of the 100-update floor) have no snapshot. Substitution plays a drawn snapshot as baseline-4, giving 75 / 15 / 10 (baseline-4 / disguise / weapon), the sealed no-snapshot opponent, with the approved specialist shares unchanged. Renormalise-and-log would give 50 / 30 / 20 for the same five updates. QA confirmed the old non-default code silently renormalised for three or more kinds, which #203 forbids, and that no approved run used a non-default mix.
Recommendation: substitution. It keeps the approved weights true at every update, matches the sealed behaviour (a missing opponent is baseline-4), is visible in the log (`opponent_sampled`, `opponent_substituted`, `snapshot_pool_size`, `config.opponent_rule`), and the two options differ for only 80 episodes. Renormalising would double the specialist exposure exactly when the learner is weakest and the games least informative. Condition: report the substituted count with any training summary, so "baseline-4 25 %" is not read as the played share (played baseline-4 was 28.0 % over the first 100 updates). The kind draw does not depend on pool state, so runs with and without a pool agree draw-for-draw only until the first real snapshot game (QA N1); deliberate and harmless.

## Recommended distribution
Keep 25 / 15 / 10 / 50 with the substitution rule. Evidence:
1. It keeps the approved 50 % self-play / 50 % scripted split (#183); only the scripted half is divided.
2. The divergence ordering matches the weight ordering: disguise changes state 2.2 times as often as weapon (46 vs 21 %) and outcome 2 times (7.8 vs 3.9 %), close to the 15:10 ratio.
3. No measured throughput cost (0.1058 vs 0.1053 s per episode).
4. The data cannot justify moving weight either way. Raising weapon (for example 25 / 12.5 / 12.5 / 50) adds exposure to the narrower, throw-only behaviour, which T44-c1 left with a known D1-c loss pattern; taking weight from disguise loses the broader diversity; taking weight from baseline-4 reduces the only opponent used by the per-update greedy eval and H7, which is already about 4 of 16 episodes per update once a pool exists.
5. Cost to name: with 25 % baseline-4, about 9 % non-baseline-4 scripted play and 50 % snapshots of a weak early learner, training signal against baseline-4 is lower than in the sealed 50/50 run. That is the price of diversity, and it is why the greedy eval against baseline-4 must stay the progress metric. It is not a reason to change the weights.
Revisit only with a trained checkpoint: re-run `m5_measure.divergence` (zero updates, evaluation only) on the first exported policy. If state divergence against it is below about 10 %, the specialists are not paying for their share and the weights are Saad's call; that would be measured evidence, unlike today's. The 10 % threshold is my suggestion, not a criterion.

## Per-opponent attribution and the M4-FA `paired_table` hook
Attribution exists in the training diagnostics but each specialist cell is 0 to 5 episodes per update. The M4-FA G2 `paired_table` hook is not wired (confirmed by QA's grep; M5 does not touch it). It depends on a design choice M5 fixes: combos are set by episode index (`_combo(i)`, 64 combos) while the opponent kind is drawn independently. A (combo, opponent) table from training samples is therefore sparse: weapon gives about 2.5 episodes per combo per 100 updates, and only about a fifth diverge from baseline-4. A paired specialist-versus-baseline-4 comparison on the same combo needs a dedicated evaluation pass (zero-update or per checkpoint, fixed stream), not a by-product of sampled training. Suggested for whoever takes the hook: build the paired table from that pass and keep sampled cells for exposure counts. Not a defect in M5.

## Tests run
```
uv run --all-extras pytest -q tests/test_M5_opponents.py tests/test_M5_qa_independent.py tests/test_t28_leaks.py tests/test_leakage.py
40 passed in 1.17s
PYTHONPATH=. uv run --all-extras python -m tools.rl.m5_measure --out <scratchpad>/measure.json
completed (about 3 minutes; figures above; no ppo.update)
```
QA's wider targeted set (153 passed) and the full suite were not repeated; the brief says targeted only.

## Findings
No blocker, major or minor defect. Notes:
- N1 The divergence evidence is update-0 only; every "useful diversity" statement is bounded by that. Re-measure on the first trained checkpoint.
- N2 Per-update specialist numbers are too small to read; aggregate over at least 10 updates.
- N3 `measure.json` is not committed; the command regenerates it and reproduced the figures exactly (deterministic).
- N4 Four existing tests were edited by the ml-agent; QA checked each as minimal. I did not re-review them further.
- N5 `paired_table` still open (above).

## Known limitations
No trained policy, no outcome claim, seed 0 only; scripted play is deterministic so streams vary only the learner. Not checked by me: web build, CI, full suite, stdlib inference latency (no change to `agents/rl`).

Leak findings: none found. Probed: diff scope (no `agents/rl`, no `pop`, from QA's diff check), specialist opponent spec (kind only), per-episode controller construction, source scan of `tools/rl/*.py` for held-out references (none beyond a comment), leak tests (pass).
Baseline fairness: unchanged. Specialists use the same observation and macros as baseline-4 (T43, T44-c1 accepted). They are training and screening opponents only, never H7 (E1-D3).
Reward and training method: unchanged by M5 (rewards and hyperparameters untouched); the mix only changes the opponent draw.
Checkpoint reproducibility: not affected; no weights written. The default plan is draw-for-draw identical to the sealed code (QA test, 60 updates x 3 seeds).
Train / held-out separation: no held-out read; `tools/rl` does not reference it.
Evaluation validity and confounds: update-0 learner; single seed; deterministic scripted opponents; fixed combos with independent kind draw; played and drawn shares differ under substitution and must be reported together.
Local inference performance: not changed by M5 and not re-measured. Training throughput measured: scripted 0.089 to 0.093 s per episode, snapshot 0.122 s (this machine, update-0 learner).
Replay and fallback: not touched.
Training-run readiness: ready for Saad's approval of the mix and the rule (command `--opponent-mix baseline=25,baseline-disguise=15,baseline-weapon=10,snapshot=50`, not run). Wall time: no measured throughput change from the sealed run.

## Unresolved findings
None blocking. `paired_table` (M4-FA G2) open.

## Requested next action
Orchestrator: Gate 3, then put to Saad (1) the weights, recommendation 25 / 15 / 10 / 50 unchanged; (2) the no-snapshot rule, recommendation substitution with the substituted count reported. Whoever wires `paired_table`: use a dedicated paired pass.

## Student decision required
Saad decides the opponent weights and whether a missing snapshot is substituted or renormalised. This report recommends and does not rule.
