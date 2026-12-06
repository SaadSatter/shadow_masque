# H7 authorisation package: facts for Saad (proposal; ML Agent, H7-PKG, 2026-12-05)

Status: **facts only.** Nothing here freezes, authorises or runs H7. No `evaluation/heldout/**` file (H6, H7, manifest, frozen pointer, ledger) was opened or executed; code, protocol text and file names were read at `c604be6` (`experiment/scroll`). Items marked **pending** are Saad's or are not yet knowable. Consumes `proposals/H7-freeze-TR-2.md` at `38b042e`.

## 1. "32 duels" against the original protocol (16 candidate games)

The two numbers count different things. Nothing about the scoring changed.

| Count | What | Where |
| --- | --- | --- |
| 8 | start configurations | `h7_decision.py:20` `N_STARTS = 8`; `PROTOCOL.md` 3.3 "Unit of analysis" |
| 16 | **candidate games** = 8 starts x 2 seat orders (policy as seat A with config `MvS`, then seat B with `SvM`) | `h7_decision.py:21` `N_GAMES = 16`; `run_h7.py` `POLICY_CONFIG`, loop at lines 402-408 |
| 16 | **symmetry-reference rows** = baseline-4 against itself (`SvS`), one row per (start, seat), read from the seat the policy takes | `run_h7.py` `REFERENCE_CONFIG`, same loop |
| 32 | games the harness plays in one call = 16 + 16 | `run_h7.py` docstring line 8 "the 16 + 16 rows" |

- The reference is not a second 16-game sample. `play(... REFERENCE_CONFIG, n)` is called with `n = 0` (seat A) and `n = 1` (seat B) but the same `seed` (0), so the two `SvS` runs of a start differ only in `row_id`. Read from code: if baseline-4 is deterministic they are the same game read from both sides, 8 distinct reference games, which is why `SYMMETRY_TEXT` says wins minus losses is 0 by construction. I did not run it; the determinism of the two replays is an assumption the Evaluation Specialist can confirm on development starts.
- **Scoring denominator.** `decide` uses only the 16 policy rows for the score: `h7_decision.py:84` `wilson(t["score"], N_GAMES)`, `:105` `score_share = score / N_GAMES`, `:105` `wilson_n = N_GAMES`. The 16 reference rows enter only at `:92` (`wins_minus_losses_ok`: policy W-L >= reference W-L). `_validate` (`:55-58`) raises unless there are exactly 16 games over 8 starts in both seats, and `:80-81` requires the reference to be the same 16 (start, seat) keys. `PROTOCOL.md` 3.3 states "The score share `s` is the score divided by 16", and the result line in `run_h7.py:518-520` prints "score X/16".
- **Unchanged since the seal.** `git diff aa2c0dd c604be6 -- evaluation/h7_decision.py evaluation/stats.py` is empty (run this session). SHA-256 at `aa2c0dd` and at `c604be6` are equal: `evaluation/h7_decision.py` `a02144ae433abdf494429ac8b606304bd387282e7460cc35e4e46fdd497d52b1`; `evaluation/stats.py` `9ac0fb371449e8b4c2f42ed46dcced86157855769920b58fad3d8dd744be66d0` (`wilson` at line 10).
- What did change after the seal: `tools/eval/run_h7.py`, +203 -15 lines over six commits (`bb1bed3`, `0adcb50`, `0223355`, `1430f52`, `95aed19`, `7d062d6`); SHA-256 at `c604be6` is `ca5e9e836a79c84bc6c28e5d37ef34fc91cf2bc06eede77f9bb1ee0e607e2c8f` (same as the `ad47780` value in the freeze proposal). By commit subjects and my reading of the current file the changes are guards (opponent check, one-claim ledger, strict second-claim token, hash-keyed sealed-file guard, refusals log, symmetry label) and reporting (`e1_reporting.h7_supplement`); the games played and the rows handed to `decide` are read as unchanged (`run_h7.py:402-408, 424`). That is my reading, not a line-by-line diff review; the Evaluation Specialist should confirm it.
- Wording to correct in the freeze proposal: its section 6 says "plays 32 duels". Read it as 16 candidate games + 16 reference rows (8 distinct reference games if deterministic); the score is out of 16.

## 2. Weights provenance

| Item | Value |
| --- | --- |
| Run commit | `88e997892c84c115f67f1aa3f7e8a492e594d3c9` (worktree `sm-run-88e9978` HEAD, checked this session) |
| Training artefact | `sm-run-88e9978/tools/rl/logs/scroll-run-3/weights.json` (sibling directory of this repository) |
| Integrated file | `agents/rl/weights/ppo-scroll-run-3.json` at `c604be6`; added by `203cddb` ("INT-I: pin TR-2 weights as RIVAL_*") |
| SHA-256 (both) | `254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab` (`shasum -a 256` on the artefact and on `git show c604be6:<path>`) |
| Size (both) | 428,208 bytes |
| Byte comparison | `cmp` of the two: identical (run this session) |
| Serialization or packaging change | none: same bytes, so the same `sm-ppo-mlp-1` JSON (251 features, sizes 251-64-64-9, tanh, last action `RIG_TRAP`). The integration commit adds the file, `RIVAL_WEIGHTS` / `RIVAL_SHA256` constants in `agents/rl/policy.py` (pinned to the same hash), a test, and changes `agents/modes.py` and `tools/web/build.py`; no weights rewrite |

