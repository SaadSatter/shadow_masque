---
handoff_id: HO-G4-RC-tech-lead
task_id: G4-RC
date: 2026-12-12 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/G4-RC.md@e66e03f (decisions #318, #319, #320); #321 (main 21a6e30) and #323 (main b5895d0) folded in by the coordinator
source_branch: release/G4-RC
source_commit: see "Identity" (the commit that holds the work; this report's own commit follows it)
reviewed_commit: n/a
verdict: n/a
scope: integrate the G4 release candidate, resolve docs, run the six verification items
next_action: QA reviews the final RC; orchestrator decides the remaining open items
student_decision_required: no (the existing-test edit was approved in #323)
---

# G4-RC: tech-lead report

Status: done, with the notes below. After decision #323 the integrated release candidate `release/G4-RC` has a green full suite on its final code commit, both Evaluation A runs, the in-tree TR-3 evaluation report, and the browser smoke re-run. Nothing was merged, deployed, tagged or pushed to the official repository. No paid call, training or H7.

**Update after #323 (read this first).** (1) `tests/test_TR3_WIRE.py` `_git_archive` now pipes `git archive` into `tar` with two `subprocess.Popen` calls and no shell; same skip, same assertions; the CF-c1 guard is untouched. (2) `tools/eval/run_default_rival_suite.py` runs the Evaluation A plan with the default rival (TR-3 via `install()`) in the M seat through the harness's `policy_factory` hook (`evaluation.controllers.make_shipped_policy` patched for the call and restored); `tests/test_eval_default_rival_driver.py` was written first and failed (4 failed, module missing) before the driver existed, then 4 passed. No default, frozen result or threshold changed; the driver refuses `--split heldout`. (3) No web code change; docs say the console logs raw entries and release evidence uses `failed_decisions`. (4) `gate/TR3-EVAL` f511ea5 is merged unchanged (15 files, byte-compared with the source commit), including the REJECT record; README, GDD, RL_POLICY, CONFIGURATION, PROJECT_PLAN and `agent-config.json` now point to the in-tree paths. (5) The recording-script command-cell edits stay as they are, for Saad to decide; Playwright 1.63 outside the repository was used for the browser smoke instead of the pinned 1.49.1.

## Identity (decision #321 item 3; every check below states its SHA)
- Branch `release/G4-RC`, created from `experiment/scroll` 967f9d9.
- **Final code commit `374d9111915f3552ceabe3966071fffc235840b7`**: the full suite, both Evaluation A runs and replays, the browser smoke and the web and `tr2` builds ran on a clean worktree of exactly this commit. Commits after it (this report, evidence text, `RELEASE_ALIGNMENT.md` identity record) are documents only; `git diff --name-only 374d911 HEAD` is checked below.
- Earlier SHAs, kept for the history: 41c6839 and 51635df (first verification pass, same builds and hashes). The first pass's red suite line is superseded.
- TR-3 weights: `rival_weights/tr3-run-1.json`, SHA-256 `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab`.
- TR-2 weights: `agents/rl/weights/ppo-scroll-run-3.json`, SHA-256 `254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab`.
- Legacy `ppo-run-1` (80e4a110..., encoder-invalid on this line) is what Evaluation A "as specified" loads.

## TR-3 status (kept visible, unchanged)
TR-3 **did not pass** its frozen evaluation: verdict REJECT (`gate/TR3-EVAL` f511ea5), C1 146/256 wins against a threshold of 148 and C5 186 time-up draws against a cap of 71. It ships by Saad's documented exception (#300, #302). No threshold or historical result was changed. 7 of the 9 numbered criteria C1 to C9 met (C9 has a greedy and a sampled threshold, so `judge.json` lists ten booleans). The evaluation report and results are now in the tree, unchanged from `gate/TR3-EVAL` f511ea5: `docs/final/orchestration/reports/TR3-EVAL.md` and `evaluation/results/TR3-EVAL/` (verdict REJECT, C1 146 against 148, C5 186 against 71).

## Integration (brief order; every merge `--no-ff`)
1. `0de32d6` TR3-DEFAULT, `fe6d197` TR3-DEFAULT QA, `7914c82` TR3-DEFAULT eval: clean.
2. `740d365` FB-COUNT-c1, `938f5c7` QA, `7fe0c05` eval: clean. Then, per #320, the two F1 tests `test_f1_log_entry_count_equals_failure_count_in_the_seat_rival` and `test_f1_server_trace_fallbacks_one_per_failure` were deleted from `tests/test_qa_TR3_DEFAULT_probes.py` (a comment records why).
3. N1 rename in `tests/test_p02_tr3_build.py`: `test_tr2_is_still_the_default_and_byte_identical` is now `test_tr2_selected_by_sm_rival_is_byte_identical`. Name only; the body is unchanged.
4. `70ed1e2` cloudflare-default, `0d6ef45` CF-c1, `cd8f3c6` CF-c1 QA: clean. (These pull in the main-line history up to 70ed1e2: `.claude/agents/**`, `CLAUDE.md`, orchestration records, three new tests. No engine file.)
5. `32aaec0` (G4-docs `f9fc812` + G4-KIT-c1): one conflict, `README.md` launch block. Resolved by keeping the Cloudflare server line and adding the G4 launch lines (SM_RIVAL=tr2, replay, test suite). Then `500e9d0` G4-DRAFTS-c1: clean. The drafts under `docs/final/orchestration/drafts/` are untouched.

### Deleted F1 tests mapped to replacements (decision #321 item 2)
`tests/test_qa_FB_COUNT_c1.py` and `tests/test_fb_count.py` contain no `xfail`, `skip` or `importorskip` (grep, no hits). Run with `-v -rsx` together with `tests/test_qa_TR3_DEFAULT_probes.py`: `21 passed in 1.66s`, 0 skipped, 0 xfailed.

| Deleted test | Scenario | Replacement (must-pass) | Same scenario? | Assertion change |
| --- | --- | --- | --- | --- |
| `test_f1_log_entry_count_equals_failure_count_in_the_seat_rival` (strict xfail) | seat rival, one injected TR-3 inference error, 120 ticks | `test_f1_seat_rival_unique_failed_decisions_is_one` (same `_seat_run`) and `test_f1_unmarked_original_assertion_on_log_entries_still_fails` | yes | `len(log)==policy_errors==1` becomes `count_failed_decisions(log)==policy_errors==fallbacks==1`; the second test pins that the log has 2 entries |
| `test_f1_server_trace_fallbacks_one_per_failure` (strict xfail) | `make_match("ai", seed=4)`, join, 60 ticks, one error | `test_f1_server_trace_failed_decisions_is_one_and_log_keeps_both` | yes (same seed, same ticks) | `len(trace["fallbacks"])==1` becomes `trace["failed_decisions"]==1`, `len(fallbacks)==2`, reasons `{controller_failed_no_input, policy_error}` |
| (kept) `test_f1_bridge_label_counts_once` | bridge counter | unchanged | | |

Coverage is not reduced: both scenarios now run as must-pass instead of strict xfail, and the 2-entry fact is asserted. Extra coverage: the server summary line and pygame exit message sources, multi-seat and multi-match non-merging, and the import boundary.

## Doc resolution
- Every dependency marker (TR3-DEFAULT, cloudflare-default) is gone from README, `agent-config.json`, `docs/final/*.md` and `docs/final/playtest/*.md`. Check: `git grep -n '\[depends on \(TR3-DEFAULT\|cloudflare-default\)' -- README.md docs/final agent-config.json ':!docs/final/orchestration'` prints nothing (0 lines). Statements now cite `sm_playtest.py:31`, `play.py:611-612`, `server/__main__.py:164-166`, `web/__init__.py:8`, `tools/web/build.py:141,191`, `server/__main__.py:96-110,139-141,159-161`.
- Trace schema (#321 item 1, Gate 2 N1): `trace["fallbacks"]` is the raw diagnostic event list (about 2 entries per failed TR-3 decision) and `failed_decisions` is the authoritative count. In CONFIGURATION (new rows after "Online server"), ONLINE_PLAY, VERIFICATION_PROTOCOL_G4 (release evidence cites `failed_decisions`), and the taxonomy paragraph in the five docs. The taxonomy block is still byte-identical across README, GDD, CONFIGURATION, RL_POLICY and GAME_MODES (scripted check: 1 distinct block).
- G4-DOCS notes: F1 dangling links: the two reports that exist only on audit branches (`G4-AUDIT-2-auditor.md` on `audit/G4-AUDIT-2` 9a3bbaf, `AUDIT-G23-final-requirements-auditor.md` on `audit/G23-final` 564ab3c) are now named with the branch and commit instead of linked; link check over README and `docs/final` (outside orchestration): 0 dangling in 38 files. F3 "6 passed": no doc states it (it is only in the historical G4-DOCS report); the documented command gives 5 (QA ran it) and is unchanged. F4: `ONLINE_PLAY.md` no longer says "same Wi-Fi" for the default (the tunnel is the default, Wi-Fi applies to `--lan`). F5: "7 of 9" now reads "7 of the 9 numbered criteria C1 to C9" with the ten-boolean note.
- README deliverables table: "after merge" markers removed for files now on the branch; the TR-3 evaluation report/results are marked as on `gate/TR3-EVAL` f511ea5.
- RELEASE_ALIGNMENT: marker sweep row marked done; identity-check block fixed (it printed the TR-2 hash, see item 6); new "G4-RC identity record" section.

## Verification (SHA 374d911 unless stated)

### 1. Full suite, clean worktree, SHA 374d9111915f3552ceabe3966071fffc235840b7, `--extra online --extra train --extra play`
```
uv run --frozen --extra online --extra train --extra play pytest -q -p no:cacheprovider -rf
4718 passed, 72 skipped, 49 xfailed, 13 warnings in 1016.30s (0:16:56)
```
0 failed. (Earlier pass on 41c6839: `1 failed, 4713 passed, 72 skipped, 49 xfailed` with the `shell=True` conflict; fixed in #323 item 1. Targeted check before the full run: `tests/test_qa_CFc1_probes.py tests/test_TR3_WIRE.py` gave `38 passed`.) File: `evidence/G4-RC/suite_result_374d911.txt`.

### 2. Evaluation A (#312), SHA 374d911, local, $0, no provider call, clean tree
**Both runs are regression and integrity evidence, not independent evidence of TR-3's strength** (#321 item 4, #323). They run the tuning scenarios TR-3 was selected on (#300).

Disclosure block (G4-LIVE-NEED 5849247, recommendation 2): the shipped in-game agent is a local PPO policy (#3). "Live" evaluation here means a fresh local run of the shipped build. Provider, tokens and cost are N/A. The legacy LLM path was last exercised 2026-10-26 and is not claimed current. Evaluation A is a regression and integrity check on development scenarios. There is no unseen-start result (H7 is held, option C). TR-3 failed C1 (146/256 against 148) and C5 (186 against 71) of its frozen criteria and ships by exception (#300, #302).

| Run | Command | M seat | Rows | Aborted | Fallbacks / policy errors | Terminations | Scenario `success` | Replays |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| As specified (**exercises the legacy ppo-run-1, 80e4a110, NOT TR-3**; prints the encoder-invalid warning) | `tools/eval/run_versus_suite.py --split tuning --configs MvS,SvM --trials 3 --seed-key-file <outside repo>` | `ppo-80e4a110` x72 | 72 | 0 | 0 / 0 | 20 won:A, 20 won:B, 32 draw:time_up | 20 of 72 | 72, 0 mismatches |
| Default rival (TR-3 via `install()`, the policy_factory hook) | `tools/eval/run_default_rival_suite.py` with the same arguments and seed key | `ppo-tr3-7723bcee` x72 | 72 | 0 | 0 / 0 | 21 won:A, 21 won:B, 30 draw:time_up | 3 of 72 | 72, 0 mismatches |

The plan has 72 rows (each start applies to one configuration), not the 138 of the planning arithmetic. The `success` flags are the development scenarios' task metrics, not the TR-3 criteria; I draw no strength conclusion from them. Results are identical to the first pass on 41c6839. Files: `evidence/G4-RC/evalA/`.

### 3. Browser smoke, SHA 374d911 (re-run on builds from this commit), served locally (`http.server`, no deployment)
Headless Chromium via `playwright-core` **1.63 from outside the repository (the pinned 1.49.1 is not installed here)**; Pyodide and Phaser from the pinned CDN. `evidence/G4-RC/browser/`.
- Default build `140aa513` (TR-3): chooser lists AI Model (trained), Baseline (scripted), Human vs Human; `?play=ai` loads `ppo-tr3-7723bcee`; full game ended "You lose vs AI Model (trained) (won:B)" after 667 frames; `?play=baseline` ended "You win vs Baseline (scripted)" after 101 frames; no console or page errors; 6 checks passed.
- `--rival tr2` build `9e5bdf8b`: `?play=ai` loads `ppo-254690a8`; full game ended in a loss after 333 frames; baseline ended in a win after 98 frames; no console errors; 6 checks passed.
- Which rival the page plays is a build property; the baseline is selectable in either build. The human played by random keys, so outcomes say nothing about strength. Screenshots are outside git in `../shadow_masque_evidence_images/G4-RC/final/`, indexed in `evidence-artifacts.tsv` (the end screenshots show the help panel scrolled by the Space key; the endings are proven by the recorded outcome text).

### 4. One forced TR-3 failure (SHA 41c6839; the game code is byte-identical at 374d911, the differences are tests, one new tool and docs)
| Front end | Result |
| --- | --- |
| pygame exit message | `AI seat B: 1 fallback(s) to no input (source: fallback)` |
| seat rival | 2 log entries (`controller_failed_no_input`, `policy_error`), all `"source": "fallback"`; `count_failed_decisions` 1; counter 1; policy picked 11 macros after the fault |
| versus runner | `seats[B].fallbacks` 1; one record `source: fallback`, `fallback_reason: error`, `input: WAIT`; 99 later controller decisions |
| real `python -m server --lan` | server log `Room DWDU, AI seat B: 1 fallback(s) this duel (source: fallback), see the trace`; trace `failed_decisions` 1, `len(fallbacks)` 2; duel ended `draw:time_up` at 3,600 frames; no client state message contained "fallback" |
| browser (default build, SHA 374d911) | visible label stays `AI Model (trained)` (honest names, #88, no count). Console: 2 raw `AI seat fallback (source: fallback)` warnings, 1 unique decision (seat B, one call). Documented (CONFIGURATION, ONLINE_PLAY): the console logs raw diagnostic entries; release evidence cites `failed_decisions`. No code change (#323 item 3) |

`evidence/G4-RC/forced_failure/`.

### 5. Process-wide rival selection (Gate 2 N3), SHA 41c6839
`install()` pins the rival per process on purpose (`sm_playtest.py:92-112`). The online server calls it once at start (`server/__main__.py:164-166`); every `ai` room and each new duel builds its AI seat from that pin (`server/match.py:77-79`), so one rival for all rooms: TR-3, or TR-2 only if the server process started with `SM_RIVAL=tr2`. A room creator picks a mode, not a rival. Observed: three simultaneous `ai` rooms all built `ppo-tr3-7723bcee`; changing `SM_RIVAL` after start changed nothing. Documented in `ONLINE_PLAY.md`, CONFIGURATION and `GAME_MODES.md`; not redesigned. `evidence/G4-RC/process_wide_rival.txt`.

### 6. Release identity, SHA 374d911
- Web build twice (`uv run --frozen python` and `python3`, as `pages.yml` runs `python3 tools/web/build.py`): identical. Build `140aa513`, `weights_sha256` `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab`, **`game.zip` SHA-256 `c5e1631847139efb1be53c1410120dede76adc9368cc2a993ae29fd78538ba67` (both builds)**, `manifest.json` `8b66ca0867be8b6300bd0637654b4a0c9948e235526680ae127a202405265fe7`. Same on 41c6839 and 51635df.
- `--rival tr2` build, twice: `9e5bdf8b`, `254690a8...6ebab`, `game.zip` `5d62aed9f712a6c4be75df0444bbe2180b04fb299d4fa231894b280d631edd2a`, manifest `30025cde79a9e8bd49ed244fe2a1c2427177c3adf0a69269838fd448b2dc66f1`.
- Source archive `git archive 374d911 | gzip -n`, twice: both `46ecaeff892562c605c2e8284f32f3ca1f10cf072726d542f0c06dcefea186c3` (the tree of 374d911; later document commits change it; the release asset is rebuilt on the Gold commit `D`).
- Checked against `.github/workflows/pages.yml` (builds `python3 tools/web/build.py` on push to `main`, Python 3.12: default build is TR-3, consistent), `docs/final/RELEASE_ALIGNMENT.md` (identity record updated to 374d911), README and the local run lines.

#### Mismatches found
1. The identity-check command printed the TR-2 hash because it skipped `install()`; fixed in the doc.
2. A committed file cannot name its own commit; identity docs name build, `game.zip` and weights hashes, and the commit is in this report and the release note.
3. `pages.yml` deploys on every push to `main`, so the merge is also the production deploy (already stated in RELEASE_ALIGNMENT step 6). Nothing was deployed.
4. `G4_RECORDING_SCRIPT.md` still names `gate/TR3-EVAL` as "on the release branch only after it is merged" in a draft line; I left the draft alone (item 6 of #323 is Saad's). The same file's command-cell edits stand for Saad to decide.

## Findings carried from the first pass, now resolved or decided
- Red test `test_no_test_shells_out_to_the_server_or_cloudflared_by_string`: resolved (#323 item 1).
- Evaluation A's M seat was the legacy ppo-run-1: both runs reported, as-specified labelled as legacy (#323 item 2).
- TR-3 evaluation report not in the tree: merged unchanged (#323 item 4).

## Open items (remaining)
1. The page shows no fallback count under honest labels (#88) and its console logs raw entries (decided in #323: no code change; documented).
2. `G4_RECORDING_SCRIPT.md` command-cell edits and its stale `gate/TR3-EVAL` sentence: for Saad (#323 item 5).
3. Playwright 1.63 outside the repository was used instead of the pinned 1.49.1 (#323 item 5 asks me to note it).
4. Forced-failure and process-wide checks were run on 41c6839; the game code is unchanged at 374d911 (changes since are tests, one new tool and docs). The full suite on 374d911 covers the same tests.
5. The planning arithmetic (138 rows, "web label is 1") should be corrected by the orchestrator: 72 rows; the page's console has 2 raw entries for 1 decision.

## Paths
Beyond the merges: `README.md`, `agent-config.json`, `docs/final/{GDD,CONFIGURATION,GAME_MODES,RL_POLICY,PROJECT_PLAN,TRACKER,RELEASE_ALIGNMENT,ONLINE_PLAY}.md`, `docs/final/G4_RECORDING_SCRIPT.md` (command cells), `docs/final/playtest/VERIFICATION_PROTOCOL_G4.md`, `tests/test_qa_TR3_DEFAULT_probes.py` (two tests deleted, #320), `tests/test_p02_tr3_build.py` (rename), `tests/test_TR3_WIRE.py` (no-shell pipe, #323), new `tools/eval/run_default_rival_suite.py` and `tests/test_eval_default_rival_driver.py` (#323), `docs/final/orchestration/evidence/G4-RC/**`, `docs/final/orchestration/evidence-artifacts.tsv`, this report. No `pop/`, `agents/`, `evaluation/` or weights change.

## Tests run
```
uv run --frozen --extra online --extra train --extra play pytest -q -p no:cacheprovider -rf     (374d911, clean worktree)
4718 passed, 72 skipped, 49 xfailed, 13 warnings in 1016.30s (0:16:56)
```

## Requested next action
Commit to review: the head of `release/G4-RC` (documents only after 374d9111915f3552ceabe3966071fffc235840b7, the final code commit that was verified)
What changed: integration of five branch groups, doc resolution against the integrated code, evidence for the six verification items; no behaviour change.
How to check it: `git log --first-parent release/G4-RC`; the commands in each verification item; `evidence/G4-RC/`.
What I am unsure about: the remaining open items above.
Touches the knowledge boundary or AI seat: no (no code change beyond what the integrated branches already carried; their Gate 2 results stand). Gate 2 does not apply to this task's own changes.

## Addendum: decision #325, integration of release/G4-drafts-r3 (after the verified code commit)
- Merged `release/G4-drafts-r3` 43ca738 `--no-ff`, unchanged. One conflict, `.github/workflows/ci.yml` (install step): kept this branch's `--extra play` install and added the drafts-r3 step `python3 tools/check_staged_images.py --tracked`; YAML parses; no behaviour change. No signed section was edited. The `.claude/agents/qa.md` and `docs/final/orchestration/agents/qa.md` files merged without conflict and are byte-identical to 43ca738.
- `python3 tools/check_staged_images.py --tracked` exits 0 on the merged tree.
- No full suite (QA runs it). Targeted run on the merged tree (head below): `tests/test_staged_image_check.py tests/test_g4_drafts_r2_qa.py tests/test_qa_CFc1_probes.py tests/test_TR3_WIRE.py tests/test_eval_default_rival_driver.py tests/test_agent_registration.py tests/test_orchestration_config.py tests/test_instr1_identity_policy_qa.py tests/test_frontend.py` gave `150 passed, 2 skipped, 2 warnings in 19.85s`.
- `git diff --name-only 374d911 <head>` outside `docs/final/orchestration/evidence/`:
```
.claude/agents/qa.md
.github/workflows/ci.yml
docs/final/RELEASE_ALIGNMENT.md
docs/final/orchestration/EVIDENCE_STORAGE.md
docs/final/orchestration/agents/qa.md
docs/final/orchestration/drafts/G4-SAAD-REVIEW-PACKET.md
docs/final/orchestration/drafts/PRODUCTION_AGENTS.md
docs/final/orchestration/drafts/official/2026-12-1X-student-to-bi.md
docs/final/orchestration/drafts/official/2026-12-1X-student-to-bug-fix.md
docs/final/orchestration/drafts/official/VALIDATE-RENDER-OUTPUT.txt
docs/final/orchestration/drafts/official/external-agents.md
docs/final/orchestration/drafts/official/official-r2-from-939a445.patch
docs/final/orchestration/drafts/official/other-roles-bi-release-lines.md
docs/final/orchestration/evidence-artifacts.tsv
docs/final/orchestration/reports/G4-DRAFTS-r2-qa.md
docs/final/orchestration/reports/G4-DRAFTS-r2-tech-lead.md
docs/final/orchestration/reports/G4-DRAFTS-r3-tech-lead.md
docs/final/orchestration/reports/G4-RC-tech-lead.md
docs/final/playtest/P02-LAUNCH-RECORD.md
tests/test_g4_drafts_r2_qa.py
tests/test_staged_image_check.py
tools/check_staged_images.py
tools/hooks/pre-commit
```
Non-doc files that changed since the verified code commit 374d911: `.github/workflows/ci.yml`, `.claude/agents/qa.md`, `tools/check_staged_images.py`, `tools/hooks/pre-commit`, `tests/test_g4_drafts_r2_qa.py`, `tests/test_staged_image_check.py`. All come from drafts-r3 (the ci.yml merge resolution aside). No `pop/`, `agents/`, `server/`, `web/`, `evaluation/` or weights file changed, so the browser smoke and web archive hashes need no re-run. The suite result on 374d911 no longer covers the new files; QA's clean full suite will.
