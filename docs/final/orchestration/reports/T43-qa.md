---
handoff_id: HO-T43-qa
task_id: T43
date: 2026-12-02 (ET)
from: qa
to: bug-fix
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/T43-tech-lead.md@da00e71 (brief docs/final/orchestration/tasks/T43.md@ecac198)
source_branch: gate/T43-qa
source_commit: see the commit that holds this file (git log gate/T43-qa -1)
reviewed_commit: da00e71 (code at 65f8fde; da00e71 only adds the Tech Lead report)
verdict: REJECT
scope: Gate 1 for baseline-disguise: criteria, behaviour re-run, regression, information boundary, baseline-4 unchanged
next_action: Bug Fix Agent (or an orchestrator-granted path edit) adds the module to the hosted build list; then QA re-check
student_decision_required: no
---

# T43: QA report

Status: done. Verdict REJECT on one major defect (QA-F1, one-line fix, a path the T43 brief does not name). Everything else holds.

Note on the consumed commit: the report's header `source_commit: 65f8fde` is the code commit; da00e71 is the branch head holding the report. Same tree otherwise (`git diff 65f8fde da00e71` is the report only).

## Work completed
Read the brief, report, module, registrations and tests. Re-ran the Tech Lead's tests, then re-measured every tuning (D1, B2, I3, F5) and validation-b (V7) start for both controllers on both seats, independently of the committed evidence. Wrote `tests/test_t43_qa.py` (13 passing, 1 strict xfail). Ran the full suite once.

## Paths
- Tests: `tests/test_t43_qa.py`. Report: this file. Defects: `docs/final/orchestration/reports/T43-qa-defects.md`.
- Scope check `git diff --name-only aa2c0dd..da00e71`: `agents/disguise_baseline.py`, `agents/modes.py`, `docs/final/MACROS.md`, evidence dir, report, `server/__main__.py`, `server/match.py`, three `tests/test_t43_*.py`, `web/bridge.py`, `web/keys.js`. All inside the brief's write set. No `pop/`, `agents/rl/`, `tools/`, `evaluation/`, `.github/`, `ci/` change. `git diff aa2c0dd..da00e71 -- agents/versus_baseline.py agents/macros.py agents/baseline.py pop` is empty.

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | `baseline-disguise` scripted opponent plays the disguise game | yes | module read; BLEND at 35, walking executor, no FOLLOW above 20, strike from disguise; labelled `scripted` |
| 2 | baseline-4 byte-for-byte unchanged (module and decisions) | yes | empty `git diff` on the three baseline files; TL pins (sha256, 4 fixed starts) pass; my `test_default_rival_and_mode_list_are_unchanged`, `test_baseline4...`; B2/D1/F5/I3 baseline-4 columns in my sweep equal the committed summary |
| 3 | Reuses observation, macros, navigation; no engine/obs/action-contract change | yes | no `pop/` diff; imports only `agents.macros`, `agents.versus_baseline`; `MODE_IDS` still `("ai","baseline","human")` |
| 4 | Sees only its own seat's observation; hidden-information tests | yes | my deep (nested) key spy over 120 decisions on seat A and seat B (B2-b, B2-c-B, F5-b): every read path exists in the seat's own observation, observation not mutated, no seed/rng/owner/identity key read. Identity of a disguised rival is not read (module uses `kind == "rival"` only as the observation labels it). Same seed twice identical; no shared state between instances |
| 5 | Selectable by name wherever baseline-4 is (runner, server `--rival`, web `?play=`), defaults unchanged | **no (hosted web)** | runner object factory, `--rival`, `Match(rival=)`, bridge `make_game`, `keys.js` all work and defaults unchanged. The hosted build does not ship the module: `tools/web/build.py:57` `AGENT_MODULES` omits it, so `?play=baseline-disguise` cannot import in Pyodide. QA-F1 (strict xfail `test_hosted_archive_ships_the_module_the_page_can_select`) |
| 6 | Distinct behaviour vs baseline-4 on same seeds, tuning/validation only | yes (see F3, F4) | my sweep below; no `heldout` read |
| 7 | 2-3 recorded episodes under `evidence/T43/` | yes | `episodes.json`, `summary.txt`; `test_committed_episodes_replay_exactly` passes |
| 8 | Failing tests first | yes | 9cac308 precedes 65f8fde (commit order; I did not re-run 9cac308) |
| 9 | Full suite once at the end | yes | TL run, and mine below |

