---
handoff_id: HO-TR3-DEFAULT-qa
task_id: TR3-DEFAULT
date: 2026-12-12
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
consumed: docs/final/orchestration/reports/TR3-DEFAULT-tech-lead.md@0de32d6 (brief tasks/TR3-DEFAULT-qa.md@a48cb0d)
reviewed_commit: 0de32d6
source_commit: see git log of gate/TR3-DEFAULT-qa (this report's commit)
verdict: ACCEPT WITH NOTES
---

# TR3-DEFAULT: QA report (Gate 1)

## Suite (fresh detached worktree at 0de32d6, clean, new .venv)
`uv run --extra online --extra train --extra play pytest -q -p no:cacheprovider -rf`
`4651 passed, 72 skipped, 49 xfailed, 11 warnings in 1054.77s (0:17:34)` (identical counts to the Tech Lead's run).
My probes, on the gate branch: `tests/test_qa_TR3_DEFAULT_probes.py` + `tests/test_tr3_default.py`: `20 passed, 2 xfailed`.

## Acceptance criteria -> evidence
| # | Criterion | Met | Evidence |
| --- | --- | --- | --- |
| 1 | TR-3 default (`install()`, build.py); TR-2 via `SM_RIVAL=tr2` / `--rival tr2`; TR-3 mismatch raises `WeightsError`; hashes | yes | Code read (`sm_playtest.py` DEFAULT="tr3", `build.py` default tr3). My `test_pinned_hashes_match_files` (7723bcee..., 254690a8... equal the files); `test_tr3_hash_mismatch_raises_weights_error_in_build_and_load`; TL's `test_tr2_can_be_selected_after_the_default_was_installed`, `test_each_archive_runs_its_own_rival_alone[tr2/tr3]` |
| 2 | Test edits match #314 + #316 only | yes, with a note | Diffed every edited test vs f3fe8e1. Class (a) (`test_int_i_pin`, `test_eval_int_i_parity`, `test_qa_int_i_probes`, `test_t22_tr2_parity`, `test_TR3_ACT_vocab`, `test_pt6b_spike_aware`, `test_t22_modes`, `test_t22fix1_modes`, `test_qa_T22fix1_probes`): only `tr2_rival` fixture/`pytestmark` and `rival="tr2"` / `python_files("tr2")` arguments; no assertion changed. Class (b) (hash-refusal tests now patch `sm_playtest.TR3_SHA256`/`TR3_WEIGHTS`; `test_p02_tr3_build` default-build tests pass tr2 explicitly). #316: only `test_t22_server.py` fb-reason set. `conftest.py` adds exactly the two approved fixtures. Note N1 |
| 3 | One TR-3 error = exactly one fallback execution, `"source": "fallback"` in runner, play recovers (pygame, server, runner) | yes | `test_one_inference_error_is_exactly_one_labelled_fallback_in_the_runner` (1 record, reason `error`, controller answers resume); `test_one_inference_error_executes_one_fallback_in_the_seat_rival` (`policy_errors==1`, `fallbacks==1`, both log lines share one `call`, all `source: fallback`); `test_guard_changes_nothing_without_errors` (same seed twice, 0 fallbacks, identical traces); TL's pygame/server/runner forced-failure tests pass |
| 4 | Double counting reproduced and reported | reproduced | Finding F1 below |
| 5 | Full suite fresh worktree with all extras | yes | line above |
| 6 | No network; no `agents/rl/tr3.py` or weights change | yes | `git diff --name-only f3fe8e1..0de32d6` outside tests/reports: `play.py`, `server/__main__.py`, `sm_playtest.py`, `tools/web/build.py`, `web/__init__.py` only. No `agents/`, `pop/`, weights, workflow change. Tests use injected faults only |

## Findings
- F1 (minor; carried from #316 condition 2; reproduced, not fixed): one TR-3 inference failure is one executed fallback and one failed decision but two diagnostic log lines (`policy_error`, `controller_failed_no_input`, same `call`). Counters of log entries therefore read 2 per failure: `play.py:413-414` (`len(rival.fallback_log)`, exit message), `server/__main__.py:67-68` (`len(trace['fallbacks'])`, server log line), `server/match.py:442` (`trace()["fallbacks"]`). Not double counted: `web/bridge.py:202` (uses `self.fallbacks`), `pop/versus_runner.py` summaries and `seats.B.fallbacks`/`errors`, evaluation harnesses (they build their own controllers, not `sm_playtest._tr3_rival`). Reproduction: `uv run pytest tests/test_qa_TR3_DEFAULT_probes.py -rx` shows `test_f1_log_entry_count_equals_failure_count_in_the_seat_rival` and `test_f1_server_trace_fallbacks_one_per_failure` as strict xfails (they assert 1 per failure; actual 2). Expected vs actual: one count per failed decision vs two. This is the accepted #315 side effect, so it is a note for the orchestrator, not a reject; if Saad wants it gone, the counting consumers (not the wrapper) need a dedupe.
- N1 (cosmetic): `tests/test_p02_tr3_build.py::test_tr2_is_still_the_default_and_byte_identical` keeps a name that is now false (TR-2 is selected explicitly by the fixture). Name left as-is under the no-assertion-change rule.
- N2 (note, unverified): the hosted page for `--rival tr2` omits `sm_playtest.py` by design; a page built this way ignores `SM_RIVAL`. Not exercised in a browser; I did not run Playwright (no deploy brief).

## Not checked
Browser/Playwright smoke of the new default build (brief did not require; no deploy). Gate 2 (evaluation) not in scope. No production-code edits made.
