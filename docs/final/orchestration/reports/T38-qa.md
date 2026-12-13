---
handoff_id: HO-T38-qa
task_id: T38
date: 2026-11-30
from: qa
to: evaluation-specialist
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/T38-tech-lead.md@4d951a6
source_branch: gate/T38-qa
source_commit: see the commit that holds this file (git log -1 gate/T38-qa)
reviewed_commit: 4d951a66478fda4c515bde4aaad0f71895324572 (code at task/T38 2b966e8)
verdict: ACCEPT WITH NOTES
---

# T38 QA (Gate 1)

## Verdict
ACCEPT WITH NOTES. No blocker or major finding reproduced. Two coverage gaps are noted (cocoa pygame not run; the 4-trap limit not driven to exhaustion in the browser).

## Full suite (clean committed tree at 4d951a6, no other changes)
```
uv run --frozen --all-extras pytest -q -rfs
2492 passed, 33 skipped, 6 xfailed, 2 warnings in 834.23s (0:13:54)
```
Same counts as the Tech Lead's run (their run took 526s; this machine was loaded by other sessions). Skips include `tests/test_web_build.py:122` (PIL missing) and `tests/test_t28_fix4_sword.py:75` (3). Untracked files I added later (`tests/browser_t38/`, no `.py`) did not exist as tracked content during the run; they are not collected by pytest.
Also: `node web/keys.test.js` 9 passed; `node web/ui.test.js` ok.

## Scope
`git diff --name-only 31522d7..4d951a6`: play.py, web/bridge.py, web/keys.js, web/online.js, tests/test_t38_rig_key.py, five docs (RULE_SOURCE_MAP, VERSUS_SPEC, WEB_BUILD, GAME_MODES, ONLINE_PLAY) and the TL report. All within permitted writes. No `pop/` change, no existing test edited, no `.github/` or `ci/` change.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | key -> RIG in pygame, local web, online | yes | pygame: `test_t38` dummy-driver spy tests (suite pass); mutation: disabling `if "rig" in held` in `play.py` and `web/bridge.py` makes 12 of 20 T38 tests fail, so the tests are not vacuous. Local web (automated, headless Chromium): E rigs seat A only, `;` rigs seat B only (local two-player); either key rigs seat A vs baseline AI. Online (automated, two browsers, one server): E for A, `;` for B, `;` pressed by A rigs A (#55). |
| 2 | hints and docs | yes | Page text in the local page contains "E rig a trap" and "; rig a trap". Docs diff reviewed; README change listed by TL for Saad (not applied, correct). |
| 3 | illegal RIG refused as for an AI seat; other seat byte-equal | yes (Python tests) / yes (browser spot check) | `test_illegal_rig_...`, trap-limit and byte-equal tests pass. Browser: seat B's state frames after A's rig have the same key set, `my_traps == []`, `traps_left == 4`, no frame with a `my_traps` entry, no rig/owner/seed top-level field. Holding the key on an already rigged cell does not rig it twice. |
| 4 | #171 documented | yes | `VERSUS_SPEC.md` R-V15a and `RULE_SOURCE_MAP.md` R-V46 (label `design`, locator `pop/guards.py:Guard.update`); worded as an intentional behavioural tell distinct from implementation leaks. |
| 5 | full suite on a clean committed tree | yes | line above |
| 6 | QA: pygame dummy and cocoa if possible, local web and two-seat online headless, labelled automated | partly | dummy pygame via suite; cocoa not run (below); local web and online done, labelled AUTOMATED below. |

## Automated browser checks (AUTOMATED, headless Chromium 1243 headless shell, playwright-core 1.49.1 from a scratch dir, not a repo dependency)
Scripts: `tests/browser_t38/{common,local,online}.cjs`. Results and screenshots: `docs/final/orchestration/reports/T38-qa-evidence/` (`local-results.json`, `online-results.json`, `local-2p.png`, `local-vsai-limit.png`, `online-A.png`, `online-A-limit.png`, `online-B.png`). Build was `tools/web/build.py --out <scratch>` served by `http.server` on 127.0.0.1:8795; the online server ran `python -m server --host 127.0.0.1 --port 8792 --trace-dir <scratch>`. Both stopped; no 8000/8765, no play-scroll worktree touched.

Local page (`?play=human`, `?play=baseline`), read from the page's own payload (JSON.parse hook), 9 checks plus "no console/page errors": all PASS.
- local two-player: E: seat A `traps_left` 4->3, rigged cell (1,3); seat B unchanged. `;`: seat B 4->3, cell (1,6); seat A unchanged.
- vs baseline AI: E and `;` each rig seat A (4->3); holding the key again does not rig the same cell twice.
Online (human room, seat A creator, seat B joiner): 11 checks, all PASS (E for A, `;` for B, B's frames carry no trap data, A pressing `;` places a second trap, B unaffected, no console errors).

## Findings
No blocker/major/minor reproduced.

Notes (not defects):
- N1 (coverage): the 4-trap limit was not driven to exhaustion in the browser. My walk-and-rig loop spent only 2 and a trap was sprung by walking onto it, so the browser check asserts only `rigged + left <= 4` and `left >= 0`. The limit itself is covered by `test_rig_beyond_the_trap_limit_is_refused_for_the_key_too` (passes, and is killed by the mutation above).
- N2 (coverage): pygame under cocoa was not run. Real OS key events would need GUI key injection on Saad's interactive desktop; the existing T38 pygame test fakes `get_pressed` (TL's own limitation), so the real SDL key-code lookup `pygame.key.key_code("e")` / `key_code(";")` is exercised only on the dummy driver. Suggest Saad presses E and `;` once in `play.py ARENA --versus`.
- N3 (observation, unverified as a defect): B's `draw` list could show A's kneel animation while A rigs (A's visible behaviour, same as an AI seat's RIG; not a trap marker). I did not diff `draw` entries frame by frame; byte-equal tests at the observation and bridge-payload level pass.
- N4 (process): port 8791 was already held by another process (not mine), which first made my page load return 404; I moved to 8795. Unrelated to T38.
- N5: the suite was 60 percent slower than the TL's run under machine load; no timing-sensitive failure appeared.

## Not checked
- Cocoa pygame (N2). Real Firefox/Safari quick-find behaviour for `;` (`shouldPrevent` change not verified in a browser other than the headless Chromium; Chromium has no quick find). Mobile/touch. Gate 2 items (AI policy behaviour with the key present) are for the Evaluation Specialist.

## Requested next action
Evaluation Specialist Gate 2 (action set, legal actions, hidden information, per the TL handoff), then orchestrator Gate 3.

## Student decision required
none
