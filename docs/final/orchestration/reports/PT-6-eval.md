---
handoff_id: HO-PT-6-eval
task_id: PT-6-eval
date: 2026-12-07
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-6-eval.md@859d1e8; docs/final/orchestration/reports/PT-6-impl-qa.md@003098e
source_branch: gate/PT-6-eval
source_commit: 003098e (base; the report commit is recorded by the receiver)
reviewed_commit: 706c125 (code d00e271, merge f6d20e6; measured at gate head 003098e, which adds only QA tests and its report)
verdict: ACCEPT WITH NOTES
---

# PT-6-eval: evaluation-specialist report (Gate 2)

Status: done. ALL RESULTS ARE PROVISIONAL (pre-PT-7); the final re-measurement runs after PT-7 on one
integrated commit (#272). Development starts only. `evaluation/heldout/**` was not opened, H7 was not run
or modified, nothing was trained, no `--live` call was made.

## Verdict
ACCEPT WITH NOTES. No leak, no determinism fault, no held-out reach, no fallback or policy error in 15,120
TR-2 games. Two notes need the orchestrator before the final re-measurement (section "Findings": N1, N2).

## Work completed
Read the brief and the QA handoff. Built `evaluation/pt6_eval.py`, which reuses `tr2_eval.play_game`
unchanged, adds the `-spk1` opponents and records the per-rival death reason. Ran the TR-2 checkpoint
(ppo-scroll-run-3, SHA-256 254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab, checked at
load; run-1 weights and a wrong SHA are refused) over the 80 development conditions (64 training combos and
16 V7 duels, 40 distinct starts, both seats), each against baseline-4, baseline-disguise and
baseline-weapon, greedy (1 game per condition) and sampled (20 seeds, 60000 to 60019, none used in training).
Three cells: engine 254aab7 x historical bots; candidate x historical bots; candidate x spk1 bots. Also
bot-against-bot rows and four labelled diagnostic ablations. Raw tables: `docs/final/evaluation/PT6-eval-results.md`.

## Paths
- `evaluation/pt6_eval.py` (new; evaluation only, no gameplay code touched)
- `tests/test_eval_pt6_eval.py` (new, 4 tests)
- `docs/final/evaluation/PT6-eval-results.md` (results, row-file SHA-256s)
- this report

Regenerate (each resumable, one process under 10 minutes; historical engine from a detached worktree at 254aab7
with `evaluation/pt6_eval.py` copied in):
`python -m evaluation.pt6_eval tr2 --engine LABEL --bots hist|spk1 --reps 20 --out FILE`,
`... bots --engine LABEL --out FILE`, `... report FILES`, `... detail FILES`.

## Acceptance criteria -> evidence
| # | Criterion | Met | Evidence |
| --- | --- | --- | --- |
| 1 | Historical engine x historical bots, labelled | Yes | Table A |
| 2 | Revised engine x historical bots | Yes | Table A |
| 3 | Revised engine x spk1 bots | Yes | Table A |
| 4 | TR-2 aggregate and per start; W/L/D, spike deaths, guard deaths, seat asymmetry (#264.7) | Yes | Tables A, B, C |
| 5 | Methodology for the 26 pending spk1 bars (propose, not set) | Yes | Section "26 bars" |
| 6 | H7 comparability, recommendation only | Yes | Section "H7" |
| 7 | Hidden info and determinism on the candidate | Yes | Section "Leak findings" |

## Table A: TR-2 against each bot set (80 conditions x 3 bots = 240 greedy games per cell)
Every cell: 0 fallbacks, 0 policy errors, 0 aborted. Wilson 95 % on games; the three bots play largely the
same game (93 to 105 distinct final states of 240), so the true n is nearer 80 conditions, and the intervals
are optimistic. Sampled-arm rows repeat conditions and are descriptive only.

| Cell (engine x bot set) | Greedy W / L / D | Win rate [Wilson] | TR-2 died by spikes | Bots died by spikes | Sampled arm (4,800) win rate |
| --- | --- | --- | --- | --- | --- |
| 254aab7 x historical | 234 / 6 / 0 | 0.975 [0.947, 0.988] | 0 | 18 of 240 | 0.967 |
| candidate x historical | 193 / 45 / 2 | 0.804 [0.749, 0.849] | 26 | 129 of 240 | 0.805 |
| candidate x spk1 | 166 / 71 / 3 | 0.692 [0.631, 0.747] | 46 | 50 of 240 | 0.705 |

Splits (greedy, candidate x spk1): baseline-4-spk1 54W 25L 1D; disguise-spk1 58W 21L 1D; weapon-spk1 54W 25L 1D.
Guard deaths of TR-2 (greedy): 0 on 254aab7, 0 on candidate x historical, 4 on candidate x spk1 (p04f; small throughout, lower bound).
Training set 142W 50L 0D (0.740, in-sample); V7 24W 21L 3D (0.500, the only out-of-sample part, 48 games).
Seat: A 83W 37L, B 83W 34L 3D (identical 0.692). Under the historical engine and bots seats are also equal (0.975 each).

What moved TR-2's numbers (greedy, historical bots, same 240 rows, paired): 193 stayed wins, 39 wins became
losses, 2 became draws, 6 losses unchanged. Moving to spk1 bots: another 27 wins became losses
(spk1 bots stop dying on spikes: bot spike deaths 129 to 50 of 240), 3 wins became draws.
A large part of the historical-bot win rate on the revised engine is the bot dying on spikes
(42 of 80 baseline-4 games), so that figure overstates TR-2; the spk1 figure is the fairer one.

## Table B: per start (greedy arm, baseline-4 conditions; both seats shown)
Not-won conditions of 80 (each start has two seats):

| Cell | Not won | Where |
| --- | --- | --- |
| 254aab7 x historical | 2 | V7-4 (A), V7-7 (B): stabbed |
| candidate x historical | 16 | spikes: p02f A+B, p04l A+B, p11f A+B, V7-3 A, V7-5 B, V7-6 A; stabbed: p15f A+B, V7-1 A, V7-4 A, V7-6 B, V7-7 B, V7-8 A |
| candidate x spk1 | 26 | spikes: p02f, p03l, p04l, p06l, p08f, p11f, p11l (each both seats), V7-3 A, V7-5 B; guard: p04f A+B; stabbed: p15f A+B, V7-1 A, V7-4 A, V7-6 B, V7-7 B, V7-8 A; draw: V7-1 B |

Start classes by wins versus losses over each group's rows: 38 positive, 2 neutral (254aab7); 30 positive,
5 negative, 5 neutral (candidate x historical); 24 positive, 10 negative, 6 neutral (candidate x spk1).
Spike deaths of TR-2 over all arms (candidate x historical, 562 deaths of 5,040 games): p04l 126, p11f 126,
p02f 90, V7-5 54, p01l 27, V7-3 25, V7-4 20, p03l 19. The first three starts are 60 % of them
(#262: "the three starts responsible"). In the sampled baseline-4 rows, p02f (A), p04l (A and B) and p11f (A and B) are lost 20 of 20.
With spk1 bots the list adds p08f 96, p11l 95, p03l 64 (977 deaths). TR-2 dies on these at frame 39 to 81
(median 81 over all spike deaths), that is, near the start.

Learned weakness or spawn disadvantage (#262, diagnostic only): on p04l, p11f, p02f both seats lose in the
same way, so it is the start, not the seat. A competent spk1 bot, playing both sides of the same starts, wins
p11f (210 frames) and p02f (104 frames) and survives to a guard on p04l (loses to a guard at frame 360); the
historical bot dies on spikes at frame 33 on p04l and p11f. So p11f and p02f are avoidable from the same
observation (the spike tiles are in the window), and TR-2's deaths there are a failure to avoid, not an
inherent spawn disadvantage. p04l is hard even for a spike-aware bot (guard). This does not say why TR-2 does
not avoid them: I have not checked what the training-time spike rule was, so I do not claim why; the observation contract does not change (#264.2).

Seat asymmetry (#264.7): aggregate none (greedy A 0.692 vs B 0.692 with spk1; 0.783 vs 0.825 with historical
bots, intervals overlap). Per start, the training starts are seat-symmetric (both seats lose together). Seat-
specific losses are only on the 16 V7 duels: V7-1 (A), V7-3 (A), V7-4 (A), V7-8 (A) lose as A only; V7-5 (B),
V7-7 (B) as B only; V7-6 loses on both (spikes as A, stabbed as B). V7 starts are asymmetric placements, so
this is start geometry, 16 duels, not a policy seat bias.

## Table C: attribution, diagnostic only (greedy, historical bots, 240 rows; not candidate results)
| Variant | W / L / D | Win rate |
| --- | --- | --- |
| 254aab7 | 234 / 6 / 0 | 0.975 |
| 254aab7 + the two PT-4 throw hunks only | 234 / 6 / 0 | 0.975 |
| candidate, spike hunks and downed-push hunk both reverted in memory | 234 / 6 / 0 | 0.975 |
| candidate, spike hunks reverted only | 201 / 30 / 9 | 0.838 |
| candidate, downed-push hunk reverted only | 208 / 30 / 2 | 0.867 |
| candidate | 193 / 45 / 2 | 0.804 |

The two reverts together reproduce 254aab7 exactly (same counts), so nothing else in the diff matters for
TR-2 here, and PT-4 changes nothing. The spike rules (R-V-PT6a/c) and the "a hit does not push a knocked-down
body" hunk of `Duel._hit` (R-V-PT6a, #259) each cost TR-2 about 11 to 14 points on their own. The downed-push
hunk is not a spike change, and the spike-aware bots do not touch it. That matters for #264.7: the drop in
TR-2's results is not all "spike deaths". Of the 45 greedy losses on candidate x historical, 21 are by stabbing (combat), 26 deaths are by spikes (two of them draws). I did not open the engine hunks' intent (R-V-PT6a text);
this is attribution by revert, not an explanation of why the push mattered (TR-2 may have relied on pushing
a felled rival away or onto spikes).

## Bot against bot (greedy, 80 conditions each, X is the first-named bot, causes are of X)
| Pair on candidate | X W / L / D | X died by spikes | Y died by spikes |
| --- | --- | --- | --- |
| historical vs historical | 37 / 37 / 6 | 29 | 29 |
| spk1 vs spk1 | 33 / 33 / 14 | 15 | 15 |
| historical (X) vs spk1 | 28 / 43 / 9 | 33 | 16 |
| spk1 (X) vs historical | 43 / 28 / 9 | 16 | 33 |

On 254aab7, historical vs itself: 35 / 35 / 10, 2 spike deaths. So the historical bot, on the revised engine,
kills itself on spikes in 36 % of mirror games, and a spk1 bot still does in 19 % (hit pushes, guard pushes,
landings), which confirms that spk1 corrects the planner, not every route (#268 limits it to that).

## Tests run
```
uv run --all-extras pytest -q -p no:cacheprovider tests/test_determinism.py tests/test_leakage.py tests/test_t28_leaks.py tests/test_traps_leaks.py tests/test_rl_encoder.py tests/test_t41_encoder.py tests/test_t28prep_encoder_view.py tests/test_pt6b_spike_aware.py tests/test_pt6_impl_r2.py
105 passed in 5.13s
uv run --all-extras pytest -q -p no:cacheprovider tests/test_eval_pt6_eval.py
4 passed in 0.19s
```
No full suite was run (QA ran it once on this commit: 4050 passed, 61 skipped, 38 xfailed; not repeated).

## Findings
No blocker or major.
- [minor, N1] The historical-bot results on the revised engine are not a valid baseline for TR-2 (opponent
  suicide: 129 of 240 bot deaths are spikes). They exist only as a labelled bridge. Any comparison or claim
  must be made against the spk1 bots, and reported with the engine SHA and bot version.
- [minor, N2] A large share of the fall in TR-2's win rate between 254aab7 and the candidate (17 points) comes from the
  downed-body no-push hunk alone (11 points when it is the only change), not from spikes (Table C). Reports that attribute the whole drop to spikes would be
  wrong. The final re-measurement should keep the two effects separate. After PT-7 (guards at two hearts) a
  third change joins; I recommend the same revert table be repeated then (the script supports it).
- [minor] `died:guard` and `died:stabbed` cannot separate a guard push onto spikes (counted as `died:spikes`);
  guard-related deaths are a lower bound. Fixing it needs engine bookkeeping (Tech Lead, not mine).
- [minor] The in-sample part (64 training combos) dominates the counts; only the 16 V7 duels are out of sample for
  the policy, and they are where it does worst (0.50 with spk1). Say "development" every time.
- Carried from QA, not re-tested: the `_spike_check` posture condition (QA note 1).

## Leak findings
none found. Probed: (1) observation schema and legal-action vocabulary hashed over 80 conditions x 12
decisions x 2 seats on 254aab7 and on the candidate: identical (67 key paths, 14 actions, same hash
2b0671d928fdfc8a); (2) `agents/spike_aware.py` overrides only `_enter` and receives the same observation as
the historical bots; (3) the leak, encoder, determinism and spike-aware tests listed above pass; (4) 15,120 TR-2
games with 0 fallbacks and 0 policy errors, so no inference path failed silently; (5) guard immunity to
spikes (#262) is a visible clue by decision, a standing guard is visible to everyone; (6) the death reason
exists only in the trusted snapshot read by my script, never in an observation.

## Determinism and replay
Same seed, same actions: two runs of the same greedy game gave the same `state_hash` and death causes
(`test_a_game_is_deterministic_and_records_a_death_cause`); greedy rows are deterministic, so 240 rows gave only
93 to 105 distinct states. The full-snapshot replay of a two-seat trace is covered by existing tests that passed;
I did not re-test replay fidelity beyond that, and a replay is not evidence.

## Baseline fairness
Historical baselines on the revised engine are no longer fair: they walk onto lethal spikes, which breaks the
"competent, avoids hazards" requirement (see N1). The spk1 versions fix only that assumption (#268) and are
the fair comparison; they still die on spikes in 19 % of mirror games through pushes and landings. The same
observation and macro affordances apply to TR-2 and to all bots.

## Reward and training method
n/a: no training, reward or trainer change. TR-2 weights unchanged (blob 8963f03b at both commits, QA).

## Checkpoint reproducibility
SHA-256 of the weights file recomputed: 254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab,
equal to the brief's. `load_checkpoint` refuses a wrong SHA (tested) and run-1 weights.

## Train / held-out separation
`evaluation/pt6_eval.py` names no held-out path (tested by source scan) and `tr2_eval.refuse_h7_path` rejects
any held-out path. Starts used: the 40 development starts. H6 and H7 were not opened or run. Sampled seeds
60000 to 60019 are the TR-2 development seeds, not held-out.

## Evaluation validity and confounds
Greedy rows are one deterministic game per condition and are the primary table; the sampled arm is for
descriptive sensitivity only. The three bots are mostly one game (93 to 105 distinct states of 240). Training
starts are in-sample. Death cause is read from the engine snapshot by a trusted observer. The ablations edit
nothing on disk (in-memory reverts in my script; the historical engine is a separate detached checkout). The
historical engine 254aab7 already lacks PT-4; "historical engine" here means the code before PT-4, PT-5 and
PT-6 together, and the PT-4-only row shows PT-4 is neutral for TR-2.

## Local inference performance
Not measured (no inference code changed; QA found `agents/rl` byte-identical). Throughput of the evaluation
runs: about 5 to 13 games per second per process on this Mac (measured, incidental).

## Replay and fallback
Fallbacks 0 and policy errors 0 in every row of every cell (15,120 TR-2 rows plus 960 diagnostic rows), none
aborted. The labelled WAIT fallback path was not exercised.

## 26 bars: a defensible methodology (proposal, not set; for Saad)
Facts first. The historical bars are of three kinds: (a) majority bars, `wins > games/2` against Wait or
Random on fixed starts with seeds (0,1) and both seat orders (about 8 to 16 games); (b) zero-event bars (0 deaths
in 4 games, 0 fallbacks); (c) property bars (seat-swap mirror, armed for at least 30 frames, sword regained,
reaches rooms 4 and 5 and gets a uniform). Against deterministic opponents the seeds repeat one game, so the
effective n is the number of start x order cells, not the number of rows (PROTOCOL section 6, E1-1).
A majority bar at n = 8 passes a bot whose true win rate is 0.7 only 81 % of the time and 0.6 only 59 %, so
these bars are coarse by construction, and a spk1 counterpart that passes once proves little.

Proposal.
1. Same statistic, same procedure, same absolute bar. Each counterpart runs the historical test body with the
   spk1 factory (the existing `POP_SPK1_COUNTERPART=1` fixture), and keeps `wins > games/2`, `0 deaths`,
   `0 fallbacks` or the property exactly. A bar is never lowered, rounded or re-expressed as a rate to make
   a bot pass. That is what makes it not a threshold reduction (#271).
2. Evidence that the bar is met, separately from the pass/fail of the old-size test: after PT-7 on one
   integrated commit, run each counterpart's scenario family on a larger calibration set of distinct start
   cells (the 40 development starts x 2 seats = 80 conditions for fight and survival bars; for reachability,
   the same starts), with seeds and starts disjoint from the test's own and from anything the bot was changed
   on (spk1 is frozen; any bot change is a new version, spk2, with its own run). Seeds are declared in a
   manifest committed before the run (suggest 70000 to 70999 for stochastic opponents; none of 10000,
   30000 to 50001, 60000 to 60019 are reused). Deterministic opponents give one row per cell, and are counted by
   distinct final states.
3. Statistic and acceptance rule: Wilson 95 % interval on the proportion over cells (the same function as
   `evaluation.stats.wilson`). A majority bar is accepted when the lower bound is above 0.5; a zero-event bar
   when the upper bound of the event rate is at most the proportion the old test could not distinguish
   from 0 (with 80 cells and 0 events, the upper bound is 0.046); a property bar when it holds in every cell.
   For orientation: 60 of 80 wins gives a lower bound of 0.645, 30 of 40 gives 0.598.
4. If a counterpart fails its unchanged absolute bar, report it and stop: the bar is not edited. The options
   (a new bot version, an approved and documented change of bar, or a retired test) go to Saad as a
   decision, with the measured rate. I do not set any bar, and nothing here authorises a reduction.
5. Pinned-number tests (digests, goldens) are regenerated on the final commit with history kept, labelled spk1
   (#266 D4 precedent), and are not bars.
6. Record per test: engine SHA, bot name and version, seeds manifest SHA, n, distinct states, interval, and the
   result of the unchanged old-size test. The final numbers come only from the final re-measurement, not from
   this provisional run (no bar is taken from Table A).

## H7 comparability (recommendation only; H7 not opened, run or modified)
1. The sealed protocol cannot run as written on this line. `tools/eval/run_h7.py` refuses unless HEAD differs
   from the frozen commit only by sealed data and ledgers, so PT-4 to PT-7 code, the spk1 bots and the new
   controller registry all need a new freeze line (as PROTOCOL-E1-revised already says for E1). `aa2c0dd`,
   `PROTOCOL.md` and H7 stay unmodified.
2. Engine rules change the game, so no H7 or dev result on 254aab7 is comparable to one on the candidate.
   Table A shows it: the same weights go from 0.975 to 0.804 to 0.692. Prior numbers stay valid labelled with
   their engine SHA and are never pooled. The ledger key (weights, engine commit) already makes a re-run on a
   new commit visible; H7 is still one claim for one final frozen candidate (#192), so it should be spent on
   the final engine (after PT-7), not on this one.
3. Opponent. Sealed H7 plays baseline-4 only, and `check_h7_opponent` refuses `baseline-4-spk1` by design.
   On the revised engine the historical baseline-4 kills itself on spikes in 36 % of mirror games and is no longer
   a competent reference (its stalemate and symmetry reference change too). Recommend a new seal line that
   (i) names `baseline-4-spk1` as the H7 opponent and its symmetry reference, (ii) declares before the run
   that baseline-4 historical is not used, (iii) keeps the sealed decision rule (Wilson 95 % on score/16, FAIL,
   ACCEPT, INCONCLUSIVE, thresholds, draw 0.5, 4-win minimum) numerically unchanged. Changing thresholds after
   seeing dev numbers would be a reduction. Disclose that the thresholds were set before PT-4 to PT-7 and
   that dev greedy win rate against spk1 baseline-4 is 0.675 [0.566, 0.768] (80 conditions), which would be a score of about 10 to 12 of 16, Wilson lower bounds 0.39 to 0.51 against the sealed 0.25, but with a wide dev interval and no H7 data. Whether to keep or re-seal the thresholds is Saad's.
4. Exposure of H7 starts to the new rules. Spawn on a spike cell is now fatal on frame 1, and PT-7 adds guard
   hearts. Someone authorised should answer one boolean question about the sealed starts (any spawn on a spike
   cell; any start where a rule change alters the opening) without printing a start, and only with Saad's
   approval given the H7 exposure rule (INCIDENT-H7-2026-12-03). I did not look.
5. Comparable quantities across the line are only those recomputed on the same engine SHA with the same bot
   version. Keep three labelled families: historical engine x historical bots, revised engine x historical bots
   (diagnostic bridge), revised engine x spk1 bots (the going-forward baseline).

## Known limitations
Provisional, pre-PT-7, development starts only, TR-2 is partly in-sample, three bots largely duplicate each
other, guard-related deaths are a lower bound, no inference latency or replay test beyond existing ones,
attribution is by in-memory revert not by mechanism.

## Unresolved findings
None blocking. N1 and N2 are notes for the final re-measurement.

## Requested next action
Orchestrator: Gate 3; carry N1 and N2 into the PT-7 brief, repeat Table A and Table C on the final commit with
`pt6_eval.py` (Tech Lead may fold it into a maintained tool); put the bar methodology (items 1 to 6) and the
H7 recommendations (items 1 to 5) to Saad.

## Student decision required
none from this report. For Saad (not a Student decision): whether the sealed ACCEPT thresholds stay as sealed on
the new line, and approval of a boolean-only spike exposure check on H7 starts.
