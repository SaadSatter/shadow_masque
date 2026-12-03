# E1-I: implement the approved revised E1 protocol (tech-lead → qa → evaluation-specialist → Gate 3; #202 item 3)

handoff_id: HO-E1-I-orchestrator · Base `experiment/scroll` at 852d1d7. Branch `task/E1-I`. Consume first: `proposals/E1-revised.md@f05a7ab` and `reports/E1-P-eval.md@f05a7ab` (branch `eval/E1-P`), and decision #202 (DECISIONS-2026-11-28.md). Issue #37.

**Do not open `evaluation/heldout/H7*` or `ledger.jsonl`, and never run `run_h7` against H7.** Test the guard with synthetic sealed files in `tmp_path`. The seal `aa2c0dd` and every H7 artifact stay byte-identical (add a test that hashes them against `aa2c0dd`).

**Implement:**
1. **New document, new seal line:** `docs/final/evaluation/PROTOCOL-E1-revised.md` states rules E1-1, E1-2, the section 3 supplement and D1–D7 as approved with Saad's qualifications (#202), plus a provenance section: revised code is a separate line from the `aa2c0dd` seal; nothing in PROTOCOL.md is overwritten.
   - D1: condition-level reporting with start-level clustering; distinguish independent starts, conditions, stochastic replicates and duplicate deterministic executions.
   - D2: start-level table, exact interval, exploratory sign test. Label fractional-score cluster Wilson intervals "approximate sensitivity summary, not a formally valid cluster-adjusted binomial interval". Sealed H7 decision statistic unchanged.
   - D3: baseline-4 primary; disguise and weapon specialists development/validation only; H7 baseline-4 only.
   - D4: R2 jitter and R3 noise (fixed e = 0.05), validation only, reported separately. Keep-out constraints verified before any jitter variant is generated. No engine variation, no held-out expansion.
   - D5: greedy is primary and the only H7 mode; sampled investigation separate, not deployable.
   - D6: one H7 claim for one final frozen candidate across all weights files.
   - D7: stalemate = `draw:time_up`; aborts separate; sealed draw scoring kept.
   - Correct the wording: the 62 % stalemate rate was measured on V7; the H7 reference rate is computed from H7's own reference games only at the authorised final evaluation.
2. **BL-4:** register `baseline-disguise` and `baseline-weapon` in `evaluation/controllers.py` (dev/validation; refuse them for H7).
3. **D6 guard:** `run_h7` refuses any second claim on the same sealed file, for any weights SHA, unless an explicit owner-authorisation token file is present; the refusal message requires disclosure of the earlier result. Failing tests first.
4. **Symmetry reference:** report wording "symmetry reference" in the H7 report template/output only; the sealed `decide` logic unchanged.
5. **Reporting helpers** in `evaluation/` (new module) for D1/D2/D7 tables, the exact interval and the sign test, tested on synthetic rows.
6. **R2/R3 generators**, validation-only and unrun except in tests: jitter variant generator with a keep-out check that fails closed; noise wrapper at e = 0.05 with a fixed seed.

Changing `tools/eval/run_h7.py` and `evaluation/controllers.py` is in scope (approved, #202). Do not edit existing tests or the frozen midterm suite. Targeted tests; no full suite (the orchestrator coordinates). No training. Report `docs/final/orchestration/reports/E1-I-tech-lead.md` (v2 header) = handoff to QA; push, draft PR to `experiment/scroll`, reference #37.
