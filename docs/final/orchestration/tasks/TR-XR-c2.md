# TR-XR-c2: corrective cycle 2 (bug-fix → qa → evaluation-specialist re-check → Gate 3)

Consume `reports/TR-XR-eval.md@1ee4769` (branch `gate/TR-XR-eval`) and `reports/TR-XR-c1-qa.md@6179260`. Branch `fix/TR-XR-c2` from 1ee4769.
- **F4 (blocker before any real run):** `build_report` and `verify_replay_set` must compare each table's rows with `plan_games`; an incomplete cell reads "Unreadable: incomplete (n of N)" and never yields an outcome-table row. The strict xfail in `tests/test_TRXR_eval.py` must pass (the Evaluation Specialist removes its marker).
- **F3 (fold in):** `verify` also checks each replayed row's recorded `result`/`status` against the replay; QA's two strict xfails in `tests/test_TRXR_c1_qa.py` must pass (QA removes markers). The report states that outcomes of non-replayed rows are as recorded.
Do not edit existing tests or QA/Gate 2 files. Synthetic fixtures and a bounded smoke (<10 min) only; no full experiment, no training, no H7. Targeted tests only. Report `reports/TR-XR-c2-bug-fix.md` (v2 header).
