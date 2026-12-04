# TR-1 consolidated training report: scroll-run-2

Orchestrator, session cb3e2471, 2026-12-04. Requested by Saad in #206 and #208 item 7.

This report brings together the reviewed sources below. It adds no new measurement. Every number comes from the named report at its commit, or from the run record.

| Source | Commit | Role |
| --- | --- | --- |
| `RUN-scroll-run-2-record.md` | main 5c7613e | orchestrator's run record |
| `reports/TR-1A-training-report.md` | `ml/TR-1A` d007e7c | ML Agent analysis |
| `reports/TR-1A-qa.md` | `gate/TR-1A-qa` c156280 | Gate 1 (QA): ACCEPT WITH NOTES |
| `reports/TR-1A-eval.md` | `gate/TR-1A-eval` 23535c0 | Gate 2 (Evaluation Specialist): ACCEPT WITH NOTES |
| REVIEW_LOG Gate 3 row, 2026-12-04 | main 3fe4132 | Gate 3 (orchestrator): ACCEPT WITH NOTES |
| `reports/SD-1-ml-agent.md` (+ r1) | `ml/SD-1` ef65746 | supplement: stalemate diagnosis. QA ac00797, Gate 2 70e60de, Gate 3 86db823 |

**What this report does not claim.** It does not claim the new policy is better than the shipped one. The shipped policy is unchanged.

## 1. Run, runtime and completion

| Item | Value |
| --- | --- |
| Authorisation | #206: one run, frozen commit `03ead03f4a9d267d2037b72a09c7d9b6f2982d4a`, worktree `sm-run-03ead03` |
| Command | `uv run --frozen --extra play --extra train python -m tools.rl.train --out tools/rl/logs/scroll-run-2 --seed 0 --seconds 5100 --workers 2 --opponent-mix baseline=25,baseline-disguise=15,baseline-weapon=10,snapshot=50 --broad-eval-every 25 --broad-eval-seeds 1` |
| Start / end | 2026-12-03T23:01:38Z / 2026-12-04T00:27:18Z. Exit code 0; no interruption; no retry |
| Runtime | Trainer wall time 5,133.9 s. Stopped on `time_cap` (the cap was 5,100 s). The course limit of 5,400 s was not reached |
| Updates / episodes / macro decisions | **324 / 5,184 / 342,733** |
| Policy errors / fallbacks / aborts | 0 / 0 / 0 |
| Completion verdict (`tools.rl.completion`) | **successful: true**, integrity_ok true, floor_met true. The floor is ≥100 updates and ≥50,000 decisions. Learning signal: first-20 window 0.265 vs last-20 window 0.911. Run three times with the same result: by the orchestrator, the ML Agent and QA |
| Final weights | SHA-256 `a6fac3c8596ffc8031bcb8a313953685cbcd9d5bba3fe4b438e8f2ee4b89eb45`. These are the last weights; no checkpoint was chosen by score. Nothing was written to `agents/rl/weights/**` |
| Artifacts (outside git) | `sm-run-03ead03/tools/rl/logs/scroll-run-2/{config,log,summary,weights}` and `scroll-run-2.stdout.log`. Their SHA-256s are in the run record. QA verified them unchanged |
| Throughput | 15.7 s per update on average. 13 updates stalled for more than 40 s each, about 60 % of the wall time. The other updates averaged about 6.6 s. The cause is unknown, and the slow updates processed a normal number of decisions. Because the run stops on time, the same seed does not guarantee the same number of updates |

## 2. Opponent distribution: requested vs actual

| Opponent | Requested | Drawn | Played |
| --- | --- | --- | --- |
| baseline-4 | 25 % | 1,301 (25.1 %) | 1,348 (26.0 %) |
| baseline-disguise | 15 % | 766 (14.8 %) | 766 (14.8 %) |
| baseline-weapon | 10 % | 466 (9.0 %) | 466 (9.0 %) |
| snapshot (self-play) | 50 % | 2,651 (51.1 %) | 2,604 (50.2 %) |

