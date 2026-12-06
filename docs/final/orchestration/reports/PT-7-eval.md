---
handoff_id: HO-PT-7-eval-evaluation-specialist
task_id: PT-7-eval
date: 2026-12-06 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-7-eval.md@ac3aaba; reports/PT-7-ML.md@6be53c1 (ml/PT-7-ML); reports/PT-7-RR-rules-reviewer.md@main (ac3aaba); reports/PT-456-eval.md@dc649e4; DECISIONS-2026-11-28.md #248, #250, #251, #254 (at ac3aaba)
source_branch: gate/PT-7-eval
source_commit: 6be53c1 (base; engine identical to 4568dbf, the ML commit adds only its report; this commit adds only this report)
reviewed_commit: 6be53c1
verdict: ACCEPT WITH NOTES
scope: Gate 2 assessment of the PT-7 design (knockdown protection, 25 percent disarm roll, guard hearts, guard combat) for TR-2, the baselines, disguise boundaries and H7. Measurement of a monkeypatch approximation only; PT-7 is not implemented.
next_action: Orchestrator takes sections 2 to 7 to Saad before any PT-7 implementation; Tech Lead and Bug Fix need the leak tests in section 4; Evaluation Specialist re-measures on the real fix (section 8).
student_decision_required: yes
---

# PT-7-eval: Evaluation Specialist report

Status: done. No training, no optimiser step, no weights change, no `evaluation/heldout/**` file opened, no H6/H7 execution, no paid call. Every number is a development-start policy or scripted run on engine 4568dbf with the ML Agent's scratch monkeypatch. It is not the real fix and no number here is a claim about a shipped engine. No tests were added: the leak tests in section 4 test code that does not exist yet, and I may not write production tests for unimplemented code.

## Work completed
1. Independently re-ran a sample of the ML scratch measurements from my own worktree with the ML's unchanged `pt7.py` (section 1): 720 games, all identical.
2. Checked the ML assumptions against #254, item by item (section 2).
3. Recomputed from the ML raw rows (not from its tables) the TR-2 dependence on downed-rival strikes and the per-set split against the existing greedy loss caps (section 3).
4. Read the observation builder and the guard code for the hidden-information boundary (section 4).
5. Assessed TR-2 as an H7 candidate on a PT-7 engine, 3 versus 2 guard hearts, the baseline references, and combined H7 implications with PT-4/5/6; wrote the re-measurement plan (sections 5 to 8).

## Paths
- This report only. Scratch (outside git): `/private/tmp/claude-501/s/244113509349/scratchpad/pt7eval/` (`out_*.json` my reruns, `cmp.py`, `an.py`, `an2.py`, `sym.py`). The runner is the ML's `/private/tmp/claude-501/s/244113509349/scratchpad/pt7/pt7.py`, unmodified.
- Engine, encoder, trainer, weights, H6/H7 files: not touched.

## 1. Independent re-run of a sample of the ML measurements
Command, from my worktree at 6be53c1: `uv run --frozen --all-extras python -I .../pt7/pt7.py OUT VARIANT SUBJECT BLOCK`. Compared by game id: result, frames, final state hash and every event counter.

| Cell | Games | Identical (result, frames, hash) | Identical counters | W / D / L (mine) |
| --- | --- | --- | --- | --- |
| base, TR-2, greedy-b4 | 80 | 80 | 80 | 79 / 0 / 1 |
| d_prot, TR-2, greedy-b4 | 80 | 80 | 80 | 13 / 63 / 4 |
| v250, TR-2, greedy-b4 | 80 | 80 | 80 | 41 / 13 / 26 |
| v251h3, TR-2, greedy-b4 | 80 | 80 | 80 | 51 / 6 / 23 |
| v251h2, TR-2, greedy-b4 | 80 | 80 | 80 | 50 / 9 / 21 |
| v251h3, TR-1, greedy-b4 | 80 | 80 | 80 | 45 / 20 / 15 |
| v251h3, baseline-4 subject (80 conditions) | 80 | 80 | 80 | 36 / 8 / 36 |
| v251h3, disguise subject | 80 | 80 | 80 | 25 / 8 / 47 |
| base, weapon subject | 80 | 80 | 80 | 37 / 9 / 34 |

