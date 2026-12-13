# E1-I-T2 Gate 2 (evaluation-specialist; #203 item 2)

Consume `reports/E1-I-T2-tech-lead.md@95aed19` and `reports/E1-I-T2-qa.md@4afa9ec` (branch `gate/E1-I-T2-qa`). Branch `gate/E1-I-T2-eval` from 4afa9ec.
1. Review the strict single-use second-claim token against #203 (weights SHA-256, sealed artifact, recorded decision, single-use atomic, original claim preserved) and held-out discipline; assess QA notes 1–2 (fail-safe ordering; decision-row check only proves existence) and recommend, do not expand scope.
2. Your own Gate 2 file `tests/test_eval_e1_i_gate2.py`: rewrite `test_one_token_authorises_every_later_claim_whatever_the_weights` and `test_the_token_has_no_field_that_names_a_weights_hash` to assert the #203 behaviour (they documented the superseded M1 finding).
3. Update the stale descriptions of the old three-field token in the `tools/eval/run_h7.py` module docstring (line ~24, text only) and `docs/final/evaluation/PROTOCOL-E1-revised.md` (~line 113); no code change.
Never open `evaluation/heldout/H7*` or the ledger; never run run_h7 on H7. Targeted tests only: all E1-I, E1-I-c1/c2, E1-I-T2 and T41 run_h7 test files must pass. Report `reports/E1-I-T2-eval.md` (v2 header).
