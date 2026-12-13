---
handoff_id: HO-G4-RC-tech-lead
task_id: G4-RC
date: 2026-12-12 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/G4-RC.md@e66e03f (decisions #318, #319, #320); #321 (main 21a6e30) folded in by the coordinator
source_branch: release/G4-RC
source_commit: see "Identity" (the commit that holds the work; this report's own commit follows it)
reviewed_commit: n/a
verdict: n/a
scope: integrate the G4 release candidate, resolve docs, run the six verification items
next_action: QA reviews; orchestrator decides the open items below (the red test, Evaluation A's M seat, the browser fallback count)
student_decision_required: yes (existing-test edit, see Open items 1)
---

# G4-RC: tech-lead report

Status: partial. The branch is integrated and documented and the verification ran. **The full suite is not green: 1 failed** (a cross-branch test conflict that needs Saad's approval to fix). Evaluation A as specified does not exercise TR-3 (Open item 2). Nothing was merged, deployed, tagged or pushed to the official repository. No paid call, training or H7.

## Identity (decision #321 item 3)
- Branch `release/G4-RC`, created from `experiment/scroll` 967f9d9.
- **Verified commit: `41c68393e8b5d042347136e38f850da05c8d1148`** (full suite, Evaluation A, forced failures, browser smoke, first builds).
- **Final head with the evidence: `51635dfd6bb56f82d2fee447afc238d303227830`**, plus this report's commit. `git diff --name-only 41c6839 51635df` outside `docs/final/orchestration/evidence/` lists only `README.md`, `docs/final/RELEASE_ALIGNMENT.md` and `docs/final/orchestration/evidence-artifacts.tsv`. No code or test differs from the verified commit. The web build and `game.zip` were rebuilt twice on 51635df with the same values (item 6).
- TR-3 weights: `rival_weights/tr3-run-1.json`, SHA-256 `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab`.
- TR-2 weights: `agents/rl/weights/ppo-scroll-run-3.json`, SHA-256 `254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab`.
- Both match `sm_playtest.py:27-28,33-34`. The legacy `ppo-run-1` (80e4a110..., encoder-invalid on this line) appears in Open item 2.

## TR-3 status (kept visible, unchanged)
TR-3 **did not pass** its frozen evaluation: verdict REJECT (`gate/TR3-EVAL` f511ea5), C1 146/256 wins against a threshold of 148 and C5 186 time-up draws against a cap of 71. It ships by Saad's documented exception (#300, #302). No threshold or historical result was changed. 7 of the 9 numbered criteria C1 to C9 met (C9 has a greedy and a sampled threshold, so `judge.json` lists ten booleans). The evaluation report itself is on `gate/TR3-EVAL`, not on this branch (Open item 5).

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

## Verification (every item states the SHA it ran on)

### 1. Full suite, clean worktree, SHA 41c6839, `--extra online --extra train --extra play`
```
uv run --frozen --extra online --extra train --extra play pytest -q -p no:cacheprovider -rf
FAILED tests/test_qa_CFc1_probes.py::test_no_test_shells_out_to_the_server_or_cloudflared_by_string
1 failed, 4713 passed, 72 skipped, 49 xfailed, 11 warnings in 1560.47s (0:26:00)
```
The machine was loaded by other agents (wall time about 75 minutes). The single failure is deterministic (re-run alone: `1 failed, 5 passed`), see Open item 1. After the last doc edits I re-ran every test file that mentions README or docs on 51635df (792 tests): `2 failed, 790 passed, 24 skipped, 2 xfailed` was from the dirty tree before the commit (ledger tests refuse a dirty tree); on the committed tree `tests/test_qa_T08_probes.py` gave `14 passed, 1 xfailed`. I did not re-run the whole suite on 51635df; the diff to 41c6839 is docs and evidence text only.

### 2. Evaluation A (#312), SHA 41c6839, local, $0, no provider call
**Label: regression and integrity evidence, not independent evidence of TR-3's strength** (#321 item 4). It is a development set that TR-3 was selected on (#300).

Disclosure block (from G4-LIVE-NEED 5849247, recommendation 2): the shipped in-game agent is a local PPO policy (#3). "Live" evaluation here means a fresh local run of the shipped build. Provider, tokens and cost are N/A. The legacy LLM path was last exercised 2026-10-26 and is not claimed current. Evaluation A is a regression and integrity check on development scenarios. There is no unseen-start result (H7 is held, option C). TR-3 failed C1 and C5 of its frozen criteria and ships by exception (#300).

Command as specified: `tools/eval/run_versus_suite.py --split tuning --configs MvS,SvM --trials 3 --seed-key-file <outside repo>` (clean tree, `dirty: false`, seed key id 1eb175e4).
- Result: `wrote results.json: 72 rows, 0 aborted`. **Not 138**: each start applies to one configuration (MvS for A-starts, SvM for B-starts); 23 starts x 2 x 3 was the plan's arithmetic. 0 harness errors, 0 fallbacks, 0 policy errors. Terminations: 20 won:A, 20 won:B, 32 draw:time_up. Scenario `success` 20 of 72. Replay of all 72 rows: 0 mismatches.
- **The M seat in this run is `ppo-80e4a110` (the legacy ppo-run-1), not TR-3** (Open item 2). The run prints `UserWarning: weights 80e4a110 are not valid for this encoder`. So this result says nothing about the shipped rival.
- Supplementary run, not the approved command (same plan and seed key, M seat patched to the integrated default rival in a scratch driver outside the repository, `evidence/G4-RC/evalA/evalA_tr3_driver.py`): M seat `ppo-tr3-7723bcee` on all 72 rows, 72 rows, 0 aborted, 0 harness errors, 0 fallbacks, 0 policy errors, 21 won:A, 21 won:B, 30 draw:time_up, scenario `success` 3 of 72, replay of all 72 rows: 0 mismatches. These `success` flags are the scenario tasks of the development suite, not the TR-3 criteria, and I draw no strength conclusion from them. I ran it only because it is local, $0 and read-only; Saad or the orchestrator should say whether it counts as Evaluation A.
- Files: `docs/final/orchestration/evidence/G4-RC/evalA/` (both `results.json`, logs, `summary.txt`, `replay_summary.txt`).

### 3. Browser smoke, SHA 41c6839, served locally (`python3 -m http.server` on 127.0.0.1, no deployment)
Headless Chromium through `playwright-core` 1.63 (outside the repository; the pinned 1.49.1 is not installed here), Pyodide and Phaser from the pinned CDN. Script `evidence/G4-RC/browser/browser_smoke.cjs`, logs beside it.
- Default build (`build 140aa513`, weights TR-3): chooser lists the three modes (AI Model (trained), Baseline (scripted), Human vs Human); `?play=ai` loads `ppo-tr3-7723bcee`; full game to an ending: "You lose vs AI Model (trained) (won:B)" after 754 frames (48 s); `?play=baseline`: scripted baseline, ends "You win vs Baseline (scripted) (won:A)" after 103 frames; no console or page errors. 6 checks passed.
- `--rival tr2` build (`build 9e5bdf8b`, weights TR-2): `?play=ai` loads `ppo-254690a8` and TR-2's pin; full game ended "You lose vs AI Model (trained)" after 232 frames (361 s); baseline mode ends "You win" after 101 frames; no console errors. 6 checks passed.
- Which rival the page plays is a build property (TR-3 by default, `--rival tr2` for TR-2); it is not a choice inside a page. The baseline is selectable in either build.
- The human played by random key presses, so the outcomes say nothing about strength. Screenshots are in `../shadow_masque_evidence_images/G4-RC/` (not tracked, indexed in `evidence-artifacts.tsv`). The "end" screenshots show the page scrolled onto the help panel by the Space key; the ending is proven by the recorded outcome text, not by those pictures.

### 4. One forced TR-3 failure, SHA 41c6839 (one `RuntimeError` in the 3rd `EncoderTR3.features` call; the code under test is unchanged)
| Front end | Result |
| --- | --- |
| pygame exit message (`play.main --mode ai`) | `AI seat B: 1 fallback(s) to no input (source: fallback)` |
| seat rival (what pygame and the page use) | 2 log entries (`controller_failed_no_input`, `policy_error`), all `"source": "fallback"`; `count_failed_decisions` 1; `fallbacks` counter 1; policy picked 11 macros after the fault (recovers) |
| versus runner | `seats[B].fallbacks` 1; one record `source: fallback`, `fallback_reason: error`, `input: WAIT`; 99 later decisions `source: controller` |
| real `python -m server --lan` (injected, one AI room, 3,611 state messages, duel ended `draw:time_up` at 3,600 frames) | server log: `Room DWDU, AI seat B: 1 fallback(s) this duel (source: fallback), see the trace`; trace `failed_decisions` 1, `len(fallbacks)` 2 (both `"source": "fallback"`, seat B); AI inputs 599; no client state message contained "fallback" |
| browser (default build, Pyodide, one injected error) | visible label stays `AI Model (trained)` (honest names, #88, no count shown). Console warnings: **2 raw entries**, 1 unique decision (seat B, call 55) |

Mismatch with the brief's "fallback count is 1 in the web label": see Open item 3. Files: `evidence/G4-RC/forced_failure/`.

### 5. Process-wide rival selection (Gate 2 N3), SHA 41c6839
- `sm_playtest.install()` pins the rival per process on purpose (`sm_playtest.py:92-112`; the frozen protocol hashes `agents/`, so the choice is rebound at runtime). Confirmed.
- Actual online behaviour: the server calls `install()` once at start (`server/__main__.py:164-166`). Every `ai` room (default room, coded rooms, each new duel) builds its AI seat from that process-wide pin (`server/match.py:77-79`, `agents/modes.py` `make_controller`). So **one rival for all rooms**, TR-3 by default and TR-2 only if the server process started with `SM_RIVAL=tr2`. A room creator chooses a mode (`ai`, `baseline`, `human`), not TR-2 or TR-3. The server's `--rival` flag is a mode for the default room, not a policy choice. Observed: three simultaneous `ai` rooms all built `ppo-tr3-7723bcee`; setting `SM_RIVAL=tr2` after start changed nothing; only a second `install()` call in the same process (the server does not make one) moved later rooms, not existing ones (`evidence/G4-RC/process_wide_rival.txt`).
- Documented in `ONLINE_PLAY.md` ("Which trained rival the rooms use (process-wide)"), CONFIGURATION (new row) and `GAME_MODES.md`. Not redesigned.

### 6. Release identity, SHA 41c6839 and re-checked on 51635df
- Web build twice (`uv run --frozen python` and `python3`, as `pages.yml` runs `python3 tools/web/build.py`), identical directories and hashes. On 41c6839 and again on 51635df: build `140aa513`, `weights_sha256` `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab`, `game.zip` SHA-256 `c5e1631847139efb1be53c1410120dede76adc9368cc2a993ae29fd78538ba67`, `manifest.json` SHA-256 `8b66ca0867be8b6300bd0637654b4a0c9948e235526680ae127a202405265fe7`.
- `--rival tr2` build, twice on 41c6839: build `9e5bdf8b`, weights `254690a8...6ebab`, `game.zip` `5d62aed9f712a6c4be75df0444bbe2180b04fb299d4fa231894b280d631edd2a`, manifest `30025cde79a9e8bd49ed244fe2a1c2427177c3adf0a69269838fd448b2dc66f1`.
- Source archive (`git archive HEAD | gzip -n`, twice on 51635df): both `230f5ee48683a8143eeea9a0d4058f6a424a83fcebc41efc26ba662ecf6b258e`. (This hash is of the tree at 51635df; this report's commit changes it. The release asset is rebuilt on the Gold commit `D`.)
- Checked against: `.github/workflows/pages.yml` (builds `python3 tools/web/build.py` on push to `main`, Python 3.12: the default build is TR-3, consistent); `docs/final/RELEASE_ALIGNMENT.md`; README; local run instructions (`uv run --extra play python play.py` and `python -m server` give TR-3).

#### Mismatches found
1. **Identity-check command printed the wrong rival.** `RELEASE_ALIGNMENT.md` "Build-identity check" ended with `from agents import modes; modes.verify_shipped()` without `sm_playtest.install()`, which prints the TR-2 hash `254690a8...` (observed). Fixed in the doc (calls `install()` first). The same pitfall is stated in VERIFICATION_PROTOCOL_G4.
2. The Gold commit cannot be named in any committed file (a file cannot hold its own commit). The identity doc and README therefore name the build hash, `game.zip` and weights hashes, not the commit; the commit is in this report and the release note, as RELEASE_ALIGNMENT already says. Pages and the official `game/` still show the G2/G3 build until Saad merges and approves (his steps).
3. `pages.yml` deploys on every push to `main`, so the merge is also the production deploy (already stated in RELEASE_ALIGNMENT step 6). Nothing was deployed.
4. The TR-3 evaluation report and results (`gate/TR3-EVAL` f511ea5) are not on this branch though README, GDD and RL_POLICY cite them (marked as on that branch).
5. The two Saad-voice drafts `G4_DISCUSSION_POST.md` (and the review packet under `orchestration/drafts/`) were not edited. `G4_RECORDING_SCRIPT.md` is a draft too; I edited only the technical command cells and the dependency markers (`SM_RIVAL=tr3` dropped), not any "say" line. It has no fallback-count statement, so no `failed_decisions` edit was needed. Saad should confirm he accepts those two cell edits, or revert them.

## Open items (need a decision or approval; I did not choose)
1. **Suite is red: `tests/test_qa_CFc1_probes.py::test_no_test_shells_out_to_the_server_or_cloudflared_by_string` fails on the integrated tree.** The CF-c1 QA probe forbids `subprocess` with `shell=True` in any test; `tests/test_TR3_WIRE.py:84` (existing on scroll 967f9d9) has `subprocess.run(f"git archive {sha} | tar -x -C ...", shell=True, ...)`. Neither branch had the other. Smallest fixes: change `tests/test_TR3_WIRE.py:84` to a no-shell pipe (an existing-test edit, needs Saad's approval), or exempt that line in the probe. I changed neither.
2. **Evaluation A's `M` seat is the legacy ppo-run-1, not TR-3** (`evaluation/controllers.py:140-141` `make_shipped_policy` uses `SHIPPED_WEIGHTS`/`SHIPPED_SHA256`, 80e4a110, flagged encoder-invalid). The G4-LIVE-PLAN assumed TR-3 ("TR-3 as default weights, hash checked at load"); that is not what the harness does. Also 72 rows, not 138. Decision needed: adopt a TR-3 variant (a `policy_factory`, harness change, ML/Evaluation scope) and which run counts as Evaluation A. The supplementary run above is evidence for that decision, not a substitute.
3. **The browser page does not show a fallback count, and its console logs the raw entries.** With honest labels (#88) the visible label has no count; the console prints one warning per raw log entry (2 per failed decision, `web/main.js:90-107`). The unique count is derivable (seat+call), but the page does not state it. `WebRival.fallbacks` (the 1 in the FB-COUNT QA test) is the non-honest label path, not what the page shows. Documented in CONFIGURATION as a raw event list; no code changed. Decide whether this is acceptable.
4. The 138-row arithmetic and "web label" wording in the brief and the G4-LIVE-PLAN should be corrected by the orchestrator (items 2 and 3).
5. `gate/TR3-EVAL` is not integrated (brief does not list it). Say whether the RC should carry it.
6. TR3-DEFAULT, FB-COUNT-c1, CF-c1 and G4-docs QA branches' suite lines were taken from their reports, not re-run, apart from the full run above.
7. Playwright 1.63 outside the repository was used instead of the pinned 1.49.1.

## Paths
Changed beyond the merges: `README.md`, `agent-config.json`, `docs/final/{GDD,CONFIGURATION,GAME_MODES,RL_POLICY,PROJECT_PLAN,TRACKER,RELEASE_ALIGNMENT,ONLINE_PLAY}.md`, `docs/final/G4_RECORDING_SCRIPT.md` (command cells), `docs/final/playtest/VERIFICATION_PROTOCOL_G4.md`, `tests/test_qa_TR3_DEFAULT_probes.py` (two tests deleted, #320), `tests/test_p02_tr3_build.py` (rename), `docs/final/orchestration/evidence/G4-RC/**`, `docs/final/orchestration/evidence-artifacts.tsv`, this report. No `pop/`, `agents/`, `evaluation/` or weights change.

## Tests run
```
uv run --frozen --extra online --extra train --extra play pytest -q -p no:cacheprovider -rf     (41c6839, clean worktree)
1 failed, 4713 passed, 72 skipped, 49 xfailed, 11 warnings in 1560.47s (0:26:00)
uv run --frozen ... pytest -v -rsx tests/test_qa_FB_COUNT_c1.py tests/test_fb_count.py tests/test_qa_TR3_DEFAULT_probes.py     (HEAD at 51635df's code)
21 passed in 1.66s
```

## Requested next action
Commit to review: 51635dfd6bb56f82d2fee447afc238d303227830 on release/G4-RC (code and tests identical to 41c68393e8b5d042347136e38f850da05c8d1148)
What changed: integration of five branch groups, doc resolution against the integrated code, evidence for the six verification items; no behaviour change.
How to check it: `git log --first-parent release/G4-RC`; the commands in each verification item; `evidence/G4-RC/`.
What I am unsure about: Open items 1 to 5; whether the edits to the two draft-adjacent files are acceptable; the Evaluation A framing.
Touches the knowledge boundary or AI seat: no (no code change beyond what the integrated branches already carried; their Gate 2 results stand). Gate 2 does not apply to this task's own changes.