720 of 720 games reproduce. The ML tables for these cells stand as measurements of the scratch approximation. I did not rerun the 552-game blocks (sampled-problem, sampled-collateral); those remain the ML's counts, checked here only for internal consistency (the sample totals match the section 3 and 5 figures). The whole sample ran in about 2 minutes on this machine, so the full re-measurement plan in section 8 is well under the 10-minute block limit for TR-2 and the scripted subjects.

## 2. The ML assumptions against #254
| #254 item | ML treatment | Assessment |
| --- | --- | --- |
| 1 lethal traps and falls keep instant death for guards | unchanged code path | Matches. Insensitive here: 0 trap or fall guard deaths in 552 base games by either policy, so the development data cannot test it. |
| 2 push away from the attacker regardless of guard facing; may leave the post; return if reachable; no teleport, no invisible barrier | push along attacker facing, 1 cell, if free; return walk only for pushed guards; stuck guard pauses 12 frames and retries | Matches in intent. Open point: 601 `guard_return_blocked` events in 16 TR-2 games. A guard that cannot return stays off post. That is the "if reachable" case, but a repeating 12-frame retry is visible behaviour and the real rule must say what a permanently stuck guard does (section 4). |
| 3 attacked from behind: turn and engage after recovering | stun 12 frames, TURN, then normal rules | Matches. 388 events in 276 TR-2 games at 3 hearts. |
| 4 three hearts provisional, consider two | both measured | Matches (section 6). |
| 5 keep the nine-frame protection, correct the docs, do not change the counter | protection through 9 contact frames, counter 10 | Matches. Note for the docs: `KNOCKDOWN_FRAMES = 10` and protection covers 9 of those frames, so a downed body is struck-proof for essentially its whole lie-down. That is why section 3 behaves like "no damage to a knocked-down body". |
| 6 counter-disarm fix approved | not modelled | **Gap.** The RR and TL flagged it; the ML did not reproduce or model it. The numbers therefore omit whatever it changes for scripted controllers and TR-2 (counter-disarm is a windup-phase event between two armed rivals, so it does touch every armed standing exchange). Direction and size unknown. State this on every PT-7 number. |
| 7 guard health in no observation, no disguise tell | hearts kept in `Guard.__dict__`; no observation change | Matches by construction in the scratch; the real implementation needs the tests in section 4 (the `vars(self)` snapshot is the trap). |

Also not modelled and not in #254: the dive-kick (#252, pending); PT-4/5/6 (the engine is pre-PT-4/5/6). Consequently every PT-7 number is also a pre-PT-4/5/6 number.

## 3. TR-2's dependence on striking downed rivals
Recomputed from the ML raw rows (base, 552 games): TR-2 hearts dealt on a downed rival 906 (`heart_on_downed_subj`) against 400 on standing rivals (69 percent); 169 kills on a downed rival (`kill_subj_on_downed`), 32 percent of its 532 wins' last blows. These match the ML section 1.

What the dependence is. The PT-7 protection removes damage to a body for its whole lie-down. It does not remove the sweep. TR-2 still sweeps (about 13 per game) and the knockdown becomes a 25 percent disarm chance (when the rival is drawn). So TR-2's learned plan, "sweep, then stab while down", becomes "sweep, then wait or fight standing". Evidence on my own sample, greedy-b4 only, TR-2:

| Variant | train 64 W / D / L | V7 16 W / D / L | all 80 | mean frames |
| --- | --- | --- | --- | --- |
| base | 64 / 0 / 0 | 15 / 0 / 1 | 79 / 0 / 1 | 677 |
| d_prot (no damage to a downed body, no roll) | 12 / 50 / 2 | 1 / 13 / 2 | 13 / 63 / 4 | 3,002 |
| v250 (plus 25 percent roll, rivals only) | 32 / 11 / 21 | 9 / 2 / 5 | 41 / 13 / 26 | 977 |
| v251h3 | 40 / 4 / 20 | 11 / 2 / 3 | 51 / 6 / 23 | 768 |
| v251h2 | 41 / 6 / 17 | 9 / 3 / 4 | 50 / 9 / 21 | 806 |

