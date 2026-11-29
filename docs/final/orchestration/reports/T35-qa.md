---
handoff_id: HO-T35-qa
task_id: T35
date: 2026-11-28
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
consumed: docs/final/orchestration/reports/T35-tech-lead.md@e441a68
reviewed_commit: e441a688cfd4c1937ebc67da151d181800a534f3
source_commit: head of gate/T35-qa
verdict: ACCEPT WITH NOTES
---

# T35: QA report (documentation Gate 1)

Scope: factual accuracy, completeness, consistency with decisions, evidence links (Saad #141). No code or tests added.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Task states and links T01-T35 | met | Checked against `gh pr list` (this repo and official): PR #11 a93d36a, #12 4e20b83, #13 271d1ee, #14 68cee7c, #15 803092f, #16 ce5b60c, #6 merged 2026-11-27, #17 open; official PR #2 a251335 (19:38:46Z), PR #3 3e6c769 (22:25:31Z). All match TRACKER. T28 held (#118) and T33 PR #17 open match REVIEW_LOG. Every relative link in TRACKER.md resolves at e441a68 (script: 0 missing). |
| 2 | Alpha/Beta/Gold criteria verbatim #140 | met | All 10 quoted strings are found in DECISIONS-2026-11-28.md and in TRACKER.md. |
| 3 | PPP verbatim #141 | met | All 4 PPP paragraphs are substrings of TRACKER.md; attributed to Saad; no agent text. |
| 4 | Risk Register update 2026-11-28 | met, see F1 | Official runs re-read with `gh`: 46058158697, 46076565357 success; PR runs 46057961937, 46076546183 success; six `cancelled` PR runs; one `failure` 44949063621 (2026-11-21). Matches; "queued" correctly replaced. PPO limits match RESULTS-T09 (13/2/1, bar 14, effective n near 8, stale 21/18). Pages run 46040177615 and dev run 46040129893 are success. P01, XGJT, cca7002 match LOG.md. |
| 5 | Final G3 plan matches SCOPE_LOCK and #140 | met | Milestone table uses #140 text; fallbacks and constraints consistent with #8, #118, #123, #141; stale items superseded by dated notes. |
| 6 | Nothing beyond #140/SCOPE_LOCK presented as approved | met | Owner column, P1-P6 and ratings are labelled "Proposed — for Saad's approval". |
| 7 | No rename or heading moved (#143) | met | Heading diff: TRACKER.md adds "Tasks through Gold"; PROJECT_PLAN adds two sections; no existing heading changed. `git diff --name-status 577a6bf e441a68`: M x3, A report; no renames. |
| 8 | Diff in permitted paths | met | Only TRACKER.md, PROJECT_PLAN.md, docs/final/README.md and the TL report. Root README.md unchanged; grep finds no stale coverage-map sentence in it. |

## Tests
`tests/test_eval_suite.py` on a clean tree, `uv run --frozen --extra train --extra online pytest -q`:
- at 577a6bf: `25 passed in 4.76s`
- at e441a68: `25 passed in 4.83s`

The Tech Lead's one full-run failure (held-out claim test, `cli.main` returned 2) did not reproduce in the file at either commit. I did not run the full suite (docs-only diff), so I cannot say whether it recurs in a full run; the cause stays unverified.
Also `tests/test_eval_t18_rooms.py`: `11 passed in 63.50s` (see F1).

## Findings
- **F1 (minor, stale fact, reproduced with gh):** TRACKER A1 row and PROJECT_PLAN say dev run 46210678040 on 577a6bf was `in_progress`. It is now `completed failure`: `tests/test_eval_t18_rooms.py::test_expired_baseline_rooms_stop_their_worker_threads`, `assert 27 >= (22 + 6)`, `1 failed, 2295 passed, 51 skipped, 5 xfailed in 483.67s`. The test passes locally (11 passed), so it looks like a timing flake on the runner; a second flaky test this week, besides the eval_suite one. The next run, 504c083 (46210916708), is success; runs on 049f44f and 9e6ef04 were still in progress when read. The text never claimed green for 577a6bf, but A1's "met at 54445c2, to be re-checked" should carry a dated line saying head of main was red once. Not a blocker.
- **F2 (note):** "No paid live evaluation run recorded for the final project" is a negative claim. I found nothing contradicting it but did not search all of REVIEW_LOG.
- **F3 (note, out of scope):** `CONFIGURATION.md` B2 and official root README line 37 still carry the stale coverage-map sentence; fix in place at the official refresh (#143). STATUS.md is stale (TL noted).
- **F4 (note):** T03, T31, T33 reports exist only on branches; the tracker says so.

## Not checked
Gate shas of older rows (only recent rows and all PR and run ids were verified); the full test suite; STATUS.md; the official repository files; why the six official runs were cancelled.

## Verdict
ACCEPT WITH NOTES (apply F1 as a dated note).
