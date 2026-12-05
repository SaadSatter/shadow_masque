---
handoff_id: HO-TR-2-I-qa
task_id: TR-2-I
date: 2026-12-04 ET
from: qa
to: evaluation-specialist
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/TR-2-I-ml-agent.md@d046f33; docs/final/orchestration/tasks/TR-2-I-qa.md@origin/main 65ae165; tasks/TR-2-I.md@66748ca
source_branch: gate/TR-2-I-qa
source_commit: d046f33 plus the commit adding tests/test_TR2I_qa_independent.py and this report
reviewed_commit: d046f33aa1dbfe64241c2dd787b3868b049539f1 (code frozen at 88e9978)
verdict: ACCEPT WITH NOTES
scope: Gate 1 on the lurker, WAIT-only seat, criteria tool and proposal r2
next_action: Gate 2 (Evaluation Specialist); orchestrator to ask Saad about the four edited existing tests
student_decision_required: yes (approval of the four existing-test edits; proposal section 9 is Saad's already)
---

# TR-2-I: QA report (Gate 1)

Status: done. No training, no H7, no paid call, no production or existing-test edit.

## Work completed
Read the ML report and brief, diffed `8e35b97..d046f33`, read `agents/lurk_baseline.py`, `evaluation/tr2_eval.py`, proposal section 6 and the four test edits, ran the full suite, and re-ran three TR-1 control blocks with the tool (below). Added `tests/test_TR2I_qa_independent.py` (7 tests, all pass) that checks the committed control rows against the plan and the thresholds.

## Acceptance criteria -> evidence
| # | Check (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Lurker = baseline-4 with only the final SEARCH -> WAIT | Met | `agents/lurk_baseline.py`: subclass overriding only `choose`, converts a `("SEARCH", ...)` result to `"WAIT"`. `versus_baseline.py` has exactly one SEARCH site (line 195, the rule-7 fallback). The differential test in `test_TR2I_lurk.py` is non-vacuous (asserts SEARCH was seen). My test asserts only `choose` is overridden |
| 2 | `versus_baseline.py` untouched | Met | `git diff --stat 8e35b97 d046f33 -- agents/versus_baseline.py` empty |
| 3 | Baseline-4 hashes, default config, TR-1 mix draws unchanged | Met | golden tests in `test_TR2I_lurk.py` pass in the full suite; `tools/rl/train.py` change is one tuple entry, `env.py` +4 lines (new kind only). TR-1's mix never names the lurker |
| 4 | WAIT-only seat | Met | `make_wait_only()` returns WAIT only; the greedy-wait block reproduces (below) |
| 5 | `tr2_eval.py` matches proposal 6.1 and cannot read H7 | Met | rival-specific sight (`kind == "rival"` in the seat's own obs), tie/cross-room/undefined rules in `initiation_class` as written in 6.1; `refuse_h7_path` refuses heldout, H6/H7, ledger on `--weights` and `--out`; no `evaluation.manifest` import; the tool reads engine snapshots only as a trusted observer, nothing is fed back to the policy |
| 6 | Four edited existing tests minimal | Met, needs Saad | Each is a one-line assertion widened to include `baseline-lurk` (`test_M2_opponent_sampling.py` x2, `test_M2_qa_independent.py`, `test_M5_opponents.py`); no logic weakened. Per AGENTS.md, edits to existing tests need Saad's approval: flagged |
| 7 | Reproduce a TR-1 control sample (<=5 min) | Met | Checkpoint SHA verified `a6fac3c8...89eb45`. Re-ran greedy-b4 (80, 22 s), greedy-wait (80, 44 s), sampled-problem at 3 replicates (72, 95 s): 0 rows differ from the committed rows in result, frames, state hash, first sight, initiation class or hearts lost. 73/6/1 equals SD-1 |
| 8 | Thresholds internally consistent, labelled post-hoc, measure discovery/decisive/combat not SEARCH frequency | Met | See notes N1-N3. Constants in the tool equal the numbers in section 6; every one labelled a post-hoc proposal; no SEARCH-frequency criterion. Re-derived from control rows: 36 testable starts (28 + 8 V7), draw rates 0.925/0.625/0.225/0.075, exactly 3 headroom starts, 35 previously successful starts |
| 9 | Game counts and runtime arithmetic | Met with a minor error | 80+80+128+480+1440 = 2,208; lurker 240; 4,656 total; 1,056 measured of TR-1's 2,208; 1,152 remaining; D2 n = 160 + 1,440 = 1,600. Per-block seconds give about 607 s per checkpoint and 112 s lurker, 887 s remaining: correct. See N3 |
| 10 | Full suite | Met | below |

## Tests run
```
uv run --all-extras pytest -q        (clean tree at d046f33; ran in the foreground to completion)
3448 passed, 33 skipped, 7 xfailed, 21 warnings in 1014.81s (0:16:54)
uv run --all-extras pytest -q tests/test_TR2I_qa_independent.py
7 passed in 0.26s
```
The full run was collected before my new test file existed, so it does not include it. Skips and xfails are the existing ones; I did not investigate them. Two full runs overlapped for part of this session (one started in the background by mistake), so wall time is inflated.

## Findings
No blocker or major finding. Reproduced: none. Notes:
- [minor] N1 `proposals/TR-2-intervention.md` section 6.6: "whole matched protocol about 22 min" and the report's "about 22 min" do not match its own arithmetic. 558 s measured (includes TR-1's 112 s lurker blocks) + 887 s remaining = 1,445 s, about 24 min. The remaining 887 s (14.8 min) that Saad's approval is quoted on is correct. Reproduction: add the section's own figures.
- [minor] N2 The D1 and draw thresholds are demanding by construction. The draw pass requires all three headroom starts including V7-1, whose control rate (0.225, 9 of 40, all in seat B) sits just above the 0.20 cut: a different 20-seed replicate could drop it below the cut and make the criterion "not testable", or fail on a single start. The proposal says this. D1 expects 27 of 36 starts to improve from a control that sights the probe in 2 of 80 games; whether that is reachable is unknown. Both are stated honestly; Gate 2 should judge.
- [minor] N3 `report --control/--candidate` does not call `refuse_h7_path` on its read directories (only `--weights` and `--out` are checked). The tool only reads `*.jsonl` there and never opens held-out scenarios, so no H7 leakage path exists, but the refusal is incomplete.
- [note] The tool's determinism rests on two matching measurement runs plus my third reproduction (0 diffs on 232 games); there is no TR-XR-style replay gate. Gate 2 to decide whether that suffices (the ML report asks the same).
- [note] The ML report cites TR-1 sampled-collateral at 288 of 1,440 games; my test pins that count. Collateral-based thresholds (hearts, new-failure rate) use that subset.
- Unverified: the TR-1 figures for sampled-collateral, sampled-lurk, greedy-spec, greedy-lurk were not re-run (time cap); I checked their counts only.

## Known limitations
Not checked: the other 4 blocks of the control (above); the proposal's chance arithmetic only approximately (I computed 22% for 2 or more failures by chance and 6% for 3 or more against the proposal's 23% and 6%, consistent); no quiet-machine timing (the machine was loaded by my own concurrent runs); design merit of the thresholds, which is Gate 2 and Saad.

## Unresolved findings
N1 to N3 (all minor). The ML report's open items (QA F2 quiet machine, N1 #210 directive absent) are outside this check.

## Requested next action
Evaluation Specialist: Gate 2 on `ml/TR-2-I` d046f33, re-reading proposal sections 6 and 12 and this report. Orchestrator: put the four existing-test edits to Saad.

## Student decision required
Yes: approval of the four one-line edits to existing tests (listed in criterion 6). Proposal section 9 decisions remain Saad's.
