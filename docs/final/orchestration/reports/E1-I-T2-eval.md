---
handoff_id: HO-E1-I-T2-eval
task_id: E1-I-T2
date: 2026-12-03 (ET)
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/E1-I-T2-tech-lead.md@95aed19 ; docs/final/orchestration/reports/E1-I-T2-qa.md@4afa9ec ; docs/final/orchestration/tasks/E1-I-T2-eval.md@8f2518f
source_branch: gate/E1-I-T2-eval
source_commit: see git log (head of gate/E1-I-T2-eval)
reviewed_commit: 4afa9ec
verdict: ACCEPT WITH NOTES
scope: Gate 2 of the strict second-claim token (#203 item 2); held-out discipline
next_action: Gate 3
student_decision_required: no
---

# E1-I-T2: evaluation-specialist report (Gate 2)

Never opened `evaluation/heldout/H7*` or any ledger; never ran `run_h7` on H7. Synthetic tmp files only. Targeted tests only. No training, no paid call.

## Verdict
ACCEPT WITH NOTES. No leak, no path from training to H7, no criterion failed.

## Review against #203
| Requirement | Result | Evidence |
| --- | --- | --- |
| Weights SHA-256 | Met | token `weights_sha256` must equal the policy key (lower-case hash the loader computes from the weights bytes); mismatch refused (`check_second_claim_token`) |
| Sealed artifact | Met | `sealed_sha256` must equal the manifest-verified file hash |
| Recorded decision | Met, weak | row existence only (note 2) |
| Single use, atomic | Met | digest in the claim line, `os.replace` then digest recheck, reuse/copy/symlink refused (QA 23 cases) |
| Original claim preserved | Met | ledger append-only; first line and `h7_results.json` byte-identical |
| Refusals consume nothing | Met | token present and no extra ledger line after each refusal |
| No claim authorised now | Met | no token file; `DEFAULT_OWNER_TOKEN` path absent; legacy `read_owner_token` and `owner_token_path` removed |

## Held-out discipline
The change touches only the claim guard. It reads no H7 data in tests (synthetic files), adds no CLI flag that names a token, and makes a second look at H7 harder than before (three bindings plus single use instead of three free-text fields). It cannot select a candidate on H7 by itself, but any authorised second claim remains a second look at H7: the ledger line records `second_claim`/`earlier_runs`, and the earlier result must be disclosed with it (D6). The token strengthens the record; it does not remove the need for Saad's written go-ahead.

## QA notes 1 and 2 (recommendations only, no scope expansion)
1. Fail-safe ordering (main ledger line written, guard-ledger append fails, token restored but dead): safe, since the claim stands and no extra claim is possible. Recommend: accept; optionally have `run_h7` report this case in its error text so the operator knows the token was spent. Not needed for Gate 3.
2. Decision-row check proves existence only: a row beginning `| N |` of any DECISIONS file satisfies it, so an unrelated decision id passes. Recommend: accept, because the owner's token is the authority and a content check would have to parse prose. If tightened later, require the row to contain a marker such as "second H7 claim" (a code change, so a separate task). Disclose in Gate 3.
Also noted: restore of a consumed token with `os.replace` could overwrite a new file at the same path (negligible).

## My changes (this branch)
- `tests/test_eval_e1_i_gate2.py`: rewrote the two superseded M1 tests. `test_one_token_authorises_exactly_one_later_claim_for_exactly_its_weights` (other weights refused with token intact, right weights allowed and token consumed, reuse refused, two claims in the ledger) and `test_the_token_must_name_a_weights_hash_a_sealed_hash_and_a_decision` (base fields kept, bindings present, legacy `read_owner_token` gone).
- Text only: `tools/eval/run_h7.py` module docstring and `docs/final/evaluation/PROTOCOL-E1-revised.md` section 6 no longer describe the three-field token or the default token file path.

## Tests
```
uv run --all-extras pytest -q tests/test_e1_i_t2.py tests/test_e1_i_t2_qa.py tests/test_t41_fix2_run_h7.py tests/test_t41_fix5.py tests/test_t41_fix4.py tests/test_t41_fix4_qa.py tests/test_e1_i_h7.py tests/test_eval_e1_i_gate2.py tests/test_e1_i_qa.py tests/test_e1_i_c1_qa.py tests/test_e1_i_c1_fixes.py tests/test_e1_i_c2_qa.py tests/test_e1_i_c2_fix.py
197 passed in 4.16s
```

## Gate 2 fields
Leak findings: none found. Probed: the change is evaluation tooling outside the observation/action boundary; no encoder, observation or seat code touched.
Baseline fairness: not affected; not re-assessed.
Reward and training method: not affected.
Checkpoint reproducibility: not affected; the token binds to the loader's weights hash.
Train / held-out separation: not weakened; no `tools/rl/` change, no H7 access by this review.
Evaluation validity and confounds: unchanged; a second H7 claim would be a second look and must be disclosed (D6).
Local inference performance: not measured (out of scope).
Replay and fallback: not affected.
Training-run readiness: not applicable to this task.

## Not checked
Full suite, real H7, ledger and token (forbidden), multi-process race beyond `os.replace` semantics.

## Student decision required
none