Independent sweep (share disguised, max suspicion, TAKE frame, outcome; 900 frames; baseline-4 | baseline-disguise):
- B2-b: 0.89, 88, none, won | 0.90, 24, none, won (seat-swapped B2-b-B same)
- B2-c: 0.88, 72, take 42, won | 0.89, 0, take 90, won
- F5-b: 0.0, 0, none, **lost** | 0.71, 0, take 78, **won** (both seats): a clear improvement
- D1, I3, B2-a, F5-a, F5-c, V7-1,2,4,5,6,7: identical to baseline-4
- V7-3: 0.78, 18, take 132, won | 0.84, 18, take 132, no result in 900 frames
- V7-8: 0.58, 16 | 0.58, 42 (suspicion higher)

## Tests run
```
uv run --frozen pytest -q tests/test_t43_*.py   (before my file) 23 passed in 4.73s
uv run --frozen pytest -q tests/test_t43_qa.py   13 passed, 1 xfailed in 1.76s
uv run --frozen --all-extras pytest -q -rfs      2823 passed, 33 skipped, 7 xfailed, 21 warnings in 499.05s (0:08:19)
```
Load average 8.1 at the start of the full suite (other agents running); the timing is not a measurement.

## Findings
Reproduced:
- [major] QA-F1 `tools/web/build.py:57` — the hosted archive omits `agents/disguise_baseline.py`; `?play=baseline-disguise` (and `?rival=`) selects a controller whose module is not in the zip. Repro: `uv run --frozen pytest -q tests/test_t43_qa.py::test_hosted_archive_ships_the_module_the_page_can_select` (strict xfail; XPASS when fixed). Expected: the name is in `python_files()`. Actual: absent. The Tech Lead flagged this and did not edit a path outside the write set. Fix is one name; `tests/test_web_build.py` stdlib-only and archive-size checks should be run after.
- [minor] QA-F2 — on B2-c it takes the uniform at frame 90, baseline-4 at 42. The brief says "takes a uniform early". The report's own "minor" admits no speed edge; this is a regression in speed on one start. Not blocking.
- [minor] QA-F3 — V7-8 max suspicion 42 against 16 for baseline-4 (still under 50). V7-3: it never finds the rival in 900 to 1,200 frames where baseline-4 strikes and wins at 793; the "approach and strike from the disguise" claim is evidenced only by the synthetic start (where baseline-4 behaves identically) and F5-b. For Gate 2.
- [minor] QA-F4 — `evidence/T43/summary.txt` lists both controllers with near-identical figures on D1-b and the synthetic start; two of the four episodes show no behavioural difference. Evidence is honest but thin.

Unverified concerns: inherited SEARCH pacing (TL finding); `_moving` filter treats paused patrol guards as moving (TL unsure item c); no Playwright/Pyodide run was done.

## Not checked
Playwright or hosted Pyodide smoke (no build was made; F1 shown at the build-list level); `evaluation/controllers.py` selection (outside the permitted paths, TL limitation 2); live or trained opponents; held-out scenarios (forbidden for this task).

## Unresolved findings
QA-F1 (major), QA-F2 to F4 (minor).

## Requested next action
Defect handoff: `docs/final/orchestration/reports/T43-qa-defects.md` to the Bug Fix Agent. After the fix, QA re-check, then the Evaluation Specialist (Gate 2, baseline change).

## Student decision required
None.
