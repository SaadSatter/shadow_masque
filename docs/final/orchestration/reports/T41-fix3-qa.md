---
handoff_id: HO-T41-fix3-qa
task_id: T41-fix3
date: 2026-12-01
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/T41-fix3-tech-lead.md@422c52f; docs/final/orchestration/tasks/T41.md@337b0df (T41-fix3 and short Gate 1 dispatch)
source_branch: gate/T41-fix3-qa
source_commit: 4e24f0217580b661451a291e09d2558a2390e424
reviewed_commit: 422c52fea8459d5d314b5e78c43ebd0ba112a951
verdict: ACCEPT
---

# T41-fix3: qa report (short Gate 1)

Status: done

## Work completed
Checked out 422c52f (task/T41-fix3 code at 8310736) on `gate/T41-fix3-qa`. Made the two authorised edits to `tests/test_t41_fix2_qa.py` (commit 4e24f02): removed the strict xfail on `test_a_refusal_record_does_not_make_the_next_legitimate_attempt_dirty`; changed the last assertion of `test_first_legitimate_run_is_not_blocked_by_its_own_claim` to tree clean (`dirty is False`) plus a repeat run refused with `H7Error` matching "already run". No other test, no production code touched. Read the diff 78db706..422c52f.

## Paths
`tests/test_t41_fix2_qa.py` (two edits); this report. Scope of the reviewed diff: `evaluation/suite.py`, `tools/eval/h7_rule.py`, `tests/test_t41_fix3.py`, the tech-lead report only (within T41 permitted writes).

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | `h7_ledger.jsonl` and `h7_ledger.refusals.jsonl` in `LEDGER_FILES` (QA-F1) | yes | diff of `evaluation/suite.py`; formerly-xfail test now passes un-marked; fix2 test confirms clean tree after a refusal and after a run |
| 2 | Converter matches the CLI schema (heldout, 8 starts, `other_controller` unset) | yes | read `to_scenario_file`: one `duel` scenario, 3600 frames, 8 starts, hearts 3, no disguise, guard posts converted (cross-room raises); `tests/test_t41_fix3.py` parses it via `spec.parse_scenarios` |
| 3 | `write_sealed` refuses to overwrite; manifest = sha256 of raw bytes; format matches `run_h7` | yes | code: checks all three paths before writing anything; hashes the exact bytes it writes; manifest `{file, sha256}` is what `run_h7.verify_sealed` reads; fix3 tests round-trip it |
| 4 | Batch (b) path/split | yes, with note | `evaluation/scenarios/validation_b.json`, scenario `V7`, split `tuning`, no manifest: the tech lead's own choice, consistent with `tuning_ledge.json`; owner/orchestrator to confirm |
| 5 | `--write-sealed` / `real_generate` never called by tests | yes | grep of `tests/`: only `test_t41_fix3.py` references them, and it monkeypatches `real_generate` to raise and only parses the flag; `test_t41_fix2_run_h7.py:218` merely greps source text. `evaluation/heldout/H7*` and `validation_b.json` do not exist in the tree |
| 6 | Full suite, 0 failures | yes | below |

## Tests run
```
uv run --frozen --all-extras pytest -q -rfs      (clean committed tree at 4e24f02, ran to completion)
2746 passed, 33 skipped, 6 xfailed, 21 warnings in 734.48s (0:12:14)
```
Skips are the pre-existing ones (T28 pins, sword cases, missing PIL). `git status` clean after the run.

## Findings
No findings. Reproduced failures: none. Unverified concerns: none new.

## Known limitations
- Converter was exercised only on synthetic `generate` output; the real call is T42's, so real-world map edge cases (for example a guard post crossing a room boundary raising `RuleError`) are not verified.
- Manifest `file` is the bare file name, not a path; consistent with `verify_sealed`, which is given the path separately.

## Not checked
No real H7 or validation generation, no training, H6, paid calls, ports 8000/8765 or `play-scroll`; `agents/rl/weights` untouched. Gate 2 (combined fix2 and fix3) is not part of this report.

## Requested next action
Gate 2 over T41-fix2 and T41-fix3 together; confirm the batch (b) split and path.

## Student decision required
none
