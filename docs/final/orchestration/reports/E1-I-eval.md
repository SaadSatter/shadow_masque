---
handoff_id: HO-E1-I-eval
task_id: E1-I
date: 2026-12-03 (ET)
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/E1-I-eval.md@700e04b ; docs/final/orchestration/reports/E1-I-tech-lead.md@9245e33 ; docs/final/orchestration/reports/E1-I-qa.md@eb09cb4 ; decision #202 (DECISIONS-2026-11-28.md@700e04b)
source_branch: gate/E1-I-eval
source_commit: eb09cb4 (branched from it; this report and tests/test_eval_e1_i_gate2.py are the only additions)
reviewed_commit: eb09cb4 (tech-lead code at bb1bed3, QA tests at eb09cb4)
verdict: ACCEPT WITH NOTES
scope: Gate 2 on E1-I: statistical soundness of PROTOCOL-E1-revised.md and e1_reporting.py against #202, held-out discipline of BL-4 and the D6 guard, M1, R2/R3, sealed decide unchanged
acceptance_criteria: brief E1-I-eval (table below)
tests_and_evidence: tests/test_eval_e1_i_gate2.py (7 pass, 1 strict xfail); targeted run below
findings_and_limitations: one defect (F1) for the Bug Fix Agent; four notes; the failing existing test and the new freeze are not ruled on
next_action: Gate 3; Bug Fix for F1 before the supplement is used in any real report; Saad rules on the superseded test, the new freeze and the M1 recommendation
student_decision_required: no
---

# E1-I: evaluation-specialist report (Gate 2)

Status: done.

Never opened `evaluation/heldout/H7*` or any ledger. Never ran `run_h7` against H7: every guard test uses a synthetic sealed file in `tmp_path`. Targeted tests only, no training, no `--live`. I did not rule on the failing `test_a_different_policy_may_still_run` or on the new freeze.

## Work completed
Read the brief, the Tech Lead report, the QA report, decision #202, `PROTOCOL-E1-revised.md`, the `run_h7.py` and `controllers.py` diffs against `aa2c0dd`, and all of `evaluation/e1_reporting.py`. Probed the reporting helpers and the D6 guard with synthetic rows and ledgers, and wrote 8 Gate 2 tests.

## Paths
Added: `tests/test_eval_e1_i_gate2.py`, this report. Nothing else changed.

## Acceptance criteria -> evidence
| # | Check (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | D1: condition is the unit, start is the cluster, four execution kinds kept apart | Met, with N1 and N2 | PROTOCOL s1; `execution_kinds`, `condition_table`, `_units`. Seat-swapped duplicates of a scripted-vs-scripted game are named but not merged in code |
| 2 | D2: start table, exact interval only at 8+ starts, exploratory sign test, cluster Wilson labelled approximate | Met except F1 | `CLUSTER_LABEL` is attached to every cluster Wilson output (`cluster_wilson`, also the H7 supplement fallback). Clopper-Pearson solved by bisection with the right tail directions; sign test is the exact one-sided binomial tail; both match QA's independent Fraction checks. F1 breaks the "not net negative" count |
| 3 | D7: stalemate is `draw:time_up`, aborts separate, sealed draw scoring kept | Met | `stalemate_table`; aborts get their own column; `_game` adds `reason` without touching `decide`'s inputs. F1 is where an abort leaks into a favourable count |
| 4 | 62 % wording | Met | PROTOCOL s7: "measured on V7"; H7 rate computed from H7's own reference games only at the final evaluation (`h7_supplement` -> `reference_stalemate`) |
| 5 | Held-out discipline of BL-4 registration | Met, with N3 | See "Train / held-out separation" |
| 6 | D6 guard | Met as written; two weaknesses (M1, N4) | See "Train / held-out separation" and M1 |
| 7 | M1 recommendation | Done | See M1 |
| 8 | R2 keep-out and R3 e = 0.05 as validation-only screens | Met | See "Evaluation validity and confounds" |
| 9 | Sealed `decide` unchanged | Met | `git diff --stat aa2c0dd HEAD -- evaluation/h7_decision.py evaluation/stats.py docs/final/evaluation/PROTOCOL.md` prints nothing; `git diff --name-only aa2c0dd HEAD -- evaluation/heldout` prints nothing (tree-level compares, no content read). `run_h7` calls `decide(policy_games, reference_games, strata)` exactly as before and computes the supplement after it |

## Tests run
```
uv run --extra train --extra play pytest -q tests/test_eval_e1_i_gate2.py tests/test_e1_i_h7.py tests/test_e1_i_reporting.py tests/test_e1_i_variants.py tests/test_e1_i_docs.py tests/test_e1_i_qa.py
105 passed, 1 xfailed in 1.48s
```
The xfail is F1 (strict: it will start failing the suite once F1 is fixed, which is the signal to delete the marker). The full suite was not run.

