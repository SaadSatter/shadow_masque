---
handoff_id: HO-P02-TR3-BUILD-qa
task_id: P02-TR3-BUILD
date: 2026-12-10 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/P02-TR3-BUILD.md@e7a3145 (source a1166626, task/P02-TR3-BUILD); brief tasks/P02-TR3-BUILD-qa.md@6abd4e5
source_branch: gate/P02-TR3-BUILD-qa
source_commit: see git log (head of gate/P02-TR3-BUILD-qa)
reviewed_commit: e7a3145a1ced376304ccfddbfc2f6643ce5a8ce5
verdict: ACCEPT WITH NOTES
---

# P02-TR3-BUILD: QA report

Verdict: **ACCEPT WITH NOTES**. No blocker or major finding. Gate 2 still applies (AI seat).

## Full suite (load average 4.2-6.4 at start, one suite at a time)
```
uv run --frozen --all-extras pytest -q
4644 passed, 71 skipped, 49 xfailed, 11 warnings in 642.29s (0:10:42)
```
This includes the frozen TR3-FINAL manifest and held-out ledger code-hash tests and `tests/test_int_i_pin.py`. My 4 added tests were written after collection; run on their own: `4 passed in 0.46s`.

## Acceptance criteria -> evidence
| Criterion | Met | Evidence |
| --- | --- | --- |
| TR-3 sha 7723bcee...7ab loaded through hash-checked path | yes | `shasum -a 256 rival_weights/tr3-run-1.json` = 7723bcee...7ab. `modes.verify_shipped()` and `make_controller("ai")` give TR-3 in a fresh process (QA test). Tamper and wrong-sha refusal in TL tests. `rival_weights/` is the only new weights file |
| TR-2 default byte-identical | yes | QA test: default `install()` returns tr2, `modes._rl_rival` is the original (`__module__ == agents.modes`), `RIVAL_SHA256` = 254690a8..., `import web` does not alter it. `git diff --name-only 7996dc5 e7a3145` touches no `agents/`, `pop/`, `evaluation/`, `tools/rl/` path. Default `tools/web/build.py` keeps TR-2 pin (TL test) |
| Wrong sha or SM_RIVAL typo fails loudly | yes | `SM_RIVAL=tr9`: `import web` and `python -m server` both exit non-zero with "unknown rival" (QA test). No silent TR-2 |
| Frozen manifest and ledger hashes intact | yes | Full suite green; no file under hashed dirs changed |
| Presentation identical, no rival-type text | yes | Labels and manifest modes identical (TL test). Hosted page in Chromium: visible text contains no tr3/ppo/7723/tr2 (only match is "support"); status line, HUD and menu unchanged |
| 3,600-frame limit; 0 policy errors, 0 fallbacks | yes | TL tests (seeds 0,7 vs baseline; idle seat to exactly 3,600). QA test: seed 5, TR-3 in seat A and in seat B, `policy_errors == fallbacks == 0`, frames <= 3600 |
| No training, H7, held-out, --live | yes | Diff list; none run by me |
| Ports | yes | I used 8795 (server) and 8796 (static); both stopped. Server `SM_RIVAL=tr3 python -m server --port 8795 --rival ai --playtest` starts and its manifest `weights_sha256` = TR-3 sha |
| Hosted build in a real browser | yes | Built `tools/web/build.py --rival tr3`, served with `http.server` on 8796, opened `?play=ai` in headless Chromium (Pyodide from the CDN): `#status` = ready, 99-101 state payloads while holding D for 4 s, 0 console and page errors. The tr3 bundle omits the TR-2 weights, so a ready AI page can only have loaded TR-3. Screenshot: `/private/tmp/claude-501/s/244113509349/scratchpad/qa-shots/tr3-hosted.png` (not committed). Page build hash `d4d9b110` equals the server's |

## Runtime rebinding review (sm_playtest.py)
- Mutates three names (`policy.RIVAL_WEIGHTS`, `policy.RIVAL_SHA256`, `modes._rl_rival`) only when the selection is tr3. Default path: no write. Confirmed by identity check in a fresh interpreter.
- All readers go through `modes` / `policy` attribute lookups (grep: no `from ... import RIVAL_*` outside tests/evaluation), so the rebinding takes effect for play.py, server and web.
- Hash is checked on every `_tr3_rival` call.

## Findings (none blocker/major)
1. minor, unverified-risk: `web/__init__.py` imports `sm_playtest` from the repo root; any process importing `web` with `SM_RIVAL` set (including to a bad value) installs or raises at import time. Reproduced: `SM_RIVAL=tr9 python -c "import web"` raises WeightsError. Intended (loud) but it means an env typo breaks `import web` tests/tools as well as the server. TL already flags the architecture question.
2. minor: a stray `rival.json` at the repo root (created only by a tr3 build in a different dir today) would silently switch a local run to TR-3 when `SM_RIVAL` is unset. Not present in this tree. Not reproduced beyond reading `active_rival()`.
3. note: process-wide choice; TR-2 and TR-3 cannot coexist in one process (TL stated). Existing in-process tests that import `sm_playtest.install()` without monkeypatch restore would leak; TL's fixture restores correctly.
4. note: `agents/rl/tr3.py` is bundled from the existing tree; the hosted default build and TR-3 build differ only as described.

## Not checked
- Real two-player online duel against the TR-3 server through a browser (only manifest sha, static page AI mode, and engine-level duels).
- Win-rate or strength of TR-3 (Gate 2 / Evaluation).
- Windows/Safari browsers; CI workflows not run.

## Tests added
`tests/test_p02_tr3_build_qa.py` (4 tests, all pass). No production code or existing test edited.
