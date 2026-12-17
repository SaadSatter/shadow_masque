---
handoff_id: HO-WEB-PARITY-eval
task_id: WEB-PARITY
date: 2026-12-16 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/WEB-PARITY-qa.md@f5288ec (and WEB-PARITY-tech-lead.md@4cd783e, work commit 29995a4)
source_branch: gate/WEB-PARITY-eval
source_commit: f5288ec
reviewed_commit: 4cd783e (QA's reviewed commit; the eval branch is f5288ec, which adds only QA files)
verdict: ACCEPT WITH NOTES
scope: Gate 2 for AI and baseline controllers delivered in-browser (Pyodide) on the browser-only page
next_action: Orchestrator Gate 3
student_decision_required: no
---

# WEB-PARITY: evaluation-specialist report

Status: done

## Work completed
Built the page from the branch (`tools/web/build.py`, 82 files), extracted `game.zip` as the page's Pyodide would, and compared the browser path (`web.browser_play.make_pick_game`, vendored `web/srv/*`) with the server path (`server/match.py` construction: `make_game` + `ai_trio` / `baseline_trio.make_seat_rival` + `TimeLimitedRival`) for the same seeds and scripted human inputs. Measured every rival decision inside real Pyodide 0.27.7 in headless Chromium (Node 26.9, Playwright 1.49.1 with the cached Chromium 1255), then ran the real page in real time. No training, no H6/H7, no paid calls, no held-out data (no `heldout`/`H6` string anywhere in the archive's Python).

## Paths
New: `tests/test_web_parity_eval.py` (4 tests), `tools/eval/web_parity_probe.py`, `tools/eval/web_pyodide_timing.cjs`, `tools/eval/web_page_fallbacks.cjs`, raw data in `docs/final/evaluation/web-parity/` (7 files), this report. Nothing in `agents/ pop/ server/ web/ tools/web/` changed.

## Acceptance criteria -> evidence
| # | Check | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Same decisions as the server path for same seed and inputs (CPython) | met | 7 choices (Aggressive, Average, Easy, Default, Hunter, Skirmisher, Disarmer) x 3 seeds x 300 ticks = 21 games, 6,300 ticks. Per-tick sha256 of the canonicalised payload: 21/21 digests equal, human-position digests equal, labels equal, 0 fallbacks both sides. The two runs used different `PYTHONHASHSEED`s. Data: `cpython_parity_{web,server}.jsonl`. Test: `test_browser_path_and_server_path_play_identically` (1 seed x 120 ticks x 7 choices) |
| 2 | Parity inside Pyodide | partly met | The Python that runs in Pyodide is the same bytes (QA compared all 9 `web/srv/*.py` to `server/*.py`). I ran the same picks in Pyodide for 900 ticks x 2 seeds x 6 picks and they completed with no error, but I did NOT compare Pyodide digests to CPython digests (the timing run uses a different loop and budget). Not claimed |
| 3 | Hidden information | met | Payload keys are exactly `draw, hud, mode, outcome, rival, seat, seat_view` for every choice, equal to the server's. The rival hook receives `observe(B)` and its legal list only (same `WebGame` code); `MeasuredRival` adds only a timer and a log. The log reaches the console only: 8 page runs, `text_mentions_fallback` false in all; fallback warnings appear in the console only. Test: `test_the_page_payload_is_only_the_human_seats_view` |
| 4 | Weight pins | met | `test_a_tampered_weights_file_is_refused_not_substituted`: one byte appended to `tr4-pressure.json` makes the Aggressive pick raise (not built, not substituted) while Average, which does not use that file, still builds. QA also saw a 404 on a missing `tr4-throw` raise a page error |
| 5 | Over-budget answer is a labelled fallback | met | `test_an_over_budget_answer_is_a_labelled_fallback_wait`: a 60 ms controller yields `None` (no input), `slow == 1`, log entry has `"source": "fallback"`. In Pyodide at CPU rate 8x the real page logged 9 `slow_answer_replaced_by_wait` warnings for Aggressive and for Average, each with source fallback, none shown on the page |
| 6 | Budget exceedance measured in Pyodide | met, as data | Table below |
| 7 | Unknown `?choice=` | met, minor note | Below |

## Pyodide timing against the 0.04 s budget (data, not a claim)
Machine: Apple-silicon Mac, headless Chromium 1255, Pyodide 0.27.7 from the CDN. Scripted pseudo-random human keys, TICKS=900 per game, 2 seeds per pick; each rival call timed with `time.perf_counter` inside Pyodide, budget disabled so every answer is seen. "Throttle" is Chromium's CPU throttling emulation (`Emulation.setCPUThrottlingRate`): an emulation of a slower device, not a measurement of a real one. Rival calls are fewer than ticks because the rival is asked on its own cadence and a game can end early (seed 1: 268 to 304 calls). p50 prints as 0 ms: the browser's clock is coarse.

Calls over 0.04 s, over all calls of both seeds (n = calls):

| Pick | n | throttle 1x (this machine) | throttle 4x | throttle 8x |
| --- | --- | --- | --- | --- |
| Aggressive (TR-4 Pressure) | 761 | 0 (max 9.0 ms, p99 8.2) | 0 (max 38.6, p99 34.8) | 44 = 5.8% (max 96.8, p99 72.6) |
| Average (TR-4 Tactics) | 761 | 0 (max 8.7, p99 8.2) | 0 (max 38.1, p99 35.3) | 44 = 5.8% (max 103.6, p99 72.5) |
| Easy (TR-3) | 829 | 0 (max 2.7) | 0 (max 11.4) | 0 (max 22.9) |
| Hunter | 739 | 0 (max 5.0) | 0 (max 21.3) | 1 (max 42.8) |
| Skirmisher | 783 | 0 (max 5.0) | 0 (max 20.7) | 1 (max 41.7) |
| Disarmer | 750 | 0 (max 4.5) | 0 (max 19.8) | 1 (max 42.2) |