`RIG_TRAP` is in the net's action list; masking is done by the policy wrapper (`macro_mask`), not by the file. I did not re-verify the mask this session.

`agents/rl/policy.py` changed since the seal (25 lines): an optional `sampler` argument (default `None`, which keeps the greedy argmax path) and the `RIVAL_*` constants. H7 passes no sampler (`run_h7.py:173,181` call `make_rl_rival(weights, sha256)`), and the script has no sampling option.

## 3. Exact configuration, rule and disclosures

**Configuration** (read from `run_h7.py` at `c604be6`): greedy argmax only (no sampler); opponent baseline-4 (`versus-baseline`, path margin 1) only, any other name raises `H7Error` (`controllers.py:73-76`); `--seed` default 0; `decision_every` default 6; 5.0 s timeout (`TIMEOUT_S`); defaults for `--h7`, `--manifest`, `--ledger`; default `--out evaluation/runs/<run id>-h7`; `--test-paths` and `--frozen-commit-file` not used. The net must have `encoder_valid is True` (`check_policy`).

**Command** (one call, no other flag; clean worktree at F; seed key outside the checkout, mode 0600):

```
python3 tools/eval/run_h7.py --weights agents/rl/weights/ppo-scroll-run-3.json \
  --sha256 254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab \
  --seed-key-file <KEY PATH, pending>
```

The weights path is the one at `c604be6`; re-check path and hash at F. Ledger lines go to `evaluation/heldout/h7_ledger.jsonl` and refusals to `h7_ledger.refusals.jsonl`; both are in `suite.LEDGER_FILES` (`suite.py:50-51`), hence in the allowed-after-seal set.

**Time cap.** Proposed 10 minutes (Saad sets it). The freeze proposal's estimate (0.071 s mean per game on the TR-2 comparison; seconds to about a minute) was not measured on H7.

