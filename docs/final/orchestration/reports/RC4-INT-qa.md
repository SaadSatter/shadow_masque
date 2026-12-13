---
handoff_id: HO-RC4-INT-qa
task_id: RC4-INT-qa
date: 2026-12-09
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/RC4-INT-tech-lead.md@56f6712; docs/final/orchestration/reports/RC4-INT-eval-fix.md@14fd665
source_branch: gate/RC4-INT-qa
source_commit: see git log (this report's commit)
reviewed_commit: 14fd665
verdict: ACCEPT
---

# RC4-INT-qa: Gate 1 on the integrated build

Verdict: **ACCEPT** (no blocker or major finding; no notes that need action).

## Suite (clean committed tree at 14fd665, load average 4 to 8 during runs)
Four shards, `ls tests/test_*.py | sort`, line index mod 4; 313 files, lists 79/78/78/78 (all non-empty), run in parallel with `uv run --all-extras pytest -q -p no:cacheprovider <files>`:
```
shard0 1278 passed, 4 skipped, 4 xfailed, 2 warnings in 238.72s (0:03:58)
shard1 1075 passed, 20 skipped, 28 xfailed, 1 warning in 242.59s (0:04:02)
shard2 952 passed, 25 skipped, 11 xfailed, 2 warnings in 182.13s (0:03:02)
shard3 1065 passed, 22 skipped, 6 xfailed, 5 warnings in 147.98s (0:02:27)
```
Sum 4370 passed, 71 skipped, 49 xfailed, 0 failed (matches Evaluation's single full run and the tech-lead's 4369 plus the repaired test). Skips are unchanged from the prior gates (71) and not investigated further. My added file, run alone after the shards: `5 passed in 0.07s` (`tests/test_qa_rc4_int.py`; not part of the shard lists).

## Acceptance criteria to evidence
| # | Criterion | Met | Evidence |
| --- | --- | --- | --- |
| 1 | Conflict resolutions keep both changes | yes | `git diff 1d2583d HEAD -- pop/display_view.py render/versus_view.py` read in full: `_motion` has the `ahead` clamp and the `flip` dict; `sprite` has the throw index = frame branch and the DK `kick_strip_index`/`_dive` branch as separate `if`s; `death_age`, impacts present. Rule map rows R-V49, R-V-RC4-THROW, R-V10 (RC4-DK text), R-V11 (cites R-V55), R-V55 present, no stale `R-V-PT4`/`R-V-PT7a` ids. Auto-merged versus.py, play.py, bridge.py, server/match.py: all RC4 THROW and DK tests (test_rc4_dk, test_rc4_throw_r1, eval boundary tests) pass in the shards. |
| 2 | Interactions | yes | New `tests/test_qa_rc4_int.py`: kick killing the kicker on spikes (not a throw) plays a 10 tick epilogue that leaves outcome, snapshot, observe and legal lists byte-identical, with `death_age` rising; no `death_age`, `flip`, `impact`, `epilogue` key in `observe()` after it; a throw after a dive kick is legal and deterministic (same trace twice); a throw kill after a kick gives the same outcome, frames and observation with and without the epilogue; a downed rival keeps its countdown (knockdown protection). Guard and online server end-of-match covered by the existing server and guard tests in the shards (all pass). Note: a kick never removes hearts, so "kick kills" means spikes only. |
| 3 | VERSUS_REPIN, TR-2, TR-3 | yes | `VERSUS_REPIN = "888172a"` in both pin tests; commit exists; `git diff 888172a HEAD -- pop/versus.py pop/observation.py pop/interface.py` empty. TR-2 hash tests (`test_int_i_pin`, `test_pt4_impl_eval`, locked-pipeline identity) pass in the shards; no `agents/`, `tools/rl`, observation, interface file differs from 1d2583d. |
| 4 | Observation, legal, wire unchanged vs 1d2583d except as gated | yes | `git diff --name-only 1d2583d 14fd665 -- pop render web play.py server agents tools evaluate.py .github ci` lists only play.py, pop/display_view.py, pop/versus.py, render/draw_list.py, render/versus_view.py, server/match.py, web/bridge.py. No agents, observation, interface, CI change. Display keys absent from `observe()` (test above). |
| 5 | Full suite, every shard line | yes | above. |
| 6 | Smoke server and play.py | partial | Not run interactively (play.py has no headless flag; no running server touched). Covered by the passing server (`test_server_*`, `test_t22*`) and play/render tests in the suite. |

## Findings
None reproduced. The earlier `test_pt7_p2_guard_hearts` failure is fixed by ac708a3 (only `evaluation/rc4_throw/throw_grid.py` plus the report differ from 56f6712).

## Unverified concerns (minor, no action required)
- The tech-lead's noted limit stands: the dive-kick `flip` frame is not advanced by `ahead` epilogue ticks (display only; a kick whose flip ease is over).
- No visual check of the merged dive kick plus throw drawing; only render unit tests.

## Not checked
Interactive play.py and a live server run (above); no Playwright run; no paid calls.

## Requested next action
Gate 3 on 14fd665 with my tests (`tests/test_qa_rc4_int.py`) on `gate/RC4-INT-qa`.