Whole-tick time (engine + rival + payload) over 83 ms (12 Hz): 0 at 1x and 4x; at 8x, 7 ticks (Aggressive seed 0 and 1), 12 and 7 (Average), 2 (Easy seed 0), none for baselines (worst 162.7 ms). Raw numbers: `pyodide_timing_throttle{1,4,8}.json`.

Real page, real time, 20 s per pick (`page_realtime_throttle{1,8}.jsonl`): at 1x, 240 frames (12.0 fps) for all 8 links, 0 fallback warnings, 0 page errors. At 8x: 232 to 236 frames (11.6 to 11.8 fps), 9 slow-answer warnings each for Aggressive and Average, 0 for the rest.

Reading: on this machine the 0.04 s budget is not exceeded in any of 6,000+ calls (max 9 ms). The two TR-4 picks need about 4x headroom (38 ms at 4x). At an 8x slowdown they exceed it on about 6% of calls and the labelled WAIT fallback takes over; the page keeps about 11.7 fps. I have no measurement from a real phone or old laptop, so which devices reach 8x is unknown.

## Tests run
```
uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider tests/test_web_parity_eval.py
4 passed in 7.70s
```
The full suite was not re-run (QA and the Tech Lead ran it; my commit adds a test file, tools and data only).

## Findings
No blocker, major or minor defect; no leak reproduced. Notes:
1. [note, behaviour difference, accepted by Saad] Browser vs server timing semantics. The server runs the rival on a worker thread: a slow answer is dropped while the human's 12 Hz loop continues, and no new question is asked until it finishes. The page cannot thread, so a slow answer still occupies the frame (8x: a tick up to 162 ms, so visible stutter) and is then discarded. The decisions are identical only when no answer is over budget; over budget, server and page diverge (different ticks get WAIT). Under a slow device the page's rival is therefore not replay-identical to the server's. Consistent with "no pre-emption", as approved.
2. [note] The page's fallback log is console-only and counts per decision, but there is no on-page indication when the rival is degrading. A player on a slow device sees a passive AI and nothing says why. Honest labelling holds (the label still says Aggressive/Average); a visible "running slowly" notice would need Saad's say-so.
3. [minor, QA note confirmed] Unknown `choice` starts the plain game: `?play=ai&choice=ai-bogus` loads, state ready, 12 fps, labelled "AI Model (trained)"; `?play=baseline&choice=nope` is labelled "Baseline (scripted)". The label is honest, but a typo in a shared link yields a different rival (the build's `--rival`, not any of the three picks) without saying so. Safe, not a leak. If Saad wants strictness, `main.js` would show an error for an unknown choice (Tech Lead change, not made here).
4. [note, pre-existing, not from this task] The JSON payload's key order depends on `PYTHONHASHSEED` (the same game gave different raw digests in different processes, identical once keys are sorted). Values are identical. Server, replay and tests compare parsed values, so no effect; it would matter only for a byte-for-byte trace hash.
5. [note] Pyodide parity was not byte-compared to CPython (criterion 2); the argument rests on identical source bytes plus identical CPython behaviour.
6. [note] The eval tests are not part of CI cost-free: `test_web_parity_eval.py` builds the page and runs about 8 s; fine for the suite.
7. [note] Playwright: I used the cached Chromium 1255, not the pinned 1148 (as QA did).

## Leak findings
None found. Probed: payload key set per choice against the server's; the rival hook's inputs (own observation and legal list only, by construction in `WebGame`); fallback text absent from the page body in 8 runs; no `heldout`/`H6`/seed/other-seat strings reached by the vendored modules. The devtools limitation (the whole engine is in the browser; a player can read the state) is pre-existing and stated in `web/bridge.py` and the Tech Lead's report; it is a disclosed property of the static page, not new here.

Baseline fairness: unchanged; the same `baseline_trio` code and the same observation and macros as online; not re-judged.
Reward and training method: not touched, no training run.
Checkpoint reproducibility: the page uses the pinned files only (SHA-256 checked by the server's loader; build refuses a non-pinned file; tamper refused).
Train / held-out separation: not touched; no held-out data read.
Evaluation validity and confounds: the timing numbers are one Apple-silicon machine, scripted random keys (not human play), and CPU-throttle emulation; the duel states differ between games, so per-call cost is a mix of situations, not a fixed benchmark. No strength claim made or implied.
Local inference performance: measured in Pyodide, table above (this machine, 1x: max 9 ms for TR-4, max 2.7 ms for TR-3).
Replay and fallback: fallbacks labelled `"source": "fallback"` (reason `slow_answer_replaced_by_wait` or `controller_failed_no_input`), console only. No replay changed; the browser path does not write a trace.
Training-run readiness: not applicable to this task.

## Known limitations
One machine; emulated slowdown only; Pyodide digests not compared with CPython's; scripted keys instead of human play; 6 picks x 2 seeds x 900 ticks.

## Unresolved findings
Notes 1, 2 and 3 are for Gate 3 / Saad to accept or ask for changes.

## Requested next action
Orchestrator Gate 3, reading this report at the commit that contains it on `gate/WEB-PARITY-eval`. To reproduce: `python3 tools/web/build.py --out S`; `node tools/eval/web_pyodide_timing.cjs S <dir containing node_modules/playwright> 4`; `pytest -q tests/test_web_parity_eval.py`.

## Student decision required
none
