---
handoff_id: HO-TR-XF-eval
task_id: TR-XF
date: 2026-12-04 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: reports/TR-XF-qa.md@0373d23 (gate/TR-XF-qa); reports/TR-XF-plan.md@5ad4b04 (eval/TR-XF); tasks/TR-XF-eval.md (main); DECISIONS-2026-11-28.md #210
source_branch: gate/TR-XF-eval
source_commit: 0373d23 (base; this report is the only addition)
reviewed_commit: 0373d23 (harness identical to 5ad4b04 plus QA tests)
verdict: ACCEPT WITH NOTES
scope: Gate 2 on the TR-XF follow-up harness and execution plan against #210; no experiment run
next_action: orchestrator applies execution rules E1 to E6 below, then runs plan section 4 on an idle machine
student_decision_required: no
---

# TR-XF: evaluation-specialist report (Gate 2)

Status: done. I read the harness (`evaluation/greedy_vs_sampled_xf.py` at 0373d23), the stored `slice.json` and `gate.json`, the plan, QA's report and #210. I did not run the experiment, the slice, the gate or any game, and I did not re-run the suite (QA: 3419 passed, 33 skipped, 7 xfailed at 5ad4b04). I did not author the harness.

## Work completed
Independent read of the criteria code (`build_report`, `_seat_equal`, `_is_*`), the probe, the run/refusal logic in `_main` and the stored evidence, judged against the exact #210 text. Verdict: ACCEPT WITH NOTES. No leak and no criterion defect that changes a reading, if the execution rules below are applied. I changed no harness code (not my path).

## Paths
`docs/final/orchestration/reports/TR-XF-eval.md` only.

## Acceptance criteria -> evidence
| # | Brief item | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Criteria implement #210 exactly | Yes (abort gap: E1) | "Criteria vs #210" |
| 2 | Measures valid | Yes, two definitional caveats (C1, C2) | "Measures" |
| 3 | N1 abort handling: rule stated | Yes | E1 |
| 4 | N2 cap binding: is the external wrapper enough | Yes, if E2 to E4 | "Cap" |
| 5 | N3 "previously successful" | Acceptable with E5 | E5 |
| 6 | Hidden information and H7 isolation | Yes | Leak findings; Train / held-out |

