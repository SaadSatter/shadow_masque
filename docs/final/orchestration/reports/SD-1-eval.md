---
handoff_id: HO-SD-1-evaluation-specialist
task_id: SD-1
date: 2026-12-03 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: reports/SD-1-ml-agent.md@1105c8440200c4b8f3b7a8b97e650f0a22314f40 (ml/SD-1); reports/SD-1-qa.md@ac00797 (gate/SD-1-qa); docs/final/orchestration/tasks/SD-1-eval.md@1bb9215 (origin/main); backlog/ML_BACKLOG.md@ac00797
source_branch: gate/SD-1-eval
source_commit: ac00797
reviewed_commit: ac00797 (content of 1105c84 plus the QA report)
verdict: ACCEPT WITH NOTES
scope: Gate 2 interpretation review of the SD-1 stalemate diagnosis and ML_BACKLOG ML-SD1-1..9; relation of the Option 1 greedy-vs-sampled experiment to ML-SD1-1; backlog priority recommendation
next_action: orchestrator takes the priority order (section 6) and notes E1-E7 to Saad; no defect handoff to Bug Fix
student_decision_required: no (priority is a recommendation; Saad decides)
---

# SD-1: Evaluation Specialist report (Gate 2)

Status: done. Held-out data not touched. No training, no sampled inference, no H7, no paid call. Game time here: about 10 s (the control script). Labels as in the ML Agent's report: **observed**, **demonstrated**, **hypothesis**.

## 1. Verdict

ACCEPT WITH NOTES. The diagnosis is a sound, reproducible description of one checkpoint on development starts, and its labels are mostly right. Seven notes (E1 to E7) tighten wording, denominators and the backlog. No leak, no held-out contact, no production change. No Gate 2 defect for the Bug Fix Agent.

## 2. Spot checks (mine, observed)

| Check | Result |
| --- | --- |
| Checkpoint SHA-256 (read-only) | `a6fac3c8...89eb45`, equal to the report |
| Diff of the branch is docs-only | taken from QA (13 files under `docs/final/orchestration/`); `git status` clean here |
| `sd1_controls.py` rerun (about 10 s) | C2 (WAIT-only seat vs baseline-4): 6 of 6 draws, min distance 12 to 27. C1 (baseline-4 both seats): 5 wins in 123, 123, 183, 183, 381 frames; `V7-5` seat A draws with min distance 1. Equals the report |
| New: learner game equals the WAIT-only control | The state hash of the learner's draw on `T:p11l:A:b4` (`b46d4e03b95a9866`, report 4.1) is the same as the C2 WAIT-only hash for that start; same for `V:V7-5:A:b4` (`24c4424ffa87f1ee`) and `T:p11l:B:b4` (`81c4b772036cd711`). So on the three WAIT-lock draws the checkpoint's game is bit-identical to a seat that only waits. This is stronger than the report's "need a rival that does not come": it shows the learner is functionally the control there |
| My own count from `sd1_games.json` (248 rows) | scripted 208: 193 W, 14 D, 1 L. Baseline-4: 80 games, 73 W, 6 D, 1 L. The 6 draws sit on 4 starts (`p04`, `p11`, `V7-1`, `V7-5`); the 24 start groups are 16 training pairs plus 8 V7 starts |
| Code read | `agents/macros.py` `_attack` (l.599): sweeps when the seat is armed, target not in low stance and facing, no randomness, same for every seat that runs the macro executor, baseline included. `PolicyMacro.choose` (`agents/rl/policy.py`): a running macro is held for `MACRO_EVERY = 4` decisions, then the net is asked again |

## 3. Interpretation review (the brief's questions)

**"Greedy never searches" (4.1).** Observed and mechanically true: SEARCH is the argmax in 32 of 26,098 no-figure picks (0.12 %), recount by QA identical. Wording note E1: say "almost never selects SEARCH". The step from this to "so the draws occur" is correctly marked partial; the checkpoint also walks (BLEND, 29 % of no-figure picks), so "does not search" must not be read as "does not move". The draws that are BLEND loops (`p04f`, `V7-1`) move over 4 cells and are a different pattern from the WAIT lock. Label status: observed + demonstrated for the mechanism, hypothesis for "sampling resolves it" (labelled so). Correct.