## Findings

### F1 [minor, reproduced; Gate 2 defect for the Bug Fix Agent] an aborted start counts as "not net negative"
- Where: `evaluation/e1_reporting.py`, `start_level_summary`: `"not_net_negative": n - neg` and `exact_not_net_negative = clopper_pearson(n - neg, n)`.
- Reproduce: `uv run --extra train --extra play pytest -q tests/test_eval_e1_i_gate2.py::test_an_aborted_start_is_not_counted_as_not_net_negative` (xfail strict). Synthetic: 8 starts, 6 net negative, 2 with an aborted game. Result: `not_net_negative = 2`, interval 0.032 to 0.651, so the two aborted starts are counted as successes.
- Expected: D7 keeps aborts separate and the document says an abort is never merged into another class. An aborted start should not be in the numerator (count it as a failure for "not net negative", or report the interval both ways). Aborted games are already scored 0 in `score`, so the cluster Wilson is conservative; only the exact interval and the printed count flatter.
- Impact: supplement only. The sealed Wilson on score/16 still decides H7, and `decide` reports aborts separately. But the number would sit beside the decision in the final report, so fix it before first real use.

### Notes
- N1 [minor, reproduced]: `start_table` averages a deterministic condition whose rows have different state hashes (one win and one loss with different hashes gives class `neutral`). `execution_kinds` lists it under `nondeterministic_conditions`, but PROTOCOL s1 says such a condition is "flagged, not averaged". Suggest `start_level_summary` carry the flagged conditions and mark the start class. Test: `test_a_deterministic_condition_with_two_outcomes_is_flagged_but_still_averaged`.
- N2 [minor, reproduced]: `start_table` merges opponents inside a start (a win against baseline-4 and a loss against baseline-weapon make the start `neutral`). The document says tables are per opponent and "opponent counts never multiply n", but the helper does not enforce it. Callers must filter rows by opponent first; recommend a `ValueError` when rows carry more than one opponent. Also the `stochastic` flag is caller-supplied: a deterministic seed sweep wrongly marked stochastic would count every duplicate as a replicate (pseudo-replication). The harness, not the analyst, should set it. Test: `test_start_class_merges_opponents_so_callers_must_filter_by_opponent`.
- N3 [minor, by reading]: the H7 opponent refusal is a refusal point, not a selector. `run_h7(opponent=...)` checks the name and nothing else; the H7 games are driven by the sealed `POLICY_CONFIG` (`MvS`, `SvM`) and `REFERENCE_CONFIG` (`SvS`), whose `S` is baseline-4. The real protection is that no sealed config names a specialist or a noise wrapper, and that `make_scripted`'s path for `versus-baseline` and its `SCRIPTED_SOURCES` hash are unchanged. That is sound, but the new freeze should include a test that the sealed config letters resolve to `versus-baseline` and the policy, so the guard is not only nominal.
- N4 [minor, by reading; pre-existing path, now relevant to D6]: D6 reads only the ledger it is given. The CLI accepts `--test-paths` with a non-default `--ledger` and the default `--h7` (only `non_default_paths` is checked, and the frozen-commit check is skipped when any path is non-default). By reading `main()`, that combination would run the real sealed H7 against a fresh empty ledger: no earlier claim is seen and the frozen-commit check is skipped (the dirty-tree check still applies). I did not run it, since it would open H7. Reproduced on synthetic files only: `test_a_fresh_ledger_path_does_not_see_the_earlier_claim`. This predates E1-I, but D6's "one claim" is only as strong as the ledger location. Recommend for the new freeze: `--test-paths` refuses when `--h7` or `--manifest` is the default, or the claim is also recorded in a second place (for example the frozen-commit file).

