---
handoff_id: HO-T41-fix3-tech-lead
task_id: T41-fix3
date: 2026-12-01
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/T41.md@2e594b3 (section T41-fix3, decisions #179-#186); reports/T41-fix2-qa.md@78db706; reports/T41-fix2-tech-lead.md@7fc29ef
source_branch: task/T41-fix3
source_commit: 8310736814ecf80f01ab68485c82105e9b00837d
reviewed_commit: n/a
verdict: n/a
---

# T41-fix3: tech-lead report

Status: done (Gate 2 does not apply to this change alone; the brief folds it into the combined T41-fix2 and fix3 Gate 2)

## Work completed
Branch `task/T41-fix3` from `gate/T41-fix2-qa` 78db706. Failing tests first (commit before the code; 13 failed), then the code.
1. QA-F1: `h7_ledger.jsonl` and `h7_ledger.refusals.jsonl` added to `evaluation/suite.py` `LEDGER_FILES`.
2. Seal format: `tools/eval/h7_rule.py` gains `to_scenario_file(starts, tag)` (pure), `write_sealed(gen, ...)` and `--write-sealed`. Nothing real was generated, written or sealed; `real_generate` was never called.

## Paths
- `evaluation/suite.py` (LEDGER_FILES only)
- `tools/eval/h7_rule.py` (converter, `write_sealed`, `build_parser`, `--write-sealed`; docstring note)
- `tests/test_t41_fix3.py` (new, 13 tests)

## Design of the converter
- H7: one `duel` scenario `H7`, split `heldout`, 3600 frames (#5), 8 starts `H7-1..8`, hearts 3, no disguise, `other_controller` unset, guards `h7<k>-g1/-g2` converted from world posts to `[room, row, [c0, c1], facing]` (a cross-room post raises RuleError). Same shape as H6.json. The stratum rule is not stored: `run_h7.stratum_of` derives it from the rival rows (test checks it on the written file).
- Batch (b): own file, scenario `V7`, split `tuning` (validation, like `tuning_ledge.json`), default path `evaluation/scenarios/validation_b.json`, no manifest. The split and path are my choice (the brief gave none): flag if you want otherwise.
- `H7.manifest.json` = `{"file": "H7.json", "sha256": <sha256 of the raw bytes written>}` at `evaluation/heldout/` (the CLI defaults); verified round trip through `run_h7.verify_sealed`.
- `write_sealed` is deterministic and refuses (writes nothing) if any of the three paths exists. `python3 tools/eval/h7_rule.py --write-sealed` is T42's one run; it is not called in tests (a test monkeypatches `real_generate` to fail).

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | h7 ledger files in LEDGER_FILES | yes | `test_h7_ledger_files_are_listed_like_the_h6_ones`, `test_untracked_h7_ledger_alone_is_not_dirty` |
| 2 | converter to CLI schema, heldout, 8 starts, other_controller unset | yes | `test_h7_file_is_what_the_cli_expects`, `test_start_content_matches_the_generate_output` |
| 3 | manifest {file, sha256 of raw bytes} at default paths | yes | `test_write_sealed_writes_files_manifest_and_hash`, `test_default_paths_are_the_ones_the_cli_reads` |
| 4 | batch (b) to its own path | yes | `test_batch_b_is_a_separate_file_with_its_own_tag` |
| 5 | tested on temp dir, synthetic only; no real H7 | yes | all temp dirs; `evaluation/heldout/H7*` and `validation_b.json` do not exist |

## Tests run
```
uv run --frozen --all-extras pytest -q tests/test_t41_fix3.py
13 passed in 0.19s
uv run --frozen --all-extras pytest -q -rfs      (clean committed tree at 8310736, waited for completion)
2 failed, 2744 passed, 33 skipped, 6 xfailed, 21 warnings in 741.59s (0:12:21)
```
The 2 failures are both in `tests/test_t41_fix2_qa.py`, which I may not edit; both are caused by the intended QA-F1 change:
1. `test_a_refusal_record_does_not_make_the_next_legitimate_attempt_dirty`: strict xfail now XPASSes (reported as FAILED). Expected by the brief; QA to remove the xfail marker.
2. `test_first_legitimate_run_is_not_blocked_by_its_own_claim`: its last assertion (`git_state(root)["dirty"] is True` after a run) encodes the old behaviour, where the untracked ledger made the tree dirty. With QA-F1 the ledger is exempt so it is `False`. Not listed in the brief; QA must update that assertion (a repeat run is still refused as "already run", since the ledger is read before the tree check). Everything else passes.

## Findings
No new findings. Scope check: the diff against 78db706 touches only `evaluation/suite.py`, `tools/eval/h7_rule.py`, `tests/test_t41_fix3.py` (and this report); no existing test edited, nothing under `agents/rl/weights`, no training, H6 or paid calls, ports 8000/8765 unused.

## Known limitations
- `write_sealed` was never run against the real world map outputs; only synthetic `generate`-shaped data over the real floor map (cells chosen by hand, not by the rule).
- The 3 `.refusals` / ledger names are matched by exact path string, as for H6.

## Unresolved findings
The two QA test updates above.

## Requested next action
QA (short): un-xfail `test_a_refusal_record_...` and fix the final assertion of `test_first_legitimate_run_...` in `tests/test_t41_fix2_qa.py`, rerun the suite, then Gate 2 over T41-fix2 and fix3 together. Read `task/T41-fix3` at 8310736.

## Student decision required
none