**Baseline-4 co-cause (4.4).** The control is sound and now has a stronger form (section 2: identical hashes). Limits to state (E2): C2 uses a WAIT-only seat, which is the learner exactly only on the three WAIT-lock draws; for the BLEND-loop draws it is an analogy (a seat shuffling inside 4 cells), not a replica. The `V7-5` seat A second cause is a real open item: baseline-4 against baseline-4 comes within one cell and still times out. That is a combat-or-geometry stalemate that no one has examined, and it contradicts the report's "all 14 draws are never-sighted draws" being the whole story for that start (for the learner's own game it is never-sighted; for the scripted pair it is not). Mark it unverified, not "not examined" only.

**SWEEP clashes via the shared `_attack` rule (4.5).** The code reading is correct and symmetric. But the heading "combat stalemates" overstates: the pattern is observed in 78 of 193 wins, and the report itself says no combat-only draw occurred (0 of 14 draws, 0 of 38 self-play draws). So it describes long duels that end, not stalemates. The 20-SWEEP threshold is a convention. The cause of why two sweeps do not damage is unverified (stated). Note E3: relabel as "long mutual-sweep duels (all end decisively)"; benefit of ML-SD1-5 is low on this evidence. Also, baseline-4 is the opponent in most of these, so a macro change moves the reference (decisions in force).

**Self-play standoff left unverified (4.6).** Right call. The proxy (greedy checkpoint vs itself, 38 of 40 never-sighted draws) is expected from determinism and symmetry (two WAIT-lock seats), so it does not test the logged mechanism; the logged 76 % after-sight draws came from sampled play against lagged snapshots that were not saved. Do not let any later text say the greedy self-play result "explains" the 74 % draw share in TR-1A. It matters more than its backlog ranking suggests, because it is the failure most likely to recur in any approved retraining, and nothing can be replayed. That makes ML-SD1-6 cheap and urgent (section 6).

**Independent units and denominators.** (E4) The unit for the draws is about 4 starts, confirmed: 4 of 40 directional starts (32 training starts, taken as 16 pairs x first/last, plus 8 V7), or 4 of 24 pair groups. The "6 of 80" counts seat orders and the "14 of 14" counts the same 6 trajectories three times. "93 % of wins (166 of 179)" mixes three opponents that share trajectories, so it is not 179 independent samples either; it describes how wins arise (baseline walks, learner waits) and is not by itself a weakness. QA N1 is accepted: the loss is 1 in 208 scripted-opponent games and sits on one start (`V7-6`); the two "losses" in self-play are the same policy in two seats. All SD-1 numbers are on in-distribution training starts plus V7 (tuning split): they cannot carry any generalisation claim, and no intervals were computed (correct for a descriptive diagnosis).

**Other labels.** Disguise (4.8) and throwing/disarming (4.7) are correctly "no weakness demonstrated". The "never sighted" flag excludes a disguised rival by design; the 7 of 14 wins without a sighting and without a disguise, and the 260 in-range rows with no flag, stay unexplained and are listed as such.

## 4. ML_BACKLOG review (ML-SD1-1..9)

Columns: W demonstrated weakness, Ev evidence, I intervention, R retraining stated yes/no, B benefit and risks, V validation, T testable without H7 (development starts and E1 start-level reporting).

| id | W | Ev | I | R | B | V | T | Gate 2 comment |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | yes (partial cause) | yes | (a) to (d) | yes per option | yes | yes, no thresholds | yes | Complete. Power sits on 4 starts. See section 5 |
| 2 | yes | yes (fixed point; now hash-identical to WAIT-only) | yes | yes/no per option | yes | yes | yes | Complete. The entropy-floor option is a training method change (Saad) |
| 3 | yes (cause of blocked leg unverified) | yes | yes | no/yes | yes | yes | yes, with a caveat | Validation "no change to the 80 outcome hashes outside those starts" is unachievable if BLEND semantics change at all: every BLEND game moves. State instead which hashes may move. Diagnose why the leg is blocked first (read-only) |
| 4 | yes | yes | yes | no/yes | yes | yes | yes | Complete. Changing a published baseline breaks comparability; prefer disclosure plus an extra opponent over editing baseline-4 |
| 5 | weak (no draw results from it) | yes | yes | yes | yes | yes | yes | See relabel E3; low value |
| 6 | yes (logging gap) | yes | yes | no | yes | yes | yes (zero-update call) | Complete and the cheapest |
| 7 | no ("speculative") | one loss | none concrete | n/a | unknown | table only | yes | Not a demonstrated weakness: 1 loss in 208, one start. Fix wording (N1) and keep on a watch list |
| 8 | no | n/a | vocabulary change | n/a | unknown | n/a | n/a | No weakness; needs CQ-1. Watch list |
| 9 | no | n/a | none | n/a | unknown | n/a | n/a | No weakness; the "9 of 12" and "76 of 84" figures count seats and repeated trajectories (E4). Watch list |

