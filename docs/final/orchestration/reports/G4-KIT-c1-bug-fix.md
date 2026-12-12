---
handoff_id: HO-G4-KIT-c1-bug-fix
task_id: G4-KIT
cycle: 1
date: 2026-12-12 ET
from: bug-fix
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/G4-KIT-qa.md@f9d6862
base_commit: 8858436 (release/G4-kit)
status: done
scope: docs only; doc tests, not the full suite
---

# G4-KIT c1: bug-fix report

## QA-1 (major): fixed
Root cause: `SM_RIVAL` is read only by `sm_playtest.install()`; the printed command called `modes.verify_shipped()` alone, so it always printed TR-2.
Fix in `docs/final/playtest/VERIFICATION_PROTOCOL_G4.md` section 0.1 row 3 and `docs/final/G4_RECORDING_SCRIPT.md` before-recording row 1: the command is now
`SM_RIVAL=tr3 uv run --frozen python -c "import sm_playtest; print(sm_playtest.install()); from agents import modes; print(modes.verify_shipped())"`.
Both rows say the first line must be `tr3`, state that with no variable it prints `tr2` and the TR-2 hash on the current branch, and keep `[depends on TR3-DEFAULT]`.

Run on 8858436 (this branch, docs-only change):
- `SM_RIVAL=tr3`: `tr3` / `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab`
- no `SM_RIVAL`: `tr2` / `254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab`

## QA-2 (minor): fixed, same 4:45 total, no content removed
Lengths (s): shot 2 1:45 -> 1:35, shot 5 0:35 -> 0:30, shot 6 0:50 -> 0:55, shot 8 0:10 -> 0:20. Start times and running totals re-chained: 0:00, 0:15, 1:50, 2:15, 2:40, 3:10, 4:05, 4:25, end 4:45. Shot 2 still holds about 1:30 of play plus the menu. Saad's dry run still decides.

## Tests
`uv run --frozen --extra online --extra train --extra play pytest -q -p no:cacheprovider` on the seven doc tests (test_TR3_FINAL, test_docs_pt9_sync, test_e1_i_docs, test_eval_t08fix1_docs, test_pt2_doc_qa, test_t41_docs, test_t41_fix2_docs): `48 passed in 9.32s`. Full suite not run (brief). No tests edited.

## Not reproduced / escalated
None.