- **Substitutions:** 47 snapshot draws were played by baseline-4, all in updates 1–5, while the pool was empty. The substitution was logged; the weight was not silently redistributed.
- **First usable snapshot:** update 6. From then on, the played mix equals the drawn mix.

## 3. Learning curves

These are 25-update windows. "Train win" is stochastic play against baseline-4 only; it is the quantity the completion criterion uses. "Greedy-8" is the per-update greedy check against baseline-4, 8 games per update.

| Updates | train win vs b4 | greedy-8 W/D/L | entropy | all training games L / time-up / W |
| --- | --- | --- | --- | --- |
| 1–25 | 0.302 | 62/0/138 | 1.40 | 250/31/119 |
| 26–50 | 0.687 | 110/0/90 | 1.10 | 113/12/275 |
| 51–75 | 0.664 | 100/2/98 | 0.92 | 111/5/284 |
| 76–100 | 0.636 | 82/2/116 | 1.01 | 114/21/265 |
| 101–125 | 0.834 | 178/2/20 | 0.96 | 88/55/257 |
| 126–150 | 0.819 | 172/0/28 | 0.83 | 85/64/251 |
| 151–175 | 0.941 | 194/4/2 | 0.78 | 69/93/238 |
| 176–200 | 0.890 | 200/0/0 | 0.60 | 55/139/206 |
| 201–225 | 0.933 | 192/8/0 | 0.52 | 55/110/235 |
| 226–250 | 0.969 | 178/22/0 | 0.41 | 42/117/241 |
| 251–275 | 0.947 | 198/2/0 | 0.37 | 74/104/222 |
| 276–300 | 0.934 | 200/0/0 | 0.34 | 38/129/233 |
| 301–324 | 0.917 | 188/4/0 | 0.33 | 35/176/173 |

