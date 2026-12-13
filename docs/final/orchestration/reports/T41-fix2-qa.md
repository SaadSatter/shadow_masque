---
handoff_id: HO-T41-fix2-qa
task_id: T41-fix2
date: 2026-12-01 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/T41-fix2-tech-lead.md@7fc29ef (brief: tasks/T41.md@ba2da62, sections T41-fix2 and short Gate 1 dispatch)
source_branch: gate/T41-fix2-qa
source_commit: fb2c40a
reviewed_commit: 7fc29ef (work at 5b1f16a)
verdict: ACCEPT WITH NOTES
---

# T41-fix2: QA report (short Gate 1)

Status: done.

## Work completed
Checked scope, the constants block and its mutation tests, `tools/eval/run_h7.py` (read in full), the refusals, the `decide` call, the claim wording, the PROTOCOL line workaround, and the ledger against the dirty-tree check. One finding (QA-F1) reproduced in a temp git repo. No real H7, training, paid call, port, or weights touched. A direct CLI run on the old weights was not done (the sandbox denied it); the suite's `test_the_shipped_old_weights_are_refused_by_the_loader` covers it.

## Paths
Added: `tests/test_t41_fix2_qa.py`, this report. Scope of the work under review (`git diff --name-only abc5769 7fc29ef`): PROTOCOL.md, T28-prep-final.md, the tech-lead report, two new test files, `tools/eval/run_h7.py`. Nothing in `pop/`, `agents/`, `render/`, `server/`, `web/` or existing tests.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | `H7_ACCEPT_MIN_WINS = 4` in the parsed block; prose-only change fails a test | yes | PROTOCOL.md line 248; `test_t41_fix2_docs.py` parses six constants against the module and cross-checks "**at least 4 wins**". The prose-only, block-only and line-deleted mutations are real in-memory mutations and each asserts a drift message. |
| 2 | CLI: manifest hash before parse, count/forced-seat check, `encoder_valid` refusal, policy and reference on the same 16 games in one call, `decide` unchanged, rows, decision, strata, ledger | yes | Read `run_h7.py`: hash checked before `parse_scenarios`; 8 starts and no `other_controller`; `check_policy` before the ledger; 8 starts x (MvS, SvM) policy games plus SvS x2 reference games; one call to `h7_decision.decide(policy_games, reference_games, strata)`, no threshold or Wilson code in the module; claim written before the first game. 25 tests in `test_t41_fix2_run_h7.py` pass. |
| 3 | Claim wording in both documents | yes | `test_the_approved_claim_wording_is_in_both_documents` passes. Note QA-N2. |
| 4 | Stale docstring in `tests/test_t28prep_encoder_view.py` listed | yes (listed, not fixed) | Existing test; not edited here. Still open for the orchestrator to authorise. |
| 5 | Short Gate 1 items: refusals on synthetic files | yes | Hash mismatch, wrong count, forced seat, invalid encoder, non-policy seat, second run, dirty and unknown tree are each covered by a test in `test_t41_fix2_run_h7.py`, and all pass in the full suite. |
| 6 | PROTOCOL line workaround acceptable | yes | `H7_ACCEPT_MIN_WINS = 4   (wins; #185, Gate 2 N1)`: the old strict regex skips it, the new one parses it, both pass in the suite. Acceptable, no existing-test edit. Cleaner is a one-line authorised edit of `test_t41_h7_decision.py` after the seal-prep is done, but a later edit of the protocol line is a protocol edit and should be done before the seal, not after. |

## Tests run
```
uv run --frozen --all-extras pytest -q -rfs -p no:cacheprovider   (clean committed tree at fb2c40a = 7fc29ef + my test file)
2732 passed, 33 skipped, 7 xfailed, 21 warnings in 722.38s (0:12:02)
```
That is 2731 passed + 6 xfailed in the Tech Lead's run, plus my 1 passed and 1 strict xfail. Skips are pre-existing (PIL missing, sword, and others). No failures.

## Findings
**QA-F1 [minor, reproduced; matters for T42]**: `evaluation/suite.py:50` `LEDGER_FILES` lists only the H6 ledger and refusals files. `run_h7.py` writes `evaluation/heldout/h7_ledger.jsonl` (default) and `h7_ledger.refusals.jsonl`; neither is gitignored (only `evaluation/runs/*` is). `suite._dirty` counts any untracked file under `evaluation/` as dirty.
- Claim line cannot block the first legitimate run: the tree check runs before the claim is written. `test_first_legitimate_run_is_not_blocked_by_its_own_claim` passes; afterwards `git_state` is dirty, but a second run is refused as "already run" first, as intended.
- A refusal record can block the retry. Any refused attempt (for example a hash mismatch, a dirty-tree refusal, a wrong seed key is not recorded) appends `h7_ledger.refusals.jsonl`; that untracked file then makes the tree dirty, so a corrected retry is refused as dirty until the operator commits or deletes the file. It does not consume the claim, so it is recoverable, but it is a trap on the seal day, and committing the refusals file changes the commit the run records. Reproduction: `uv run --frozen --all-extras pytest -q tests/test_t41_fix2_qa.py -rx` (strict xfail `test_a_refusal_record_does_not_make_the_next_legitimate_attempt_dirty`: tampered file, refused, file restored, `git_state(...)["dirty"]` is True).
- Expected vs actual: refusals/ledger of the H7 run should be exempt (or ignored) like the H6 ones; actual: they dirty the tree. Fix options for T42 prep (needs authorisation to edit `evaluation/suite.py`): add both names to `LEDGER_FILES`, or write the H7 ledger and refusals under an ignored path. Remove the xfail marker when fixed (strict, so it will flag).

**QA-N2 [note]**: `test_the_forbidden_claims_appear_only_as_prohibitions` only requires the word "never" somewhere in the same paragraph as "beats"/"navigates"/"reads the screen"; a paragraph that says both "never" and an unrelated claim of "beats baseline-4" would pass. Weak but not wrong for the current text.

**QA-N3 [note]**: `run_h7.py` records seed-key id and the claim before the first game; Ctrl-C leaves a used claim with no results (as designed, "no rerun"). Operator should know this before the seal day.

**QA-N4 [note, T42]**: the CLI reads the seed key (`load_seed_key`) after the policy; a bad key file is a plain exit 2 without a refusals record, as before the ledger. Not a defect.

## Record for T42
- Sealed-file format the CLI expects: a scenario-schema file (`evaluation.spec.parse_scenarios(..., "heldout")`, split `heldout`), exactly 8 starts in total across its scenarios, every `other_controller` unset, plus `H7.manifest.json` = `{"file": name, "sha256": <hex of the exact file bytes>}`. The hash is checked on raw bytes before parsing. `h7_rule.generate` output is not this format; the seal step must convert it. Default paths `evaluation/heldout/H7.json`, `H7.manifest.json`, `h7_ledger.jsonl`.
- Stratum: `ground` only if both rivals start on room row 2, else `ledge`.
- Ledger vs dirty tree: see QA-F1.

## Not checked
Real 3,600-frame runtime and memory for 32 games; a real trained policy (none exists); CLI run on the old weights directly (sandbox denied; unit test covers it); `.github/workflows` (no change in scope); Playwright (no web change).

## Student decision required
none
