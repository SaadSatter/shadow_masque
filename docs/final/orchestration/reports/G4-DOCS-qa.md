---
handoff_id: HO-G4-DOCS-qa
task_id: G4-DOCS
date: 2026-12-12 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/G4-DOCS-qa.md@bd17afe (main); docs/final/orchestration/reports/G4-DOCS-tech-lead.md@f9fc812 (release/G4-docs)
source_branch: gate/G4-DOCS-qa
source_commit: f9fc812b2326972dc47aa8912a1084c246319612 (no tests added; report only)
reviewed_commit: f9fc812b2326972dc47aa8912a1084c246319612
verdict: ACCEPT WITH NOTES
---

# G4-DOCS: qa report

Status: done. Gate 2 does not apply (documentation only).

## Work completed
Checked every locator and value in the taxonomy and CONFIGURATION corrections against the code at f3fe8e1 (the reviewed tree contains it), compared the taxonomy across five docs, ran the forced-failure command, checked TR-3/P02 wording, the dependency markers, RELEASE_ALIGNMENT approvals, build identity, and the full suite. Added no tests (nothing in scope needed one; docs tests already exist).

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Diff is docs/README/agent-config.json only | yes | `git diff --name-only f3fe8e1..f9fc812`: README.md, agent-config.json, 7 files in docs/final, and the tech-lead report. No code, test, workflow or asset. |
| 2 | Locators and values match code | yes | versus_runner.py:48 `FALLBACK_ACTION = "WAIT"`, :50 `DEFAULT_TIMEOUT_S = 5.0`, :70 `max_fallbacks`; server/rival.py:18 `DEFAULT_BUDGET_S = 0.04`; pop/runner.py:37 `20.0`, :38 `"WAIT"`; providers.py:97 timeout 15.0, :106 `max_retries=0`, :157-162 only anthropic and vertex, error text says an OpenAI adapter is not implemented; policy.py:41-42, :91; tr3.py:186; server/__main__.py:119-124; tr3 weights 446,687 B sha 7723bcee...7ab, TR-2 428,208 B sha 254690a8...6ebab (recomputed with shasum); MACRO_EVERY=4; GAME_VERSION 0.1.0; web/versions.json Pyodide 0.27.7, Phaser 3.88.2, Playwright 1.49.1; ci.yml timeout 45 and extras. |
| 2b | Taxonomy identical in all five docs | yes | scripted extraction README/GDD/CONFIGURATION/RL_POLICY/GAME_MODES: 1 occurrence each, 4,502 chars each, 1 distinct block. |
| 3 | Forced-failure command runs and passes | yes | `5 passed in 1.05s` (the four node ids expand to 5 tests; the tech-lead's "6 passed" included the extra real-clock test, which is not in the documented command; harmless). |
| 4 | TR-3 never called passing; C1 146/148, C5 186/71 match f511ea5; P02 quoted only | yes | `gate/TR3-EVAL` = f511ea5; `reports/TR3-EVAL.md` lines 80, 84: C1 146 vs >=148, C5 186 vs <=71, verdict REJECT, judge line C1 False C5 False; "7 of 9" consistent with C1..C9. grep for "TR-3 ... passed" hits only negations ("never described as passed"). P02 quotes ("No reproducible software defects were identified", "No new release-blocking defects identified during P02", "should not be generalized", "retain the current TR-3 behavior") exist verbatim in main's PLAYTEST-P02-2026-12-11.md; the paraphrased facts match its section 2; no interpretation added. |
| 5 | Dependency markers correct, none missing | yes | Every default-rival statement carries `[depends on TR3-DEFAULT]` (README:24,36,54,58; GDD:25,35,39; CONFIGURATION:17,51,55; GAME_MODES:11,17,21; RL_POLICY:11,18,22; RELEASE_ALIGNMENT:99; agent-config.json status_note and default_mode say "after TR3-DEFAULT / pending"). Cloudflare statements marked (README:35, GDD:26, CONFIGURATION:40, GAME_MODES:88, RELEASE_ALIGNMENT step 4). On the base: SM_RIVAL default "tr2" (sm_playtest.py:35), `build.py --rival` default tr2, so the markers are accurate. `task/cloudflare-default` 70ed1e2 is contained only by task/cloudflare-default, fix/CF-c1 and origin/task/cloudflare-default, not origin/main, so "not merged" is correct. |
| 6 | RELEASE_ALIGNMENT marks merge/push/tag/deploy as Saad's approval; identity commands run | yes | Steps 2, 4, 5, 6 (deploy), 9 (tag, publish), 11 (official push, tag), 13 (declare Gold) carry APPROVAL; 10 is scratch only. Ran the build twice into scratch dirs: identical `build 7352927a`, identical game.zip hash, weights_sha256 = TR-2 254690a8... (so the identity block's TR-3 assert would correctly fail until TR3-DEFAULT, as the doc says); `modes.verify_shipped()` prints the same TR-2 hash; agent-config.json parses; README replay snippet printed `won:A replay identical: True`; README replay trace file exists. Hosted `curl` and `diff -rq` not run (no deploy). |
| 7 | Full suite, three extras | yes | `uv run --frozen --extra online --extra train --extra play pytest -q -p no:cacheprovider`: **4637 passed, 72 skipped, 49 xfailed, 11 warnings in 1314.53s (0:21:54)**, 0 failed. NOT a quiet run: three other agents' pytest runs shared the machine (load 8 to 14 at start; I also added 20 pytest launches under busy loops, load peaked about 52). |

