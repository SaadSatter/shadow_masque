---
handoff_id: HO-TR-2-R-eval
task_id: TR-2-R
date: 2026-12-05 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/TR-2-R-qa.md@e2019b7 (ACCEPT WITH NOTES N1-N4); reports/TR-2-consolidated.md and reports/TR-2-R-ml-agent.md at ml/TR-2-R 4b7b441 (read at e2019b7, same files); tasks/TR-2-R-eval.md and DECISIONS-2026-11-28.md row 212 at origin/main 30156b8
source_branch: gate/TR-2-R-eval
source_commit: e2019b7
reviewed_commit: e2019b7 (content under review: 4b7b441)
verdict: ACCEPT WITH NOTES
scope: Gate 2 on the TR-2 result and consolidated report (#212)
next_action: Gate 3 (orchestrator); documents-only wording fix N1/N3 by the ML Agent; Saad decides any next training or the control run
student_decision_required: no
---

# TR-2-R: evaluation-specialist report (Gate 2)

Status: done

**Verdict: ACCEPT WITH NOTES.** The #212 overall verdict **PASS stands** under the frozen, pre-registered pooled-point-estimate criteria. It is a statement about six development-start criteria in one training run. **PASS does not authorise deployment, replacing the shipped policy, or running H7.** Those need Saad's separate approval. I ran nothing new: no training, no H7, no new games, no replays, no paid call. This is a document and method review of QA's recomputation and the ML Agent's consolidated report.

## Work completed
Read QA's report first (all six criteria and the #212 item-3 extras independently recomputed, 31 of 31 replays matched, artifact hashes equal). Read the consolidated report sections this brief names (0, 1, 3, 8, 10, 11, 12 to 15). Confirmed the diff d046f33..e2019b7 is documents and analysis scripts only (no `pop/`, `agents/`, `tools/`, `evaluation/`, test or threshold file). Read `agents/lurk_baseline.py` at 88e9978 for the hidden-information check.

## Paths
This file only. No tests or evaluation files added (the checks need external run folders that CI does not have).

## Acceptance criteria to evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | QA report read first | yes | `consumed:` |
| 2 | Judge whether PASS stands under frozen pooled criteria | yes, stands | section "PASS and N2" |
| 3 | How to report N2 without changing thresholds | yes | same section |
| 4 | Confounds and wording (N3) | yes | "Confounds", "Wording" |
| 5 | Remaining weaknesses | yes | "Remaining weaknesses" |
| 6 | Hidden information and H7 isolation | yes | "Leak findings", "Train / held-out separation" |
| 7 | Next action; PASS is not deployment or H7 | yes | "Requested next action" |
| 8 | No training, no H7, no new games | yes | nothing run |

## PASS and N2 (how to report it)
- The thresholds were approved in #212 and applied to **pooled point estimates**, with the rule "PASS: all six pass" and "do not modify thresholds after observing TR-2 results". QA independently recomputed all six (6 of 6 equal; the tool's six verdicts are all "pass"). I checked that the report's threshold table equals the pre-registered one and that no `evaluation/` file changed. So the verdict is **PASS**. I do not downgrade it, and it is not MARGINAL (V7-1 passes at 0 of 40, the only MARGINAL path in #212).
- **N2 is reported, not used to change the verdict.** Required wording wherever PASS is quoted: "PASS on the pre-registered pooled point estimates. Descriptive start-clustered intervals (starts resampled, 10,000 draws) are weaker: the TR-2 learner-initiated share of sighted baseline-4 games has a clustered lower bound of 36.3 % (QA 36.5 %), below the 38.5 % threshold, although the improvement over TR-1 stays positive (+9.3 to +28.2 points on the conditional share; +11.1 to +31.4 on all games); the sampled combat upper bounds are 0.144 to 0.148 hearts (limit 0.15) and 4.6 to 4.7 points (limit 5), just inside the limits." The 38.5 % threshold was written for the pooled estimate. The clustered bound is a different, non-pre-registered statistic and must not become a retroactive pass or fail. It does say that the D2 level (48.3 %) is not tightly pinned across starts (40 starts; 26 % of training games repeat a trace, so replicates are not independent).
- The greedy combat test (n 72) cannot discriminate. Combat is not shown to be better, and a larger sample could cross a limit.

## Confounds (open; none removable from this run)
1. **One seed** per arm: no seed-to-seed variance estimate.
2. **Mix changed together**: self-play 50 to 30 % and the lurker added at 20 %. The two cannot be separated.
3. **Budget not matched**: 3,018 vs 324 updates (9.3x); 2.08 M vs 0.34 M macro decisions (6.1x); 1.7 s vs 15.7 s per update (TR-1 had 13 stalled updates). "TR-2 beats TR-1" is confounded with about nine times more training. Only the optional control run (TR-1's mix at TR-2's update count) could separate mix from budget; #212 says not to execute it.
4. Replay logging on in TR-2, off in TR-1 (claimed to touch no RNG; TR-2's own replays reproduce).
5. Development starts only (32 training, 8 V7), seen by the analysis. This is no out-of-distribution evidence.
6. Criterion 1 and D2 use WAIT-only and baseline-4 sampled probes; the lurker block is diagnostic. TR-2 trained against the lurker, a passive opponent type TR-1 never saw, so the discovery gain is partly in-distribution by design. It says nothing yet about humans or novel opponents.

## Wording (N3, N1)
Accept section 0: "associated with the TR-2 opponent distribution in a single training run". Two sentences need a documents-only ML Agent edit, as QA suggested: section 10, "TR-2 nearly eliminated self-play stalemates that happen before the rivals meet (232 of 976 to 55 of 5,471)" should read "the pre-contact share of self-play time-ups was lower in TR-2 (24 % to 1 %)", naming the different denominators and budgets; section 12.1, "Cause in the replays", should read "Observed in the replays". No numbers change. N1: the ML report header should name the commit that holds the report and say the "3448 passed" line was run at 206b129 (diff since is documents only; I did not re-run the suite). I judge these cosmetic. They should be fixed before the report is quoted in the final write-up.

## Remaining weaknesses (all demonstrated in the report; none newly found by me)
1. **Post-contact self-play standoffs**: 5,416 of 14,476 self-play games time out after a sight (37.8 % overall, about 50 % late, 61 % in the last 18 updates). All 12 replayed late cases are adjacent standing duels (distance about 1.0 for the last 1,200 frames, half the decisions STRIKE, 0 or 2 heart changes). The overall self-play draw share is not lower than TR-1's (37.8 % vs 37.5 %); only the pre-sight part fell. Self-play is not in the shipped game, but this is a training-signal pathology and was not fixed.
2. **WAIT lock after discovery**: 6 of 19 WAIT-only draws (p08f, p10l, p15f, both seats) stand at distance 4 to 5 for 3,300+ frames after a sight. Greedy only. It matters for a human who stands still.
3. **p02f** is the one failing start: 2 to 9 non-wins of 40, all one 224-frame losing line taken in 9 of 40 seeds. It passed the allowance (at most 2 starts). A training-set gap is a hypothesis, not shown.
4. **Entropy 0.15 and 26 % duplicate traces**: counts overstate effective n; clustered intervals are the honest ones (hence N2).
5. **Losses did not fall as draws did**: sampled losses to baseline-4 38 to 35 of 1,600; V7-1 weapon 3 to 6; V7-5 1 to 3 (small n). Stalemates became wins, with a few more losses on specific starts.
6. Late or no discovery remains on some starts (6 WAIT-only starts with zero sightings, 4 unaided; lurker draws 10 greedy, 7 sampled).
7. Procedural: run folder 1.3 GB against the 500 MB budget (orchestrator's record).

## Leak findings
None found. Probes: the TR-2 code diff from the TR-1 run commit 03ead03 to 88e9978 is only `agents/lurk_baseline.py` (ML report s13). I read that file: `LurkBaseline` subclasses baseline-4 and replaces only the final no-information `SEARCH` with `WAIT`; it reads one seat's observation and legal list and does not import the engine or the duel. Encoder (`agents/rl/encoder.py`, 251 features), macro executor and the `RIG_TRAP` mask are unchanged (hash prefixes recorded); `RIG_TRAP` was chosen 0 times. The lurker is training and evaluation only, absent from `agents.modes`, the server and the web build. I did not re-run the leak tests (unchanged code, nothing new).

## Baseline fairness
baseline-4 is unedited, with the same observation and macro affordances as the policy. The lurker and WAIT-only seats are labelled diagnostic probes, not baselines or strength claims.

## Reward and training method
Reward, entropy schedule, observation contract, action vocabulary, macro executor and baseline-4 preserved as #212 required (shaping on; lr 5e-4, gamma 0.995, lambda 0.95, clip 0.2; seed 0, from scratch, two workers; stopped on `time_cap` at 5,107.9 s). The last weights are the candidate; `checkpoint_chosen_by_score` is false. Played mix equals the request (25.1 / 15.0 / 9.7 / 20.2 / 30.0 %); 26 empty-pool snapshot draws were played by baseline-4 and logged. The first-vs-last-window rise (0.146 to 0.987) is a floor, not performance, because the mix changes. Losses not falling is the open diagnostic.

## Checkpoint reproducibility
Weights SHA-256 `254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab`, run commit 88e9978. Eight artifacts and `report.json` were re-hashed by the ML Agent and by QA and equal the run record; 3,018 snapshot files. I did not re-hash. Same-seed regeneration was not run (two workers); reproducibility rests on replay of logged games (QA 31 of 31; ML Agent 27 and 45).

## Train / held-out separation
H7, H6 and held-out files were not read or run by the ML Agent or QA (both state it; the diff touches no such file), and I read none. The evaluation starts are development starts, so none of this is held-out evidence. The sealed `aa2c0dd` and H7 are untouched. PASS is not an H7 authorisation (#192: H7 runs once, for one final frozen candidate, on Saad's approval).

## Evaluation validity and confounds
Same tool, harness, conditions and seeds for both checkpoints (4,896 rows, 288 s; zero policy errors, fallbacks, aborts); C3 determinism 80 vs 80 for each. Wilson and start-clustered intervals are reported, and every block's W/D/L is shown, including TR-2's losses (V7-4 seat A greedy; p02f). Confounds as above. The comparison is evidence about this checkpoint pair on these starts, not about the training method.

## Local inference performance
Not measured in this gate. The network (251-64-64-9 tanh MLP) and encoder are unchanged from TR-1, so no new latency risk is expected; that is an estimate, not a measurement. No TR-2 latency figure is asserted.

## Replay and fallback
QA replayed 31 of 31 training games to their logged hashes (read-only, including late self-play); the ML Agent reports 27 of 27 and 45 of 45. I did not repeat them. Fallbacks plus policy errors over 4,896 comparison rows: 0; training run 0 / 0 / 0. Replays are not new evidence. The rival-vs-guard probe (s9.4, 320 games) was not independently repeated by QA or me.

## Training-run readiness
No run is requested. A next run is not ready: Saad must first choose among (a) the matched-budget control (excluded by #212; needs separate approval), (b) a methodology proposal for the post-contact standoff and the WAIT lock, or (c) stopping here. Wall time of any such run is estimated at about 85 minutes (from the 5,100 s cap).

## Findings
- [minor] N2 (QA), confirmed from the report: clustered D2 lower bound 36.3 % < 38.5 %; combat upper bounds within 0.006 hearts and 0.4 points of the limits. Reporting rule above; no verdict change.
- [minor] N3 wording in `reports/TR-2-consolidated.md` s10 and s12.1; N1 header in `reports/TR-2-R-ml-agent.md` lines 7-11. Documents-only fix.
- [minor] Mine: criterion 1 and D2 use probes TR-2 trained against (confound 6); state it wherever PASS is quoted.
- No leak, no threshold change, no held-out access and no unreported failed trial found. Not verified: items under Known limitations.

## Known limitations
I recomputed no numbers; I relied on QA's independent recomputation and the committed outputs. I did not run pytest, replays, the guard probe or the leak tests. QA's "Not checked" list stands (full suite at 4b7b441, s9.4 guard probe, the 27 and 45 replays, per-window learning-curve values).

## Unresolved findings
N1 and N3 (wording). Confounds 1 to 3 cannot be resolved without runs that are not authorised.

## Requested next action
Orchestrator, Gate 3: record PASS on the pre-registered criteria with the N2 wording and the confounds; ask the ML Agent for the documents-only N1/N3 edit; take the choice among a matched-budget control, a standoff/WAIT-lock methodology proposal, or no further training to Saad. **PASS does not authorise deployment, replacing the shipped policy, or running H7.** PR #46 stays unmerged.

## Student decision required
none.
