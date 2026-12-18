---
handoff_id: HO-G5-ANON-qa
task_id: G5-ANON
date: 2026-12-17
from: qa
to: orchestrator
consumed: docs/final/orchestration/reports/G5-ANON-tech-lead.md@d924d5c558a8c2f3f6cd2e9f4b139cec4cb8a112
reviewed_commit: d924d5c558a8c2f3f6cd2e9f4b139cec4cb8a112
verdict: ACCEPT WITH NOTES
---

# G5-ANON: QA report (Gate 1)

Verdict: **ACCEPT WITH NOTES**. Everything in the brief is met; the notes are about reach (hits the brief excludes), not defects. In this report the name is called "the first name".

## Criteria
| # | Check | Met | Evidence |
| --- | --- | --- | --- |
| 1 | Scope matches the brief | yes | `git diff --numstat d2d3d5b3 HEAD`: 8 files in the brief's paths plus the tech-lead report. No DECISIONS, REVIEW_LOG, audit, review or other report touched. |
| 2 | COLD_START_NOTES changed only at the name | yes | Word diff: exactly 4 tokens changed (the first name, with and without `,` / `'s`), each to "Cold G4 Playtest" (4 lines, 4+/4-). No other word changed. |
| 3 | Tracker CSV/JSON changed only in two PR titles | yes | 4 files, 1 line each. Word diff shows only `(<first name>)` -> `([participant])`. The rest of each line (state, dates, merge commit, base, head, url) is identical. Other CSVs untouched. |
| 4 | PR numbers/URLs intact | yes | #101 (dev) and #22 (official) keep number and URL; `json.loads` of both raw files succeeds (test). |
| 5 | Redaction cannot be bypassed by `--refresh-gh` | yes | Read `tools/tracker/export.py`: `refresh_gh` writes `redact_records(data)` for both PR and issue JSON, so raw never holds the name; `export_gh` also calls `redact_title` on PR and issue titles, so even an old unredacted raw file is redacted on export. These are the only places titles are read or written. Not run against GitHub (no API call). |
| 6 | New test is meaningful | yes | Covers the function (case-insensitive, unrelated titles untouched), `redact_records` (other fields preserved), and guards on the committed CSV/raw/notes. The name is split in the source so the test is not itself a hit. 4 passed. |
| 7 | No existing test edited | yes | Only `tests/test_tracker_redaction.py` added. |
| 8 | No history rewrite | yes | Branch is `d2d3d5b3` + 2 linear commits; fast-forward only. |

## Results
- `uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider tests/test_tracker_redaction.py` -> `4 passed in 0.06s`
- Full suite, same flags, on d924d5c5 -> `5082 passed, 72 skipped, 55 xfailed, 16 xpassed, 30 warnings in 1103.76s (0:18:23)`

## Remaining-hit list (git grep -i at HEAD)
Independently reproduced; it is complete and the counts match: `docs/RULE_SOURCE_MAP.md` 1 (line 199), `g5/A-release-audit.md` 2, `g5/B-aar-evidence.md` 4, `g5/C-playtest-evidence.md` 6, `reports/G5-PLG-qa.md` 1, `reports/G5-TRK-qa.md` 1. No hit in `tracker/`, `tools/`, `tests/` or `docs/final/playtest/`; no tracked file name contains it. (This QA report contains none.)

## Notes
1. `docs/RULE_SOURCE_MAP.md:199` (R-T01) is a live rule-map row, not an immutable record. It is outside the brief, but it is a candidate for Saad to approve a one-word edit (AGENTS.md requires the map to stay accurate, not named).
2. The g5 evidence summaries (B, C, A) are the orchestrator's own working files and likely feed the AAR; they carry 12 hits. Decide before the AAR text is reused or published.
3. `origin/main` (851241a6) still has the name in `COLD_START_NOTES.md` and the tracker until this branch is merged. Git history, GitHub PR #101/#22 titles and branch names are untouched by instruction.
4. `raw/*_prs.json` is no longer verbatim `gh` output for two titles (the README says so). The tracker's decisions/review_log exports are rebuilt from docs; if one of the 12 hit files is ever ingested, the name would enter `tracker/`, but the new guard test would fail then.
5. Redaction is a single hard-coded name, substring and case-insensitive, titles only. Adequate for this scope.
