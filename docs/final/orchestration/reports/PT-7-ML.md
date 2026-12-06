---
handoff_id: HO-PT-7-ML-ml-agent
task_id: PT-7-ML
date: 2026-12-06 ET
from: ml-agent
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-7-ML.md@f096242 (incl. #254 amendment); reports/PT-7-RR-rules-reviewer.md@main (ba9d970 line numbers); reports/PT-7-TL-tech-lead.md@b5eb8e2; reports/PT-DK-qa.md@6727d01; reports/PT-456-eval.md@dc649e4 (TR-1 path and hash)
source_branch: ml/PT-7-ML
source_commit: 4568dbff5a10e0ce5e3db8bee5fe8a70dc24be36 (engine base; this commit adds only this report. No engine, agent, tool, test or weights file changed)
reviewed_commit: n/a
verdict: n/a
scope: read-only scratch measurement of the PT-7 design (#248, #250, #251, #254) on TR-2, TR-1 and the scripted baselines, development starts only. No training, no optimiser step, no weights change, no heldout or H6/H7 file, no paid call.
next_action: orchestrator takes sections 1, 5 and 6 to Saad before any PT-7 implementation; Evaluation Specialist (Gate 2) re-measures on the real fix if Saad approves PT-7.
student_decision_required: yes (what the effects below mean for the sealed TR-2 candidate and for the dive-kick and guard balance; nothing here decides them)
---

# PT-7-ML: ml-agent report (TR-2 / baseline impact of the PT-7 knockdown and guard-combat design)

Status: done. Everything below is a monkeypatch approximation on engine 4568dbf, measured on development starts. It is not the real fix and not a performance claim about any shipped engine.

## Work completed
1. Instrumented 4568dbf (counters only, no behaviour change) and showed the instrumented base reproduces the PT-456 greedy-b4 games exactly (80 of 80 same result and frame count; TR-2 79W 0D 1L, TR-1 73W 6D 1L, as in PT-456-eval).
2. Wrote a scratch approximation of #250/#251/#254 (section 4 lists every choice) and ran it for TR-2 (sealed `ppo-scroll-run-3`, hash `254690a8...6ebab`), TR-1 (`ppo-scroll-run-2`, `a6fac3c8...eb45`, hash verified by `shasum` here and loaded through `load_checkpoint`), and four scripted baselines (baseline-4, disguise, weapon, lurk) as the subject against baseline-4.
3. Ran the design in pieces to separate causes: (d_prot) no damage while down only; (d_noreko) plus no re-knockdown; (v250) plus the 25 percent roll, rivals only; (d_guardh3) guard hearts only; (v251h3 / v251h2) the full design with 3-heart and 2-heart guards.
4. Counted, per game and by role (subject, opponent, guard): strikes and kills on downed rivals, knockdowns, rolls, guard hits and downs, uniform acquisitions, disguise frames, guard-engaged frames, hearts lost to guards, time in the two guard rooms.

## Paths
- This report only (committed on `ml/PT-7-ML`).
- Scratch, outside git: `/private/tmp/claude-501/s/244113509349/scratchpad/pt7/` (`pt7.py` the approximation and runner, `agg.py`, `tab.py`, `extra.py` aggregation, `out_<variant>_<subject>.json` raw rows, `jobs.txt`, `runall.sh`).
- Reproduce one cell: from the worktree, `uv run --frozen --all-extras python -I .../pt7/pt7.py OUT v251h3 tr2 greedy-b4,greedy-spec,greedy-lurk,sampled-problem:5,sampled-collateral:2` (variants `base d_prot d_noreko v250 d_guardh3 v251h3 v251h2`; subjects `tr2 tr1 b4 dis wpn lurk`; scripted subjects take `cond80`).

## Games measured
Per variant: TR-2 552 games and TR-1 552 games (`greedy-b4` 80, `greedy-spec` 128 = disguise and weapon baselines on the 64 training combos, `greedy-lurk` 80, `sampled-problem` 120 = 5 replicates, `sampled-collateral` 144 = 2 replicates; the replicate counts are reduced from the TR-2-I defaults of 20 to keep each block under 10 minutes), and 80 games per scripted subject (the 80 development conditions, subject on the condition's seat, baseline-4 opposite, seed 10000). Greedy for the policies, sampled seeds 60000 onward. One checkpoint seed per arm, opponents do not adapt, no intervals (replicates of a start are not independent). Wall time per policy cell about 2 minutes (TR-2) to about 10 minutes (TR-1).

## 1. Do TR-2, TR-1 and the baselines strike downed rivals, and how much do they rely on it (engine as it is today)
Base counts (4568dbf, instrumented):

| Subject | Games | Wins | Hearts it dealt to rivals: standing / on a downed rival | Games with at least one strike on a downed rival | Wins whose last blow was on a downed rival |
| --- | --- | --- | --- | --- | --- |
| TR-2 | 552 | 532 | 400 / 906 (69% on downed) | 473 (86%) | 169 (32%) |
| TR-1 | 552 | 393 | 353 / 593 (63%) | 346 (63%) | 63 (16%) |
| baseline-4 | 80 | 35 | 27 / 45 (62%) | 32 (40%) | 10 (29%) |
| disguise | 80 | 33 | 33 / 37 (53%) | 26 (32%) | 6 (18%) |
| weapon | 80 | 37 | 31 / 49 (61%) | 31 (39%) | 7 (19%) |
| lurk | 80 | 32 | 23 / 55 (71%) | 41 (51%) | 9 (28%) |

The pattern is sweep then stab. TR-2 sweeps rivals 6,403 times in 476 of 552 games (about 13 per game; `act_subj_SWEEP` 6,601 submitted); baseline-4 sweeps 1,601 times in 50 of 80 games. The opponent baselines do the same to TR-2 (5,616 sweeps on the learner) but land only 137 hearts on a downed learner, because TR-2 rarely stays down within reach. In base the opponent's killing blow on a standing TR-2 occurs 3 times; on a downed TR-2 5 times. A re-knockdown (sweep on a body already down) never occurred in base (0 of 552 games, both policies): the stunlock TL measured is real in the engine but these controllers never trigger it.

Counterfactual decomposition (same games, no controller adapts):

| TR-2, all 552 games | W / D / L | mean frames | hearts lost |
| --- | --- | --- | --- |
| base | 532 / 10 / 10 | 706 | 0.68 |
| d_prot (no damage to a downed rival) | 109 / 424 / 19 | 2,982 | 0.51 |
| d_noreko (plus no re-knockdown) | identical to d_prot | | |
| v250 (plus 25% roll, rivals only) | 287 / 40 / 225 | 783 | 1.02 |

On greedy baseline-4 alone: base 79W 0D 1L, d_prot 13W 63D 4L, v250 41W 13D 26L. The same collapse is in every subject: baseline-4 35W 10D 35L to 17W 46D 17L (d_prot) to 32W 16D 32L (v250); weapon baseline 37 / 9 / 34 to 17 / 41 / 22 to 52 / 1 / 27; TR-1 393 / 156 / 3 to 123 / 427 / 2 to 200 / 190 / 162.

Reading, with the limits in section 7:
- A very large part of every scripted controller's and both policies' progress runs through stabbing downed rivals. Remove the damage and they keep sweeping (40,494 TR-2 sweeps in d_prot against 6,403 in base) and time out at 3,600 frames: draws, not wins.
- The 25 percent roll rescues the end of the game (draws shrink again) but not TR-2's advantage: against its opponents (baseline-4, disguise, weapon), in base the opponent killed a standing TR-2 3 times; in v250 217 times, and TR-2 hearts dealt to standing rivals go from 400 to 705 while the opponent's go from 174 to 704. TR-2 loses its edge, and in `greedy-spec` versus the weapon baseline it falls from 64W of 64 to 14W 2D 48L. The comparison "TR-2 is stronger than the baseline" does not survive the change as a fixed policy.
- The re-knockdown rule changes nothing measurable on its own (identical to d_prot). In v250 it refuses 640 re-knockdowns, all in 3 TR-2 games (a sweep loop on a rival who is protected). It matters only as a stalemate source.
- Roll rate check: 530 successes of 2,009 drawn-rival knockdowns (26.4%) for TR-2. No controller emits KICK (PT-DK-qa DK-3), so every roll here follows a sweep; the roll and the dive-kick change interact only for humans.

## 2. Guard defeats, uniform acquisition and disguise use
With guards of 3 hearts (v251h3) or 2 hearts (v251h2), standing combat and the same protection:

| Subject (games) | Uniforms acquired by subject: base | v250 | h3 | h2 | Median first uniform frame: base | h3 | h2 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TR-2 (552) | 5 in 4 games | 8 | 3 | 5 | 367 | 2,683 | 505 |
| TR-1 (552) | 83 | 84 | 52 | 43 | 111 | 177 | 161 |
| baseline-4 (80) | 22 | 20 | 6 | 8 | 153 | 333 | 277 |
| disguise (80) | 24 | 24 | 6 | 10 | 114 | 207 | 219 |
| weapon (80) | 20 | 18 | 6 | 8 | 138 | 333 | 277 |
| lurk (80) | 0 | 0 | 0 | 0 | | | |

- Guards downed by anyone, TR-2 (552 games): 392 base, 408 v250, 166 h3, 213 h2. TR-1: 400, 404, 181, 233. Guards downed fall to about 42 to 55 percent of base for the policies and to about 27 to 36 percent for baseline-4 (44, 40, 12, 16). Today's guard is a one-hit kill; with hearts the guard fights back, so fewer guards are defeated. Uniform acquisitions fall to 63 percent (3 hearts) and 52 percent (2 hearts) of base for TR-1, and to 27 to 36 percent of base for the scripted baselines (baseline-4 22 to 6 and 8).
- Guard hearts alone (d_guardh3) already cut TR-1's uniforms from 83 to 64 and the baselines' from 22 to 10; the protection of downed guards adds the rest.
- Uniform use by TR-2 was already negligible (5 in 552 games, 4 games); the PT-7 change cannot take much from it. Disguise matters to TR-1 (83 games, 69,814 disguised frames in base, 47,624 at h3, 31,818 at h2) and to the disguise baseline.
- The disguise baseline also changes sign against baseline-4: 33W 10D 37L to 25W 8D 47L at h3 (27 / 12 / 41 at h2); it needs more time to reach a uniform and takes more guard hits (0.66 to 1.10 per game at h3).
- 2 hearts versus 3 hearts: 2 hearts gives more uniforms than 3 hearts for the scripted baselines and the disguise baseline (8 versus 6, 10 versus 6); for TR-1 it gives fewer (43 versus 52, a small-count reversal), shorter guard fights (guard-engaged frames per game for TR-2 147 versus 190), and TR-2 W/D/L 325 / 39 / 188 versus 331 / 43 / 178. The difference between 2 and 3 hearts is smaller than the difference between either and today's one-hit guard.

## 3. Guard combat and navigation past guards
Per game, subject, base / v250 / h3 / h2:
- Hearts lost to guard hits: TR-2 0.12 / 0.13 / 0.36 / 0.31; TR-1 0.06 / 0.05 / 0.16 / 0.14; baseline-4 0.61 / 0.64 / 0.86 / 0.86; disguise 0.66 / 0.69 / 1.10 / 1.00.
- Frames in which a guard is targeting the subject: TR-2 10 / 11 / 190 / 147; TR-1 7 / 7 / 65 / 60; baseline-4 29 / 26 / 53 / 46. A guard that survives a hit keeps chasing, which is an order-of-magnitude change for the policies, which in base downed it in one hit.
- Time spent in the two guard rooms (4 and 5): TR-2 207 / 245 / 328 / 306 frames per game; TR-1 513 / 431 / 300 / 317.
- Guard knockdowns and strikes: TR-2 lunges at guards 183 downs (base) versus 515 non-lethal hits and 151 downs (h3); TR-2 `act_subj_LUNGE` 1,862 base to 6,548 at h3 and `act_subj_SWEEP` 6,601 to 3,772: TR-2 fights the guards with the same action mix and spends many more actions on them. This was not a learned adaptation: the policy never saw a standing guard hit.
- Guard hit-from-behind occurred 388 times in 276 TR-2 games at h3 (guard turns and engages after recovery, per #254); the push moved a guard in 479 of 544 attempts and out of its post range in 79; a further 65 pushes were blocked (wall, gate, body or ledge behind the guard). 601 `guard_return_blocked` events in 16 games mean a pushed guard that cannot walk back to its post stays out of it (my approximation of "if reachable"); a guard walked back to its post 36 times.
- Full-design outcomes against the opponents TR-2 faces, all 552 games: base 532 / 10 / 10; v250 287 / 40 / 225; h3 331 / 43 / 178; h2 325 / 39 / 188. Guard hearts alone (d_guardh3, rivals as today): 494 / 11 / 47. TR-1: base 393 / 156 / 3; d_guardh3 426 / 116 / 10; v250 200 / 190 / 162; h3 277 / 144 / 131; h2 255 / 171 / 126.
- Episode length (mean frames, all games): TR-2 706 base, 783 v250, 778 h3, 746 h2 (greedy-b4 only: 677, 977, 768, 806); TR-1 1,735, 1,651, 1,529, 1,628; baseline-4 831, 954, 629, 936. d_prot alone (no roll) pushes TR-2 to 2,982 and baseline-4 to 2,173 (draw by time-up).

## 4. Assumptions used for the design items the Rules Reviewer left open (per #254)
Each is a scratch choice, not a rule. All are in `pt7.py` (`guard_hit`, `gupdate`, `gdecide`, `contacts`, `sword_meets`).
1. Guard traps and falls (R-V30): lethal, instant `knock_out` as today (#254). Unchanged code path. In these development games a trap or fall downed a guard 0 times in base (guards downed by lunge: 183 + 209 = 392 = total), so the measurements are insensitive to this item.
2. Push direction: along the attacker's facing, 1 cell, if `cell_free_for_guard`; else no push. Applied to a lunge hit and to a thrown sword (direction of flight).
3. Post range: a push may leave c0..c1. A guard pushed out sets a flag; after it has lost sight and sheathed, it turns and walks back one step at a time (patrol pace) while the next cell is free; if blocked it pauses 12 frames and retries. Chasing guards already leave their post today; they are not given the return walk (only pushed guards), to avoid changing existing behaviour.
4. Hit reaction: a non-lethal hit cancels action and attack, sets 12 frames of invulnerability (R-V06) and a 12-frame stun in which the guard does nothing; its attack cooldown keeps running; stance and sword state are kept; no new observation field.
5. Hit from behind: the attacker is behind when it faces the same way the guard faces. After the stun the guard turns (`TURN` frames) and then acts under the normal rules (sees the attacker, draws, chases, lunges).
6. Thrown sword on a standing guard costs 1 heart (not a knock-out); deflection by the guard's stance as today.
7. Zero hearts: `knock_out` (downed, uniform takeable); hearts 3 or 2 at spawn, per variant. Hearts are invisible to every seat (no observation or encoder change).
8. Protection: a lunge or thrown sword on a knocked-down rival or guard is a spent no-op (no damage, no push, no pushback on the attacker, no invulnerability, no disguise change). Kick or sweep on a body already down does nothing. Knockdown protection stays 9 contact frames (counter 10).
9. Roll: `Duel.rng.randrange(4) == 0` once per applied knockdown (kick or sweep) of a drawn Rival, order cancel, roll, `drop_sword` (its own `choice((1, 2))` follows), then set the counter. A sheathed or disguised rival, a guard, a blocked knockdown and a refused re-knockdown never roll.
10. Not modelled: the counter-disarm leak the RR and TL flagged (not reproduced); interplay of the guard's new invulnerability with a kick or sweep (guards are knocked down regardless, as the RR asked); thrown-sword PT-4 and PT-5/6 changes (engine is the pre-PT-4/5/6 4568dbf, so every number is also pre-PT-4/5/6).

## 5. What this means for the TR-2 evaluation and for the baseline (descriptive, not a recommendation)
- Every TR-2 development number (TR-2-V, SD-1, TR-2-I) and every PT-456 scratch number is now doubly stale: before R-V22a and PT-4/5/6, and before PT-7. Permitted wording is that of PT-456-eval section 2, extended: "measured on engine 4568dbf, before PT-7".
- PT-7 hits the sealed policy harder than anything in PT-456. At 3 hearts TR-2 would score 331 W / 43 D / 178 L on these 552 development games against 532 / 10 / 10 today; at 2 hearts 325 / 39 / 188. TR-1 falls less in wins but gains losses (3 to 131 or 126). The scratch ordering "TR-2 beats TR-1 on losses and wins" in base (10 versus 3 losses, 532 versus 393 wins) becomes TR-2 178 or 188 losses versus TR-1 131 or 126, with wins 331 or 325 versus 277 or 255; it changes shape and I label it an approximation of two fixed policies against non-adapting opponents, not a ranking.
- The baselines are changed too. Baseline-4 against itself is symmetric by construction and stays near 35 / 10 / 35; but the weapon baseline gains (37W to 52W, mean frames 750 to 415 at v250) and the disguise baseline loses (33W to 25W at h3): a PT-7 engine changes which scripted opponent is hardest. Any baseline-4 reference in the H7 rule (W minus L at least the reference, 16 games) must be recomputed on the final engine.
- The stalemate regime: if only the damage protection were applied (d_prot) most games time out. The roll is what restores decisive games, so the 25 percent figure is the load-bearing balance number. It was not tuned here; at 25 percent a drawn rival is disarmed in about one of four knockdowns, and the measured 26.4 percent is the roll behaving as specified.
- TR-2's learned strategy (sweep then stab, 906 hearts on downed rivals, 69% of its damage) is the one the rule removes. Without retraining it still sweeps (act_subj_SWEEP 1,258 in v250) but then wins by trading standing hits at even odds (705 versus 704 hearts). This is an out-of-distribution measurement of a sealed policy; nothing is proposed for training here (#189, #192).
- The uniform route: TR-2 almost never took it (5 in 552 games), so TR-2's own "disguise use" does not move; TR-1 and the disguise baseline move strongly (83 to 52 or 43; 24 to 6 or 10). If the report's goal "disguise as a viable plan" holds, 3 hearts weakens it more than 2 hearts, but both weaken it markedly against today's one-hit guard. That is a balance question for Saad, not a measurement result.

## 6. Open questions the measurements cannot answer (for the orchestrator to take to Saad)
- Whether the 25 percent roll, the 3-heart or 2-heart guard and the 9-frame protection are the numbers wanted. The data above say how the three move the sealed policy, the control and the baselines; they do not say which is right.
- Whether the sealed TR-2 stays the H7 candidate on a PT-7 engine, or whether to retrain (Saad's decision; the frozen candidate rule #192 would apply).
- Whether the dive-kick (#252) needs a fix and a rebalance together with PT-7: no controller kicks, so none of this measures it.
- Whether stuck guards that cannot return to post (16 TR-2 games here, a 12-frame pause loop) are acceptable or need a tuned rule.

## 7. Known limitations
- Monkeypatch approximation of the design as I read the decisions; no real implementation exists. The real fix may order effects or place the roll differently.
- Pre-PT-4/5/6 engine. Opponents do not adapt. One seed per policy arm. Reduced sampled replicates (5 and 2). No confidence intervals; all counts are descriptive. The sampled-problem block sits on four starts.
- Scripted subjects are measured on the 80 conditions, subject on the condition's seat, one seed, baseline-4 opposite; the baseline-4 subject versus baseline-4 is a mirror, not a strength measure.
- "Guard-engaged frames" and "hearts lost to guard hits" are counted from the trusted engine state, not from any seat observation. The policies' observation, encoder and action interface are unchanged by construction (hearts and the roll are not in any field).
- The per-start breakdown (which starts move) was not computed.
- Variants d_prot and d_noreko are identical in every counter I looked at; I did not investigate whether anything else differs.

## Acceptance criteria to evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | How often TR-2, TR-1 and the baselines strike downed rivals, and how much win rate depends on it | Met | section 1 (table and decomposition) |
| 2 | Scratch approximation of #250/#251 (no damage to downed, no re-knockdown, 25% per knockdown on drawn, guards 3 hearts, standing combat, same protection) | Met | section 4, variants v250, v251h3 |
| 3 | Effect on guard defeats, uniform acquisition, disguise use, navigation past guards, W/D/L and length | Met | sections 2, 3 |
| 4 | Flag open items (guard trap/fall, push direction, post range, hit reaction) with assumption | Met | section 4 items 1 to 5 (superseded by #254 as stated) |
| 5 | #254: both 3-heart and 2-heart guards compared on acquisition, guard combat, navigation, TR-2 strategies | Met | sections 2, 3, 5 |
| 6 | Read-only, no training, no weights, no heldout, no H7 | Met | none touched; no optimiser step; `agents/rl/weights/**` unchanged |

## Tests run
```
uv run --frozen --all-extras pytest -q -rfs      (clean committed tree at 4568dbf; no code changed)
3793 passed, 34 skipped, 11 xfailed, 10 warnings in 610.75s (0:10:10)
```
The measurement scripts are scratch and were not part of any test.

## Findings
- [major, design consequence] The sweep-then-stab line carries most of the policies' and scripted controllers' wins (section 1: 69% of TR-2's damage, 32% of its wins' last blows). Removing it alone converts about 80 percent of TR-2's wins into time-out draws; the 25 percent roll, not the protection, restores decisive games. Reproduced: section 1 table.
- [major, design consequence] PT-7 as measured flips TR-2 from 10 losses of 552 to 178 or 188 (and TR-1 from 3 to 131 or 126). TR-2's lead over TR-1 on losses disappears under the approximation. Descriptive, one seed each.
- [minor] Guard hearts reduce uniform acquisition to 63 percent (3 hearts) or 52 percent (2 hearts) of base for TR-1 and to 27 to 36 percent of base for the scripted baselines. 2 hearts recovers a part of it for the baselines.
- [minor] Pushed guards that cannot walk back stay out of post (16 games). The #254 "if reachable" fallback leaves a stuck guard.
- [note] Re-knockdown never occurred in base play by any of the six controllers; the rule matters only as a stall source in v250 (640 refused in 3 games).
- No leak reproduced or searched for here (no observation change).

## Unresolved findings
The balance and candidate questions in section 6; the unreproduced counter-disarm leak (RR/TL); the missing per-start breakdown.

## Requested next action
Orchestrator: take sections 1, 5 and 6 to Saad with the numbers for the 25 percent roll and the 2- versus 3-heart guard. If PT-7 is approved, Tech Lead implements with failing tests first (the RR list), then Evaluation Specialist re-measures on the real fix with both policies and the baselines (the runner `pt7.py` here is the template; blocks and seeds as in section "Games measured", then the full TR-2-I replicate counts). QA checks the base reproduction (instrumented base equals PT-456 greedy-b4) and the section 1 and 2 tables.

## Student decision required
For Saad's information, not answered here: roll percentage and guard hearts (2 or 3); whether the sealed TR-2 remains the candidate on a PT-7 engine or is retrained; how the dive-kick fix and PT-7 are sequenced.
