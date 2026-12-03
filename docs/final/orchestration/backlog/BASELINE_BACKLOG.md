# Scripted baseline backlog

Owner: orchestrator intake; Tech Lead implements approved items; ML Agent triages relevance to training diversity. Not in any repair scope (#194).

| id | source | finding | status |
| --- | --- | --- | --- |
| BL-1 | T43 QA-F2, reports/T43-qa.md@91aaa92 | baseline-disguise takes the uniform at frame 90 on B2-c (baseline-4: 42) | open; for Gate 2 / ML triage |
| BL-2 | T43 QA-F3, same | V7-8 max suspicion 42 vs 16 (under 50); V7-3 never finds the rival (baseline-4 wins frame 793). Inherited SEARCH idles in some rooms | open; for Gate 2 / ML triage |
| BL-3 | T43 QA-F4, same | 2 of 4 committed episodes show no difference from baseline-4 | open; Gate 2 decides if diversity justifies inclusion (#194) |
| BL-4 | T43 tech-lead report da00e71 | `evaluation/controllers.py` has no `baseline-disguise` entry | open; needed before M2/E1 use it |
