---
handoff_id: HO-E1-I-T2-tech-lead
task_id: E1-I-T2
date: 2026-12-03 (ET)
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/E1-I-T2.md@059e008 ; docs/final/orchestration/reports/E1-I-c2-qa.md@8ac4e43
source_branch: task/E1-I-T2
source_commit: 1430f52f0e9308fe122465c46f7df12610846060
reviewed_commit: n/a
verdict: n/a
scope: two #203-authorised test edits; strict second-claim token in tools/eval/run_h7.py
next_action: QA review, then Evaluation Specialist (hidden-claim guard), then Gate 3
student_decision_required: no
---

# E1-I-T2: tech-lead report

Status: done

Never opened `evaluation/heldout/H7*` or any ledger; never ran `run_h7` on H7. Synthetic files in tmp dirs only. Targeted tests only (no full suite run).

## Work completed
- Edited the two tests #203 names, nothing else: `test_a_different_policy_may_still_run` is now `test_a_different_policy_is_refused_after_the_sealed_evaluation_is_consumed` (asserts the "second claim" refusal, no game played, one ledger line). `test_explicit_frozen_commit_file_is_used` now runs on a synthetic non-sealed `--h7`/`--manifest` and asserts the explicit frozen file replaces the default.
- New `tests/test_e1_i_t2.py` (30 cases), written and seen failing (30 failed) before the code.
- `tools/eval/run_h7.py`: a second claim needs a token with `authorised_by`, `date`, `disclosure`, `weights_sha256` (must equal the candidate's file hash), `sealed_sha256` (must equal this sealed file's hash), and `decision_id` (must be a row `| id |` in `DECISIONS-*.md`; `#` prefix allowed). Hashes are case-insensitive. Single use: the claim line carries the token digest, a reused digest (same file, a copy, or in the guard ledger) is refused as "already used". Consumption: `os.replace` moves the token aside, re-checks its digest, then the claim line is appended (and the guard ledger); if the append fails, the token is moved back. Failed validation consumes nothing. The ledger stays append-only, so the original claim and `h7_results.json` are untouched. The refusal text now names what the token must carry. No token exists and no claim is authorised.

## Paths
`tools/eval/run_h7.py`, `tests/test_e1_i_t2.py` (new), `tests/test_t41_fix2_run_h7.py`, `tests/test_t41_fix5.py` (one test each), this report.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Two authorised test edits only | Met | `git diff 8ac4e43..1430f52 --stat` on tests: one function in each file |
| 2 | Token names weights SHA and sealed SHA | Met | `test_a_token_for_other_weights_is_refused`, `..._another_sealed_artifact_...`, malformed-hash cases |
| 3 | References a recorded decision id | Met | `test_an_unrecorded_decision_id_is_refused`, default lookup test |
| 4 | Single use, atomic with the claim line | Met | reuse, copy, guard-ledger, token-file-moved, failed-write-restores tests |
| 5 | Original claim and result preserved | Met | `test_the_original_claim_and_result_are_preserved` |
| 6 | No claim authorised now | Met | no token created; default path absent |

## Tests run
```
uv run --all-extras pytest -q tests/test_e1_i_t2.py tests/test_t41_fix2_run_h7.py tests/test_t41_fix5.py tests/test_t41_fix4.py tests/test_t41_fix4_qa.py tests/test_e1_i_h7.py tests/test_eval_e1_i_gate2.py tests/test_e1_i_qa.py tests/test_e1_i_c1_qa.py tests/test_e1_i_c1_fixes.py tests/test_e1_i_c2_qa.py tests/test_e1_i_c2_fix.py
1 failed, 173 passed in 3.52s (the failure is the Gate 2 file above)
```

## Findings
Orchestrator ruling applied (after the first report): the legacy three-field path is deleted (`read_owner_token`, the `owner_token_path` parameter and its branch in `run_h7`). `tests/test_e1_i_h7.py` (this line's own file) now uses the strict token. `tests/test_eval_e1_i_gate2.py` is not edited, as instructed. Left failing, for the Evaluation Specialist at Gate 2: `test_eval_e1_i_gate2.py::test_one_token_authorises_every_later_claim_whatever_the_weights` (TypeError, it passes `owner_token_path`). `test_the_token_has_no_field_that_names_a_weights_hash` still passes only because `TOKEN_FIELDS` (the three base fields) is unchanged; it is now stale in meaning.

## Known limitations
- Token validity does not check that the cited decision actually authorises a second claim, only that the row exists (decision #203 itself would pass once it is on the base). The owner's authority is the token's existence.
- `os.replace` is atomic on one filesystem; a token on another mount than itself is not a concern (same directory rename).
- This base (8ac4e43) holds decisions up to 151; the default-lookup test uses 151.

## Unresolved findings
`test_eval_e1_i_gate2.py::test_one_token_authorises_every_later_claim_whatever_the_weights` fails until the Evaluation Specialist updates it.

## Requested next action
Commit to review: 1430f52f0e9308fe122465c46f7df12610846060 on task/E1-I-T2
What changed: second-claim token is now bound to weights hash, sealed hash and a recorded decision, single use, consumed with the claim line; two authorised test edits.
How to check it: the targeted command above; `tests/test_e1_i_t2.py` per case.
What I am unsure about: decision check is existence only; no concurrency stress test beyond `os.replace` semantics.
Touches the knowledge boundary or AI seat: no (evaluation tooling; guards a hidden-set claim, so Evaluation Specialist review is suggested)

## Student decision required
none
