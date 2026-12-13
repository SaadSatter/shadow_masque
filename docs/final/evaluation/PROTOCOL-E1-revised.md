# Revised E1 evaluation protocol (E1-I)

Status: written by the Tech Lead (task E1-I) from the Evaluation Specialist's proposal and Saad's
approval with qualifications in decision #202 (2026-12-03). It awaits QA, the Evaluation
Specialist and Gate 3. It is **not** a held-out run, a training authorisation or a seal.
Training is still not authorised (#202).

## 0. Provenance

| Item | Value |
| --- | --- |
| Proposal consumed | `docs/final/orchestration/proposals/E1-revised.md` at `f05a7ab` (branch `eval/E1-P`), task E1-P |
| Report consumed | `docs/final/orchestration/reports/E1-P-eval.md` at `f05a7ab` |
| Approval | decision #202: "I approve E1-D1 through E1-D7 with the following qualifications" (restated below) |
| Brief | `docs/final/orchestration/tasks/E1-I.md` at `1efcf8c` |
| Base | `experiment/scroll` at `852d1d7` |
| Sealed original | `aa2c0dd` (decisions #182, #185); `docs/final/evaluation/PROTOCOL.md`, `evaluation/h7_decision.py`, `evaluation/stats.py` and every `evaluation/heldout/H7*` artifact are byte-identical to it (a test compares git blob ids; no H7 file is opened) |

**This is a separate line from the `aa2c0dd` seal.** The revised code (`tools/eval/run_h7.py`,
`evaluation/controllers.py`, `evaluation/e1_reporting.py`, `evaluation/e1_variants.py`) is a new
line of code. `PROTOCOL.md` is not overwritten: it stays as sealed. The sealed H7 decision rule is not
changed: `decide` is called with the same arguments as before. Because the run command and the
controller registry changed after the freeze, `run_h7`'s frozen-commit check will refuse a real run
until a new freeze (`seal/T46` style) names a commit that contains this code; that step needs the
Evaluation Specialist and Saad and is not done here. The statistic that decides H7 is still the
sealed one: Wilson 95 % on score/16, FAIL, ACCEPT, INCONCLUSIVE as in `PROTOCOL.md` 3.3.

## 1. What counts as a trial (E1-1, D1)

The independent unit is the **condition**: one (start, subject seat, opponent kind). The **start**
is the cluster. Reports distinguish four things and never add them together:

1. **Independent starts**: distinct start configurations (with their guard layouts).
2. **Conditions**: (start, seat, opponent) triples. Several conditions on one start are correlated,
   and so are conditions against different opponents that produce the same game.
3. **Stochastic replicates**: rows of one condition whose outcome consumes a seed (a sampling
   policy, a noise wrapper, a disarm draw). Only these are seed-based trials.
4. **Duplicate deterministic executions**: rows of one condition with the same final-state hash
   (a seed sweep of greedy play against a scripted opponent). They count once.

A start and its seat-swapped mirror are one game seen from both sides when both controllers are the
same scripted one. Tables carry the nominal row count and the distinct-state count.
`evaluation/e1_reporting.py` (`execution_kinds`, `condition_table`) does this; a deterministic
condition whose rows differ is flagged, not averaged.

## 2. Inference mode (E1-2, D5)

Greedy argmax is the primary mode and the **only** H7 mode: it is what ships, it is deterministic and
it replays. Sampled inference is a separate investigation, reported as its own labelled row on
tuning and validation only, never in place of greedy, never on H7, and **not deployable**. It does
not change shipped inference (#196). Its replicates are the only seed-based trials in the project and
are summarised per condition first, then over starts.

## 3. The section 3 supplement (D2)

The section 3 supplement sits beside the sealed interval and never decides. For every comparison:

1. **Start-level table**: per start, the game results in seat order, with the start classed net
   positive, neutral or net negative (wins minus losses).
2. **Exact interval**: Clopper-Pearson 95 % on "starts not net negative" and on "starts net positive",
   given only with at least 8 starts. Wald is never used.
3. **Sign test**: exploratory, one-sided, exact, on non-neutral starts against the symmetry
   reference; not run on fewer than 5 non-neutral starts (8 of 8: p = 0.0039; 7 of 8: 0.035; 6 of 8:
   0.145; 5 of 8: 0.363).
4. **Cluster Wilson**: Wilson on the mean score share with n = number of starts. It is labelled, every
   time it is printed: **approximate sensitivity summary, not a formally valid cluster-adjusted binomial interval**.

For H7 the sealed Wilson interval on score/16 stays the decision statistic. For dev and validation
tables: per-condition outcomes first, then per-start means, then an interval over starts only
(never over rows or seeds); with fewer than 8 starts the table is printed and no interval.

**Symmetry reference.** The H7 reference plays baseline-4 against itself and reads the result from
the seat the policy takes, so it is one game seen from both sides and its wins minus losses is 0 by
construction. Reports call it the **symmetry reference**, not a "matched reference". Only the
wording of the H7 report output changes; `h7_decision.decide` is untouched.

## 4. Opponents (D3)

| Opponent | Role |
| --- | --- |
| baseline-4 (`versus-baseline`) | **primary**; tuning, validation and the only H7 opponent |
| baseline-disguise (T43) | specialist; development and validation only |
| baseline-weapon (T44) | specialist; development and validation only |

H7 is played against **baseline-4 only**. `run_h7` refuses any other opponent name, including a
specialist and a noise wrapper, before it writes a claim; `evaluation/controllers.py` registers the
two specialists as scripted controllers for the dev and validation harness
(`build("scripted", name="baseline-disguise")`) and refuses them for H7
(`check_h7_opponent`). Results are reported per opponent; opponent counts never multiply n.

## 5. Variation screens (D4)

Two screens, **validation only**, reported separately from the baseline-4 rows:

- **R2 start jitter** (`evaluation/e1_variants.py`): one rival moved one column inside its room.
  Variants are sensitivity checks, not unseen starts, and carry their parent. The **keep-out
  constraints are verified before any variant is generated**: the S2 keep-out, the used cells U and
  the H7 cells are supplied as three non-empty sets, and the generator fails closed (it raises when
  one is missing or empty, lists every rejected cell with its reason, and re-verifies every variant).
  The 9-column separation and 5-column guard rule of #165 must still hold.
- **R3 decision noise** (`NoisyController`): with probability fixed at **e = 0.05** per decision a
  uniformly random legal input replaces the controller's choice. e is a constant, not an argument; it
  is never tuned on results. The wrapper sees only the observation and legal list.

No engine variation (R5) and no held-out expansion (R1). Neither screen is run by this task; both
exist as code and tests only.

## 6. One H7 claim (D6)

H7 is read once, for **one H7 claim for one final frozen candidate across all weights files**. The
ledger refuses a second claim on the same sealed file for any weights SHA-256, not only the same one,
unless the owner's strict authorisation token is supplied (decision #203, E1-I-T2: JSON with non-empty
`authorised_by`, `date` and `disclosure`, plus `weights_sha256` equal to the candidate's weights hash,
`sealed_sha256` equal to the sealed file's hash and a recorded `decision_id`; single use, moved aside
atomically with the claim line; no token exists now). The refusal message requires that the earlier result be
disclosed with any later claim; a second claim that is allowed writes `second_claim`, `earlier_runs`
and the token into its ledger line. A crash consumes the claim. No candidate is chosen on H7. The
pre-run checklist of the proposal (weights SHA-256, frozen commit, seed key id, exact command, report
template, Saad's written go-ahead) is unchanged.

## 7. Stalemates and aborts (D7)

A stalemate is a game whose runner outcome is `draw:time_up`. Aborted games (`aborted`, any cap, any
harness error) are a **separate** count and are never merged into draws. Every table reports W, D
(`draw:time_up`), other draws, L, aborted, the time_up share, and a decisive-only line (W and L, draws
excluded) as a description with its n. **Sealed draw scoring is kept** (D = 0.5, #185); a policy
whose H7 outcome is INCONCLUSIVE because of draws is reported with the per-start table and the
time_up share, not rescued by the decisive-only line. A stalemate is a property of the pair.

### Wording correction: the 62 % rate

The proposal and report say baseline-4 stalemates in 62 % of reference games. That rate (5 of 8
starts) was **measured on V7**, the validation batch (b) dev file, and is not an H7 figure. The H7
reference rate is **computed from H7's own reference games only at the authorised final evaluation**;
until then no H7 stalemate rate exists and none is quoted. The H7 report prints it from the H7
reference rows next to the policy's `draw:time_up` share.

## 8. What this document does not do

It authorises no training, no H7 run, no deployment and no change to the engine, the observation
schema, the macro vocabulary or the sealed rule. It does not touch `aa2c0dd` or any H7 artifact.
