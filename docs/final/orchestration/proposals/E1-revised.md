# E1 revised: evaluation protocol for multi-opponent training and a once-only H7

Author: evaluation-specialist (Sonnet 5.5), task E1-P, 2026-12-03. Status: **PROPOSAL, for Saad.** Nothing here is in force. It changes no engine, evaluation code, held-out file or success criterion; it does not touch the seal `aa2c0dd`, the H7 file (SHA-256 `63c61cd6...`) or its frozen decision rule (#185). A revised protocol that is adopted becomes a **new** document and a new seal line (ARCH-2: `seal/T46`), never an overwrite.

Sources consumed: `T44-eval@c4d56d6` ("Arena"), `M4-eval@8e1e447`, `M3-eval@4dc8609`, `M2-eval@df61fc8`; PROTOCOL.md sections 3.3 and 6, `evaluation/h7_decision.py`, `tools/eval/run_h7.py` and `evaluation/stats.py` as sealed on `experiment/scroll` (`aa2c0dd`); decisions #181, #185, #192, #196 to #200.

## 0. What I measured to support this (read-only, dev starts only)

Harness: scratch scripts (listed in section 10), run against a detached checkout of `c4d56d6` (the T44 line: baseline-4, baseline-disguise, baseline-weapon, `validation_b.json`). `validation_b.json` is the *validation batch (b) dev file*, not H7; H7, `evaluation/heldout/**`, training and the full suite were not touched. Seed 0 unless stated. Every number is **measured** here, once, on one machine; the scripts are deterministic, so a rerun gives the same hashes.

| # | Question | Result (V7, 8 dev starts) |
| --- | --- | --- |
| M-A | Is the baseline-4 vs baseline-4 reference game deterministic, and what does it read as? | Each start run twice (as `run_h7` does for seat A and seat B): all 8 pairs have the identical final hash. Outcomes: 1 `won:A`, 2 `won:B`, **5 `draw:time_up`**. Read from seat A: 1 W, 2 L, 5 D; from seat B: 2 W, 1 L, 5 D. |
| M-B | Does the engine seed create independent trials for scripted play? | Seeds 0 to 3, baseline-4 vs baseline-4: **1 distinct final hash on each of the 8 starts** (32 runs, 8 distinct games). Agrees with T44 (arena, F5-c, V7). |
| M-C | Do other scripted opponents change the game on duel starts? | baseline-4 as subject in either seat against baseline-4, baseline-disguise, baseline-weapon (16 conditions each): disguise differs from baseline-4 in **0 of 16** (hash and outcome); weapon in **4 of 16** by hash, **1 of 16** by outcome (V7-4, subject seat B: `won:B` becomes `won:A`). 10 of 16 baseline-4 conditions (5 of 8 starts) are `draw:time_up`. |
| M-D | Does start jitter create variation? | Moving one rival's start column by one cell, either seat, either way (32 variants of the 8 starts, baseline-4 vs baseline-4): final hash differs from the original in **25 of 32**, outcome class in **17 of 32**; `V7-7` is inert (4 of 4 identical). |
| M-E | Does decision noise create variation? | Evaluation-side wrapper on both baseline seats, random legal input with probability e per decision, noise seeds 0 to 7 per start: e = 0.02, 0.05, 0.10 give **63 or 64 of 64** distinct hashes per level (7 to 8 of 8 per start), and the 5 stalemated starts become decisive: draws are 1, 0 and 0 of 64 games, against 5 of 8 with no noise. |
| M-F | Interval widths | See section 3 (computed, no games). |

Two consequences are already clear and are the reason for this proposal. First, **the sealed "matched reference" cannot differ from W minus L = 0**: baseline-4 against itself is one deterministic game read from two seats, so every win seen from seat A is a loss seen from seat B (M-A). Second, **on duel starts without a forced disguise event, baseline-disguise plays exactly like baseline-4 (M-C), and 5 of 8 of the starts end in a stalemate**, so opponent counts overstate independent information.

## 1. What counts as an independent trial

The engine RNG (`Duel.rng`, `pop/versus.py:426`) is read in exactly one place, `drop_sword` (R-V07: a sword knocked out of a hand rests 1 or 2 cells away). Scripted opponents never trigger it, so a seed sweep against them repeats one game (M-B; T44 Arena).

**Rule E1-1 (unit).** The independent unit is the **condition**: one (start, subject seat, opponent kind) triple. Rows that share a condition and the same final-state hash are replicates and count once (this is what `analysis.py` already does for rates, `n` against `n_rows`; the rule extends it to the headline and to H7).
- **Seeds are replicates only where something consumes them**: a sampling policy (M4 option A) or a rival that can disarm (R-V07 draw, a stochastic opponent from section 7). A seed sweep of greedy PPO against a scripted opponent is reported as one condition.
- **Mirrors.** A start and its seat-swapped mirror are two conditions only if the controllers differ. For two identical scripted controllers (SvS), a start read from seat A and from seat B is **one game seen from both sides**, and the pair is one condition, not two (M-A).
- **Cluster.** The unit of *generalisation* is the start (the start configuration with its guard layout). Conditions on the same start are correlated, and so are conditions against different opponents on the same start (M-C: they are often the same game). Summaries over many conditions use the start as the cluster (section 3).
- **What one start can contribute.** At most 2 games per opponent kind, and in practice about one decisive game: 5 of the 8 V7 baseline-4 references are stalemates (M-A, 62 %).

H7 as sealed already states "8 independent start configurations, 16 total games, effective n between 8 and 16" (`EFFECTIVE_N_NOTE`). This rule agrees with it and makes the reading uniform across every other table in the project.

## 2. Evidence the sealed H7 reference rules

`run_h7.py` plays the reference as `SvS` twice per start (`n=0` read from seat A, `n=1` from seat B). By M-A these are the same game. Consequences, stated for Saad's information; none changes the sealed rule:
- Reference wins minus losses is **0 by construction**, so the ACCEPT clause "wins minus losses at least baseline-4's own" is exactly "W minus L at least 0". The reference carries no information about start difficulty beyond the number of draws, and the score is fixed at 8.0 of 16.
- The sealed bar therefore reads: score at least 7.5, at least 4 wins, W at least L, no policy error, no abort. That is the intended "not collapsing" bar, so the outcome is unchanged. The description in PROTOCOL.md 3.3 ("matched reference") should be reported as "symmetry reference" in the H7 report.
- A reference that varies would be a different pairing (for example the previous policy or an opponent in the pool), which is a new rule and needs a new seal line (section 8, option R2).

## 3. Interval method

The frozen H7 interval is Wilson 95 % on score/16. It treats the two seat games of a start as independent and is therefore optimistic (`EFFECTIVE_N_NOTE` says so). It stays the **deciding** statistic for H7 because it is sealed (#185).

Proposed for every other comparison, and as a supplement (never deciding) for H7. The supplement is fixed in the H7 report template before the run:

1. **Start-level table.** For each start, the policy's two game results as (W, D, L, in seat order). Classify the start net positive, neutral, or net negative. Report the counts and the full per-start table.
2. **Start-level exact interval.** Clopper-Pearson 95 % on "starts not net negative" and on "starts net positive" over n = 8 starts. An exact test is used because n is 8; Wilson is acceptable but has the usual small-n bias, and Wald is never used.
3. **Paired sign test** on non-neutral starts against the symmetry reference (computed; no games): 8 of 8 positive gives one-sided p = 0.0039, 7 of 8 gives 0.035, 6 of 8 gives 0.145, 5 of 8 gives 0.363 (ties dropped, not tested if fewer than 5 non-neutral starts). Exploratory; at n = 8 it can only ever show a large effect.
4. **Cluster-aware Wilson.** Wilson on score/2 with n = 8 (each start contributes one score share in 0, 0.25, ..., 1). It is the conservative counterpart of the sealed n = 16 and shows how much the frozen interval is optimistic.

Computed widths (same score, three methods; no games run):

| Score of 16 | Wilson, n = 16 (sealed) | Wilson, start-level n = 8 | Clopper-Pearson, 4 starts of 8 |
| --- | --- | --- | --- |
| 8.0 | 0.28 to 0.72 | 0.22 to 0.78 | 0.16 to 0.84 |
| 10.0 | 0.39 to 0.82 | 0.31 to 0.86 | 0.24 to 0.91 |
| 12.0 | 0.51 to 0.90 | 0.41 to 0.93 | 0.35 to 0.97 |
| 14.0 | 0.64 to 0.97 | 0.53 to 0.98 | 0.47 to 1.00 |
| 16.0 | 0.81 to 1.00 | 0.68 to 1.00 | 0.63 to 1.00 |

(The last column rounds score/2 to whole starts, so it is coarse; it is shown for scale.) A score that clears the sealed lower bound of 0.25 (7.5 of 16) does not clear 0.5 on the cluster-aware reading until about 13 of 16. The proposal does **not** move the sealed bar; it adds the honest width beside it.

**Dev and validation comparisons with many rows** (tuning, validation, M-series diagnostics): unit = condition (section 1), cluster = start. Report per-condition outcomes first, then per-start means, then an interval over starts (exact or cluster bootstrap, 2,000 resamples of starts, labelled with n starts). Never an interval over rows or seeds. When n starts is below 8 print the table and no interval.

## 4. Opponent set

| Opponent | Role | Where measured | Independent information (M-C) |
| --- | --- | --- | --- |
| baseline-4 | primary; the sealed H7 and the training reference | tuning, validation, **H7** | the reference |
| baseline-disguise (T43, accepted) | specialist; diverges on B2 and F5 | tuning, validation; **not H7** | 0 of 16 differ on V7 duel starts; it matters only where a disguise event occurs |
| baseline-weapon (T44, after T44-c1) | specialist; throws a sword | tuning, validation; **not H7** | 4 of 16 differ by hash, 1 of 16 by outcome on V7; T44: about 13 independent divergent situations of 94 dev conditions, all throw-based |
| snapshots (previous checkpoints of the learner) | training-time opponents (M2 mix); in evaluation a **progress reference only** | validation, labelled; never a strength claim, never H7 | greedy snapshots are deterministic, so one condition per (start, seat) |
| WAIT / decoy stand-ins | scenario subjects (D1, B2, I3, F5) | tuning scenarios | passive; not a duel opponent |

Rules:
- Report **per opponent**. No pooled headline over opponents. If Saad wants a pooled figure, the weights are fixed before the run.
- Opponent counts do not multiply n. Two opponents that produce the same final state on a start are one condition (section 1). A table must carry both the nominal and the distinct-state count (as `analysis.py` does).
- A specialist's role in training is **diversity of experience**, not an evaluation target (#194). Evaluation against it supports "the policy is not worse than baseline-4 against varied opponents", not a ranking of specialists.
- Every opponent: same observation and macro affordances as a seat (decision #3). The weapon baseline's `fetch` is a scripted-only executor parameter (T44 Gate 2); say so in each comparison against it.
- A disguise specialist may matter more once the policy disguises itself, because the policy then creates the events the specialist reacts to. M-C used baseline-4 as subject; the 0 of 16 is a statement about scripted subjects, not about PPO. It should be re-measured with the policy on validation before any claim that the specialist adds no information.
- BL-4 (open): `evaluation/controllers.py` has no `baseline-disguise` entry. Needed before the evaluation harness can run the pool; an evaluation-owned change for the E1 implementation brief.

## 5. Greedy versus sampled reporting (M3, M4)

Facts from M4/M3: greedy PPO draws 24 of 384 duels (two scenarios, pair 2 learner second, both seats) where sampled draws 6; sampled adds 5 or 6 losses; points are within noise; M4 option A is not approved and not seed-proven for replay.

**Rule E1-2.** Greedy argmax is the **only** inference mode for H7, tuning and validation gates, because it is what ships, is deterministic and replays. Reported as one condition per (start, seat, opponent).
If M4 option A (controlled sampling) is ever approved:
- It is evaluated **in addition**, as a separate labelled row, on tuning and validation only, never in place of greedy and never on H7 unless H7 itself is re-sealed for it.
- Its replicates are the only seed-based trials in the project: `n_replicates` per (start, seat, opponent) from RNG state derived from `(episode seed, decision index)` only (M4 E5), at least 8 per condition, summarised **per condition first** (W/D/L fractions), then over starts. The interval is the section 3 start-level interval, never Wilson on all games.
- The headline remains greedy; sampled is reported as "does the same policy stall less, and at what cost in losses", with ranges not point values (M4: T = 0.5 draws moved 8 to 14 across seed sets).
- Like-for-like only: the same scenarios and opponent on both. Do not compare a greedy rate on 8 fixed games with a training win rate over a different mix (M4 E2).

## 6. Stalemate counting

**Rule E1-3.** A stalemate is a game whose runner outcome reason is `draw:time_up` (M3 `ends.time_up`). Aborted games (`aborted`, any `max_frames` cap, harness error) are a **separate** count and are never merged with stalemates (M3 N6): summing `draws` while a cap is set mixes them.
- Every table reports for each condition set: W, D (= time_up), L, aborted, and the **time_up share**; and a **decisive-only** line (W and L, draws excluded) as description with its n. H7 keeps the sealed scoring (D = 0.5, #185).
- Stalemate attribution: a stalemate is a property of the pair (policy and opponent), not of the policy alone (M4 section 3, M3 diagnostics). In reports say "the pair stalemates". Baseline-4 against itself stalemates in 5 of 8 V7 starts (M-A), so a draw-heavy policy result must be read against that rate, not against zero.
- Training diagnostics: read `ends.time_up` together with `max_same_macro_run` (M3 section 1); do not use `distinct_positions` or `no_rival_sight_time_up` as stall signals (M3 N3).
- A policy whose H7 outcome is INCONCLUSIVE because of draws is reported with the per-start table and the time_up share, not rescued by a decisive-only metric.

## 7. Options for adding real variation

Since the engine seed cannot vary scripted play, independent evidence comes only from (a) more starts, (b) a sampling policy, (c) a stochastic opponent, (d) engine changes. Each row lists what I measured or whether it is an estimate.

| Option | What it adds | Cost | Risk | Approval needed |
| --- | --- | --- | --- | --- |
| **R0 Do nothing, report honestly** (recommended baseline) | nothing; states n as starts x seats, wide intervals, "not collapsing" language | none | a small n may leave H7 INCONCLUSIVE for a decent policy | none: it is the current rule plus section 1 wording |
| **R1 More starts** (new frozen validation or tuning sets; H7 is never extended) | real independent starts | high: the keep-out and separation rules (#165, #175, #180) leave a pool of 62 cells and 19 non-overlapping pairs for the 16 pairs required, so about 3 spare pairs by the decision record (my reading, not recomputed); more requires weakening rules #180 forbids | any weakening of separation or keep-out | Saad (#197 evaluation-set change; #180) |
| **R2 Dev-start jitter** (+-1 column variants of validation starts, evaluation-owned scenario file) | measured: 25 of 32 variants change the final state, 17 of 32 the outcome class (M-D) | low: a generated validation file, tests; no engine change | not unseen cells (they sit next to known starts), so a result is sensitivity analysis, not generalisation; variants cluster with their parent; the S2 keep-out must hold; **never H7, never training** | Saad (new evaluation file, #197) |
| **R3 Stochastic opponent** (evaluation-side wrapper "baseline-4 with decision noise e", in `evaluation/controllers.py`, noise seed derived from `seed_key` per #24) | measured: at e = 0.02 to 0.10, 63 or 64 of 64 games distinct (M-E) | low: about 40 lines and tests; no engine, no policy change | it is **not baseline-4**: noise breaks the stalemates (5 of 8 starts decisive at every level), so it measures robustness to a clumsy opponent, not the sealed comparison; the noise choice (random legal input) can include harmful inputs; the e value must be fixed before any run and never tuned on results | Saad (new opponent kind, #197) |
| **R4 Sampling policy** (M4 option A) | independent seeds through policy sampling | medium: seed-derivation spec, same-seed trace test, record or re-derive sampled macros | replay determinism untested (M4 E5); changes shipped inference (#196) | Saad (#196) |
| **R5 Engine variation** (e.g. an engine-RNG draw for guard patrol phase or small start offsets at reset) | engine seed becomes real for every opponent | medium to high: a RULE_SOURCE_MAP row, a failing test first, QA, regeneration of every golden trace and digest | changes game behaviour and balance; invalidates the sealed frozen commit `58b6115` (run_h7 refuses a HEAD that differs from it), so it needs a **new seal** and a rerun of every dev comparison; a game-rule change in the course project | **Saad**, explicitly (AGENTS.md rule row; decision #200: "no engine change without approval") |

**Recommendation.** R0 for H7. For development and the validation screen, R3 as one labelled stress condition at one pre-fixed e (suggested 0.05; I chose it only because 0.02 to 0.10 behave alike in M-E) and R2 as a sensitivity check, both on validation only and both reported separately from the baseline-4 rows. Not R5 now: it is the only option that changes the product, it voids the seal, and R2 and R3 answer the same question (is the result a property of one deterministic game) at a fraction of the cost. R1 is not available without breaking #180.

## 8. How H7 is read, once

Constraints in force: #185 rule frozen at the seal; #192 H7 reserved for one final frozen candidate; #198 "reserve H7 for the final frozen candidate"; the ledger (`h7_ledger.jsonl`) is keyed on (weights SHA-256, sealed file), so **the code would allow one claim per candidate, hence several candidates**. The project rule is stricter, and I propose it explicitly:

1. **One candidate, one claim.** H7 is claimed for exactly one weights file, the final frozen candidate. A second claim for a different candidate needs Saad's recorded approval and is reported as such with every earlier claim; it is a selection step on held-out data and the claim wording must say so. (Code request, not done here: `run_h7` could refuse a second claim of any key on the same sealed file unless a one-line owner token exists. Tech Lead; it changes `tools/eval`, so also needs a seal line.)
2. **Before the run, committed and quoted:** weights SHA-256, the commit, `H7.frozen_commit` equals the run ancestor, the seed key id, the exact command, the report template (section 3 supplements), the e of any noise condition (none: H7 has no stochastic opponent), and Saad's written go-ahead. The candidate is frozen by *time-ordered tuning/validation evidence only* (last weights exported, no checkpoint chosen by score; none selected on H7).
3. **One command** (`tools/eval/run_h7.py`) writes the claim line before the first game, plays 16 policy and 16 reference games, and calls the sealed `decide`. A crash is an aborted game, a FAIL reason, and consumes the claim. No rerun changes an outcome.
4. **Report in full:** the per-game rows, FAIL/ACCEPT/INCONCLUSIVE, the sealed Wilson interval, the section 3 supplements, the per-start table, the stratum counts (ground 0 of 8 by the pool: "insufficient sample, no claim"), the time_up share against the 62 % reference rate, and the one-sentence claim wording of PROTOCOL 3.3 only. No post hoc metric changes the outcome.
5. **Opponent for H7:** baseline-4 only, as sealed. Reading H7 against the specialists would be a different sealed run; I recommend against it (the specialists add 0 to 4 differing games of 16 on V7, M-C, so they would consume the claim for almost no independent information). Specialist and noise conditions are screened on tuning and validation, which need no claim.
6. **Never:** H7 for tuning, for choosing among candidates, among opponent mixes, or among sampling temperatures (M2 section 5.6). A candidate failing H7 is reported as FAIL; no retraining toward H7.

## 9. Open items and limits of this proposal

- Everything measured is on **scripted subjects** or on the learner-free validation set; it says what the harness can show, not how strong any PPO policy is. No policy was run, no weights were read.
- M-C used one seed because play is deterministic; the 16 conditions are 8 starts x 2 seats, not 16 independent starts.
- M-D jitter variants were not checked against the keep-out rule; a real R2 file would be generated by a rule written first (as 3.2 does), not by me.
- M-E's wrapper is a scratch implementation; the real one needs its own fairness review (same observation, decision #3).
- T44-c1 (the sword-loss fix) is not on the measured line; weapon-baseline numbers may change after it.
- BL-4, the symmetry-reference wording (section 2) and the `run_h7` second-claim guard (section 8.1) are requests for the Tech Lead; none is done here.

## 10. Decisions for Saad

| # | Decision | Recommendation |
| --- | --- | --- |
| E1-D1 | Adopt rule E1-1 (unit = condition; start is the cluster; seeds only count where something consumes them; SvS mirror is one game) for all future reports | Yes. No cost, no code |
| E1-D2 | Add the section 3 supplement (start-level table, exact interval, sign test, cluster Wilson) beside the sealed Wilson interval; the sealed interval stays the decider | Yes |
| E1-D3 | Opponent set: baseline-4 primary; disguise and weapon on tuning/validation only; **H7 against baseline-4 only** (alternative: H7 against the pool, which needs a new seal and gives little independent information) | As stated |
| E1-D4 | Variation: R0 for H7; R3 (one noise level, validation only, labelled) and R2 (jitter, validation only) as screens. R4 only with M4 option A; R5 not now; R1 unavailable | Approve R3 and R2 as a brief, or choose R0 only |
| E1-D5 | Greedy is the headline and the only H7 mode; sampled only as an extra labelled row if M4 option A is approved | Yes |
| E1-D6 | H7 once for one candidate, with the section 8 pre-run checklist; a second claim needs recorded approval | Yes; and the code guard as a Tech Lead request |
| E1-D7 | Stalemate = `draw:time_up`, reported with the time_up share and a decisive-only line; sealed D = 0.5 unchanged | Yes |

## Appendix: scratch measurements (not committed code)

Run from a detached checkout of `c4d56d6` with `PYTHONPATH` set to it; they only build `ScenarioEpisode(start, 3600, seed)` from `validation_b.json` (V7) and play two controllers through `VersusRunner(max_frames=3600, threaded=False)`.
- M-A, M-B: baseline-4 both seats, run twice and seeds 0 to 3; compare `final_snapshot_sha256` and `outcome.reason`.
- M-C: baseline-4 in one seat; baseline-4, disguise or weapon baseline in the other; both seats.
- M-D: `dataclasses.replace(start, rivals=...)` with one rival column +-1.
- M-E: `Noisy(inner, e, seed)`: `decide` calls the inner controller, then with probability e returns `Random(seed).choice(sorted(legal))`; seeds 2s and 2s+1 for seats A and B, s = 0..7.
Sources are in the scratchpad of the session that ran them; outputs are quoted above. Only the proposal and the report are committed (task scope).