## M1: the owner token (recommend, not changed)
Reproduced (`test_one_token_authorises_every_later_claim_whatever_the_weights`): one valid token file allows any number of later claims with any weights hash; the claim line records the token's SHA-256 but nothing checks it. `TOKEN_FIELDS` has no weights field. Recommendation, for the Tech Lead to implement on Saad's authority:
1. Add a required field naming the permitted weights SHA-256 (the loader's computed, lower-case hash) and refuse a token whose field differs from `policy_key`.
2. Make it single-use: refuse a token whose own SHA-256 already appears as `owner_token.sha256` in any ledger line. The ledger already records the data needed.
3. Bind it to the earlier run ids it discloses (`earlier_runs`), so it cannot be reused after a third claim.
Together these turn a standing licence into one named exception. The token stays outside `evaluation/`, so it does not dirty the tree.

## Leak findings
Not applicable to the seat boundary: E1-I touches no observation, action, encoder, macro or seat code (the diff lists only docs, `evaluation/`, `tools/eval/run_h7.py` and tests). Probed for held-out leakage instead: nothing in the diff reads, quotes or enumerates `evaluation/heldout/H7*` content; the jitter generator takes the H7 cell set as a caller argument and cannot read H7. None found.

## Baseline fairness
BL-4 registers `baseline-disguise` and `baseline-weapon` as scripted controllers through the same `make_scripted` path, with a `source:` version hash that includes each specialist's file. They are development and validation opponents only; baseline-4 stays the primary and the only H7 opponent. Their competence was assessed in T43 and T44, not here. Nothing in `suite.py` selects them yet.

## Reward and training method
Not touched. Training remains unauthorised (#202).

## Checkpoint reproducibility
Not touched. D6 is keyed on the SHA-256 computed from the weights bytes, so an upper-case string cannot make a second key (existing behaviour retained).

## Train / held-out separation
- BL-4: specialists are refused for H7 by name before the claim (QA tested empty, wrong-case and noise names) and are not reachable from the sealed configs (N3).
- D6: a crash consumes the claim (QA test); refusals go to the refusals file, not the ledger; the refusal comes before the claim, so a refused attempt consumes nothing. The same key still gets "already run" and a token never overrides it. The guard counts `status: "claimed"` lines for the same `h7_sha256`, so it keys on the sealed file's hash, not the ledger's name (weakness N4: the ledger path). A regenerated H7 file would have a new hash and a fresh claim; #202 forbids regeneration, and the frozen-commit check plus the byte-identical blob test cover it, but D6 itself does not.
- The token lives at the repository root, untracked, outside `EVALUATOR_DIRS`, and `suite._dirty` ignores it (QA tested), so it does not join the frozen diff.
- The new code is a new line (`PROTOCOL-E1-revised.md` s0): `PROTOCOL.md`, `h7_decision.py`, `stats.py` and every `heldout/H7*` file have no diff against `aa2c0dd`.

## Evaluation validity and confounds
- Statistical soundness against #202: D1 (condition unit, start cluster) is implemented as written apart from N1 and N2. D2 gives the start table, the exact interval at 8+ starts, an exploratory sign test and a cluster Wilson labelled approximate on every print, matching #202's wording. The sign test is one-sided against a 0.5 null on non-neutral starts, the right null for the symmetry reference. Two exact intervals, one sign test and a Wilson are reported with no multiplicity correction; the document calls them descriptive and exploratory, which is acceptable only if no report treats any of them as confirmatory. Power with 8 starts is low (5 of 8 gives p = 0.36 and an exact interval of roughly 0.24 to 0.91); say so in any report.
- "4 of 8 gives 0.22 to 0.78" in the document is a rounding of 0.215 to 0.785 (QA); cosmetic.
- D7: the sealed scoring (D = 0.5) remains the decider; the decisive-only line is labelled description only.
- R2 jitter: the keep-out check runs first (`_check_keepout` in `jitter_report`); an empty or absent set raises `JitterError`; rejected cells are listed with a reason; `verify_variants` re-checks every emitted start. Validation only, carries its parent, unrun on real inputs (no real S2, used or H7 cell sets exist). Sound as a design; the real test comes when an authorised step supplies the three sets. Variants are correlated with their parent and must be summarised per parent, not counted as extra starts.
- R3 noise: e = 0.05 is a module constant, another value raises, two draws per decision fix the stream by seed, and QA measured a visible change rate of 0.0375 (the replacement is uniform over legal inputs and may equal the inner choice). Fine as a validation screen. The document should say that the visible change rate is lower than e. Never an H7 mode.
- Confounds that remain: few starts, nearest-figure targeting, one frozen candidate, baseline-4 stalemating in a large share of validation games (62 % on V7 only), and seat-swapped scripted games that are one game seen from both sides.

## Local inference performance
Not measured; out of scope (no policy or inference code changed).

## Replay and fallback
Not touched. A refused or crashed H7 attempt is a recorded refusal or a consumed claim, never dropped. A replay is never new evidence.

## Training-run readiness
Not ready for any H7 claim: (a) a real run is refused by the frozen-commit check until a new freeze names a commit containing this code (Saad's and the orchestrator's step; not ruled here); (b) F1 and the N4 hardening should land before that freeze, since the freeze would otherwise seal them in; (c) the superseded `test_a_different_policy_may_still_run` needs the orchestrator's and Saad's disposition. Training is not authorised and nothing here starts it.

## Known limitations
- Reporting helpers and the guard checked only on synthetic rows and ledgers; no real result file was read.
- N3 and N4 are by reading: I did not exercise `main()`, because it opens the real sealed file.
- Full suite not run; no browser or latency measurement.

## Requested next action
- Bug Fix Agent: F1 (and N1, N2 if the orchestrator agrees); no change to `h7_decision.py`, `stats.py` or any H7 artifact.
- Tech Lead, on Saad's authority: M1 token hardening and N4, before the new freeze.
- Saad: the superseded test, the new freeze, and whether to adopt the M1 recommendation.

## Student decision required
None.
