---
handoff_id: HO-TR-2-V-evaluation-specialist
task_id: TR-2-V
date: 2026-12-05 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/TR-2-V-eval.md@c114547; docs/final/orchestration/reports/TR-2-V-qa.md@ba691a4 (gate/TR-2-V-qa); docs/final/orchestration/reports/TR-2-V-ml-agent.md@330bc43; docs/final/orchestration/proposals/H7-freeze-TR-2.md@330bc43
source_branch: gate/TR-2-V-eval
source_commit: ba691a4 (base; the commit holding this file is the head of gate/TR-2-V-eval, recorded by the receiver)
reviewed_commit: 330bc4331fba80ad500c237f338726dae556f4ec
verdict: ACCEPT WITH NOTES
---

# TR-2-V: evaluation-specialist report (Gate 2)

Status: done. Targeted tests only. No file under `evaluation/heldout/**`, no H6 or H7 data was opened (the path string `evaluation/heldout/H7.frozen_commit` appears only as a constant); `run_h7` was never run; no game played; no training; no paid call; no production code, encoder, trainer or criterion edited.

## Work completed
1. Re-derived criterion 2 (D2) from the raw `TR2-cmp` rows with my own script (not the ML Agent's) and checked the Wilson and start-clustered bounds.
2. Checked the claim wording against #213 and the "significant weakness" reading (ML report 2.5) against INT-P 6.3.
3. Wrote `tests/test_eval_tr2v_h7_plan.py` (11 tests): `h7_decision.decide` arithmetic and boundaries under the symmetry reference, and `run_h7.check_frozen` against a throwaway git repository with a real C..F list.
4. Read the H7 freeze plan (`proposals/H7-freeze-TR-2.md`) against `tools/eval/run_h7.py`, `evaluation/h7_decision.py`, `evaluation/suite.py` and `tests/test_e1_i_docs.py`.

## Paths
- `tests/test_eval_tr2v_h7_plan.py` (new)
- this report

## Acceptance criteria to evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Criterion 2, D2 share and Wilson / clustered bounds | yes, with a qualifier | section 1 |
| 2 | Claim wording limited to #213 | yes | section 2 |
| 3 | Significant-weakness reading | yes (stated as interpretation) | section 3 |
| 4 | H7 freeze plan: `decide` arithmetic, E1 scope, clean worktree, authorisation elements | yes, with notes | section 4 |
| 5 | Never open heldout / H6 / H7; never run run_h7 | yes | not opened, not run |

### 1. Criterion 2 (D2), independently re-derived
Raw rows `sm-xp-runs/TR2-cmp/{tr1,tr2}`, blocks `sampled-collateral` plus `sampled-problem` with opponent b4, sighted games only:
- TR-2: 764 of 1,582 learner-initiated = 48.3%, Wilson 45.8 to 50.8%. TR-1: 427 of 1,442 = 29.6%, Wilson 27.3 to 32.0%. Equal to the ML report and to `cmp_an.out.txt`. The pooled test (threshold 38.5%, Wilson lower above TR-1's upper 32.0%) passes as stated.
- Start-clustered (my own bootstrap, 5,000 draws, starts resampled, share weighted by sighted games): TR-2 95% 37.0 to 60.2%; TR-1 20.8 to 38.9%. The ML report gives 36.3% (QA 36.5%); mine is within bootstrap noise. All three lower bounds are **below the 38.5% threshold**, and the clustered TR-1 upper bound (38.9%) is above the clustered TR-2 lower bound (37.0%): at start level the two intervals overlap. The ML report states that the difference interval stays positive (+9.3 to +28.2); I did not re-derive the paired difference.
- Per start: 22 of 40 TR-2 starts and 17 of 39 TR-1 starts have a share of at least 38.5%.
- The denominator is sighted games, and sighting itself changed (TR-1 1,442 of 1,600, TR-2 1,582 of 1,600), so a conditional share compares different subsets. The all-games share is in the ML report (+11.1 to +31.4).

Reading: criterion 2 passes as pre-registered (pooled point estimate, pooled Wilson). It is the weakest of the six; under the start unit the lower bound misses the threshold. ML 1.3 already discloses this; keep the qualifier wherever PASS is quoted.

### 2. Claim wording
ML 1.4 quotes #213 exactly ("substantially improved candidate in this single-seed experiment") and adds no causal, human-play, held-out or general claim. 1.3 carries the nine-times-training confound, one seed, the changed self-play share and lurker, replay logging in TR-2 only, and development-start use of V7. Good. Two additions for wherever PASS is quoted: (a) the criterion 2 qualifier above; (b) "TR-2 was never played against TR-1" (ML section 2; keep it). Nothing may say "better than TR-1 because of the opponent distribution".

### 3. "Significant weakness" (ML 2.5)
The reading is labelled as interpretation: the thresholds are INT-P 6.3 proposals not accepted by Saad; technical failure is not met in the logs; stalemate or non-engagement and experience are defined on human players and cannot be evaluated because no human has played TR-2. I agree with the reading and its limit: "no significant weakness by proposed thresholds" is not evidence that there is none. Facts Saad should see with it (none new): WAIT lock after a sighting on 6 of 80 WAIT-only conditions; self-play draw share 37.8% (61% in the last 18 updates, n 77); tr-LL4 draws about 63.5% in self-play, cause not investigated; sampled baseline-4 losses 38 to 35 while draws fell 98 to 2; V7-5 A draws became losses (wins unchanged) and V7-1 B weapon losses 0 to 3. Stalemate risk against a human is unmeasured. I amend no threshold.

### 4. H7 freeze plan
- **`decide` arithmetic** (tested on synthetic rows). Score share is (wins + half draws) / 16. FAIL at score 4.0 or lower (Wilson upper 0.495), not at 4.5 (0.526). ACCEPT needs score 7.5 or more (Wilson lower 0.255; 7.0 gives 0.231), at least 4 wins, and wins minus losses at least the reference's. Under the symmetry reference that is 0 (tested with a mirrored reference), so the rule reads "at least 0", as the plan says. Cases: 4W 8D 4L ACCEPT; 3W 10D 3L, 16 draws, 4W 6D 6L and 4W 7D 5L INCONCLUSIVE; any policy error or aborted game FAIL even with 15 wins; a reference over different games raises `ProtocolError`.
- **What ACCEPT means.** Parity with baseline-4's mirror and about half the points; 4 wins, 8 draws and 4 losses ACCEPTs. The sealed sentence ("not collapsing", never "beats") is the right limit; effective n is 8 to 16. Saad should read ACCEPT as parity, not strength.
- **The symmetry reference is zero only if the two reference games are one game.** `run_h7.run_h7` plays the reference for seat A as trial n=0 and for seat B as trial n=1 of the same SvS configuration with the same `seed` (0). From reading `suite.run_trial` (the runner gets `t.seed`, not `n`) and the deterministic baseline, they are the same game, so wins minus losses is 0 by construction. I did not play it. Request: before F, one check on a **development** start that the two SvS rows are mirrored. This is the one arithmetic assumption not proven by a test here.
- **E1 amendment scope.** Necessary and narrow. `tests/test_e1_i_docs.py` lines 59 to 66 select every path whose basename starts with `H7`, `PROTOCOL.md`, and paths ending `ledger.jsonl`, and assert the HEAD blob equals the seal blob. At F the pointer (basename `H7.frozen_commit`) differs from the seal, so the unamended test fails. The test file is not in `allowed_after_seal`, so it cannot ride in F; it must be in C (tested: a C..F change to it is refused). **Not addressed in the plan:** the same selector matches `ledger.jsonl` and `h7_ledger.jsonl`; the run appends to the ledger, so the test fails again after the run unless ledgers are exempt. The script does not call pytest, so the run is unaffected, but the amendment text should say how ledgers are treated after the one run.
- **`check_frozen` against a real C..F list** (throwaway repo): F changing only the pointer passes and returns C; a C..HEAD change to `tests/test_e1_i_docs.py`, `tools/eval/run_h7.py` or a `docs/` file is refused naming the path (E1, E6); a short or non-ancestor pointer is refused. Not run on the real repository, since C and F do not exist.
- **Clean worktree, seed key, one command, one claim.** Consistent with the script: claim written to the ledger before game 1 (a crash consumes it), second claim refused without a strict token, unclean tree refused, other opponents refused. Untracked files under `evaluation/` or `tools/eval/` are dirty, so the key lives outside the checkout. `H7.second_claim_authorisation.json` is an untracked repository-root file and must be confirmed absent.
- **Authorisation elements (14).** Complete against INT-P 7.2, E1, E2, E6, E8 and decisions #182, #185, #190, #192, #202, #203. To add, none blocking: (a) paste the exact `git diff --name-only C F` output; (b) say how the `ground` versus `ledge` stratum report is used (it never decides); (c) record how the E1 ledger exemption question is resolved; (d) name the default opponent `versus-baseline`.
- **Not checked:** that C and F do not exist (no network), the weights at C, the sealed file's hash (manifest not opened), runtime (the plan's 0.071 s per game is measured on development starts, not on H7).

## Tests run
```
uv run --frozen --all-extras pytest -q tests/test_eval_tr2v_h7_plan.py tests/test_tr2v_freeze_facts.py
14 passed in 2.49s
```
11 mine, 3 the ML Agent's, no skips. The D2 raw-row recomputation was an ad hoc script over `sm-xp-runs/TR2-cmp` (output in section 1, not committed). Full suite not run (instruction).

## Findings
- [minor] `tests/test_e1_i_docs.py:59-66` (existing test, not edited): the amendment as drafted (skip exactly `H7.frozen_commit`) leaves the post-run ledger change failing the same assertion. Expected: the amendment also states how ledger blobs are treated after the one run. Route: Tech Lead drafting the amendment; needs Saad's approval (existing-test edit).
- [note] SvS trial 0 and trial 1 being the same game is read from code, not played. One development-start check requested before F.
- [note] D2 clustered lower bound (37.0%, ML 36.3%) is below 38.5% and TR-1 and TR-2 start-level intervals overlap; PASS rests on pooled bounds. Already disclosed.
- [note] "No significant weakness" is an interpretation under unaccepted thresholds and no human data.

Leak findings: none found. Probed: this task changed no encoder, observation, action, mask or baseline code; the ML Agent's `tools/rl/analysis/tr2v_figures.py` takes stored rows and imports no engine and no `evaluation/heldout`; I opened no held-out file.
Baseline fairness: unchanged by this task. Baseline-4 is the only H7 opponent (`controllers.H7_OPPONENT`); others are refused.
Reward and training method: no training here. Last weights are the candidate (`checkpoint_chosen_by_score` false per the run record, cited, not re-verified).
Checkpoint reproducibility: weights SHA-256 `254690a8...6ebab` confirmed by QA (62 of 62 hashes); one seed, not reproduced by retraining.
Train / held-out separation: not changed; held-out untouched; H7 reachable only through `run_h7` after the freeze steps.
Evaluation validity and confounds: probes partly trained against; 9.3 times TR-1's updates; one seed; development starts only; D2 clustered bounds below threshold. An H7 ACCEPT would mean parity on 8 starts, effective n 8 to 16.
Local inference performance: not measured here (no run). Estimate cited from the ML report: 0.071 s mean and 0.42 s maximum per whole game on development starts; decision latency not measured.
Replay and fallback: no new replay or fallback run by me; the 45 of 45, 27 of 27 and 31 of 31 replays and the 0 errors, 0 fallbacks, 0 aborts are cited, not re-run.
Training-run readiness: no training requested, none recommended by me. H7: not ready to run today because C and F do not exist; the plan is ready for Saad's review with the notes above.

## Known limitations
Evidence is local only (outside git); no network; no engine run; paired D2 difference not re-derived; SvS equivalence by code reading.

## Unresolved findings
The minor ledger finding; the SvS dry-check request.

## Requested next action
Orchestrator: Gate 3. Take to Saad the E1 amendment (with the ledger question), the SvS dry-check request, and the 14 authorisation elements plus items (a) to (d). H7 stays unrun until C and F exist and Saad writes the authorisation.

## Student decision required
none (the authorisation and the E1 amendment approval are Saad's).