### Criteria vs #210
- Unit = start; seats = conditions; seeds = replicates: `build_report` selects by start and arm; cells are keyed (start, seat, arm) and never pooled.
- Seat-equal weighting: `_seat_equal` is the mean of the two seats' own rates, independent of row counts per seat. Matches "equally weighting both seats".
- Below half, strict: `x < g/2` in exact `Fraction`s (exactly half fails; QA tested the boundary). The #210 example (greedy 50 percent, sampled below 25 percent) is the same inequality. A start with greedy draw rate 0 is "not evaluable, counted as not passed": conservative and shown.
- 3 of 4: `passes[arm] >= 3`; S1 primary, S05 reported.
- Replicates: 32 per seat per sampled arm on the four draw starts (#210 minimum 20); collateral 16 (brief minimum). Greedy reference: 4 games per seat on draw starts, 1 per seat on collateral (see E5 and confounds).
- 10-pp rule: `d >= 1/10` on the seat-equal combined draw+loss rate, inclusive; only starts whose greedy bad rate is 0; draws and losses also reported separately. With 16 per seat a flag needs at least 4 bad sampled games of 32 (3/32 = 9.4 pp does not count), so one stochastic draw or loss cannot flag a start, as #210 requires.
- Post-hoc label and F3 text are in every report (QA test). The four draw starts are fixed by name and excluded from (b).

### Measures
- SEARCH share: fraction of new picks made with no figure in the seat's own observation that were SEARCH. Valid.
- First sight: first decision whose own observation holds a figure; frequency and mean frames. Valid with caveat C1.
- WAIT-lock: all of the last 100 decisions (600 frames) WAIT, at macro and at input level. Valid. A game shorter than 100 decisions cannot register one; report it as defined.
- New failures (b) and competitive cost (collateral win rate, mean frames, losses, aborts): present.
- C1: `_live_figures` is `bool(obs["figures"])`, which includes downed or dead bodies and guards, not only the rival (the policy's own filter excludes downed and dead). "First sight" and "no-figure picks" therefore mean "no figure of any kind in view", not "rival not yet seen". State this when reporting.
- C2: the SEARCH share is None when a cell has no no-figure picks; report it as undefined, not zero.

## Findings (none blocks; no defect handoff)
- [minor, N1 -> E1] Aborts. `_is_draw` and `_is_bad` are false for `aborted`, and rates divide by `len(rows)`, so a sampled abort lowers the sampled draw rate (helps (a)) and is invisible in (b); a greedy abort is "not bad", which also makes that start "previously successful". The bias is real only if aborts occur; E1 removes it without code change.
- [minor, N2 -> E2 to E4] Cap is a projection from `slice.json`, which carries no weights hash and no plan hash (checked: no such key), and there is no in-run deadline.
- [minor, N3 -> E5] "Previously successful" rests on one greedy game per seat.
- [cosmetic, N4] The gate's 22 plan-seed games are not data. Agreed.
- [minor] The slice puts the draw-start non-win share at 0.63 and that sizes the replay set. At share 1.0 verify grows by about 50 s (central about 465 s): still under the cap, with less margin.

## Cap: is the orchestrator's external deadline enough? (N2)
Yes, as the enforcement, if set up as follows. The harness cannot stop itself, and its refusal reads an unbound slice file, so a wall-clock limit outside the process is the only real enforcement. #210 says "maximum runtime of 10 minutes", which that satisfies when:
- E2. The deadline covers `run` plus `verify` as one 600 s budget from the start of `run` (the plan's projection is for that total). `gate`, `slice` and `report` (about 30 s, 30 s, seconds) lie outside it. State this reading of the cap in the results. Record the load average before starting and run only on an idle machine (the stored slice saw 4.9 before, 21.5 after, on 10 cores; the loaded upper estimate of 540 s leaves 60 s). If load is above about 15, wait. Re-run `slice` just before `run` on the same weights if the stored one is not from this session; that binds the projection to the weights in practice.
- E3. The wrapper kills the whole process group (the `run` pool and `verify`'s fresh-interpreter children), or orphans keep running after the "stop".
- E4. If the deadline fires the outcome is "stopped at the cap, no result". Do not resume `run` (rows are resumable, so resuming would exceed the cap), do not read partial `rows.jsonl`, and do not run `report` (it already refuses without a passing `replay-full.json`). Return with elapsed time, games completed and a revised estimate, as #210 asks.

## Execution rules for the orchestrator
- E1 (aborts). Print the abort count per start, seat and arm beside every draw rate. Read (a) as passing for a start only if it passes both as computed and under the worst case that counts every sampled abort in that start as a draw. Treat sampled aborts as bad in (b); a start whose greedy game aborted is listed as unclassified, not as previously successful. If the readings differ, say "not established" and show both. Zero aborts means the readings coincide. Never drop an aborted row.
- E5 (previously successful). Keep the frozen definition (greedy bad rate 0 on its single game per seat; it follows #210's wording) but also report (i) the starts excluded because greedy's single game was a draw or loss, with their sampled draw and loss rates, and (ii) that 36 starts x 2 arms are screened against a one-game baseline, so a flag is a prompt to inspect, not proof of regression. Do not redefine after seeing results.
- E6 (uncertainty). Add Wilson 95 percent intervals to per-start, per-seat sampled draw and loss rates when writing the results, read from the existing rows (no new games, no change to the frozen criteria). Greedy's draw-start rate rests on 4 games per seat; say beside each (a) verdict that "below half" compares against a coarse number. S05 is secondary.

## Leak findings
None found. Probed: `Probe` wraps `PolicyMacro.choose` on the instance, forwards the call and returns the policy's own answer, and reads only `obs["figures"]` (the seat's own observation, already given to the policy) and the macro name; it does not mutate `obs` and does not read the engine, the other seat, the seed, `minutes_left` or `outcome()`. Instrumented, plain and TR-XR traces match (gate item `same_process` passed on the real checkpoint; QA's identity test). The `digest` path uses `instrument=False`. The new episode builder for pairs 8 to 15 and p11l builds the same `VersusEpisode`; QA's test equals TR-XR's builder for pair 4. Metrics are stored after play and never feed a seat.

## Baseline fairness
Opponent is baseline-4 only (`check_opponent` refuses others). Same runner and macros as TR-XR. Greedy and sampled arms differ only in the sampler. Disclosed: greedy reference is 4 games per seat on draw starts and 1 per seat on collateral (plus a duplicate excluded from rates).

## Reward and training method
No training. Frozen checkpoint is the last-weights export `scroll-run-2/weights.json`, SHA-256 `a6fac3c8...89eb45`, checked at load. No checkpoint chosen by these results.

## Checkpoint reproducibility
Hash checked at load; the gate recorded the same hash; fresh-process replays under PYTHONHASHSEED 1 and 2 passed in the gate. I did not re-derive the checkpoint's training provenance (outside this task).

## Train / held-out separation
`evaluation/heldout/**` is never opened: `refuse_h7_path` guards output paths, `test_source_never_opens_heldout` scans the source, and a test refuses an H7 path. Fresh seeds 40000-40031 are disjoint from 30000-30015, training seeds (0-5183) and training eval seeds (900000-901999), checked in code. Public-suite seeds derive from a secret key and cannot be enumerated here (disclosed): unverifiable, not shown to overlap. H7 is not run and stays a one-time, separately authorised step (#192, #210). Nothing was tuned against held-out scenarios.

## Evaluation validity and confounds
- Post-hoc criteria informed by Option 1 (label printed); development conditions, one checkpoint, one opponent (baseline-4). It cannot support a claim of general strength, and #210 says reduced draws alone are not evidence of a stronger policy.
- The four draw starts were chosen because greedy drew there (selection on outcome; regression toward fewer draws is possible, limited by fresh seeds).
- Greedy's rate from 4 games per seat is coarse (seat-equal rates move in steps of 1/8) against 32 sampled; S1 primary, S05 secondary.
- (b) screens 36 starts x 2 arms on a single-game greedy baseline (E5).
- Known confounds carried over: two tuning starts only, nearest-figure targeting. "Draw" is any non-win, non-loss result (time limit, double KO), as in TR-X.
- Replays are verification, not new evidence.

## Local inference performance
Not measured in this task. Slice whole-game CPU cost (measured, Python 3.13.5, this development machine, loaded): about 0.91 s sampled and 1.11 s greedy per draw-start game, 0.18 s and 0.20 s per collateral game. These are not decision latency and not a speed claim; rows carry `latency_ms`, which I did not analyse.

## Replay and fallback
Gate on the real checkpoint passed (6 items, 22 games); the 115-game slice verify passed (plan). I did not audit `verify_replay_set` or `_fresh_digest` line by line, and nor did QA. The disclosed pooled rerun is acceptable: the compared fields (state hash, trace hash, result, reason, status, fallback counts) are unchanged. Replay set: every greedy game, sampled seeds 40000 and 40001, and every sampled draw, loss, abort or fallback. Fallbacks are counted per seat and the sampler's separately; a busy or runner-terminal game is an `aborted` row. F3 wording must appear in the results (the harness prints it).

## Training-run readiness
Not applicable (no training). Ready for the orchestrator to run the experiment under E1 to E6. Estimated wall time for `run` plus `verify`: about 413 s central, 335 s ideal, about 540 s loaded upper (about 465 s if every draw-start sampled game is a non-win), all from the stored slice on a loaded machine.

## Tests run
None by me (read-only review; no experiment, slice or gate run). Relying on QA: `uv run --all-extras pytest -q` 3419 passed, 33 skipped, 7 xfailed at 5ad4b04; `tests/test_TRXF_qa.py` 16 passed.

## Known limitations
No independent re-derivation of `verify_replay_set` or `_fresh_digest`; the 8-worker pool unchecked at experiment scale; public seeds not enumerated; stored timings from one loaded machine.

## Unresolved findings
None blocking. E1 to E6 are conditions of the verdict.

## Requested next action
Orchestrator: record E1 to E6 in the execution notes; start on an idle machine under an external 600 s process-group deadline over `run` plus `verify`; report aborts and Wilson intervals with every verdict.

## Student decision required
None.