## The dive-kick test (Saad #311)
`tests/test_pt_dk_qa.py::test_desktop_window_dive_kick_with_wasd_f` (lines 205-257) drives `play.py` `versus_main` with `--screenshot`. Evidence of its timing dependence:
- Keys are scripted by **display-frame count** (`flip()` increments a counter and swaps the held set at frames 0, 1, 8, 11); `pygame.key.get_pressed` is replaced. The simulation is advanced once per loop pass. In the `--screenshot` path `play.py` skips `clock.tick` (it `continue`s after counting `frames_left`), so there is **no wall-clock input** to the test or the loop it drives. `time.monotonic` is used only by the telemetry recorder, not by rules or input.
- Repro under load: `ncpu` busy loops (`while :; do :; done`, load average about 52) plus 20 sequential runs of the test alone: **pass=20 fail=0** (run times 0.5 s to 11 s, the slow one only from startup under load). In the full suite (above) it passed.
- The tech-lead's failure (one in a 936 s suite) did **not reproduce** in either my 20 loaded runs or my full suite. Its failure text was not recorded, so I cannot say what failed. By reading the code it is unlikely to be load-only through timing; a more plausible class is order or shared-state dependence inside a long single process (module `play` and pygame/SDL state persist across tests, the test mutates `os.environ["SDL_VIDEODRIVER"]` and writes `traces/pt-dk-test.png` in the worktree). That is a hypothesis, not shown.
- Classification: **no product defect found and no test-timing defect reproduced; cause of the one earlier failure unproven.** Finding F2 below records it as an unverified concern. I did not edit the test.

## Findings
Reproduced: none.
Unverified / notes:
- F1 [minor, docs] `docs/final/GDD.md:28` and `TRACKER.md` link to `PLAYTEST-P02-2026-12-11.md` and `reports/G4-AUDIT-2-auditor.md`, which are not on this base (dangling until merged with main). Already disclosed by the tech-lead; the orchestrator should check links after the merge.
- F2 [minor, unverified] The single earlier failure of the dive-kick test in the tech-lead's full run is unexplained. Suggested follow-up for whoever next sees it: capture the pytest failure text and run the suite with `-p no:randomly`/`-x` ordering notes. Not routed to bug-fix because nothing reproduces.
- F3 [cosmetic] Tech-lead report says the fallback command is "6 passed"; the documented four-node command gives 5.
- F4 [minor, docs] `ONLINE_PLAY.md` still says "same Wi-Fi"; the tech-lead did not edit it (out of the brief's list). Will contradict the Cloudflare default once it lands.
- F5 [note] "7 of 9 criteria" is a count of C1..C9 with C9 greedy/sampled merged; it matches the TR3-EVAL table, but a reader counting judge.json entries sees 10 booleans.

## Not checked
Hosted Pages `curl`, official-repo `diff -rq` and the official CI (no deploy exists). TR-3 training numbers and the P02 Gate 2 p99 0.37 ms (they are recorded in reports not on this base; only C1/C5 were verified against f511ea5). Contents of `game/` in the official repository. A quiet-machine full suite: the machine was never quiet; the zero-failure result was obtained under load, which is the harder condition for timing but does not prove the earlier failure away.

## Requested next action
Orchestrator: Gate 3. Reconcile the `[depends on ...]` markers after TR3-DEFAULT and cloudflare-default land (RELEASE_ALIGNMENT step 3). Student decision required: none.
