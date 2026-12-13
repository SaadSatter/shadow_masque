---
handoff_id: HO-E1-AMD-tech-lead
task_id: E1-AMD
date: 2026-12-05 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/E1-AMD.md@c3b630e; docs/final/orchestration/reports/TR-2-V-evaluation-specialist.md@38b042e
source_branch: task/E1-AMD
source_commit: 4217a7edba455712c28a2b11fd791ee04be969eb
reviewed_commit: n/a
verdict: n/a
scope: seal test exempts the four named append-only H7 ledger files; new append-only and one-claim tests
next_action: QA reviews the amendment, then Evaluation Specialist, then Gate 3
student_decision_required: no
---

# E1-AMD: tech-lead report

Status: done (targeted tests only, as the brief says; the full suite was not run).

## Work completed
- Branch `task/E1-AMD` from `experiment/scroll` c604be6 (checked with `git rev-parse HEAD`).
- Saad #225 (as quoted in the brief): exempt "the explicitly designated append-only H7 ledger files from the immutable-seal comparison", conditional on preserving all other seal checks, H7 scenarios/scoring/acceptance criteria, ledger integrity and one-claim enforcement; no broad directory exemptions.
- `tests/test_e1_i_docs.py`: added a literal tuple `LEDGER_EXEMPT` of the four ledger paths (the same four as `evaluation.suite.LEDGER_FILES`, which `run_h7.allowed_after_seal()` includes) and one `continue` in the loop of `test_every_h7_artifact_and_the_old_protocol_are_byte_identical_to_the_seal`. Nothing else in that file changed. `evaluation/heldout/H7.frozen_commit` is NOT exempt.
- New `tests/test_e1_amd_ledger.py` (12 tests): the exemption is exactly four literal paths and no glob or directory; H7.json, manifest, PROTOCOL.md, H7.frozen_commit, h7_decision.py and stats.py are not exempt and are still compared; ledgers may only grow by appending (checked from `git diff --numstat` counts and `@@` hunk headers, never ledger lines; a synthetic tmp repo covers append, unchanged, truncation, edit of first or last line, insertion before or between sealed lines, emptied); one-claim enforcement in `run_h7` on a synthetic sealed file (second claim without the strict token refused, same weights told "already run", refused claim leaves the ledger a pure append).
- No change to `run_h7.py`, `h7_decision.py`, `stats.py` or scenarios. I did not run `run_h7` for real.

## Paths
- `tests/test_e1_i_docs.py` (that one test, plus the constant above it)
- `tests/test_e1_amd_ledger.py` (new)
- this report

## Acceptance criteria to evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Exempt only named ledger files by exact path | yes | `LEDGER_EXEMPT`; `test_the_exemption_is_exactly_the_four_named_ledger_files` |
| 2 | H7.frozen_commit not exempted | yes | `test_nothing_else_is_exempt`, `test_sealed_h7_data_and_protocol_are_still_compared` |
| 3 | New append-only test | yes | `test_sealed_ledgers_only_grow_by_appending_in_the_real_repository`, `test_truncation_edit_or_insertion_is_caught` |
| 4 | One-claim still refuses a second claim, synthetic | yes | `test_a_second_claim_without_the_strict_token_is_still_refused`, `test_the_same_weights_cannot_claim_twice` |
| 5 | No heldout data opened; no engine or decision code changed | yes, one noted slip | Findings |

## Tests run
```
uv run --frozen --all-extras pytest -q tests/test_e1_amd_ledger.py tests/test_e1_i_docs.py tests/test_e1_i_t2.py tests/test_t41_fix2_run_h7.py
76 passed in 1.67s
```
`tests/test_tr2v_freeze_facts.py` (named in the Evaluation report) is not on this base, so it was not run.

## Findings
- [note, process] While looking for ledger names in code, one command of mine would also have read `evaluation/heldout/ledger.jsonl` (a line count). The permission system denied it and it did not run. I opened no heldout content afterwards. The real-repo test reads only counts and hunk headers.
- [note] Only `evaluation/heldout/ledger.jsonl` exists in the seal among the four exempt paths. The other three are absent at the seal, so the old test never compared them; the exemption is explicit and exact regardless.
- [note] `git hash-object -t tree -w` in the new test writes the empty tree object into the object store (no tracked change).

## Known limitations
The real-repo append-only check is trivially true today (HEAD equals the seal); it bites only after the run. Full suite not run.

## Unresolved findings
None.

## Requested next action
Commit to review: 4217a7edba455712c28a2b11fd791ee04be969eb on task/E1-AMD
What changed: the seal test skips four exact ledger paths; new tests prove those ledgers can only be appended to and that the one-claim rule is intact.
How to check it: the pytest command above; change a sealed H7 blob or `H7.frozen_commit` and the old test still fails.
What I am unsure about: whether Saad wants three exempt paths named that are absent at the seal (I followed `suite.LEDGER_FILES` and `allowed_after_seal()`); the H7.frozen_commit question awaits Saad.
Touches the knowledge boundary or AI seat: no (Gate 2 does not apply; the brief routes the amendment to the Evaluation Specialist anyway)

## Student decision required
none