**One-claim and interruption policy.** One H7 claim for one final frozen candidate across all weights files (E1-D6, #202, #203). The claim line is written to the ledger before the first game (`run_h7.py:374-376`), so a crash, interruption or abort consumes it. No retry, no rerun, no second-claim token (`H7.second_claim_authorisation.json` must not exist), no choosing another candidate on H7's result. A crashed game becomes an `aborted` row (`:396-399`), which FAILs by the sealed rule.

**Sealed acceptance rule** (`evaluation/h7_decision.py:69-78, 86-101`, unchanged since `aa2c0dd`):

> FAIL: any policy error, any aborted game, or a Wilson 95 % upper bound of the policy's score share below FAIL_UPPER_BELOW. ACCEPT: not FAIL, wins minus losses at least the reference's on the same 16 games, the Wilson lower bound at least ACCEPT_LOWER_AT_LEAST, and at least ACCEPT_MIN_WINS wins (#185). INCONCLUSIVE: neither.

Constants (`:22-24`): `FAIL_UPPER_BELOW = 0.5`, `ACCEPT_LOWER_AT_LEAST = 0.25`, `ACCEPT_MIN_WINS = 4`. Score = W + 0.5 D, divided by 16. Under the symmetry reference the W-L condition means "at least 0".

**The only sentence allowed on ACCEPT** (`PROTOCOL.md` 3.3, "Claim wording"): the policy is "not collapsing relative to baseline-4 on 8 unseen start configurations of the known map". Never "beats", "navigates", "reads the screen", or any other map. ACCEPT is not statistical superiority (`h7_decision.WORDING`). INCONCLUSIVE and FAIL are reported with the same numbers.

**Required disclosures in the H7 report:**
1. Incident 2026-12-03 (`INCIDENT-H7-2026-12-03.md`, #203): containment verdict CONFINED (0 meaningful seed, cell or pair matches; no games; no H7 data to any worker). The wording is taken from the freeze proposal section 5; I did not open the incident file.
2. `tools/eval/run_h7.py` changed after the seal (six commits, +203 -15; hash above); `h7_decision.py` and `stats.py` did not.
3. D2 supplement: the report also prints the start-level table and the **cluster Wilson** (n = 8 starts), labelled "approximate sensitivity summary, not a formally valid cluster-adjusted binomial interval" (`PROTOCOL-E1-revised.md` section 3, item 4). It decides nothing; the sealed Wilson on score/16 decides. The qualifier must travel with the number whenever it is quoted. The effective n is between 8 and 16 (`EFFECTIVE_N_NOTE`), so the sealed interval is optimistic.
4. Training-budget confound (TR-2): one seed; self-play 50 to 30 percent and the lurker changed together; 9.3 times TR-1's updates; replay logging on only in TR-2; development starts only; discovery probes partly trained against. A better result than TR-1 cannot be attributed to one change.
5. The stalemate reference printed is from H7's own reference games only; the 62 percent figure was measured on V7 and is not reused.
6. H7 does not authorise deployment or replacing the shipped policy by itself (#212, #213).
7. Rule change after development evidence (Saad, #234). TR-2 was trained under earlier combat rules. The final candidate includes R-V22a (`pop/versus.py`, f1b3c13; decisions #228, #229). The weights, observations and legal action interface are unchanged; the rule changes environment dynamics. The development impact analysis (`docs/final/PT2_IMPACT.md`: 19 of 408 development games changed, W/D/L 391/10/7 unchanged) was completed before H7 execution. All development evidence was produced under the previous rule, so development numbers and H7 numbers are not comparable. Unchanged aggregates do not show the six TR-2 criteria still hold.
8. Presentation (QA N1): nothing from a development-start result may be presented as H7 evidence.
9. Access (QA N1): only the worker Saad names may open H7 files.

Constraint on C: C must descend from f1b3c13 (contain R-V22a), and the frozen-commit record must state it.

## 4. The 14 authorisation elements

Numbering follows `H7-freeze-TR-2.md` section 7. Nothing below is Saad's wording.

| # | Element | Fact now | State |
| --- | --- | --- | --- |
| 1 | Candidate commit C and freeze commit F; `git diff --name-only C F` is exactly `evaluation/heldout/H7.frozen_commit` | C: the INT-I integrated candidate commit once INT-I is merged into `experiment/scroll`. `c604be6` carries the integrated weights but is not named as C here. F = C + one pointer-only commit, made only on Saad's instruction | **C pending, F pending** |
| 2 | Weights path at F and SHA-256 | `agents/rl/weights/ppo-scroll-run-3.json`; `254690a8...6ebab`, 428,208 bytes; byte-identical to the run artefact at `88e9978` (section 2) | filled; re-check at F |
| 3 | Sealed H7 file SHA-256 | recorded by the orchestrator in `REVIEW_LOG.md`; I did not open `H7.json` or the manifest | **pending** (orchestrator) |
| 4 | Narrow E1 amendment to `tests/test_e1_i_docs.py`: skip exactly `evaluation/heldout/H7.frozen_commit` in `test_every_h7_artifact_and_the_old_protocol_are_byte_identical_to_the_seal`; goes into C | #225 approved the **ledger** exemption only. The `H7.frozen_commit` exemption (freeze plan 3.2) **still needs Saad's explicit approval**; it edits an existing test and lands in C, not F | **pending: Saad's explicit approval** |
| 5 | SHA-256 of `run_h7.py`, `h7_decision.py`, `stats.py` at F; acknowledgement that `run_h7.py` changed after the seal | `run_h7.py` `ca5e9e83...e2c8f`; `h7_decision.py` `a02144ae...52b1`; `stats.py` `9ac0fb37...d66d0` (at `c604be6`; full values in section 1). The last two equal the seal | filled; **recompute at F** |
| 6 | Symmetry reading: wins minus losses at least 0 | `SYMMETRY_TEXT` (`run_h7.py:71-74`); section 1 | filled (Saad states it) |
| 7 | One claim, one run, a crash consumes it; no retry, no token, no re-choice | section 3 | filled |
| 8 | Greedy only, baseline-4 only, defaults, seed 0, the exact command | section 3 | filled except the key path |
| 9 | Who runs it, clean worktree at F, seed key outside the checkout, cap, output location, Saad reads the result himself | cap proposed 10 min; output `evaluation/runs/<run id>-h7/h7_results.json`; runner and key path open | **pending** |
| 10 | Rule unchanged and the allowed sentence | section 3 | filled |
| 11 | Incident and confound disclosures in the H7 report | section 3, items 1 to 9 | filled |
| 12 | What the result does and does not authorise | no deployment or replacement by itself (#212, #213) | filled (Saad states it) |
| 13 | Single claim before or after the first human playtests (Gate 2 E8); a later training run makes this candidate no longer final | an open choice | **pending: Saad** |
| 14 | Freeze after F: nothing that touches the run changes between F and the run | the run refuses any path changed between the frozen commit and HEAD outside `allowed_after_seal()` (`run_h7.py:116-117, 142-146`); documents count too | filled; Saad confirms |

Also pending, not an element: the Evaluation Specialist's dry check (reading `check_frozen` and `allowed_after_seal` against the real `C..F` file list; confirming the sealed blobs equal `aa2c0dd`) and seed-key creation (`--make-seed-key`, outside the checkout).

## 5. Limits of this package

- No test or game was run for it. Commands used: `git show`, `git diff`, `git log`, `shasum`, `cmp`, `wc` and file reads. It is a documents-only change.
- Not verified: `h7_decision.decide` arithmetic beyond reading it; determinism of the baseline-4 replays; `check_frozen` against a real `C..F` list (C and F do not exist yet); the action mask on `RIG_TRAP`.
