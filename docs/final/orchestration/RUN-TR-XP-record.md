# TR-XP Option 1 run record (orchestrator, #208)

- One execution, `experiment/scroll` d0c6b86 (worktree eval/TR-XP 2088faf), checkpoint SHA-256 a6fac3c8…89eb45 re-checked at start. Approval quote passed verbatim (#208).
- Driver: combined cap 3,600 s. **COMPLETED in 368 s** (run-tuning 95 s; tuning rows hash committed to main 3b28606 before validation; run-validation 45 s; verify 221 s rc 0; report 5 s). No interruption, no retry. Projection was 35–56 min under heavy load; actual load at start 3.4.
- Output (outside git) `/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-xp-runs/TR-XP-d0c6b86`:
  - 559ce41713a353b43f953049a4e391b8cc4f4f737f1a87ef66d29b12dfb491e4  rows-tuning.jsonl
  - cf46c017bfe9a0682bdbfd83b74dfcc410736cdbd52b710f3b882e0083bc34d1  rows-validation.jsonl
  - e13d93086406bcab2e165f53ddd4b3236c416acefa781f0b9e30e7ab59e8e006  replay-full.json
  - cb764b819c62a80890da2de8ae372add4ea20c10113b10d58c29db487870cc91  report.json
  - 9dab661d7bcc65fb7d149717227f49ed491466654d3517200d19c4d27c00ced9  report.txt
- Runner report (descriptive, per cell): tuning G 30/2/0 (n=32), S1 458/37/17 (n=512), S05 464/42/6 (n=512) — both sampled arms "No reduction of stalemates observed". Validation G 13/2/1 (n=16), S1 236/9/11 (n=256), S05 223/27/6 (n=256) — both recorded "Fewer draws without more losses". Orchestrator note for Gate 1/2: S1 validation has 7 conditions with a sampled loss where greedy did not lose; check the outcome-table classification.
- F3 disclosure to carry in the report: "Outcomes of non-replayed rows were not independently re-derived; only replay-set rows had result, reason, status and fallback counts checked."
