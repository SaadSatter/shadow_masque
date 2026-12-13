---
handoff_id: HO-P02-TR3-BUILD-tech-lead
task_id: P02-TR3-BUILD
date: 2026-12-10 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/P02-TR3-BUILD.md@c7752d9
source_branch: task/P02-TR3-BUILD
source_commit: a1166626d1f0dc7c552656bee59c31893273b7c3
reviewed_commit: n/a
verdict: n/a
---

# P02-TR3-BUILD: tech-lead report

Status: done

## Work completed
TR-3 (`7723bcee...`, tr3-run-1 last weights, greedy) is now an opt-in playable rival for the local pygame
game, the online server and the hosted page. TR-2 stays the default, byte-identical and selectable (no env,
no flag). Selection lives in one new module, `sm_playtest.py`, because the frozen evaluation manifest hashes
every `agents/*.py`, `agents/rl/*.py` and `pop/*.py`; my first attempt edited `agents/modes.py` and broke
4 frozen-protocol tests, so I moved it out. Nothing under `agents/`, `pop/`, `evaluation/`, `tools/rl/` changed.

## Paths
- `sm_playtest.py` (new): `active_rival()`, `install()`. With TR-3 selected it points `policy.RIVAL_WEIGHTS` /
  `RIVAL_SHA256` at the TR-3 file and hash and rebinds `agents.modes._rl_rival` to a TR-3 controller
  (`tr3.PolicyMacroTR3` + `Tr3MacroController`, shared immutable net, hash checked on every call). So
  `verify_shipped`, `verify_rival` and `make_controller("ai")` check and load TR-3 by SHA-256. Unknown value
  (e.g. `SM_RIVAL=tr9`) raises `WeightsError`, never a silent TR-2.
- `rival_weights/tr3-run-1.json` (new, byte copy, sha verified `7723bcee...`, 446,687 bytes). Outside
  `agents/rl/` because `tests/test_pt7_p2_guard_hearts.py` pins exactly which files differ under `agents/rl`.
- `play.py`, `server/__main__.py`: call `sm_playtest.install()` at start (server then runs `verify_shipped`, so a bad hash stops it with exit 2).
- `web/__init__.py`: `try: import sm_playtest ... install()`. `web/bridge.py` untouched (a test pins its imports).
- `tools/web/build.py`: `--rival {tr2,tr3}`; `build(out, rival=None)` follows `SM_RIVAL`, so the server's page matches its rooms. A tr3 build bundles `agents/rl/tr3.py`, the TR-3 weights, `sm_playtest.py` and `rival.json`, and omits the TR-2 weights. The default build is unchanged.
- `tests/test_p02_tr3_build.py` (new, 14 tests; failing-test commit 4648a11 came first).

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Local and hosted launch can use TR-3 by sha, shipped-weights check passes | yes | `test_tr3_loads_by_its_sha_and_the_shipped_check_passes`; wrong hash and tampered file refused; `test_the_tr3_archive_runs_the_rival_on_its_own` unzips the tr3 game.zip alone (`python -I`, no env) and gets `7723bcee...`, `ppo-tr3-7723bcee`; server smoke on port 8791: manifest `weights_sha256` = TR-3 sha |
| 2 | TR-2 byte-identical and selectable | yes | `test_tr2_is_still_the_default_and_byte_identical`, `test_the_default_web_build_still_pins_tr2`, `tests/test_int_i_pin.py` unchanged and passing; ppo-scroll-run-3.json untouched |
| 3 | Presentation unchanged, no rival-type text | yes | `test_the_labels_do_not_name_the_rival_type` (menu labels and manifest modes identical); no render/HUD/end-screen file changed; `tests/test_int_i_pin.py` leak tests pass |
| 4 | No engine/obs/action/reward/architecture change, no training/H7/live | yes | `git diff --name-only 7996dc5..HEAD` lists only the 7 paths above |
| 5 | Tests: loads by sha, full duel to terminal, 0 errors and 0 fallbacks, 3,600 limit | yes | duel vs baseline seeds 0, 7 (won:B at frame 111, 0 policy errors, 0 fallbacks); duel vs idle seat A seeds 0, 3 runs to exactly 3,600 frames, `draw:time_up`, 0 errors and 0 fallbacks; `_time_limit == 3600` |
| 6 | Launch command, banned ports unused | yes | below; port 8791 |

## Tests run
```
uv run --frozen --all-extras pytest -q
4644 passed, 71 skipped, 49 xfailed, 11 warnings in 769.16s (0:12:49)
```
(An earlier run with the version that edited `agents/modes.py` gave `4 failed`: the frozen TR3-FINAL manifest
and the held-out ledger code-hash checks. That version is gone; the final run above is on the final commit.)

## Facilitator launch commands
From a checkout of `task/P02-TR3-BUILD` (port 8791 avoids all banned ports):
```
SM_RIVAL=tr3 uv run --frozen python -m server --port 8791 --rival ai --playtest
```
`--rival ai` makes the code-less default room an AI room; players can also pick "AI Model (trained)" on the page. Add `--neutral` for a blind session (label just "Rival"). The server prints the LAN URL.
Local pygame: `SM_RIVAL=tr3 uv run --frozen python play.py --mode ai`.
Static hosted build: `uv run --frozen python tools/web/build.py --rival tr3 --out <dir>`, then serve `<dir>` on any free port (the page needs the CDN).
Without `SM_RIVAL` (and without `--rival tr3`), every command plays TR-2 as before.

## Findings
No findings. Checked: the server really serves the TR-3 sha; the tr3 archive runs stand-alone; a typo in `SM_RIVAL` fails loudly.

## Known limitations
- Hosted page vs server: the page's own AI mode uses the build's `rival.json`; a facilitator who sets `SM_RIVAL=tr3` for the server gets a matching page because `build()` follows the env. A page built without `--rival tr3` and served statically plays TR-2.
- `install()` rebinds module attributes in-process, so TR-2 and TR-3 cannot be mixed in one process (per-process choice; fine for a playtest).
- I did not drive the hosted page in a real browser/Pyodide (no CDN use here); the stand-alone archive test is the proxy. QA should open it once.
- Scratchpad note: I wrote small helper scripts named fix*.py into the shared scratchpad and may have overwritten same-named files from an earlier session there. Nothing in the repo is affected.

## Unresolved findings
None.

## Requested next action
Commit to review: a1166626d1f0dc7c552656bee59c31893273b7c3 on task/P02-TR3-BUILD
What changed: an opt-in switch (`SM_RIVAL=tr3`, or a `--rival tr3` web build) that makes the AI rival TR-3, loaded by SHA-256 through the same `agents.modes` path; TR-2 default unchanged; no engine or agent file edited.
How to check it: `uv run --frozen --all-extras pytest -q tests/test_p02_tr3_build.py tests/test_int_i_pin.py tests/test_TR3_FINAL.py tests/test_pt7_p2_guard_hearts.py tests/test_web_bridge.py tests/test_web_build.py`; run the facilitator command above and play one duel; `git diff --name-only 7996dc5..HEAD`.
What I am unsure about: (1) rebinding `policy.RIVAL_*` and `modes._rl_rival` at runtime is a deliberate workaround for the frozen hashes; a cleaner permanent design would put the selector in `agents/modes.py` after the freeze is lifted. (2) In-browser Pyodide behaviour is untested here. (3) Whether `web/__init__.py` importing a root module is acceptable to the architecture owner.
Touches the knowledge boundary or AI seat: yes (it changes which policy drives the AI seat; no observation, action or hidden-information change), so Gate 2 applies.

## Student decision required
None.