- Of the 79 greedy base wins, 63 become time-out draws under protection alone: a win that rests on stabbing a downed body. That is the same 80 percent the ML found over 552 games. It is a measure of reliance by this fixed policy, not of its skill.
- The decisive-game regime comes back only through the 25 percent roll, and then TR-2 loses its edge: with guard hearts it loses 23 and 21 of 80 greedy games, 20 of the 64 training combos at 3 hearts (the existing greedy loss cap is 1 of 64 and 2 of 16).
- Starts as the unit (D2): base has 1 start of 40 with a non-win; at 3 hearts, 20 of 40 starts have a non-win. The effect is not confined to a few starts. That differs from PT-6 (structural at a few starts) and means a "per-start" excuse is not available here.
- Fallbacks: 0 in my 720 games (the `fallbacks` field is recorded). Not a source of any result above.
- TR-1 (control) at 3 hearts, same block: 45 / 20 / 15 over all 80 against its base 73 / 6 / 1 (PT-456-eval), so the control also moves, less in losses (15 versus 23).

## 4. Disguise information boundaries and leak checks
Read at 6be53c1: `pop/versus.py` `observe` (1225 to 1290), `_contacts`/`_hit` (1064 to 1160), `pop/guards.py` `snapshot`, `agents/rl/encoder.py` figure inputs. PT-7 is not implemented, so what is checked is the design and the places a new field would leak.

Leak findings: none found. Probed:
- Guard health. No observation field carries it. `observe` emits per guard `kind, row, col, facing, posture, stance, armed, motion` and nothing else; the encoder reads only those. Posture strings stay `standing`, `knocked_down`, `downed`.
- **Trap for the implementer (not a leak today).** `Guard.snapshot()` is `vars(self)` minus underscored names (`pop/guards.py:188-189`). A new public `hearts` attribute enters the trusted snapshot automatically, hence traces, state hashes and `tools/rl/env.py:243` (training-time reward view). That is trusted state and acceptable, but then (a) a test must prove `hearts` is in no observation or `display_view`, and (b) every recorded state hash changes (section 7). Name the attribute with a leading underscore or keep it in a side table if the Tech Lead wants it out of the snapshot; that is the Tech Lead's decision.
- Disguise tell on a struck figure. Today a lunge on a guard knocks it out (`downed`); a lunge on a disguised rival ends the disguise (R-V21, `_hurt`), and the figure then reads `kind: rival`. After PT-7 a struck guard stays `kind: guard` and survives, and a struck disguised rival becomes `rival`. The information gained by the attacker ("a figure that stays a guard after a hit is a guard") is the same bit it gets today ("a figure that falls `downed` is a guard"). I found no new tell in this, but the implementation must keep the two reactions free of any field the other lacks. Specifically:
  - the hit reaction of a guard (12-frame stun, push) must be shown with the same `motion` and `posture` vocabulary a rival's hurt reaction uses, or none; no new `motion` effect names outside `GUARD_MOTIONS` and the existing mask;
  - a disguised rival that is knocked down must still read `knocked_down` with `kind: guard`, as a guard does;
  - a pushed guard that cannot return to post (the stuck case) is visibly a guard that repeats a pause every 12 frames. A disguised rival that stands still would not repeat a pause pattern; this is a weak tell and should be avoided by letting a stuck guard hold still (no retry pattern) or by documenting it as accepted. I did not reproduce it as a tell on any seat; it is a design risk.
- Indirect channels. List order: figures are sorted by every observed field (existing GATE-T01 L2 fix); a surviving guard's id is not exposed. Counts: the encoder counts nothing new. Error text and `last_result`: the `last_result` dict is the seat's own action result, unchanged. Logs and replay: the trace carries seat actions only.
- Reward-shaping view (`on_frame`) reaching inference: not changed; shaping reads training-time data only (not touched, no retraining).
- A hit on a protected guard that does nothing (no-op, no push, no invulnerability) must be indistinguishable in the observation from a hit on a protected disguised rival. By #251 both are the same rule; the test below pins it.

Required tests for the implementation (I may not write them; Tech Lead / Bug Fix to add, Evaluation to re-check at the fix sha):
1. The key set of a `guard` figure and of a disguised-rival figure in `obs["figures"]` is identical, and no key or value contains a heart count; the `obs` of a seat is byte-identical across two games that differ only in guard hearts (3 versus 2) at every frame in which no guard has been hit.
2. After a non-lethal guard hit, the guard's figure fields use only the existing vocabulary, and an `obs` from a game with a 3-heart guard and from a game with a 2-heart guard that took the same hit (not lethal in either) are identical.
3. A lunge or thrown sword on a knocked-down disguised rival and on a knocked-down guard produces identical observations for the attacker (both no-ops).
4. The roll does not alter any observation field other than through the existing `armed`/`stance`/`sword` fields it changes anyway; a sheathed or disguised rival consumes no `rng` draw (determinism of the stream).
5. `display_view` and the web seat message never contain `hearts` (a source scan plus a state test).
6. A stuck pushed guard behaves as specified (hold or retry) and the figure fields while it does are within the guard vocabulary.

