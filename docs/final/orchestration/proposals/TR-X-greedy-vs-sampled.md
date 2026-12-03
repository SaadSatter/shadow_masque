# TR-X: pre-registered protocol, greedy versus sampled inference on the first trained checkpoint

Author: Evaluation Specialist (task TR-X), 2026-12-03. Revision r1 (2026-12-03) addresses review notes N1 to N5 of `reports/TR-X-review.md@d7061a5`. Status: **proposal, pre-registration. Nothing here is run, approved or implemented.** Base `experiment/scroll` at `dfdfa23`. Documents only: no game, no training, no optimiser step, nothing under `evaluation/heldout/**`, no H7.

Consumes: `reports/TR-X-review.md@d7061a5`; `proposals/M4-decision-table.md@2ab4081` section 3; `reports/M4-T-eval.md@608d4cd` (T1 to T9); `reports/M4-FA-eval.md@41c21fc` (EVAL-M4FA-1, notes 1 to 3); `reports/M4-FA-c2-qa.md@e09a88b`; `docs/final/evaluation/PROTOCOL-E1-revised.md` (E1-1 to E1-3, D5, D7); decisions #202, #203, #204.

## 0. Status of this experiment (read first)

- **Exploratory and descriptive.** It estimates nothing about strength, sets no threshold and selects nothing. It answers one question about one checkpoint: on fixed development conditions, how do draws, losses and game length differ between greedy and seeded sampled inference?
- **Greedy stays the default and the only deployed and H7 mode** (#202 D5, #203, #204). No outcome of this experiment changes shipped inference, a temperature, the sealed H7 rule or any weights choice. Adopting any sampled mode would need a new Saad decision and a new protocol (sections 8 and 9).
- **No H7.** H7 is never a source, selector or confirmer here (#202 D5; E1-R sections 5, 8).
- Training is not authorised (#204). This protocol is valid only for a checkpoint produced by a training run Saad has approved, and is committed before that checkpoint is evaluated.

## 1. Preconditions (all must hold; otherwise do not run)

| # | Precondition | Check |
| --- | --- | --- |
| P1 | A scroll-line checkpoint exists, exported as the **last weights** of an approved run (no choice by score on any scenario). Run-1 weights (`INVALID_FOR_ENCODER`) are never used. | `weights.sha256` recorded in the report header and `load_net` passes |
| P2 | The seeded sampler (M4-FA, PR #42) and the c2 fix for EVAL-M4FA-1 are on the evaluated line (they are not on base `dfdfa23`) | `git log` shows both; targeted `tests/test_M4FA_*` pass |
| P3 | This file is committed, with its sha recorded, **before** the first game | git history |
| P4 | The seed list (section 4) is checked against public dev seeds (10000 to 10011, 20000 to 20011, noise 0 to 7, trainer 900000 and 901000+) and the training log's seeds | scan result printed in the report. On this base `30000` to `30015` appear in no tracked file outside `evaluation/heldout/**` (grep, which did not open held-out files). Disjointness from the sealed H7 key cannot be checked by design and is immaterial because H7 is not touched |
| P5 | The training run's summary and any training log are read **after** this protocol is committed, and are not used to choose anything below | order of commits |
| P6 | The implementing brief states a **measured** per-game wall time (from a timed slice, not a guess) and the resulting total for the chosen option of section 4, including repeats and replay re-plays. If the total could exceed 10 minutes, Saad's approval is quoted in the brief. The replay gate (section 5) is run first on a small slice (for example 2 conditions x 2 seeds x 3 arms) so a failure costs almost nothing | brief |

If any item fails the experiment is reported as "not run", with the reason.

## 2. Matched development conditions

Fixed now; not changed after any result.

**Two tables, never combined.**

1. **Tuning table.** `tools/rl/env.COMBOS` over `TUNING_STARTS`: 8 ground pairs x 2 subject seats x 2 start orders = **32 conditions** per opponent. These starts are in the training distribution (the first 8 of `TRAIN_STARTS`), so every figure is **in-sample** and labelled so (M4-E; M4-T section 3.1).
2. **Validation table.** `evaluation/scenarios/validation_b.json`, scenario V7: **8 starts x 2 subject seats = 16 conditions** per opponent. Run only after the tuning table is written and committed, as a separate table. It is read by the evaluation harness, never edited, and is not training data. It is a dev file, not H7. No H7 or ledger file is opened.

**Opponents.** baseline-4 (`versus-baseline`) is primary and is in every option. Whether the accepted specialists (baseline-disguise, baseline-weapon, unchanged per #203) are run is **Saad's choice, not decided here**; section 4 lists the options with their costs. Whatever is run, each opponent is its own labelled table on the same conditions, and nothing is pooled across opponents (E1-R section 4, D3). The choice is made in the implementing brief before any game and never after results.

**V7 provenance (N5).** V7 is a validation batch, not H7 and not under `evaluation/heldout/**`, but earlier work has already read it (for example the 62 % baseline-4-against-baseline-4 stalemate figure was measured on V7). Earlier V7 results may therefore be known to readers. Nothing in this protocol is chosen by outcome on V7, and its table is labelled "validation, previously read", not "unseen".

**Held constant for every arm:** the same checkpoint (one SHA-256), the same conditions, the same opponent, the 3,600-frame limit, `VersusRunner` and `VersusLimits` as shipped, the same macro cadence. The only difference between arms is the inference mode. Nothing else is added (no loop-breaker, no epsilon, no noise wrapper: M4 options B and C are not part of this experiment).

## 3. Arms and temperatures (fixed in advance)

| Arm | Inference | Fixed parameter |
| --- | --- | --- |
| **G** | greedy argmax, shipped path (`sampler=None`) | none |
| **S1** | seeded sampling | T = 1.0 (the training distribution) |
| **S05** | seeded sampling | T = 0.5 |

Exactly these three. **No sweep and no third temperature added after results.** T is never chosen from run-1 numbers or from this experiment (M4-P section 4). The sampler is the committed M4-FA one: stdlib only, stateless per-decision seed from (episode seed, seat, decision index) with a fixed-width, length-prefixed key (T6 fixed), masked-out slots exactly probability 0, all-masked gives the labelled `WAIT`.

## 4. Seeds and the evaluation pass

- Episode seeds **30000, 30001, ..., 30015** (16 seeds), committed here before any run. Not extended, replaced, reordered or sub-selected after results.
- **Sampled arms (S1, S05):** each condition is played once per seed: 16 replicates per condition. Replicates are the only seed-based trials (E1-1 item 3).
- **Greedy arm (G):** deterministic against scripted opponents, so it is run **once per condition** with seed 30000 and reported as one game per condition. As a check, each condition is replayed with seed 30015; the final-state hashes must match (duplicate deterministic execution, counted once, E1-1 item 4). A mismatch is a finding: flagged, not averaged.
- **Dedicated paired evaluation pass.** All arms are played in one pass over the same condition list and seed list, by the evaluation harness, with no learning code in the process. **Training-time rollouts and training-log evaluation samples are never used as data** (the trainer's sampled rollouts use a different start mix; M4-FA G2). A game is identified by (checkpoint SHA, opponent, table, start, subject seat, start order, arm, seed). Pairing is by condition.
- **Game counts and the specialist choice (for Saad; not decided here).** Per opponent, tuning is 32 greedy + 2 x 32 x 16 = 1,056 games and validation is 16 + 2 x 16 x 16 = 528, so 1,584. Excluded from these counts: the greedy seed-30015 repeats (+48 per opponent) and replay re-plays.

  | Option | Opponents and tables | Games (before repeats and replay) |
  | --- | --- | --- |
  | 1 | baseline-4 only, tuning and validation | 1,584 |
  | 2 | baseline-4 tuning and validation, plus each specialist on V7 validation only | 1,584 + 2 x 528 = 2,640 (1,056 extra) |
  | 3 | baseline-4 plus both specialists, tuning and validation | 3 x 1,584 = 4,752 |

  The review recommends option 1 (the draw question concerns baseline-4; the specialists reuse the same 8 starts and add tables in which noise can be over-read; they can be added later under a new protocol with fresh seeds). That is a recommendation, not a decision. The counts are stated so these rows are not read as independent trials (section 6).
- **Order of reading:** baseline-4 tuning, baseline-4 validation, then any specialist tables of the chosen option. All produced tables are reported whatever they show. A table is never dropped, re-run on other seeds or reported selectively.

## 5. Replay and determinism verification (a gate: every item passes before any sampled row is read)

Record in the header: `python --version`, `platform.platform()`, `platform.machine()`, numpy version, forward path used (pure Python or numpy), `PYTHONHASHSEED` values, git commit, weights SHA-256, hashes of `tuning.json`, `validation_b.json` and `train_distribution.json`, the seed list, start time and a machine-load note.

1. **Same process, twice.** Identical final-state hash and full trace for every game in the replay set.
2. **Fresh processes with different `PYTHONHASHSEED`.** The replay set in two fresh processes: identical.
3. **Greedy golden.** `GREEDY_GOLDEN` (`tests/test_M4FA_sampler.py`) passes on the evaluated commit, and every greedy game's trace hash equals that of the `sampler=None` path.
4. **Replay without the policy.** The recorded macro per decision, fed back as actions, reproduces the trace (same seed + same actions = identical trace; M4-E E5).
5. **Liveness.** Different seeds give different traces on at least the conditions where greedy draws; a change only in a masked-out slot changes nothing.
6. **Stream independence.** Turning sampling off in one seat leaves the other seat's choices unchanged for the same seed.

**Replay set (fixed now):**
- **Sampled arms (S1, S05):** for every table and opponent, all games with seeds 30000 and 30001; plus **every** sampled game that ended `draw:time_up`, lost, aborted or used a fallback.
- **Greedy arm (G):** every greedy game (the seed-30000 game of each condition) **and** its seed-30015 repeat. Greedy is one game per condition, so the whole arm is replayed.
- Items 3 to 6 run on a fixed subset of at most 16 conditions per table: sorted by the string condition id `<table>/<start id>/<subject seat>/<start order>` with `tuning` starts `T0` to `T7` in `TUNING_STARTS` index order, V7 starts `V7-1` to `V7-8`, seats `A` before `B`, the first-listed start order before the other; the first 16 in that sort. The rule never looks at outcomes.

**Scope of the claim.** Reproducibility is verified **on the recorded platform and Python build only** (M4-FA note 3). Cross-platform float equality (`math.exp`) and the web path are not tested and not claimed. A published sampled replay names the Python version and platform. A failed item makes the affected arm "replay not verified" and its rows are not read.

## 6. Reporting and statistics (E1-1 to E1-3, D1, D2, D7)

- **Unit and cluster.** Independent unit = condition (start, subject seat, start order, opponent). The **start** is the cluster. Tables print four counts and never add them: independent starts, conditions, stochastic replicates, duplicate deterministic executions (`evaluation/e1_reporting.execution_kinds`, `condition_table`).
- **Separate tables, no pooling.** One table each for G, S1, S05, per opponent and per development table. No row, percentage or interval pools greedy with sampled, tuning with validation, or one opponent with another. No "best of" row. Paired comparison is side by side (`paired_table`: separate `greedy` and `sampled` cells, `greedy_only` and `sampled_only` listed), always with n per cell.
- **Per condition first:** W / D (`draw:time_up`) / other draws / L / aborted over the 16 replicates (sampled) or the one game (greedy). **Aborts are a separate column, never merged into draws** (#202 D7). An aborted or failed game stays in the denominator and is listed.
- **Then per start,** then an interval over **starts only**, never over rows or seeds: exact Clopper-Pearson on "starts not net negative" and "starts net positive", only with at least 8 starts; the one-sided exact sign test, exploratory, only with at least 5 non-neutral starts; cluster Wilson on the mean score share, always labelled "approximate sensitivity summary, not a formally valid cluster-adjusted binomial interval". Each table has 8 starts, so intervals are printable but wide, and the report says so. Wald is never used.
- **Descriptive headline quantities (fixed now):**
  1. **Draw comparison, with its unit named (N3).** Greedy is one game per condition and a sampled arm is 16 replicates, so a greedy count and a sampled count are never subtracted. Two quantities are printed instead: (a) the table-level share of games ending `draw:time_up`: greedy = draws / conditions, sampled = draws / (conditions x 16); and (b) the number of conditions where greedy ended `draw:time_up` and at least one sampled replicate did not. Aborts stay in each denominator and are not draws.
  2. Number of conditions (and which starts) with a sampled loss where greedy did not lose; the sampled loss share per arm.
  3. Mean and range of game length in frames per arm.
  4. The greedy arm's own `draw:time_up` share on the same conditions, beside the sampled arms, as the like-for-like stalemate reference (T8). The 62 % figure is V7 baseline against baseline and is not this reference.
  5. The number of conditions that carry the effect (T9).
- **Points** (W + D/2, sealed scoring) are printed and **not used to rank arms**. A decisive-only line is a description with its n, not a rescue.
- **Fallbacks (T7).** Per arm, seat and table: count of `"source": "fallback"` decisions, their reasons, and the games containing one. Any non-zero count is shown, the game stays in, and it joins the replay set. Nothing is silently counted as a normal decision.
- **Local inference latency.** Per-decision wall time for G, S1 and S05 on this machine (injected clock): median, 95th percentile, maximum, n, machine and load. Labelled "measured on this machine".
- **In-sample label.** Every tuning-table figure is printed as in-sample.

## 7. Wording fixed in advance

Allowed: "On these development conditions, with this checkpoint (SHA), the sampled arm at T = x had a draw share of a % against greedy's b % (greedy: d of C conditions; sampled: e of C x 16 games) and a loss share of f % against greedy's g %; in k of the d greedy-draw conditions at least one sampled replicate did not draw, and in m conditions a sampled replicate lost where greedy did not." "Greedy drew N of ... on the same conditions." "Replay verified on [platform, Python]."

Not allowed: that sampled inference is better, stronger, more robust or should ship; that the result generalises to H7, other starts, checkpoints or opponents; a pooled win rate over arms; any threshold or pass/fail language; that the stalemate is fixed.

## 8. Decision rule

No adoption threshold. **Every outcome, including any not listed, leads to the same action: no deployment change; greedy stays the default.** The descriptions below only fix how a result may be worded.

**Operational definitions (N1).** For each (arm, table, opponent) cell separately, comparing that sampled arm with greedy on the same conditions:
- **Draw direction:** compare the table-level `draw:time_up` shares of section 6 item 1(a). "Draws fewer" = sampled share strictly below greedy share; "draws equal" = identical shares; "draws more" = strictly above. Item 1(b) is printed beside it as a count, not used to set the direction.
- **Loss direction:** same, on the table-level share of games lost by the subject. "Loses more" = sampled loss share strictly above greedy's; "equal"; "loses fewer".
- A cell with a replay-gate failure or an unexplained greedy repeat mismatch is **unreadable** and gets no direction.

**Pre-registered descriptions (exhaustive).** Each readable cell falls in one row.

| Draw direction | Loss direction | Recorded as |
| --- | --- | --- |
| no greedy `draw:time_up` in the table | any | "No stalemate to remove on this checkpoint in this table"; loss and length reported. |
| fewer | more | "Trade of draws for losses on this table." |
| fewer | equal or fewer | "Fewer draws without more losses on this table (descriptive, one checkpoint, in-sample if tuning)." |
| equal or more | any | "No reduction of stalemates observed on this table." |
| any pattern not covered above, including mixed results across S1 and S05, tuning and validation, or opponents | | "Reported as observed, per cell. No recommendation, and no summary across cells." |

The last row is a catch-all: a result may not be re-framed after the fact. Results of different arms, tables and opponents are never combined into one verdict.

Any proposal to deploy or enable sampling, to reverse #202 D5, to add options C, D, E or G, or a new temperature is a **separate** Saad decision with its own protocol, new seeds and fresh conditions. This experiment cannot supply a threshold for it. H7 is never used to decide it.

## 9. Stop conditions and approvals

Stop and report what was done if: a precondition fails; the seed list or this file changes after the first game; a replay item fails; any file under `evaluation/heldout/**` would be opened; a run would exceed the P6 budget without Saad's approval; a game error is not labelled. Never start training, a paid `--live` call or H7. Saad decides any inference change.

## 10. What this protocol does not do

It authorises no training run, deployment, engine, encoder, macro, reward or trainer change, and writes no test file. It does not touch `PROTOCOL.md`, `aa2c0dd` or any H7 artifact. The runner that executes section 4 and prints section 6 is a separate implementing task needing Saad's approval of the checkpoint, the run and the specialist option.
