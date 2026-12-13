---
handoff_id: HO-TR-2-I-ml-agent
task_id: TR-2-I
date: 2026-12-04 ET
from: ml-agent
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/TR-2-I.md@66748ca; proposals/TR-2-intervention.md@c4c2a34; reports/TR-2-P-eval.md@137868c; reports/TR-2-P-r1-eval.md@fb1d239; reports/TR-2-P-r1-qa.md@79fa872; DECISIONS-2026-11-28.md rows 210, 211 @66748ca
source_branch: ml/TR-2-I
source_commit: 88e997892c84c115f67f1aa3f7e8a492e594d3c9 (frozen implementation commit; the report and proposal commits after it change documents only)
reviewed_commit: n/a
verdict: n/a
---

# TR-2-I: ml-agent report

> **Measured under the previous combat rule (before R-V22a, #228).** Every number, threshold and result in this document was produced before the airborne-lunge rule R-V22a (#228, #229). Historical text and numbers are unchanged; see `docs/final/PT2_IMPACT.md`.

Status: done. No training, no H7, no held-out file, no weights written, no merge. The TR-1 checkpoint was only read (SHA-256 `a6fac3c8596ffc8031bcb8a313953685cbcd9d5bba3fe4b438e8f2ee4b89eb45` checked at load by the tool).

## Work completed
- Tests first (`d0a24f9`, failing on import), then `baseline-lurk` and the WAIT-only seat, registration, the criteria tool `evaluation/tr2_eval.py` with its tests, and the `MACROS.md` disclosure. Last code commit **88e9978**.
- Measured the TR-1 control with the tool (1,296 games) and set every threshold from it, before any TR-2 row exists.
- Revised `proposals/TR-2-intervention.md` to r2 (section 6 rewritten; 5.1, 5.2, 9, 12 updated).

## Paths
- `agents/lurk_baseline.py` (new): `LurkBaseline`, `make_lurk_baseline`, `make_wait_only`. `agents/versus_baseline.py` untouched.
- `tools/rl/env.py` (+4 lines), `tools/rl/train.py` (`OPPONENT_KINDS` +1 name). Default config byte-identical in behaviour (golden test).
- `evaluation/tr2_eval.py` (new, the criteria tool; **placed in `evaluation/`, not `tools/rl/`, because three existing boundary tests forbid `tools/rl` from importing `evaluation` or naming held-out paths; the full suite caught this at 89a8e6c**; reuses the SD-1 condition plan and harness settings, `evaluation.stats.wilson`; imports no trainer and no `evaluation.manifest`).
- `tests/test_TR2I_lurk.py`, `tests/test_TR2I_eval.py` (new). **Four existing one-line assertions changed** (they enumerated the opponent kinds or the counter keys): `tests/test_M2_opponent_sampling.py` (2), `tests/test_M2_qa_independent.py`, `tests/test_M5_opponents.py`. The only log effect: a non-default mix logs one more key, `baseline-lurk`, value 0 (TR-1's mix draws are unchanged).
- `docs/final/MACROS.md` (disclosure), `docs/final/orchestration/proposals/TR-2-intervention.md` (r2).
- `docs/final/orchestration/reports/tr2i/`: the 1,296 TR-1 rows (`*.jsonl`), `control_summary.json`, `measure.sh`, `analyze_control.py`. (The scripts name scratch paths of this machine; they are provenance, not part of the tool.)

## Acceptance criteria to evidence
| # | Brief item | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | `baseline-lurk` in OPPONENT_KINDS; default config and baseline-4 hashes unchanged | Met | `test_TR2I_lurk.py`: differential test (equal to baseline-4 except SEARCH to WAIT, non-vacuous), 6 baseline-4 outcome hashes and the default and TR-1-mix draw signatures computed at 8e35b97, file-identical check of `versus_baseline.py`; disclosed existing-test edits above |
| 2 | WAIT-only evaluation seat | Met | did not exist as a macro seat (only `pop.seats.WaitController`); `make_wait_only()`, test that it only issues WAIT |
| 3 | Smallest evaluation script: discovery (rival-specific first sight, learner-initiated first contact, distance closing with tie and cross-room rules), decisive outcomes, combat non-regression | Met | `evaluation/tr2_eval.py`; definitions in proposal 6.1; 46 TR-2-I tests |
| 4 | Disclose in MACROS.md | Met | new section at the end of `docs/final/MACROS.md` |
| 5 | TR-1 baseline values, read-only, at most 10 minutes | Met with a caveat | below; sum of in-game wall time 558 s (9.3 min) for 1,296 games; the first 928 games took 317 s wall clock. The second run's wall clock is unusable (the machine suspended, elapsed 14,513 s), so the in-game sum is the figure. Load average 4 to 22: not a quiet machine |
| 6 | Proposal r2 with final thresholds, protocol, timed slice, scratch vs init, command naming frozen commit, cap, storage | Met | proposal 5.1, 5.2, 6.1 to 6.6, 9, 12. The 5.2 command and freeze row name 89a8e6c |

## Measured TR-1 control (greedy seed 10,000; sampled T = 1.0 seeds 60,000 to 60,019 as noted; development conditions only)
| Block | Games | W / D / L | Notes |
| --- | --- | --- | --- |
| greedy-b4 | 80 | 73 / 6 / 1 | equals SD-1 (60/4/0 + 13/2/1); losses train 0, V7 1; learner-initiated 8 of 68 sighted (11.8%); hearts lost on wins 0.45, 4.1% lost 2+; win length 969 |
| greedy-wait (WAIT-only probe) | 80 | 10 / 70 / 0 | sighted in 2 games only (V7-1 B frame 24, V7-6 A frame 408); 8 wins are unaided (p02f, p03f, p05l, p06l, 46 to 86 frames); 36 testable starts (28 + 8 V7) |
| greedy-lurk | 80 | 2 / 78 / 0 | equals the proposal's check |
| greedy-spec | 128 | 120 / 8 / 0 | baseline-disguise and baseline-weapon on the 64 training combos |
| sampled-problem | 480 | 246 / 224 / 10 | baseline-4 draw rates: p04f 0.925, p11l 0.625, V7-1 0.225 (A 0, B 9 of 20), V7-5 0.075; specialists in proposal 6.3 |
| sampled-collateral (4 replicates) | 288 | 274 / 7 / 7 | learner-initiated 71 of 270 sighted; hearts 0.50, 6.9% 2+; length 837 |
| sampled-lurk (2 replicates) | 160 | 53 / 104 / 3 | |
| sampled baseline-4, problem + collateral | 448 | | learner-initiated 103 of 362 sighted = 28.5% (Wilson 24.1 to 33.3), 10 ties, 86 never sighted; 357 wins, hearts 0.57, 9.8% 2+, length 979 |

The first 928-game run (commit 5d816cc) and the final run (89a8e6c) gave identical results for the shared blocks. The first version of the tool marked 13 of 68 sighted games `undefined` because frame 0 was not sampled; fixed in 5d816cc by reading the fresh episode; now 0 undefined.

Per-game wall seconds by block (load 4 to 22): greedy-b4 0.18, greedy-wait 0.87, greedy-lurk 0.62, greedy-spec 0.37, sampled-problem 0.57, sampled-collateral 0.14, sampled-lurk 0.39.

## Thresholds set from these values (proposal 6.2 to 6.4; post-hoc proposals for Saad)
Discovery D1: at least 27 of 36 testable starts improve on the WAIT-only probe, 6 of them V7. D2: learner-initiated share at least 38.5% (TR-1 28.5% + 10 points) with non-overlapping Wilson intervals on 1,600 games. Draws: headroom at control rate 0.20 (p04f, p11l, V7-1 qualify; V7-5 does not), pass below half the control rate, at least 3 starts including V7-1. Combat: greedy losses at most 1 of 64 and 2 of 16; at most 2 previously successful starts (35) with a rise of 10 points or more; paired wins fail on mean hearts +0.15, or share of 2+ hearts +5 points, or mean length above 1.25x. One difference from r1: failing starts allowed 1 changed to 2, with the chance arithmetic in 6.4 (estimates).

## Tests run
```
uv run --frozen --all-extras pytest -q tests/test_TR2I_lurk.py tests/test_TR2I_eval.py
46 passed (before the final doc commits)
```
Full suite: see the line recorded in the final message and below.

```
uv run --all-extras pytest -q      (clean committed tree, after the commit that references 88e9978)
3448 passed, 33 skipped, 7 xfailed, 21 warnings in 895.64s (0:14:55)
```
An earlier full run at 89a8e6c failed 3 tests (`test_eval_registry`, `test_gate_w3_eval_T07_probes`, `test_qa_T08_probes`: `tools/rl` must not import `evaluation` or name held-out paths); fixed by moving the tool to `evaluation/tr2_eval.py` (88e9978).

## Findings
- [minor] The criteria are demanding in one place: with only one V7 start (V7-1) above the 20% headroom cut, and its control rate (0.225) just above the cut with 9 of 40 draws all in one seat, the V7 requirement rests on a marginal start. Stated in 6.3.
- [minor] The WAIT-only probe has 4 starts where the probe seat dies unaided; they are excluded (36 testable). TR-1 sights the WAIT-only seat in 2 of 80 games, so the D1 threshold of 27 starts is far above TR-1; whether it is reachable is unknown.
- [minor] D2 and the hearts rules compare sighted or paired subsets, which select on outcomes; shown beside never-sighted and loss/draw counts.

## Known limitations
No quiet-machine slice (QA F2 open). One training seed. Specialists are not in the sampled collateral block. The checkpoint was read from the external worktree `sm-run-03ead03`; its SHA was verified at load. `evaluation/tr2_eval.py` has no replay-gate like TR-XR's; determinism rests on the tool's own repeat check in tests and on the two measurement runs agreeing. Gate 2 should decide whether that suffices.

## Unresolved findings
None from earlier gates left open except QA F2 (quiet machine) and N1 (the #210 directive absent from the repo).

## Requested next action
QA (Gate 1) then Evaluation Specialist (Gate 2) at the final commit of `ml/TR-2-I`; Gate 2 should re-read proposal sections 6 and 12 and the disclosed edits to four existing test assertions. Gate 2 applies (training opponent, evaluation criteria, baseline disclosure).

## Student decision required
Proposal section 9 (Saad): lever, mix, scratch vs init, the thresholds, the quoted evaluation approval (about 15 min remaining, about 22 min whole protocol), the optional control. None written here.