Entries 1 to 6 carry all six fields the brief asks for; 7 to 9 do not and are honestly marked speculative (E6: they are watch-list notes, not backlog items, and should not compete in priority). Validation for 1 to 6 uses "not worse" with no threshold or minimum n; any acceptance test needs one set before the run (E5). All development-only checks are testable without H7. They cannot show generalisation, and under #192 H7 stays for one final frozen candidate.

## 5. Option 1 (greedy vs sampled, unchanged) and ML-SD1-1

- It tests only intervention (a), on baseline-4 only (#207), arms G, S1 (T = 1.0), S05 (T = 0.5), one frozen checkpoint. It cannot test (b) to (d), the self-play standoff, or the specialists.
- It is the cheapest decisive step: no retraining, and the readout is clean: draws on the four draw starts (plus never-sighted share) per arm. Most of its 1,584 games are won starts and add no information about draws; the power for the draw question sits in about 4 starts, so report per-start draw rates and use E1 start-level reporting, not the pooled game count.
- Predicted effect is uncertain, so a null or negative result would not refute the hypothesis (E7). Reasons: (i) the "one pick in five" figure is arithmetic on mean no-figure probabilities (0.18), not a per-state sampling rate; (ii) the net is asked every 4 decisions (24 frames), so a sampled SEARCH can be replaced by WAIT or BLEND before it reaches an exit, and SEARCH resets when a macro is re-begun; (iii) at T = 0.5 the same mean-probability arithmetic gives SEARCH roughly 9 % of no-figure picks (0.18^2 over the sum of squares of 0.41, 0.39, 0.18), about half of T = 1.0, so S05 may help less; (iv) sampling also adds noise in the in-view region, where the policy is near-deterministic (median top probability 0.9986), so wins should not change much, and any win-rate change there is a separate effect.
- Reading rule: if sampled arms leave the 4 draw starts and win the same rates, (a) is confirmed as the cheap fix and (b) to (c) can wait; if the draws persist, the baseline co-cause (ML-SD1-4) and the WAIT lock (ML-SD1-2) become the next targets, and a retrain is not justified by this evidence alone.
- Disclosure: the experiment's own F3 text still applies. Greedy stays the shipped default.

## 6. Recommended backlog priority for Saad

1. **ML-SD1-1 (a), through the approved Option 1 experiment.** No retraining, already authorised (execution package and the >10 min approval still pending), decides whether the heavier options are needed. Treat (b) to (d) as contingent on its result.
2. **ML-SD1-6 (logging, no training).** Cheap, no gameplay change, and the only way to diagnose the self-play standoff, which is the main risk to any later retraining. Do before any training approval, in parallel with 1.
3. **ML-SD1-4 (opponent blind spot), as disclosure first.** Report the 4 shared-failure starts as their own stratum in every comparison now; consider a roaming opponent in the mix only if a retrain is approved. Do not edit baseline-4 (comparability).
4. **ML-SD1-2 (WAIT lock)**, decided after Option 1. If sampling removes the lock at the three affected starts, no observation change is needed.
5. **ML-SD1-3 (BLEND)**: first a read-only diagnosis of why the leg is blocked on `T:p04f` and `V7-1`; no macro change until then (it moves every baseline).
6. **ML-SD1-5 (mutual sweeps)**: lowest; no draws come from it.
7. ML-SD1-7 to 9: watch list, no action.

## Findings and notes

- E1 [minor] Report 4.1 and backlog ML-SD1-1: replace "never searches" with "SEARCH is the argmax in 0.12 % of no-figure picks"; keep it distinct from "does not move".
- E2 [minor] 4.4 and ML-SD1-4: C2 is identical to the learner only on the three WAIT-lock draws (hash equal, section 2); for BLEND-loop draws it is an analogy. State that. `V7-5` seat A baseline-vs-baseline draw at distance 1 is an unexamined stalemate; list it as unverified.
- E3 [minor] 4.5 and ML-SD1-5: rename "combat stalemates" to "long mutual-sweep duels"; there is no combat time-up draw in the evidence.
- E4 [minor] Quote draw frequency as "4 of 40 starts (6 of 80 games)"; do not use 80, 14 or 179 as sample sizes. In ML-SD1-9 the "9 of 12" and "76 of 84" are game counts over shared trajectories.
- E5 [minor] Backlog validation lines have no thresholds or minimum n; add before any run is briefed. The ML-SD1-3 hash criterion is unachievable as written.
- E6 [minor] ML-SD1-7 to 9 lack the six fields and ML-SD1-7 still says "one loss in 248" (QA N1: 1 in 208); move to a watch list.
- E7 [minor] The "SEARCH at about one pick in five" arithmetic should carry its caveats (mean not per-state; macro held 4 decisions; temperature) wherever it is quoted, including in the Option 1 package.
- No blocker or major finding. QA N3 (ledger tests fail on a dirty tree) is a Tech Lead item and not affected by this review.

## Leak findings, validity and the Gate 2 checklist (scope: this task)

Leak findings: none found; not in scope beyond what I read. The diagnosis scripts wrap `Net` and `PolicyMacro` in analysis code; QA and I confirm 80 of 80 hashes equal TR-1A, so the wrappers do not alter play. I probed `PolicyMacro.choose` (reads `obs`, legal list, own status only).
Baseline fairness: baseline-4 uses the same macro executor and the same `_attack` rule as the policy; its SEARCH does not find a stationary rival (6 of 6 draws); disclose it as a limit of the reference, not of the learner alone. The checkpoint's wins are mostly the baseline walking into a waiting learner (93 % of sighted wins).
Reward and training method: not touched by SD-1 (diagnosis only, no reward change); the self-play draw share growth (7 % to 74 %) is in the run log and remains unexplained.
Checkpoint reproducibility: SHA verified; replays deterministic and reproduced by QA and by me (controls).
Train / held-out separation: all SD-1 data are training and V7 tuning starts; no held-out file read; no H7. Nothing here is out-of-distribution evidence.
Evaluation validity and confounds: single deterministic game per condition; effective n is starts; shared trajectories across opponents; two-seat symmetry; nearest-figure targeting.
Local inference performance: not measured in this task (n/a).
Replay and fallback: 0 policy errors and 0 fallbacks in 248 games (report; QA recount).
Training-run readiness: not asserted by this task. SD-1 supports a decision about which intervention to try, not a training approval; order in section 6.

## Tests run

```
uv run --frozen --extra play --extra train python docs/final/orchestration/reports/sd1/sd1_controls.py <scratch>/ctl.json
12 rows printed: C2 6 of 6 draw:time_up; C1 5 wins and V7-5 A draw
python3 <scratch>/spot.py docs/final/orchestration/reports/sd1/sd1_games.json
248 games; scripted 193 W / 14 D / 1 L; baseline-4 73 W / 6 D / 1 L; draws on 4 starts
```
I did not run the full test suite (docs-only review).

## Paths

`docs/final/orchestration/reports/SD-1-eval.md` (this report). No other file.

## Known limitations

Spot checks only; I did not rerun the 248-game replay (QA did, all 248 equal) nor re-derive `sd1_analyze.py` outputs (166 of 179, 260 rows). Option 1 effects are reasoning from probabilities, not results.

## Unresolved findings

Mechanism of the logged self-play after-sight stalemates; why `V7-5` baseline-vs-baseline times out at distance 1; why BLEND is blocked on `T:p04f`; why baseline-4 SEARCH stays in 2 rooms; why simultaneous sweeps do no damage.

## Requested next action

Orchestrator: carry section 6 and E1 to E7 to Saad; ask the ML Agent to apply E1 to E6 wording and threshold edits to the backlog (documentation only) and to add the two-seat hash identity to 4.4; keep Option 1 package pending Saad's runtime approval.

## Student decision required

None. Saad decides the priority and any (b) to (d) intervention.
