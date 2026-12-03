# E1-I-c1: corrective cycle 1 (bug-fix → qa → Gate 3; #202 item 3)

Consume `reports/E1-I-eval.md@64dd109` (branch `gate/E1-I-eval`) and `reports/E1-I-qa.md@eb09cb4`. Branch `fix/E1-I-c1` from 64dd109.
Repair, each with regression coverage (failing first; the strict xfail for F1 must flip):
- **F1:** `e1_reporting.start_level_summary` counts an aborted start as "not net negative"; aborts must be excluded/reported separately per D7, not flatter the exact interval.
- **N1:** a deterministic condition with differing outcomes is flagged but still averaged in the start table; the protocol says not averaged.
- **N4:** `run_h7 --test-paths` with a fresh `--ledger` and default `--h7` can skip the earlier-claim and frozen-commit checks; the D6 guard must not be bypassable this way on the real sealed file.
Out of scope (Saad decides): owner-token semantics (M1), the failing `test_a_different_policy_may_still_run`, the new freeze, N2/N3. Never open `evaluation/heldout/H7*` or the ledger; never run run_h7 on H7; synthetic files only. Do not edit existing tests. Targeted tests only. Report `reports/E1-I-c1-bug-fix.md` (v2 header).
