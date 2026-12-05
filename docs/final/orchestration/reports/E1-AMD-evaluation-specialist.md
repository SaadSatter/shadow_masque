---
handoff_id: HO-E1-AMD-evaluation-specialist
task_id: E1-AMD
date: 2026-12-05 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/E1-AMD-qa.md@e6b6ad0; docs/final/orchestration/reports/E1-AMD-tech-lead.md@9fe56c5
source_branch: gate/E1-AMD-eval
source_commit: see the commit that adds this file
reviewed_commit: e6b6ad0 (code identical to 9fe56c5)
verdict: ACCEPT WITH NOTES
scope: Gate 2 for E1-AMD (#225), targeted tests only; no held-out file opened, run_h7 not run
next_action: Orchestrator Gate 3
student_decision_required: no
---

# E1-AMD: Evaluation Specialist report (Gate 2)

Verdict: **ACCEPT WITH NOTES**. No leak, no weakening of H7 one-claim or decision integrity. One recommendation on the real-repo test (note 1).

## Run
`uv run --frozen --all-extras pytest -q tests/test_e1_amd_ledger.py tests/test_e1_i_docs.py tests/test_e1_i_t2.py tests/test_t41_fix2_run_h7.py` -> `76 passed in 1.60s` (run by me, this session). Full suite not run. I read `tests/test_e1_amd_ledger.py`, the diff to `tests/test_e1_i_docs.py`, `suite.LEDGER_FILES`, `run_h7.allowed_after_seal()`, and the incident record. I opened no file under `evaluation/heldout/`.

## Judgement on the brief's questions
1. **Exemption vs `allowed_after_seal()` and `LEDGER_FILES`: consistent.** `LEDGER_EXEMPT` is the same four literals as `suite.LEDGER_FILES` (evaluation/suite.py:50), and `allowed_after_seal()` is `SEAL_DATA_FILES + SEAL_TEST_FILES + LEDGER_FILES + (FROZEN_REL,)`. The test file exempts a strict subset of what the run is already allowed to change; `H7.frozen_commit` is allowed after the seal for the run but stays compared by the test (stricter than the run, which is fine). `test_the_exemption_is_exactly_the_four_named_ledger_files` pins equality with `suite.LEDGER_FILES`, so a future change to one without the other fails.
2. **Real-repo `git diff --numstat` on a held-out ledger: acceptable for counts, but I recommend narrowing it (note 1).**
3. **H7 one-claim and decision integrity: not weakened.** No change to `run_h7.py`, `h7_decision.py`, `stats.py`, scenarios or scoring (QA's `--name-only` diff confirms; I agree from the diff of the test file). The three one-claim tests run on synthetic sealed files and exercise the real `run_h7` code path (second claim refused, same weights refused, refused claim is a pure append). The ledger exemption cannot let a rewritten ledger pass undetected after the run once the real-repo append-only check bites (and the synthetic cases prove its logic for truncation, edits, insertion, emptying).

## Notes
1. **Real-repo test and the H7 isolation rules.** The module docstring and QA say the real-repo check reads only counts and hunk headers. Counts yes (`--numstat`), but `only_appended` runs `git diff -U0` and captures the full diff text into Python memory, then regexes the headers. The body of `evaluation/heldout/ledger.jsonl` (the H6 ledger at the seal; after an H7 run, possibly the H7 results) therefore passes through the test process, though nothing prints it: the assertion message shows only the path, and `check=True` errors carry the command, not stdout. This is not a violation of the incident rules (the incident concerned H7 scenario data; the ledger holds results, and nothing is surfaced), and it is trivially true today. But the INCIDENT-H7 intent is that no agent process handle held-out content, so I recommend, as a follow-up and not as a blocker: confine the real-repo path to `git diff --numstat` only (assert deleted == 0 for each ledger), and keep the prefix/insertion logic in the synthetic-repo tests, or run the full check as a post-run step by Saad or the orchestrator, not from an agent test. Numstat alone cannot see an insertion before sealed lines with no deletion; that residual is covered after the run by the orchestrator's Gate 3 reading of the committed ledger, so the owner should decide the trade-off. Not changed by me (not my paths).
2. The three exempt ledgers other than `ledger.jsonl` do not exist at the seal, so the exemption is a no-op for them today; the real-repo test skips them (anything written later is by definition an append).
3. The real-repo test is vacuous until after the run; its worth is shown only by the synthetic mutations (QA's M2). Honest, and the TL says so.
4. `git hash-object -t tree -w` writes the empty tree object to the repo; harmless.
5. `H7.frozen_commit` remains compared; whether Saad wants it exempt is his question, unresolved and untouched.

## Required Gate 2 headings
Leak findings: none found. Probed: the diff of `tests/test_e1_i_docs.py`, the new test file (reads counts and hunk headers only, no ledger lines surfaced), `run_h7` ledger code paths via the synthetic tests; no encoder, observation or action code changed.
Baseline fairness: not affected (no change to baseline or macros).
Reward and training method: not affected.
Checkpoint reproducibility: not affected.
Train / held-out separation: preserved; the change touches `tests/` only, nothing under `tools/rl/` reads held-out data. Note 1 concerns test-process handling of a held-out ledger, not training.
Evaluation validity and confounds: H7 scenarios, scoring and acceptance criteria byte-unchanged; seal comparison for H7.json, manifest, PROTOCOL.md and H7.frozen_commit retained.
Local inference performance: not applicable (no inference path touched); not measured.
Replay and fallback: not affected.
Training-run readiness: not applicable to this task.

## Student decision required
none
