---
handoff_id: HO-E1-I-T2-qa
task_id: E1-I-T2
date: 2026-12-03 (ET)
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/E1-I-T2-tech-lead.md@95aed19 ; docs/final/orchestration/tasks/E1-I-T2-qa.md@1de43ae
source_branch: gate/E1-I-T2-qa
source_commit: see git log (head of gate/E1-I-T2-qa)
reviewed_commit: 95aed1920b4970cb1bc94ed37c6e1f9c9ccbaef2
verdict: ACCEPT WITH NOTES
scope: Gate 1 of the strict second-claim token (#203 item 2)
next_action: Evaluation Specialist Gate 2 (update the stale test), then Gate 3
student_decision_required: no
---

# E1-I-T2: QA report (Gate 1)

Never opened `evaluation/heldout/H7*` or any ledger; never ran `run_h7` on H7. Targeted tests only; synthetic tmp files.

## Result
ACCEPT WITH NOTES. No blocker or major finding.

## Acceptance criteria -> evidence
| Criterion | Met? | Evidence |
| --- | --- | --- |
| Exactly the two #203 test edits, no other pre-E1 test change | Met, with a note | `git diff 8ac4e43..95aed19 -- tests`: `test_t41_fix2_run_h7.py` (one function renamed, refusal asserted, no game played, one ledger line), `test_t41_fix5.py` (synthetic non-sealed `--h7/--manifest`, asserts explicit frozen file replaces the default). Also `tests/test_e1_i_h7.py` edited (the E1-I line's own file, moved to the strict token, per the orchestrator ruling); `tests/test_e1_i_c1_qa.py` shows no diff vs 8ac4e43 (the 4-line change in the report stat is c2 history). No other pre-E1 test touched. |
| Strict token: weights SHA, sealed SHA, decision id | Met | `check_second_claim_token`; mismatch, malformed (bool, negative, unicode digit, blank, wrong type) and unrecorded-id probes refused (QA tests, 8 parametrised cases) |
| Single use, atomically consumed | Met | digest stored in the claim line; reuse, byte copy, symlink target, renamed-back consumed file all refused; `os.replace` plus digest recheck |
| Copies/renames refused | Met | `test_consumed_token_renamed_back_is_refused`, `test_a_reused_token_is_refused_as_used`, symlink test |
| Refused claims consume nothing | Met | wrong weights, third candidate, malformed, directory, non-object, dirty tree: token present, ledger still 1 line, no `.consumed-*` file |
| Ledger append-only, original claim intact | Met | first line byte-identical after a second claim; failed write restores the token and adds no line |
| No weak path remains | Met | `grep` for `owner_token_path`/`read_owner_token`: only `tests/test_eval_e1_i_gate2.py:33` (Gate 2's file, expected); no CLI flag names a token |
| No token file exists | Met | `DEFAULT_OWNER_TOKEN` absent; `git ls-files` has no token |
| Expected failure only | Met | targeted run: 1 failed (the named Gate 2 test, TypeError on `owner_token_path`), 173 passed |

## Findings (none blocking)
- minor (unverified-in-practice, reproduced by reading) `tools/eval/run_h7.py` `run_h7` — if the main ledger append succeeds and the guard-ledger append then fails, the token is restored but its digest is already in the main ledger, so it is dead and the claim stands. Fails safe (no extra claim). Expected: acceptable; note for Gate 3.
- minor `decision_recorded` checks only that a row `| id |` exists at a line start in any `DECISIONS-*.md`, as the Tech Lead disclosed. Any table row beginning with that number counts.
- minor (stale docs) `tools/eval/run_h7.py:24` docstring and `docs/final/evaluation/PROTOCOL-E1-revised.md:113` still describe the old three-field token. Docs/protocol are the Evaluation Specialist's or orchestrator's to update; no QA edit made.
- note `tests/test_eval_e1_i_gate2.py::test_the_token_has_no_field_that_names_a_weights_hash` passes only because `TOKEN_FIELDS` is the unchanged three base fields; its meaning is stale (Tech Lead disclosed). Gate 2 should rewrite both tests.
- note a restored token on consume-failure uses `os.replace` and could overwrite a file newly created at the same path; negligible.

## Tests
```
uv run --all-extras pytest -q tests/test_e1_i_t2.py tests/test_t41_fix2_run_h7.py tests/test_t41_fix5.py tests/test_t41_fix4.py tests/test_t41_fix4_qa.py tests/test_e1_i_h7.py tests/test_eval_e1_i_gate2.py tests/test_e1_i_qa.py tests/test_e1_i_c1_qa.py tests/test_e1_i_c1_fixes.py tests/test_e1_i_c2_qa.py tests/test_e1_i_c2_fix.py
1 failed, 173 passed in 4.12s
uv run --all-extras pytest -q tests/test_e1_i_t2_qa.py
23 passed in 0.08s
```
New QA tests: `tests/test_e1_i_t2_qa.py` (23 cases, all pass).

## Not checked
Full suite (brief: targeted only); real H7, ledger and token (forbidden); true multi-process race on `os.replace` (semantics only); CI files (no change in scope).
