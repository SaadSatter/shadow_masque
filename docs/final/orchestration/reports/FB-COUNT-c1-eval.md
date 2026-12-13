---
task: FB-COUNT-c1
role: evaluation-specialist
to: orchestrator
status: done
consumed: docs/final/orchestration/reports/FB-COUNT-c1-bug-fix.md@740d365; docs/final/orchestration/reports/FB-COUNT-c1-qa.md@938f5c7
reviewed_commit: 740d365 (code identical at 938f5c7)
verdict: PASS-with-notes
---
# FB-COUNT-c1 Gate 2 evaluation

Local only: no paid calls, no training, no H7.

## Checks against the brief
1. **Fallback execution unchanged: met.** `git diff 0de32d6 938f5c7` over `agents/ pop/ evaluation/ tools/` and weights is empty. The only code changes are `play.py` (message), `server/__main__.py` (message), `server/match.py` (adds `failed_decisions` to the trace, keeps `fallbacks`) and new `web/fallback_count.py`. `fallback_log` and `_note_fallbacks` writers (`"source": "fallback"` labels) are untouched. TR-3 manifest test passes: `tests/test_fb_count.py tests/test_qa_FB_COUNT_c1.py tests/test_TR3_FINAL.py`: 26 passed (3.44s). I did not rerun the full suite; I rely on QA's 4666 passed (948s) on d276fa7 and Bug Fix's 4658 passed, both read from their reports.
2. **Counting semantics: met, with notes.** Key is `(match, seat, call or frame)`. Play-side entries carry `call` (one per decision), server entries carry `frame` (one decision per seat per tick, so one failure per frame; QA N2 stays theoretical). Seats and matches do not merge (tested over 16 entries to 8). Both reasons stay in the log and trace. A slow-answer entry on the server counts as one failed decision, consistent with 1 failure = 1. Notes: (a) the `failed_decisions` vs `fallbacks` distinction is documented only in the helper docstring and the bug-fix report; no `docs/final` file or trace schema note says that `trace["fallbacks"]` is a list of diagnostic entries (about 2 per failed controller decision) and `failed_decisions` is the count. An analyst taking `len(trace["fallbacks"])` would still double count. (b) The `call`/`frame` fallback means an entry with neither key collapses to one key per seat; no such writer exists.
3. **Interfaces agree: met.** pygame exit message, server summary and server trace use the unique count. Web bridge `WebRival.fallbacks` and the versus runner / evaluation counters (`seats[s]["fallbacks"]`) already count one per failure and are untouched (grep: evaluation code reads per-seat counters, never log length). Server summary is still gated on `trace["fallbacks"]` being non-empty, so it fires exactly when `failed_decisions > 0`.
4. **No historical result changes: met.** No evaluation code, result file, threshold or TR-3 REJECT record is in the diff. Reported results used per-seat counters, which were already correct.

## Findings
- N1 (note): add a one-line schema note (for example in `docs/final/VERSUS_RUNNER.md` or the trace docs) that `fallbacks` entries are diagnostic and `failed_decisions` is the failure count. Owner decision on whether to ask for it.
- N2 (note, carried from QA): the TR3-DEFAULT F1 tests assert `len(log)==1` and fail by design; treat F1 as resolved by the unique count.
- N3 (note, carried from QA): Bug Fix did not watch its tests fail pre-fix; QA reproduced the old behaviour.

## Verdict
PASS-with-notes. No defects for the Bug Fix Agent.