## 5. Is TR-2 still a meaningful rival and H7 candidate on a PT-7 engine (described, not decided)
- Provenance and weights are unchanged and valid: `254690a8...6ebab`, last weights, no checkpoint chosen by score, observation, encoder and action interface unchanged by PT-7.
- Its learned strategy is the one the rule removes. On the approximation it still plays (no fallbacks), it still beats TR-1 on wins in the large blocks (ML: 331 versus 277 at 3 hearts) but not on losses (178 versus 131). On my greedy-b4 sample the same ordering: wins 51 versus 45, losses 23 versus 15. The base ordering "TR-2 strictly stronger than TR-1" does not hold on the approximation. Both are fixed policies against non-adapting opponents, so I label this descriptive, not a ranking.
- As a *rival* in the game (an opponent that plays with human seats) TR-2 would still be a working agent: it moves, fights, never errors, plays full-length games; it is weaker against a scripted opponent and is exposed in the way the engine design intends (the sweep-then-stab trick is gone). That is a statement about play, not a strength claim.
- As an *H7 candidate* three facts matter and are Saad's to weigh: (1) the evidence used to select it (TR-2-V, SD-1, TR-2-I) was gathered on a rule set that PT-7 changes more than PT-4/5/6 did; (2) under the approximation the greedy loss caps (1 of 64, 2 of 16) would be exceeded by about 20 times at 3 hearts; (3) the H7 rule is unchanged (FAIL if the Wilson upper bound of score/16 is below 0.5; ACCEPT needs lower bound at least 0.25, at least 4 wins, W minus L at least the reference). TR-2 at 3 hearts scores about 0.68 of 80 greedy games against baseline-4 on development starts (51 wins plus half of 6 draws, over 80) which is not near the FAIL line, but that number is one seed, one opponent, a scratch engine, and I do not turn it into an H7 forecast.
- If the final engine is PT-7, the sealed TR-2 is a candidate whose development record is stale, not one that has failed. Whether to keep it (re-measure and disclose), or to retrain (which would make H7 wait for a new frozen candidate, #192), is Saad's decision (#254 forbids retraining without further approval).

## 6. Three versus two guard hearts: acquisition, combat, navigation
All from the ML tables (my sample reproduces the TR-2 greedy cells) plus my greedy-b4 check:
- **Disguise acquisition.** Uniforms acquired by the scripted baselines: 22 (base), 6 (3 hearts), 8 (2 hearts) for baseline-4; 24, 6, 10 for the disguise baseline. TR-1: 83, 52, 43. So 2 hearts returns somewhat more uniforms than 3 for the scripted controllers and fewer for TR-1 (small counts, a reversal I do not interpret). Both are far below a one-hit guard. TR-2 itself barely used the uniform (5 in 552 games), so its numbers do not move. Median first uniform for baseline-4: 153 (base), 333 (3), 277 (2).
- **Guard combat.** Guard-targeting-subject frames per game for TR-2: 10 (base), 190 (3), 147 (2). Hearts lost to guard hits for the disguise baseline: 0.66, 1.10, 1.00. The difference between 2 and 3 hearts is smaller than that between either and today's guard, in every counter the ML lists.
- **Navigation.** Time in guard rooms 4 and 5 per game for TR-2: 207, 328, 306; TR-1: 513, 300, 317 (TR-1 spends less time there because it acquires fewer uniforms). 16 TR-2 games have stuck guards.
- **Outcomes.** TR-2 over 552 games: 331 / 43 / 178 at 3 hearts, 325 / 39 / 188 at 2; greedy-b4 sample 51 / 6 / 23 and 50 / 9 / 21. No consistent separation between 2 and 3 in win-rate terms. The one measured difference that favours 2: shorter guard fights and more uniforms for the scripted disguise baseline.
- Whether "disguise as a viable plan" is a goal and how viable it must be is a design question. The data say both values depress it markedly against today's one-hit guard; 2 hearts depresses it less. I do not recommend a number.

## 7. Baseline references that must be recomputed, and combined H7 implications with PT-4/5/6
Recompute on the final engine (any engine containing PT-7), development starts only:
1. The baseline-4 symmetry reference for H7 (W minus L). On the approximation it is 0 by construction in the pooled counts: baseline-4 subject 35/35 (base), 32/32 (v250), 36/36 (h3), 32/32 (h2). The pairing of the two seat reads per start is not a mirror even in base (16 of 40 starts read win/win from the two seat sides) so I would not rely on a mirror argument, only on the recorded pooled count and on a determinism replay as in PT-456-eval section 6. The PT-456-eval determinism check (40 of 40 identical replays) must be redone because the roll consumes `Duel.rng` and changes the stream.
2. All scripted-baseline strengths. PT-7 reorders them: the weapon baseline gains (37W to 52W at v250), the disguise baseline loses (33W to 25W at 3 hearts). The ML's "which baseline is hardest" statement holds only on the approximation. Any statement of the form "TR-2 beats the strongest baseline" needs a fresh strongest-baseline determination.
3. Stalemate reference (disclosure 5) and the draw-halving criterion. d_prot shows what a stalemate regime looks like (63 of 80 greedy draws); the roll removes it, so draw counts depend on the roll number. Recompute and name the roll value.
4. The six TR-2-V criteria and the greedy loss caps (1 of 64, 2 of 16). Not claimed to hold or fail; they would fail on the approximation. Criteria are not edited here.
5. The determinism and replay record. Every recorded trace that includes a knockdown of a drawn rival, a guard hit, or a lunge on a downed body diverges (the roll draws from the stream, guards survive, hearts enter the snapshot), so recorded T44 and TR-2 traces will not reproduce. This extends the loss already accepted for R-V22a (#232) and the PT-4/5/6 extension in PT-456-eval; it must be recorded, not hidden.

Combined H7 implications with PT-4/5/6 (description). The H7 candidate commit C must descend from f1b3c13, the PT-4, PT-5, PT-6 fixes and PT-7 (and the dive-kick resolution if any). Disclosure 7 must then list all of them as rule changes after development evidence: PT-4 (swords cross rooms, exposure not leak), PT-5(a) (gate-closing truncation), PT-6 (impalement on push), PT-7 (knockdown protection, 25 percent disarm roll, guard hearts and combat). Combined direction on the sealed TR-2, each measured separately and never together: PT-6 hits TR-2 at a few structural starts (p11l, V7-5/B); PT-7 hits it broadly (about half of starts). The two are independent scratch approximations, so their joint effect is unmeasured and may not add; the first real number is the re-measurement on C. The training-budget confound (disclosure 4) gains: the policy was never trained against protection of downed bodies, the roll, hearted guards, impalement, gate truncation or cross-room swords. The H7 authorisation elements and the single-claim rule are unaffected. Whatever Saad decides about TR-2, H7 stays unrun until one frozen final candidate on one commit exists (#192).

## 8. Re-measurement plan on the final engine (every block under 10 minutes; no training)
Commit C' = the real PT-7 fix together with R-V22a and PT-4/5/6 (and the dive-kick fix if approved). Development starts only.
1. Reproduction gate first: on C' with PT-7 switches in their base position (if the implementation has them) or on the PT-456 commit, the instrumented base must reproduce the PT-456 greedy-b4 games exactly (the ML did this at 4568dbf: 80 of 80). Without a switch, compare to the monkeypatch and report every divergence.
2. Policy blocks, TR-2 and TR-1 on C', same seeds (greedy 10,000; sampled 60,000 to 60,019 for TR-2-I replicates): greedy-b4, greedy-spec, greedy-lurk, greedy-wait, sampled-problem, sampled-collateral, sampled-lurk. Measured sample time: TR-2 greedy-b4 80 games about 15 s (this task), so TR-2 full battery about 6 minutes (PT-456-eval); TR-1 estimated 20 to 30 minutes, run as separate blocks in parallel, each under 10 minutes.
3. Scripted subjects (baseline-4, disguise, weapon, lurk) on the 80 conditions: about 10 s each, measured here.
4. Both guard-heart values as two engine configurations if Saad has not chosen, otherwise the chosen one. Same for the roll value if it is parameterised. Run the pairs in the same blocks so the comparison is paired.
5. Counters kept as diagnostics: strikes and kills on downed bodies (expected 0 by the rule: a check that the protection holds), rolls and successes per knockdown (expected near 25 percent over thousands, report the Wilson interval), guard downs, uniforms, guard-engaged frames, stuck guards, refused re-knockdowns.
6. Tables by start as well as pooled (D2: start is the unit; the sampled blocks sit on four starts).
7. Leak checks of section 4 re-run at the fix sha, plus the existing boundary tests (`tests/test_leakage.py`, `test_online_boundary.py`, the `test_eval_*_boundary.py` family).
8. Local inference latency (decision time of the stdlib policy) re-measured only if the encoder or weights change; PT-7 changes neither. A decision-time number is not needed for PT-7; aggregate throughput is reported as in PT-456-eval.
9. Report every game including draws and aborted ones, with Wilson intervals where a rate is claimed, and label every number "measured on commit C'".

## Leak findings
None found. Probed: figure fields and posture strings in `observe`, the encoder's figure inputs, the guard `snapshot` via `vars(self)` (trap named in section 4), sort keys for list-order leaks, `last_result`, `display_view` imports, the hit and protection effect order for a guard versus a disguised rival. PT-7 is not implemented, so the cross-case tests in section 4 are the gate.

## Baseline fairness
The scripted baselines see the same observation and legal list as the policy and are unaffected in interface by PT-7. PT-7 changes their relative strength (weapon baseline up, disguise baseline down, section 7). New asymmetry to disclose: baselines do not adapt to the roll or to hearted guards (they keep striking downed bodies, which is a no-op), exactly as TR-2 does not. Neither side learned the new rules, so the comparison is fair in that sense and uninformative about learning. The counter-disarm fix (#254 item 6) is not modelled and may change baseline competence.

## Reward and training method
Not touched; nothing was trained. The sealed weights are the last weights, no checkpoint chosen by score. The reward and shaping code was not read for PT-7 effects beyond the snapshot point in section 4. A retrained policy would need the real engine in `tools/rl/env.py`; that is Saad's decision (#254, #192).

## Checkpoint reproducibility
TR-2 `agents/rl/weights/ppo-scroll-run-3.json` loaded with `254690a8...6ebab` through `E.load_checkpoint`; TR-1 at `/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-run-03ead03/tools/rl/logs/scroll-run-2/weights.json` with `a6fac3c8...eb45` (a wrong hash is refused). My 720 reruns are bit-identical to the ML's, so the same weights and seed give the same traces. Pure-Python versus numpy parity not re-run (no weights or inference change).

## Train / held-out separation
Unchanged and not touched. I read no `evaluation/heldout/**` file and no H6/H7 number; the development set used is `tr2_eval` conditions (40 starts: 32 training, 8 V7). The scratch imports only the start lists via `tr2_eval`. No tuning against any held-out scenario. A note: the roll, hearts and protection values must not be chosen by looking at H7 results; they are design decisions made before any H7 run.

## Evaluation validity and confounds
- One training seed per arm, two arms, development starts only. One game seed per condition; opponents do not adapt; replicates of a start are not independent. My sample is greedy-b4 (80 games) per cell, so I give counts, not intervals (Wilson intervals on 80 correlated games would overstate precision).
- The variants are a monkeypatch of the design as the ML read it, on a pre-PT-4/5/6 engine, without the counter-disarm fix. The real implementation may order effects or place the roll differently.
- Confound: nearest-figure targeting and two tuning starts (existing). New confound: "TR-2 loses to hearted guards' stalemates" and "TR-2 loses to the roll" cannot be separated from "TR-2 was never trained under these rules".
- The H7 denominator stays 16; the effects here are broad enough to change the expected H7 score, which cannot be estimated without opening H7 (forbidden).

## Local inference performance
Not remeasured: no inference, encoder or weights change. Measured aggregate only, this machine (Darwin 25.5, 10 cores, several jobs in parallel): TR-2 greedy-b4 80 games in 13 to 28 s with the PT-7 scratch variants (the whole game loop including baselines), which is well inside the 6-frame cadence in aggregate. This is throughput, not per-decision latency; the last per-decision numbers predate this task. Browser build not checked.

## Replay and fallback
No replay used as evidence. Recorded traces that include a knockdown of a drawn rival, a guard hit or a downed-body strike will not reproduce on a PT-7 engine (section 7, item 5); this extends the already accepted loss and must be stated. The fallback path (`"source": "fallback"`) is not touched by PT-7. Fallback counts: 0 in all 720 games I ran. Not otherwise re-tested.

## Training-run readiness
Not ready for any training or H7 claim, and none is proposed. Required first: the real PT-7 fix on one commit with the tests in section 4; the re-measurement in section 8; Saad's decisions on the roll, guard hearts, the counter-disarm fix and the TR-2 candidate question. Estimated wall time of the re-measurement: about 6 minutes for TR-2 (measured at 4568dbf), about 20 to 30 minutes for TR-1 (estimated), under 2 minutes for the four scripted subjects (measured here), each block under 10 minutes.

## Acceptance criteria to evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Independently re-run a sample of the ML measurements | Met | section 1, 720 of 720 games identical |
| 2 | Check the ML assumptions against #254 | Met | section 2; one gap (counter-disarm, item 6) |
| 3 | TR-2's dependence on striking downed rivals | Met | section 3 |
| 4 | Is TR-2 a meaningful rival and H7 candidate on PT-7 (describe) | Met | section 5 |
| 5 | 3 versus 2 hearts: acquisition, combat, navigation | Met | section 6 |
| 6 | Disguise information boundaries, no new tells, leak checks | Met by reading; tests required for the implementation | section 4 |
| 7 | Baseline references to recompute; combined H7 with PT-4/5/6 | Met | section 7 |
| 8 | Re-measurement plan, blocks under 10 minutes | Met | section 8 |
| 9 | No training, no heldout, no H7 | Met | none touched |

## Tests run
```
No pytest run (report-only; measurement scripts are scratch outside git).
uv run --frozen --all-extras python -I .../pt7/pt7.py ... (9 cells, 720 games) -> all identical to the ML Agent's rows
python3 .../pt7eval/cmp.py, an.py, an2.py, sym.py -> tables in sections 1, 3, 7
```

## Findings
- [major, design consequence] PT-7 removes the sweep-then-stab line TR-2 depends on (69 percent of its damage, 32 percent of its wins' last blows). Protection alone converts 63 of 79 greedy wins to time-out draws; the roll restores decisive games but also the losses (greedy base 1 of 80 to 21 to 26 of 80). Reproduced: section 3, my own rerun.
- [major, design consequence] The effect is broad (about half of the 40 starts have a non-win at 3 hearts), unlike PT-6 which was structural at a few starts. The existing greedy loss caps would be exceeded roughly 20-fold on the approximation. Not a defect; it decides how TR-2-V and H7 evidence can be read.
- [minor, gap] #254 item 6 (counter-disarm fix) is not modelled in the scratch, so every PT-7 number omits it. State it on every figure.
- [minor, design risk] A pushed guard that cannot return to post and repeats a 12-frame pause is a weak visible tell and an unspecified behaviour; the real rule should say what a stuck guard does. Reproduction: ML `guard_return_blocked`, 601 events in 16 TR-2 games.
- [minor, implementation trap] `Guard.snapshot()` is `vars(self)`: a public `hearts` attribute enters traces and state hashes automatically (section 4). Tests 1 and 5 pin it.
- [note] No leak found; PT-7 is unimplemented, so the boundary rests on the six tests in section 4.
- [note] The "knockdown protection nine frames" documentation should say the knockdown lasts 10 frames and protection covers 9 of them (#254 item 5).
- No defect handoff to Bug Fix is raised, because nothing is implemented.

## Known limitations
- Everything under PT-7 is a scratch monkeypatch on a pre-PT-4/5/6 engine without the counter-disarm fix. One seed per arm. Opponents do not adapt. No intervals. My independent rerun covers 9 cells (720 games), not the 552-game sampled blocks. Per-decision latency and the browser build were not measured. The full pytest suite was not run (report only; the ML ran it at 4568dbf).
- The symmetry check in section 7 (item 1) shows the pairing is not a mirror even on the base engine; I did not investigate why (it may reflect how the condition list assigns the seat to the subject).

## Unresolved findings
The balance and candidate questions (roll, hearts, TR-2 as H7 candidate); the counter-disarm gap; the stuck-guard rule; the PT-7 leak tests.

## Requested next action
Orchestrator: when asking Saad about PT-7, quote sections 3, 5 and 6 and the counter-disarm gap. If PT-7 is approved, Tech Lead / Bug Fix implement with failing tests first and add the six boundary tests in section 4; Evaluation Specialist re-checks the leak tests at the fix sha and runs the section 8 plan.

## Student decision required
For Saad's information, not answered here: roll percentage; guard hearts (2 or 3); whether the counter-disarm fix is evaluated before or after the roll; whether the sealed TR-2 stays the candidate on a PT-7 engine or is retrained (#192); how a stuck guard behaves; sequencing with the dive-kick.