**Limit of the first-20 vs last-20 comparison (#206).** The opponent mix changed during the run. Baseline-4 was 133 of 320 games in the first 20 updates (41.6 %) and 66 of 320 in the last 20 (20.6 %). Counting baseline-4 games only, the pooled win rate was 0.211 in the first 20 updates and 0.909 in the last 20. The criterion is a floor, not a performance claim.

## 4. Per-opponent performance (stochastic training play)

| Opponent | Games | W | D (time-up) | L |
| --- | --- | --- | --- | --- |
| baseline-4 | 1,348 | 1,047 | 46 | 255 |
| baseline-disguise | 766 | 631 | 18 | 117 |
| baseline-weapon | 466 | 372 | 16 | 78 |
| snapshot (self-play) | 2,604 | 949 | 976 | 679 |

`TR-1A-training-report.md` section 5 has the per-window breakdown (25-update windows, with counts). In self-play, wins and losses are expected to balance by symmetry, so the meaningful number there is the draws.

## 5. Broad greedy evaluation progression (diagnostic only)

This is greedy play against baseline-4 on the same 64 combinations with the same seed, every 25 updates. It is a diagnostic, not a criterion (#206).

| Update | 25 | 50 | 75 | 100 | 125 | 150 | 175 | 200 | 225 | 250 | 275 | 300 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| W | 42 | 48 | 46 | 50 | 52 | 58 | 56 | 50 | 52 | 52 | 58 | 58 |
| D | 6 | 8 | 4 | 10 | 6 | 6 | 8 | 12 | 12 | 12 | 6 | 6 |
| L | 16 | 8 | 14 | 4 | 6 | 0 | 0 | 2 | 0 | 0 | 0 | 0 |

**Stalemate share.** At the first check (update 25) it was 6/64 (9.4 %), and at the last check (update 300) also 6/64 (9.4 %). It peaked at 12/64 (18.8 %) at updates 200–250. Every draw was a `time_up`.

## 6. Comparison with the shipped run-1 policy (E1 development conditions; no H7)

| Set | Shipped run-1 W/D/L | scroll-run-2 W/D/L |
| --- | --- | --- |
| 64 training-start combinations | 50/2/12 | 60/4/0 |
| V7 validation, 8 starts × 2 seats | 12/0/4 | 13/2/1 |

Gate 2 rules that this comparison supports almost nothing:
- The run-1 weights are `INVALID_FOR_ENCODER` on this code line, so that column is not how the shipped game plays.
- Even that mismatched policy beats baseline-4 in 50 of 64 conditions. Win rate against baseline-4 therefore barely separates policies.
- The training starts are in-distribution for run 2. V7 has only 8 starts.
- The start-level "not net negative" interval ignores draws.
- Run-2 wins take longer: mean game length is 1,196 frames vs 764.

## 7. Terminations, stalemates and weaknesses

**Terminations.** All 5,184 training games ended as 2,999 wins, 1,129 losses and 1,056 time-ups (20.4 %), with 0 aborts. Of the time-ups, 976 (92 %) were in self-play, and the self-play time-up share per window rose to 74 %. In 744 of those 976, the rivals had seen each other.

**Macro mix (first 20 vs last 20 updates).** BLEND rose from 28 % to 64 %, STRIKE from 6.5 % to 18 %. SEARCH fell from 19 % to 5 %, CLIMB from 23 % to 1.2 %, and WAIT from 18.7 % to 8.6 %.

**Supplement: SD-1 stalemate diagnosis.** It covered 248 deterministic greedy games on development starts.
- Every draw against the scripted opponents is one where the rivals never saw each other. The draws come from about 4 of 40 starts.
- The policy almost never selects SEARCH greedily: 32 of 26,098 picks with no figure in view.
- On 3 draws, the policy plays move-for-move like a seat that only waits (WAIT lock). Other draws are BLEND turning in place.
- Baseline-4's narrow search is a co-cause.
- Long sweep-for-sweep duels occur, but all end decisively.
- No weakness was found in throwing, disarming, recovery or disguise.
- Against scripted opponents the record was 1 loss in 208 games.
- The logged self-play standoffs (744 after a sighting) **cannot be replayed**, because neither snapshots nor per-game seeds were saved. Their cause is unverified. Gate 2 calls this the main risk to any retraining (backlog ML-SD1-6).

**Hypotheses (not demonstrated):**
- A draw reward of 0 lets mutual hiding persist.
- The policy collapses onto a few moves when playing copies of itself.
- A standoff follows when the rivals see each other.

## 8. Independent review verdicts

| Gate | Reviewer | Verdict | Key notes |
| --- | --- | --- | --- |
| 1 | QA (c156280) | ACCEPT WITH NOTES | All five artifact hashes match. Completion re-run: successful. Every sampled number recomputed from `log.jsonl` matches. The dev comparison reproduces (41.8 s). Minor notes: the report header's `source_commit`; config and summary don't store the launch command |
| 2 | Evaluation Specialist (23535c0) | ACCEPT WITH NOTES | Improvement is demonstrated only on training starts (fixed-opponent greedy: wins 42 → 58, losses 16 → 0 of 64). The run-1 comparison supports almost nothing. The draw reward of 0 is a fact of the objective; that it causes stalemates is a hypothesis. Slow updates are unexplained. No superiority claim is made |
| 3 | Orchestrator (3fe4132) | ACCEPT WITH NOTES | Documentation only on the branch. Next experiment recommended to Saad |

All workers ran `claude-sonnet-5-5`; the orchestrator ran `claude-opus-5-5`.

## 9. Next steps (decided by Saad in #207 and #208)

1. **Greedy vs sampled, Option 1.** Running under the 3,600 s combined cap from 2026-12-04T07:11Z. It is preliminary evidence for ML-SD1-1.
2. **ML-SD1-6: reproducible self-play logging.** Implementation is in progress; no training.
3. ML-SD1-4 (disclosure), ML-SD1-2, a read-only ML-SD1-3 diagnosis, then ML-SD1-5 (deferred).

No further training, policy replacement or H7 is authorised.
