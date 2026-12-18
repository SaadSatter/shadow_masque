---
handoff_id: HO-G5-ANON-tech-lead
task_id: G5-ANON
date: 2026-12-17
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/G5-ANON.md@d2d3d5b3
source_branch: task/G5-ANON
source_commit: c2269982053b208875c5415e3746cbf5f88db2b5
reviewed_commit: n/a
verdict: n/a
scope: anonymize the cold-start participant's first name in COLD_START_NOTES.md, tracker export and export tool
next_action: QA checks the redaction, byte-identity of other tracker fields, and the remaining-hit list
student_decision_required: no
---

# G5-ANON: tech-lead report

Status: done

## Work completed
Wrote the failing redaction test first (4 failed), then replaced the name in `COLD_START_NOTES.md` with "Cold G4 Playtest" (4 places, nothing else changed), replaced it with `[participant]` in the PR titles of PR #101 (dev) and #22 (official) in the two PR CSVs and two raw JSON files (one line each), added `redact_title`/`redact_records` to `tools/tracker/export.py` (applied in `refresh_gh` and `export_gh`), and added a README note. No git history, branches, GitHub titles, DECISIONS, REVIEW_LOG, audits or reports were edited. I ran the exporter to check it reproduces the committed PR CSVs; its `review_log.csv` output picked up newer REVIEW_LOG rows, so I reverted that file to keep the change to titles only.

## Paths
`docs/final/playtest/COLD_START_NOTES.md`, `tracker/dev_prs.csv`, `tracker/official_prs.csv`, `tracker/raw/dev_prs.json`, `tracker/raw/official_prs.json`, `tracker/README.md`, `tools/tracker/export.py`, `tests/test_tracker_redaction.py` (new).

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Notes: name replaced, nothing else changed | yes | `git diff`: 4 lines |
| 2 | Tracker titles redacted, other fields identical, README note | yes | 4 one-line diffs; README paragraph "Titles are redacted" |
| 3 | Exporter redacts; test added | yes | tests/test_tracker_redaction.py |
| 4 | No history rewrite, no forbidden edits | yes | diffstat |
| 5 | Remaining hits listed | yes | below |

## Tests run
```
uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider tests/test_tracker_redaction.py
4 passed in 0.05s
```
There were no earlier tracker tests. The full suite was not run (docs/data/tooling change only).

## Findings: remaining name hits at HEAD (not edited; need Saad)
| File | Count | Reason |
| --- | --- | --- |
| `docs/RULE_SOURCE_MAP.md:199` | 1 | R-T01 rule row, outside the brief's paths |
| `docs/final/orchestration/g5/A-release-audit.md` (lines 59, 129) | 2 | committed audit finding |
| `docs/final/orchestration/g5/B-aar-evidence.md` (148, 185, 313, 333) | 4 | committed evidence summary |
| `docs/final/orchestration/g5/C-playtest-evidence.md` (14, 15, 100, 101, 144, 162) | 6 | committed evidence summary |
| `docs/final/orchestration/reports/G5-PLG-qa.md:25` | 1 | committed QA report |
| `docs/final/orchestration/reports/G5-TRK-qa.md:33` | 1 | committed QA report (describes the tracker leak) |
Also outside the tree: Git history, the GitHub titles of PR #101 and #22, and branch names, all untouched by instruction.
