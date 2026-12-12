---
handoff_id: HO-G4-KIT-c1-qa
task_id: G4-KIT-c1
date: 2026-12-12 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/G4-KIT-c1-bug-fix.md@32aaec0
source_branch: gate/G4-KIT-c1-qa
source_commit: 32aaec0
reviewed_commit: 32aaec0
verdict: ACCEPT
---

# G4-KIT-c1: QA report

Status: done

## Work completed
Re-verified QA-1 and QA-2 from `reports/G4-KIT-qa.md` (f9d6862) on fix/G4-KIT-c1 @ 32aaec0. No tests added (doc-only task); report only.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Corrected command with SM_RIVAL=tr3 prints tr3 and TR-3 hash | Met | `SM_RIVAL=tr3 uv run --frozen python -c "import sm_playtest; print(sm_playtest.install()); ..."` printed `tr3` then `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab` |
| 2 | Without the variable it prints tr2 and TR-2 hash, as both docs now say | Met | with SM_RIVAL unset: `tr2` / `254690a8...6ebab`. Both docs state this. (`SM_RIVAL=` set to empty raises WeightsError; docs say "no variable", so not a defect) |
| 3 | Both files carry the corrected command | Met | diff: VERIFICATION_PROTOCOL_G4.md section 0.1 row 3 and G4_RECORDING_SCRIPT.md before-recording row 1; `[depends on TR3-DEFAULT]` kept. No other doc still has the old bare command (grep; remaining hits are historical reports) |
| 4 | Shot lengths total 4:45, no content removed | Met | lengths 15+95+25+25+30+55+20+20 = 285 s = 4:45; start times 0:00, 0:15, 1:50, 2:15, 2:40, 3:10, 4:05, 4:25 chain correctly; diff shows only Time/Length/Total cells changed, text of Show/Command columns unchanged |
| 5 | Diff 8858436..32aaec0 only the two docs and the report | Met | `git diff --name-status`: M G4_RECORDING_SCRIPT.md, M VERIFICATION_PROTOCOL_G4.md, A reports/G4-KIT-c1-bug-fix.md |
| 6 | Doc tests pass | Met | below |

## Tests run
```
uv run --frozen --extra online --extra train --extra play pytest -q -p no:cacheprovider tests/test_TR3_FINAL.py tests/test_docs_pt9_sync.py tests/test_e1_i_docs.py tests/test_eval_t08fix1_docs.py tests/test_pt2_doc_qa.py tests/test_t41_docs.py tests/test_t41_fix2_docs.py
48 passed in 10.41s
```
Full suite not run (brief: doc tests only).

## Findings
No findings. QA-1 and QA-2 both resolved.

## Known limitations
Shot 2 length (1:35) vs real play time depends on Saad's dry run; unverified by QA.

## Not checked
Full suite, browser, Gate 2 (docs only).
