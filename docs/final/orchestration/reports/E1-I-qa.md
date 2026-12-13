---
handoff_id: HO-E1-I-qa
task_id: E1-I
date: 2026-12-03 (ET)
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/E1-I-tech-lead.md@9245e33 ; docs/final/orchestration/tasks/E1-I-qa.md@fd3a2b4
source_branch: gate/E1-I-qa
source_commit: see the commit that holds this file
reviewed_commit: 9245e3317ef442968717237e2cbb9e4275589c77
verdict: ACCEPT WITH NOTES
scope: Gate 1 on E1-I (protocol document, BL-4, D6 guard, symmetry wording, reporting helpers, R2/R3)
acceptance_criteria: brief checks (table below)
tests_and_evidence: tests/test_e1_i_qa.py (23 new); targeted runs below
findings_and_limitations: two items flagged for Saad (not ruled); two minor notes
next_action: Gate 2 (Evaluation Specialist), then Gate 3; Saad to rule on flags (a) and (b)
student_decision_required: no
---

# E1-I: QA report (Gate 1)

Never opened `evaluation/heldout/H7*` or the ledger; never ran `run_h7` on H7 (synthetic sealed files in `tmp_path` only). Targeted tests only, no full suite, no training.

## Results
- E1-I tests (`test_e1_i_h7/reporting/variants/docs`): `76 passed in 0.51s`.
- Regression set named in the handoff: `1 failed, 210 passed, 1 warning in 9.32s`; the one failure is `tests/test_t41_fix2_run_h7.py::test_a_different_policy_may_still_run`. No other existing test fails because of E1-I.
- My new `tests/test_e1_i_qa.py`: `23 passed in 0.07s`.

## Acceptance criteria -> evidence
| Check | Met | Evidence |
| --- | --- | --- |
| Protocol doc vs #202: D1 condition/start clustering | Met | PROTOCOL-E1-revised.md s1 (start is the cluster; conditions, replicates, duplicate deterministic executions kept apart) |
| D2 start table, exact interval, exploratory sign test, cluster Wilson labelled approximate | Met | s3; interval only with >= 8 starts; sign test not under 5 non-neutral; label constant `CLUSTER_LABEL` |
| D3 baseline-4 primary, specialists dev/validation only, H7 baseline-4 only | Met | s4; `check_h7_opponent`; QA test refuses specialists, noise name, empty and wrong-case names before any claim |
| D4 R2/R3 validation only, e = 0.05, keep-out verified first | Met | s5; `_check_keepout` runs first in `jitter_report`; `NoisyController` refuses any other e; QA measured visible change rate 0.0375 = 0.05 x 3/4 on 20,000 decisions, reproducible per seed |
| D5 greedy only H7 mode, sampled not deployable | Met | s2 |
| D6 one claim for one candidate | Met | `run_h7`; QA test: a crashed claim still consumes the file; token file is at repo root, outside `EVALUATOR_DIRS`, and `suite._dirty` ignores it (tested) |
| D7 stalemate = draw:time_up, aborts separate, sealed scoring kept | Met | s7; `_game` adds `reason` |
| 62 % corrected to "measured on V7"; H7 rate computed from H7's own games at final evaluation | Met | s7 "Wording correction" |
| Controller registration; H7 refusals | Met | `controllers.py` diff read; refusal happens before `verify_sealed` and before the claim |
| D6 guard, synthetic sealed files only | Met | `test_e1_i_h7.py` plus QA crash and opponent tests |
| "symmetry reference" wording, `decide` unchanged | Met | `git diff aa2c0dd HEAD` for `h7_decision.py`: empty; only the printed line and header changed; `decide` still called with the same arguments, supplement computed after it |
| Reporting numbers independent | Met | Clopper-Pearson for 7 (k,n) pairs matched an exact-Fraction bisection (not the code's float path) to 1e-6, e.g. 4/8 = 0.15701 to 0.84299, 0/8 upper 0.36942; sign tests 8/8 0.00391, 7/8 0.03516, 6/8 0.14453, 5/8 0.36328 match exact binomial tails; Wilson 4/8 = 0.215 to 0.785 (the doc's 0.22 to 0.78 is a rounding) |
| R2 keep-out fail-closed | Met | empty/absent set raises `JitterError`; rejected cells listed with reason; `verify_variants` re-checks |
| R3 e = 0.05 | Met | constant, not an argument |
| H7 artifacts, PROTOCOL.md, h7_decision.py, stats.py byte-identical to aa2c0dd | Met | `git diff --stat aa2c0dd 9245e33 -- evaluation/heldout docs/final/evaluation/PROTOCOL.md evaluation/h7_decision.py evaluation/stats.py` printed nothing (tree-level compare; no content read) |
| No image files committed | Met | `git diff --name-only 852d1d7..HEAD` lists 10 text files (docs, evaluation, tests, tools/eval); no image |
| Scope | Met | only the paths the report lists; `run_h7.py` and `controllers.py` are the two #202-approved changes |

## Flags for Saad (not ruled)
- (a) `tests/test_t41_fix2_run_h7.py::test_a_different_policy_may_still_run` fails by design: D6 forbids what it asserts. It needs an authorised edit (replace by the opposite assertion, already covered by `test_a_second_claim_with_another_weights_hash_is_refused`) or a recorded waiver. The full suite stays red until then.
- (b) `allowed_after_seal()` is not extended, so a real H7 run is refused by the frozen-commit check until a new freeze names a commit containing this code.

## Findings (all minor, not reproduced as failures)
- M1 minor: `tools/eval/run_h7.py` `read_owner_token` / D6 — the token is not consumed. Once the file exists, every later claim on that sealed file is allowed (each records the token). Expected for a file-based owner token; repro: write a valid token, make three claims with distinct keys, all pass. Suggest the Evaluation Specialist decide whether the token should name the permitted weights SHA.
- M2 minor: the D6 guard counts only `status: "claimed"` lines for the same `h7_sha256`; this is the intended behaviour, and the QA crash test confirms a crash consumes the claim. Unverified concern only: a ledger rewritten by hand would bypass it (same as before E1-I).
- Cluster Wilson uses fractional successes; it is labelled approximate, as #202 requires.

## Not checked
Full suite (instructed); any real H7 or ledger content (forbidden); the jitter generator on real S2/used/H7 cell sets (none exist); browser build (not touched); CI files (no change in diff).

## Requested next action
Gate 2 (Evaluation Specialist: baseline registration, held-out discipline, scenario generator), then Gate 3. Saad to rule on flags (a) and (b).
