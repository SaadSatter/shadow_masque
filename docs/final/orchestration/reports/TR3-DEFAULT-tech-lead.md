---
handoff_id: HO-TR3-DEFAULT-tech-lead
task_id: TR3-DEFAULT
date: 2026-12-12
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/TR3-DEFAULT.md@5c3cd3f (plus coordinator additions: decision #308 classification, #311 forced-failure test)
source_branch: task/TR3-DEFAULT
source_commit: f6f2165fbe309839c44966b82dcd7486a21a9632
reviewed_commit: n/a
verdict: n/a
---

# TR3-DEFAULT: tech-lead report

Status: partial (update after #314: test edits applied and the suite is green; criterion 4 item 3 of #311 awaits a design choice, see "Update after #314"). The code and the new tests are done and green. Criterion 3 forces a stop: 58 existing tests pin TR-2 as
the default and I did not edit any of them (Saad approves). The full suite on this branch therefore fails in exactly
those tests. The classification Saad asked for (#308) and the exact proposed edits are below, and I verified the edits
in a scratch copy outside the repository.

## Work completed
- `sm_playtest.py`: TR-3 is the default (`DEFAULT = "tr3"`). `SM_RIVAL=tr2` selects TR-2, also after the default was
  already installed in the process (it restores the TR-2 pin only if an earlier `install()` moved it to TR-3). An unknown
  `SM_RIVAL` is still a `WeightsError`. `TR2_WEIGHTS`/`TR2_SHA256` added (same file and hash as `policy.RIVAL_*`).
- `play.py`, `server/__main__.py`: comments only; both already call `sm_playtest.install()`, which now installs TR-3.
- `tools/web/build.py`: default build and `--rival` default are TR-3 (`rival.json` marker, `sm_playtest.py`,
  `rival_weights/tr3-run-1.json`, no TR-2 weights). `--rival tr2` is the previous build byte for byte (TR-2 weights, no
  marker, no `sm_playtest.py`). A TR-3 hash mismatch is now a `WeightsError` (was `SystemExit`) so all three front ends
  fail the same way. The TR-2 build checks TR-2's own pin even when the process already installed TR-3.
- `web/__init__.py`: comment only.
- The runtime-rebinding workaround in `sm_playtest.py` stays: it is still needed. The frozen protocol hashes every
  `agents/*.py`, `agents/rl/*.py` and `pop/*.py` file, so the default cannot be changed inside `agents/modes.py` or
  `agents/rl/policy.py`.
- No engine, observation, action-mask, reward, `agents/**` or `pop/**` change. TR-2 weights file untouched.
- New `tests/test_tr3_default.py` (14 tests, written first and seen failing before the change; no network).

## Paths
Changed: `play.py`, `server/__main__.py`, `sm_playtest.py`, `tools/web/build.py`, `web/__init__.py`.
New: `tests/test_tr3_default.py`, this report. Scope check `git diff --name-only f3fe8e1..HEAD` lists only these.

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | No `SM_RIVAL`/`--rival`: play.py, server, hosted build load TR-3 by SHA-256 | yes | `test_default_selection_is_tr3`, `test_the_server_entry_point_loads_tr3_by_default`, `test_the_pygame_entry_point_loads_tr3_by_default`, `test_the_default_web_build_ships_and_pins_tr3`, `test_each_archive_runs_its_own_rival_alone[tr3]` (unzipped alone, no env: prints the TR-3 hash and `ppo-tr3-7723bcee`) |
| 2 | TR-2 byte-identical and selectable; baseline selectable; bad `SM_RIVAL` fails clearly; freeze workaround only if unneeded | yes | `test_tr2_stays_selectable_and_byte_identical`, `test_tr2_can_be_selected_after_the_default_was_installed`, `test_the_tr2_web_build_stays_selectable`, `test_each_archive_runs_its_own_rival_alone[tr2]`, `test_a_bad_selector_fails_clearly`; baseline is a menu mode and `--rival baseline`, untouched. Workaround kept: still needed (frozen hashes) |
| 3 | Failing test first; list existing TR-2-pinning tests, do not edit | yes (list below) | the 10 new tests for the default failed first (6 of 10 on the first run, the rest by construction passing); no existing test edited |
| 4 | Fallback on error unchanged and covered for TR-3 | yes | see "Forced-failure tests (#311)" |
| 5 | No engine/observation/mask/reward change; manifests | yes | scope check. Hash changes below |
| 6 | Full suite with `--extra online --extra train --extra play` | red, by criterion 3 | result lines below |

Hash record (criterion 5). The frozen evaluation manifests are not edited. The hosted default build changes: before
(TR-2 build) its manifest named `weights_sha256` 254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab and
bundled `agents/rl/weights/ppo-scroll-run-3.json`. Now it names 7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab
and bundles `rival_weights/tr3-run-1.json`, `rival.json`, `sm_playtest.py`, `agents/rl/tr3.py`. The per-file hashes and
the build id in `manifest.json` change with it (they are computed at build time, none is committed). `--rival tr2`
reproduces the old file set.

## Forced-failure tests (#311)
Real failure path of the default TR-3 rival, injected at the TR-3 inference step (`EncoderTR3.features`) for an error
and a sleep longer than the budget for a timeout. Each test asserts the labelled fallback and that the match keeps
running to a normal end:
- Pygame seat (`modes.step_ai_seat`, the hook `play.versus_main` calls each tick): `test_pygame_ai_seat_recovers_from_a_tr3_inference_error` (6 errors, `fallback_log` entries `"source": "fallback"`, reason `policy_error`, WAIT submitted, duel reaches a terminal outcome by 3,600 frames, the policy picks macros again afterwards) and `test_pygame_entry_point_prints_the_labelled_fallback_and_finishes` (real `play.main`, prints `fallback(s) to no input (source: fallback)`). The pygame seat has no timer (a slow answer just arrives late), so there is no timeout path to test there.
- Online server seat via `server/rival.py`: `test_online_server_ai_seat_labels_a_tr3_error_and_a_timeout_and_the_match_ends_normally` (a 0.3 s stall against the 0.04 s budget gives `slow_answer_replaced_by_wait`; the error gives `policy_error`; both in `trace()["fallbacks"]` as `"source": "fallback"`, seat B; room state `ended`, outcome not `ongoing`; no fallback text in any client state message).
- Versus runner: `test_versus_runner_labels_tr3_error_and_timeout_and_the_run_ends_normally`: (1) inference error is counted by the policy and answered WAIT; (2) a 0.4 s stall against `timeout_s=0.1` is a runner record with `"source": "fallback"`, `"fallback_reason": "timeout"`, `"input": "WAIT"`, and later decisions are `"source": "controller"` again; (3) an exception out of the controller is `"fallback_reason": "error"`, input WAIT; the run ends with a normal outcome, never `aborted`.

Reproduce (about 25 s):
```
uv run --extra online --extra train --extra play pytest -q tests/test_tr3_default.py -k "pygame or online_server or versus_runner"
```
Note for QA: a TR-3 inference error inside `PolicyMacroTR3.choose` is caught there and answered WAIT, so the versus
runner records it as a controller answer, not as `source: fallback`; the runner labels the timeout and controller
exceptions. That is existing behaviour, unchanged.

## Tests run
New file: the 13-test version gave `13 passed in 24.34s`; the 14th (`test_tr2_can_be_selected_after_the_default_was_installed`) passed in the combined run with `test_p02_tr3_build.py` (`25 passed, 2 failed`, the 2 being old default-pinning tests) and in the full run above, where `tests/test_tr3_default.py` has no failure.

Full suite on the branch, unedited existing tests, with three tests deselected because they now hang (see Findings):
```
uv run --extra online --extra train --extra play pytest -q -p no:cacheprovider -rf --deselect tests/test_int_i_pin.py::test_the_server_refuses_a_wrong_hash_before_it_starts --deselect tests/test_t22_server.py::test_the_server_checks_the_shipped_weights_before_it_starts --deselect tests/test_qa_T22_probes.py::test_server_start_and_web_build_refuse_a_tampered_file
58 failed, 4590 passed, 72 skipped, 3 deselected, 49 xfailed, 11 warnings in 1090.41s (0:18:10)
```
None of the 58 is in `tests/test_tr3_default.py`. All 58 are the existing tests listed below, plus one order-dependent
case (`test_M2_qa_independent.py::...[over1]`, which passes alone: `33 passed`).

Proposed edits applied in a scratch copy at `/private/tmp/claude-501/s/341045733625/scratchpad/proto` (not in the repo;
that copy has no `.git`, so its full run shows unrelated environment failures in tests that call git, and is not used as
evidence). On that copy the 18 pinning files that matter, run together with the three formerly hanging tests included,
gave `335 passed, 16 skipped` and, for the extra files added after, `111 passed, 2 skipped`.

## Findings
- [major] Existing tests pin TR-2 as the default: 58 failures, classified below. Not edited, by instruction.
- [major] Three existing tests now hang instead of failing: they patch `policy.RIVAL_SHA256`/`RIVAL_WEIGHTS` to a bad value and then call `server.__main__.main(["--rival", ...])`. `main()` now runs `sm_playtest.install()` first, which overwrites the bad pin with TR-3's good one, the check passes and the server starts and serves forever. Run them with a hard kill, not in CI as they stand: `test_int_i_pin.py::test_the_server_refuses_a_wrong_hash_before_it_starts`, `test_t22_server.py::test_the_server_checks_the_shipped_weights_before_it_starts`, `test_qa_T22_probes.py::test_server_start_and_web_build_refuse_a_tampered_file`. The proposed edits fix all three (they patch `sm_playtest.TR3_*`, which `install()` copies, so the refusal still happens before the server starts).
- [minor] `install()` rebinds three names for the whole process and any `import web`, `play.main` or `server.__main__.main` in a test does it permanently. That is why the TR-2-pinned tests also failed by order in the full run (`test_M2_qa_independent` over1 is the visible symptom). The `rival_pins` fixture below restores the names per test.

## Classification of existing tests that pin TR-2 (#308)
Class (a): TR-2 identity, parity or recorded-result invariant. The assertions stay as they are. They fail only
because they read the process-wide pin (`policy.RIVAL_*`), which the default install moved. Fix is a fixture argument,
no assertion text changes.
Class (b): tests of the configurable runtime default. These legitimately change.

| File::test | Asserts | Class | Recommendation |
| --- | --- | --- | --- |
| test_int_i_pin::test_the_rival_pair_is_tr2_and_the_shipped_pair_is_untouched | `policy.RIVAL_*` is TR-2's hash and path, `SHIPPED_*` untouched | a | keep; add `tr2_rival` |
| test_int_i_pin::test_tr2_loads_without_a_warning_and_is_encoder_valid | TR-2 file loads warning-free, encoder valid | a | keep; add `tr2_rival` |
| test_int_i_pin::test_game_path_matches_runner_path_for_the_tr2_rival | E3 game path equals runner path for TR-2 on the tuning start | a | keep; add `tr2_rival` |
| test_eval_int_i_parity (9 failing: `test_game_path_equals_runner_path_for_tr2[0..3-A/B]`, `test_empty_legal_decision_ticks_occurred_so_the_hunk_was_exercised`) | recorded TR-2 parity | a | keep; module `usefixtures("tr2_rival")` |
| test_qa_int_i_probes (4: `test_game_path_equals_runner_path_other_seeds_and_both_seats[1-False]`, `[7-False]`, `[3-True]`, `test_the_empty_legal_case_really_occurs_in_a_duel`) | TR-2 parity on other seeds/seats | a | keep; module `usefixtures("tr2_rival")` |
| test_t22_tr2_parity (24: `test_tr2_cause_is_wait_mapped_to_no_input[0..11]`, `test_tr2_game_path_matches_runner_path[0..11]`) | TR-2 parity, WAIT mapping | a | keep; module `usefixtures("tr2_rival")` |
| test_TR3_ACT_vocab::test_tr2_vocabulary_and_locked_weights_still_load, ::test_loader_matches_vocabulary_and_refuses_the_other_one | locked TR-2 weights hash `254690a8`, TR-2 vocabulary, TR-3 loader refuses TR-2 weights | a | keep; add `tr2_rival` |
| test_pt6b_spike_aware::test_tr2_still_runs_the_stock_executor_and_view | TR-2 controller uses the stock executor | a | keep; add `tr2_rival` |
| test_M2_qa_independent::test_old_and_new_train_loops_plan_identically_over_210_updates[over1] | training-loop plan identity; fails only by order, passes alone | a (no pin; leak symptom) | no edit needed once the pins stop leaking; re-check after the fixture change |
| test_int_i_pin::test_the_ai_mode_defaults_to_tr2_greedy_with_rig_trap_masked | `make_controller("ai")` is named `ppo-254690a8`, greedy, RIG_TRAP masked | b | add `tr2_rival` (it tests TR-2 behaviour; the new default is covered by `test_tr3_default.py`) |
| test_int_i_pin::test_pygame_refuses_a_wrong_hash | `play.main --mode ai` with a bad pin exits 2 | b | patch `sm_playtest.TR3_SHA256` (the value the default install copies) |
| test_int_i_pin::test_the_server_refuses_a_wrong_hash_before_it_starts (hangs) | server exits 2 on a bad pin | b | same |
| test_int_i_pin::test_the_web_build_ships_tr2_only_and_refuses_a_wrong_hash | default build bundles TR-2 only, refuses a bad hash | b | `rival="tr2"` |
| test_int_i_pin::test_the_web_build_manifest_names_the_tr2_hash | default build manifest names TR-2 hash | b | `rival="tr2"` |
| test_t22_modes::test_ai_mode_loads_the_shipped_weights_by_hash | `ai` controller named `ppo-<RIVAL_SHA256[:8]>` | b | add `tr2_rival` |
| test_t22_modes::test_the_bundle_holds_the_weights_with_the_right_hash_and_the_stdlib_policy (and its `dist` fixture) | default bundle has `ppo-scroll-run-3.json` | b | `rival="tr2"` in `dist` |
| test_t22_pygame::test_mode_ai_refuses_a_wrong_hash_with_a_clear_error | exit 2 on a bad pin | b | patch `sm_playtest.TR3_SHA256` |
| test_t22_server::test_the_server_checks_the_shipped_weights_before_it_starts (hangs) | server refuses a bad pin | b | patch `sm_playtest.TR3_SHA256` |
| test_qa_T22_probes::test_pygame_ai_mode_with_bad_weights_exits_2_and_never_starts_a_duel | tampered file exits 2 | b | `tampered` fixture also patches `sm_playtest.TR3_WEIGHTS` |
| test_qa_T22_probes::test_server_start_and_web_build_refuse_a_tampered_file (hangs) | server and build refuse a tampered file | b | same fixture change |
| test_qa_T22_probes::test_bundle_ships_weights_with_the_right_hash_and_one_mode_list | default bundle ships TR-2 weights | b | `rival="tr2"` |
| test_qa_T22fix1_probes::test_same_content_other_path_is_checked_again | counts `policy.load_net` calls (TR-2 loader) | b | add `tr2_rival` |
| test_t22fix1_modes::test_the_network_is_loaded_and_hash_checked_once_per_process | counts TR-2 net loads | b | add `tr2_rival` |
| test_p02_tr3_build::test_tr2_is_still_the_default_and_byte_identical | name says it: TR-2 is the default | b | select TR-2 explicitly (`SM_RIVAL=tr2`); the new default is `test_tr3_default.py` |
| test_p02_tr3_build::test_the_web_build_bundles_exactly_one_rival | default build lacks the TR-3 files | b | `python_files("tr2")` |
| test_p02_tr3_build::test_the_default_web_build_still_pins_tr2 | default build pins TR-2 | b | `rival="tr2"` |

Tests that read `policy.RIVAL_*` but passed in the full run (so unchanged by the default): the rest of
`test_int_i_pin.py`, `test_p02_tr3_build.py`, `test_TR3_FINAL.py` (frozen claims name `254690a8` as data), `test_pt4_impl_eval.py`
(reads the TR-2 file directly), `test_eval_T22fix2_boundary.py`, `test_qa_T22fix2_probes.py`. They read files or
literals, not the mutable pin.

### Exact proposed edits for class (b) and the fixture for (a) (verified in the scratch copy)
`-` is the current line, `+` the proposed one, grouped by file. The fixtures go in `tests/conftest.py`.
```
### tests/conftest.py
+
+
+@pytest.fixture
+def rival_pins(monkeypatch):
+    """TR3-DEFAULT (#306): `sm_playtest.install()` (run by `play.main`, `server.__main__.main` and `import web`)
+    rebinds three names for the process; this restores them after the test."""
+    from agents import modes
+    from agents.rl import policy
+    for obj, name in ((policy, "RIVAL_WEIGHTS"), (policy, "RIVAL_SHA256"), (modes, "_rl_rival")):
+        monkeypatch.setattr(obj, name, getattr(obj, name))
+
+
+@pytest.fixture
+def tr2_rival(rival_pins, monkeypatch):
+    """Select TR-2 for one test (`SM_RIVAL=tr2`)."""
+    import sm_playtest
+    monkeypatch.setenv("SM_RIVAL", "tr2")
+    sm_playtest.install()
### tests/test_int_i_pin.py
-def test_the_rival_pair_is_tr2_and_the_shipped_pair_is_untouched():
+def test_the_rival_pair_is_tr2_and_the_shipped_pair_is_untouched(tr2_rival):
-def test_tr2_loads_without_a_warning_and_is_encoder_valid():
+def test_tr2_loads_without_a_warning_and_is_encoder_valid(tr2_rival):
-def test_the_ai_mode_defaults_to_tr2_greedy_with_rig_trap_masked():
+def test_the_ai_mode_defaults_to_tr2_greedy_with_rig_trap_masked(tr2_rival):
-def test_pygame_refuses_a_wrong_hash(monkeypatch, capsys, tmp_path):
+def test_pygame_refuses_a_wrong_hash(rival_pins, monkeypatch, capsys, tmp_path):
-    monkeypatch.setattr(policy, "RIVAL_SHA256", "0" * 64)
+    import sm_playtest
+    monkeypatch.setattr(sm_playtest, "TR3_SHA256", "0" * 64)
-def test_the_server_refuses_a_wrong_hash_before_it_starts(monkeypatch):
-    monkeypatch.setattr(policy, "RIVAL_SHA256", "1" * 64)
+def test_the_server_refuses_a_wrong_hash_before_it_starts(rival_pins, monkeypatch):
+    import sm_playtest
+    monkeypatch.setattr(sm_playtest, "TR3_SHA256", "1" * 64)
-def test_the_web_build_ships_tr2_only_and_refuses_a_wrong_hash(monkeypatch, tmp_path):
+def test_the_web_build_ships_tr2_only_and_refuses_a_wrong_hash(monkeypatch, tmp_path, tr2_rival):
-    names = {n for n, _ in build.python_files()}
+    names = {n for n, _ in build.python_files("tr2")}
-        build.build(tmp_path / "dist")
+        build.build(tmp_path / "dist", rival="tr2")
-def test_the_web_build_manifest_names_the_tr2_hash(tmp_path):
+def test_the_web_build_manifest_names_the_tr2_hash(tmp_path, tr2_rival):
-    m = build.build(tmp_path / "dist")
+    m = build.build(tmp_path / "dist", rival="tr2")
-def test_game_path_matches_runner_path_for_the_tr2_rival():
+def test_game_path_matches_runner_path_for_the_tr2_rival(tr2_rival):
### tests/test_t22_modes.py
-def test_ai_mode_loads_the_shipped_weights_by_hash():
+def test_ai_mode_loads_the_shipped_weights_by_hash(tr2_rival):
-    return out, build.build(out)
+    return out, build.build(out, rival="tr2")
-def test_the_bundle_holds_the_weights_with_the_right_hash_and_the_stdlib_policy(dist):
+def test_the_bundle_holds_the_weights_with_the_right_hash_and_the_stdlib_policy(dist, tr2_rival):
### tests/test_t22_pygame.py
-def test_mode_ai_refuses_a_wrong_hash_with_a_clear_error(monkeypatch, capsys, tmp_path):
-    from agents.rl import policy
-    monkeypatch.setattr(policy, "RIVAL_SHA256", "0" * 64)
+def test_mode_ai_refuses_a_wrong_hash_with_a_clear_error(rival_pins, monkeypatch, capsys, tmp_path):
+    import sm_playtest
+    monkeypatch.setattr(sm_playtest, "TR3_SHA256", "0" * 64)
### tests/test_t22_server.py
-def test_the_server_checks_the_shipped_weights_before_it_starts(monkeypatch):
+def test_the_server_checks_the_shipped_weights_before_it_starts(rival_pins, monkeypatch):
+    import sm_playtest
+    monkeypatch.setattr(sm_playtest, "TR3_SHA256", "1" * 64)
### tests/test_qa_T22_probes.py
-def tampered(tmp_path, monkeypatch):
+def tampered(rival_pins, tmp_path, monkeypatch):
+    import sm_playtest
+    monkeypatch.setattr(sm_playtest, "TR3_WEIGHTS", bad)      # the default entry points install this one
-def test_bundle_ships_weights_with_the_right_hash_and_one_mode_list(tmp_path):
+def test_bundle_ships_weights_with_the_right_hash_and_one_mode_list(tmp_path, tr2_rival):
-    man = build.build(tmp_path / "site")
+    man = build.build(tmp_path / "site", rival="tr2")
### tests/test_qa_T22fix1_probes.py
-def test_same_content_other_path_is_checked_again(weights_copy, tmp_path, monkeypatch):
+def test_same_content_other_path_is_checked_again(tr2_rival, weights_copy, tmp_path, monkeypatch):
### tests/test_p02_tr3_build.py
-def test_tr2_is_still_the_default_and_byte_identical(monkeypatch):
-    monkeypatch.delenv("SM_RIVAL", raising=False)
+def test_tr2_is_still_the_default_and_byte_identical(monkeypatch, tr2_rival):
+    monkeypatch.setenv("SM_RIVAL", "tr2")
-    names2 = {n for n, _ in build.python_files()}
+    names2 = {n for n, _ in build.python_files("tr2")}
-    assert build.build(tmp_path / "dist")["weights_sha256"] == TR2_SHA
+    assert build.build(tmp_path / "dist", rival="tr2")["weights_sha256"] == TR2_SHA
### tests/test_eval_int_i_parity.py
+pytestmark = pytest.mark.usefixtures("tr2_rival")      # TR3-DEFAULT (#306): these pin TR-2
+
### tests/test_t22_tr2_parity.py
+pytestmark = pytest.mark.usefixtures("tr2_rival")      # TR3-DEFAULT (#306): these pin TR-2
+
### tests/test_qa_int_i_probes.py
-pytestmark = pytest.mark.skipif(not policy.RIVAL_WEIGHTS.is_file(), reason="TR-2 file absent")
+pytestmark = [pytest.mark.skipif(not policy.RIVAL_WEIGHTS.is_file(), reason="TR-2 file absent"),
+              pytest.mark.usefixtures("tr2_rival")]      # TR3-DEFAULT (#306)
### tests/test_TR3_ACT_vocab.py
-def test_tr2_vocabulary_and_locked_weights_still_load():
+def test_tr2_vocabulary_and_locked_weights_still_load(tr2_rival):
-def test_loader_matches_vocabulary_and_refuses_the_other_one(tmp_path):
+def test_loader_matches_vocabulary_and_refuses_the_other_one(tmp_path, tr2_rival):
### tests/test_pt6b_spike_aware.py
-def test_tr2_still_runs_the_stock_executor_and_view():
+def test_tr2_still_runs_the_stock_executor_and_view(tr2_rival):
### tests/test_t22fix1_modes.py
-def test_the_network_is_loaded_and_hash_checked_once_per_process(monkeypatch):
+def test_the_network_is_loaded_and_hash_checked_once_per_process(tr2_rival, monkeypatch):
```
Option B for Saad (smaller diff, broader effect): one `autouse=True` fixture in `tests/conftest.py` that runs
`tr2_rival` for every test except `tests/test_tr3_default.py`, so the legacy suite keeps testing TR-2 and only the
new file tests the default. It also removes the order dependence, but it hides from the legacy files which tests are
about a configurable default. I recommend the explicit edits above.

## Known limitations
- The full suite is red until Saad approves the edits above. The scratch copy shows they bring the pinning files to green, but I have not run the whole suite with them applied inside a git checkout.
- The pygame seat has no time limit, so only error injection applies there.
- `install()` is process-global by design (the frozen files cannot change); long-lived processes that call it twice with different `SM_RIVAL` get the latest choice.

## Unresolved findings
The 58 failures and 3 hangs above, pending Saad's approval of the test edits.

## Requested next action
Commit to review: f6f2165fbe309839c44966b82dcd7486a21a9632 on task/TR3-DEFAULT (report commit follows it)
What changed: TR-3 is the default AI rival for `play.py`, the online server and the hosted build; TR-2 and the baseline stay selectable; a bad selector or TR-3 hash fails clearly; the labelled WAIT fallback is unchanged and tested for TR-3 at the three seats.
How to check it: `uv run --extra online --extra train --extra play pytest -q tests/test_tr3_default.py`; then `python tools/web/build.py --out /tmp/x` and read `weights_sha256` in `manifest.json` (TR-3), and with `--rival tr2` (TR-2). Local: `uv run python play.py --mode ai` loads TR-3, `SM_RIVAL=tr2 uv run python play.py --mode ai` loads TR-2.
What I am unsure about: whether Saad wants explicit per-test edits or Option B; whether `import web` should install the default when no marker exists (today it does, which is what moves the pin at import time in tests); the TR-3 mismatch exception type changed from `SystemExit` to `WeightsError` in the build (no existing test relied on it).
Touches the knowledge boundary or AI seat: yes (Gate 2 applies: the default AI rival and its fallback path change; no observation, action or mask change).

Orchestrator: Saad to approve or reject the class (a)/(b) edits (#308). Then QA reads this report, then the Evaluation Specialist (Gate 2).

## Student decision required
Approve the test edits listed above (or Option B). Nothing else.


## Update after #314 (appended; the text above is the 1c28441 report)
Commit c2a55fe9b2f3a3a0e2ced266f3d59e8cdc402d3a applies exactly the approved edits: the two `tests/conftest.py` fixtures
(`rival_pins`, `tr2_rival`) and the class (a)/(b) edits listed above, in the 14 files listed, nothing else.

Full suite, clean committed tree, the 3 previously hanging tests included, nothing deselected:
```
uv run --extra online --extra train --extra play pytest -q -p no:cacheprovider -rf
4651 passed, 72 skipped, 49 xfailed, 11 warnings in 1122.91s (0:18:42)
```
(An earlier run with the edits uncommitted showed 3 failures in `test_eval_suite.py` and `test_qa_T08_probes.py`: the ledger tests refuse a dirty
tree. They pass on the committed tree, as the line above shows.)

### #311 item 3: a TR-3 inference error as a labelled fallback in all three entry points: NOT done, needs a design choice
Today: `PolicyMacroTR3.choose` (`agents/rl/tr3.py`) catches the error, counts `errors`, and returns WAIT. Pygame (`ModeRival`) and the
server then log it as `"source": "fallback", "reason": "policy_error"` (tested). The versus runner only labels exceptions out of
`decide`, timeouts, malformed or illegal answers, so there the error looks like a normal controller answer; only
`controller.policy_errors()` counts it. I did not change anything, because every way to make the runner label it changes behaviour:
- Option A: re-raise in `PolicyMacroTR3.choose`. Labels everywhere. But `agents/rl/tr3.py` is a frozen, hashed file (PROTOCOL_MANIFEST) and the ML Agent's, the evaluated TR-3 would change, and pygame/server would drop from "WAIT submitted" to "no input". Not recommended.
- Option B: in `sm_playtest._tr3_rival` (not frozen) wrap the controller: after `decide`, if `pm.errors` went up, raise. The runner then records `source: fallback, fallback_reason: error, input: WAIT` (the runner's own fallback input is WAIT). Pygame and server would then submit no input instead of WAIT for that decision and write two log entries for it (`controller_failed_no_input` and `policy_error`) unless `ModeRival` is also adjusted (it lives in `agents/modes.py`, frozen). Only the shipped entry points use this controller, so the frozen evaluations are untouched.
- Option C: keep as is and have the runner-side evidence read `policy_errors()` (counted, WAIT submitted, but not a `source: fallback` trace record). No behaviour change; does not meet the #311 wording.
Recommendation: B, if Saad accepts "no input" instead of WAIT on that one decision in pygame and the server and the double log line. Say which option and I will implement it with the label asserted in all three forced-failure tests.

## Update after #315 (option B implemented)
Failing tests first: the three forced-failure tests were changed to assert the labels and failed against the old code
(`3 failed`), then passed with the change (`tests/test_tr3_default.py`: `14 passed`).

Change: `sm_playtest._tr3_rival` wraps the TR-3 controller's `decide` (`_surface_policy_errors`): after the policy counts
an inference error it raises `PolicyInferenceError`. `agents/rl/tr3.py` and every other frozen or hashed file are untouched.
Effect per entry point, each asserted and each followed by a match that runs to a normal outcome:
- Versus runner: the error is a runner record `"source": "fallback"`, `"fallback_reason": "error"`, `"input": "WAIT"`, counted in `seats.B.errors` (equal to `policy_errors()`); later decisions are `"source": "controller"` again; the run ends normally.
- Pygame seat and online server seat (`ModeRival`): the seat submits NO input for that one decision (instead of WAIT), and that decision is logged twice, both `"source": "fallback"`: `controller_failed_no_input` and `policy_error`. So 6 injected errors give 12 log entries (asserted). The server writes the same two reasons into `trace()["fallbacks"]`, which no client receives.
Side effects to know (Saad accepted them in #315): the one-decision no-input instead of WAIT, and the double log line; the controller's macro state for that decision is not advanced. Timeouts are unchanged.

### Consequence of #315 that needs one more existing-test edit (not made: Saad approves existing-test edits)
`tests/test_t22_server.py::test_a_policy_error_in_an_online_ai_room_is_logged_as_a_fallback_not_sent` asserts the room's fallback
reasons are exactly `{"policy_error"}`. With option B the same decision also logs `controller_failed_no_input` (the documented double log).
Proposed edit, one line (verified in the scratch copy, `12 passed` for that file):
```
-    assert fb and {f["reason"] for f in fb} == {"policy_error"}
+    assert fb and {f["reason"] for f in fb} == {"policy_error", "controller_failed_no_input"}
```
Until it is approved, the full suite shows exactly that one failure and nothing else (line in the final message).
Also: I removed a timing-dependent assertion from my own runner test (after a stalled call the seat is "busy" for a real-time
interval, so "later decisions recover" is not deterministic); the recovery assertion stays for the error path, which is.

## Update after #316
Edit made, exactly as approved: `tests/test_t22_server.py::test_a_policy_error_in_an_online_ai_room_is_logged_as_a_fallback_not_sent`
now asserts `{f["reason"] for f in fb} == {"policy_error", "controller_failed_no_input"}`. No other test edit in this step.

### (a) Two reasons, one failed decision: one fallback executed, two diagnostic log lines
Probe (`/private/tmp/claude-501/s/341045733625/scratchpad/probe.py`: one injected TR-3 inference error, default install, seed 0/4):
```
ModeRival: policy_errors 1 | fallbacks counter 1 | fallback_log entries 2
 log: [(49, 'controller_failed_no_input'), (49, 'policy_error')]
 decisions with no input (None) at the failing call: [48]
Runner: seats.B fallbacks 1 errors 1 | trace fallback records 1
Server: trace fallbacks ['controller_failed_no_input', 'policy_error'] | bridge label counter (rival.inner.fallbacks) 1
```
Both lines carry the same `call` (49): they are two views of one decision. The fallback itself is executed once: `agents/modes.py:221-225`
(`except Exception: self.fallbacks += 1; return None`) returns "no input" a single time and the tick is skipped once (the probe shows exactly one `None`
at the failing call). The second line comes from `agents/modes.py:236-241`, which compares the controller's own `policy_errors` counter (`agents/modes.py:197-200`,
set in `agents/rl/tr3.py` `PolicyMacroTR3.choose`, `self.errors += 1`) with its last seen value and appends a `policy_error` entry. The server does the same from
`server/match.py:351-371` (it reads `rival.slow`, `inner.fallbacks`, `inner.policy_errors` as three separate counters and logs each increase).

### (b) Counters that count one failure as two
Per-counter, each counts it once (`fallbacks` 1, `policy_errors` 1, runner `seats.B.fallbacks` 1 / `errors` 1). Anything that counts LOG ENTRIES counts two:
- `play.py:413-414` prints `len(rival.fallback_log)` as "N fallback(s) to no input": 2 for one failure (pygame exit message).
- `server/__main__.py:67-68` prints `len(trace['fallbacks'])` per duel: 2 for one failure (server log line).
- `trace()["fallbacks"]` in `server/match.py:442` (the per-duel server trace) holds 2 entries per failure.
Not double counted: `web/bridge.py:202` label uses `self.fallbacks` only (1); `pop/versus_runner.py:351-354` summaries (1); every `evaluation/*` and `tools/eval` figure sums `res["seats"][s]["fallbacks"]` (runner counter, 1) and uses controllers built by the evaluation harnesses, not `sm_playtest._tr3_rival`, so frozen evaluations are unaffected. Reported, not fixed (no brief).

### TR-2 still selectable and historical tests unchanged
`SM_RIVAL=tr2` -> `install()` returns `tr2`, `verify_shipped()` starts `254690a8`, controller `ppo-254690a8`; `build.py --rival tr2` manifest `weights_sha256` starts `254690a8`
(output of the two commands above; also `tests/test_tr3_default.py::test_tr2_stays_selectable_and_byte_identical`, `::test_tr2_can_be_selected_after_the_default_was_installed`, `::test_the_tr2_web_build_stays_selectable`, `::test_each_archive_runs_its_own_rival_alone[tr2]`).
The TR-2 identity and parity tests (`test_int_i_pin`, `test_eval_int_i_parity`, `test_qa_int_i_probes`, `test_t22_tr2_parity`, `test_TR3_ACT_vocab`, `test_pt6b_spike_aware`) carry only the approved fixture argument or `pytestmark` (#314); their assertions are unchanged and they pass in the full run below.

### Full suite, fresh worktree, clean committed tree
Fresh detached worktree at b2df93fb8c4d7495e39bcd88b9f15c6f5db83706 (`git status` empty, new `.venv`):
```
uv run --extra online --extra train --extra play pytest -q -p no:cacheprovider -rf
4651 passed, 72 skipped, 49 xfailed, 11 warnings in 1121.00s (0:18:41)
```
This commit and the one after it differ from b2df93f only in this report.
