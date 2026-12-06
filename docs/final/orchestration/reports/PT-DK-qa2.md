---
handoff_id: HO-PT-DK-qa2
task_id: PT-DK-qa2
from: qa
to: orchestrator
consumed: docs/final/orchestration/reports/PT-DK-fix.md@1956174 ; docs/final/orchestration/reports/PT-DK-fix2.md@226c499 ; tasks/PT-DK-qa2.md amendment #255 @067c66b
reviewed_commit: 226c499b371f5a4d22ae3fb2dbe599a6c6696e19
source_branch: gate/PT-DK-qa2
verdict: REJECT
next_action: Bug Fix repairs DK-4 per reports/PT-DK-qa2-defects.md; QA un-xfails test_dk4*
---

# PT-DK-qa2

## Verdict: REJECT (one defect from the #255 amendment, DK-4; DK-1 and DK-1b are fixed)

## Acceptance criteria to evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | DK-1/DK-1b fixed; un-xfail my markers | Met | markers removed; pass at 226c499, including desktop DK-1 with pygame (play.py `versus_main` loop, scripted keys) |
| 2 | Standing and running flips, held Up/Down, both key sets | Met | `test_pt_dk_qa2.py`: standing flip, keys never released, attack joining at ticks 2/7/9/12, with D+W+F, D+W+S+F, +Shift; Right+Up+`.` and +Down; running flip all held; D+S+F kicks not sweeps |
| 3 | Sword drawn / sheathed / absent | Met for the kick; see DK-4 for what follows | drawn, absent (thrown) and sheathed all kick; no THROW at or before the kick |
| 4 | Ground controls unchanged | Met | armed W+F throws, F lunges, unarmed attack never kicks; `air_attack` unit tests |
| 5 | Desktop, browser bridge, online reliable | Met for the kick | desktop loop, `WebGame`, `server.match.Match` (keys message, both seats, refusal mirror never records KICK as refused) |
| 6 | #255: no sword throw queued after a successful kick | NOT MET | DK-4 |
| 7 | #255: holding attack through landing triggers no follow-up attack | NOT MET | DK-4b |
| 8 | #255: helper changes no ground controls and no AI behaviour | Met | `git diff --name-only 6727d01 226c499` touches only play.py, server/match.py, web/bridge.py, web/keys.js, tests, reports; nothing in `agents/`, `pop/`, `render/`; `air_attack` is used only by the three human input paths |
| 9 | Hint reads "During a flip, press F to dive kick." | Met | `web/keys.js` HINT_A; HINT_B says ". to dive kick."; `test_hint_text_says_attack_kicks_in_the_air` updated to the new text and passes |
| 10 | Full suite with extras | Run, 3 failures | below |
| 11 | Recording and exact controls | Met | below |

## Full suite (226c499 plus my tests, `uv run --extra play --extra train --extra online pytest -q`, load average 5 to 20, 18 minutes)
`3 failed, 3845 passed, 35 skipped, 15 xfailed, 10 warnings in 1095.06s`
Failures: `test_eval_suite.py::test_a_real_heldout_run_is_claimed_once_per_frozen_policy`, `test_qa_T08_probes.py` x2 (heldout ledger CLI returns exit 2). They are eval-ledger tests; this change touches no eval file. I did not run them on the base commit, so "pre-existing" is unverified. No input, play.py, bridge, server or web_js test fails; the targeted dive-kick files give 51 passed, 4 xfailed (DK-2, DK-4, DK-4b x2) at the point of my last targeted run.

## Finding (reproduced)
- **[major] DK-4/DK-4b** `web/bridge.py air_attack`, used in `WebGame.tick`, `play.py`, `server/match.py`: it only maps an attack to KICK while KICK is legal. The tick after the kick starts KICK is no longer legal, the held key (W+F gives THROW, F gives LUNGE) passes through and is queued; it fires after the kick. Repro: seat A, sword drawn (G), flip D+W at tick 14, hold D+W+F from tick 22: KICK@22, THROW@23..28 (sword thrown, rival disarmed). With D+F: LUNGE@23..29. Expected: no follow-up attack until the keys are released. Tests: `tests/test_pt_dk_qa2.py::test_dk4_*`, `test_dk4b_*` (strict xfail). Defect handoff: `reports/PT-DK-qa2-defects.md`.
- DK-2 (hop cannot kick) unchanged by design (#253), xfail kept.

## Exact desktop key sequence (verified in the play.py loop with scripted key state)
`uv run --extra play python play.py ARENA --versus` (local two-player; seat A keys). Stand within about 2 cells of rival B facing it. Hold **D+W** to flip right; keep them down or release them; during the second half of the flip (about 0.5 s, 6 ticks standing, 8 running) press **F**. Seat B set: **Right+Up**, then **.**. With a sword drawn, release the keys right after the kick or you will throw/lunge (DK-4). The page hint reads "During a flip, press F to dive kick."

## Recording (outside git, release-then-F variant, play.py window loop, generated art, scale 3)
`/private/tmp/claude-501/s/244113509349/scratchpad/rec2/dive_kick.gif`, 31 frames, 2124x622, sha256 `d1f1ad3e6856781e6970e777934babb589b19b90d7980ad6438f3409ff22ab58` (identical to the earlier recording, so deterministic). Captions on every frame: D+W held, release, F at frame 8 (engine log `(8,'A','KICK')`), release. Recorder: `tests/pt_dk_record.py`.

## Not checked
Physical keyboard and real window (SDL dummy driver), real browser, real socket (in-process `Match`), the 3 eval-ledger failures on the base commit, cocoa alpha.
