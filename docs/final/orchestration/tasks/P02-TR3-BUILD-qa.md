# P02-TR3-BUILD-qa

- Worker: qa (Gate 1). Branch gate/P02-TR3-BUILD-qa.
- Review target: task/P02-TR3-BUILD @ e7a3145 (work a116662). Read docs/final/orchestration/reports/P02-TR3-BUILD.md at e7a3145 and task brief tasks/P02-TR3-BUILD.md @ c7752d9. Authority #300.
- Verify: TR-3 sha 7723bcee…7ab loaded through the hash-checked path; TR-2 default byte-identical; wrong sha or SM_RIVAL typo fails loudly; no change under agents/, pop/, evaluation/, tools/rl/; frozen manifest and held-out ledger hashes intact; rival presentation identical (no rival-type text); 3,600-frame limit; 0 policy errors/fallbacks.
- QA-specific: review the runtime rebinding in sm_playtest.py for leaks into the default path; open the hosted build in a real browser once (Pyodide) if feasible, otherwise say so; run the full suite.
- No training, H7, evaluation/heldout/**, --live; avoid ports 8000, 8765, 8431, 8452, 8471-8473, 8481-8483. Commit report docs/final/orchestration/reports/P02-TR3-BUILD-qa.md with consumed: line.
