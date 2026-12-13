---
task_id: T43
handoff_id: HO-T43-tech-lead
from: tech-lead
to: qa
source_branch: task/T43
source_commit: 65f8fde
consumed: docs/final/orchestration/tasks/T43.md@fb9a410
scope: "baseline-disguise: a new scripted opponent beside baseline-4 (unchanged), selectable by name in agents.modes, server --rival, web bridge and ?play=; MACROS.md section; recorded episodes. No engine, observation, action or macro-vocabulary change. Not touched: agents/rl/**, tools/rl/**, evaluation/**, tools/web/build.py."
acceptance_criteria: "see the table below (brief T43)"
tests_and_evidence: "full suite 2810 passed, 33 skipped, 6 xfailed in 475.94s; tests/test_t43_*.py (22 tests); evidence docs/final/orchestration/evidence/T43/{episodes.json,summary.txt}"
findings_and_limitations: "see Known limitations: the web build does not ship the new module (tools/web/build.py not permitted); uniform-taking is not better than baseline-4 where baseline-4 already takes it; SEARCH pacing is inherited."
verdict: n/a
next_action: "qa reviews task/T43 at 65f8fde"
student_decision_required: no
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
date: 2026-12-02 (ET)
---

# T43: tech-lead report

Status: done, with one gap that needs a path I may not write (web build list).

## Work completed
Built `agents/disguise_baseline.py` (`baseline-disguise`, `kind: scripted`): baseline-4's policy class
subclassed, with a disguised-branch of its own and a stock executor that walks to its target while a
guard faces it. Registered it by name without changing any default (details below). Failing tests were
committed first (9cac308: the baseline-4 pins passed, every new-behaviour test failed on the missing
module), then the module and registrations (65f8fde).

What it does differently, all from its own observation: BLEND at suspicion 35 (baseline-4: 50), walk
instead of leap while a guard faces it, no FOLLOW unless suspicion is under 20, leave a merely-standing
guard alone when disguised (baseline-4 treats a guard standing still over 2 s as a tell and strikes it,
which is what broke B2-c's cover), one heart left means BLEND, lone-guard fights at 2 hearts (baseline-4: 3).
Documented in `docs/final/MACROS.md` (new section at the end).

## Paths
- New: `agents/disguise_baseline.py`, `tests/test_t43_baseline_disguise.py`, `tests/test_t43_support.py`,
  `tests/test_t43_evidence.py`, `docs/final/orchestration/evidence/T43/episodes.json`, `.../summary.txt`,
  this report.
- Changed (registration only): `agents/modes.py` (`EXTRA_RIVALS`, `RIVAL_IDS`; `MODES`, `MODE_IDS`,
  manifest unchanged), `server/match.py`, `server/__main__.py`, `web/bridge.py`, `web/keys.js`,
  `docs/final/MACROS.md`.
- Not changed: `agents/versus_baseline.py`, `agents/macros.py`, `agents/baseline.py` (hashes pinned),
  `pop/**`, `evaluation/**`, `agents/rl/**`, `tools/**`. `pop/versus_runner.py` needed no change: the
  runner takes controller objects and has no name registry.

## Acceptance criteria → evidence
| # | Criterion (T43 brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | New scripted opponent `baseline-disguise` plays the disguise game | yes | `agents/disguise_baseline.py`; MACROS.md table |
| 2 | baseline-4 unchanged byte for byte (module and decisions on fixed seeds) | yes | `test_baseline4_sources_are_byte_identical` (3 sha256), `test_baseline4_decisions_are_identical_on_fixed_seeds` (4 starts: D1-a, B2-b, V7-3, V7-8; input trace and final snapshot hashes taken at aa2c0dd before any change) |
| 3 | Reuses observation, macros, navigation; no engine, observation or action-contract change | yes | `git diff --name-only aa2c0dd..HEAD` shows no `pop/` path; imports test allows only `agents.macros`, `agents.versus_baseline` |
| 4 | Sees only its own seat's observation; hidden-information tests as for baseline-4 | yes (with the caveat under unsure) | `test_module_imports_only_the_seat_side_of_the_code`; `test_it_reads_only_published_observation_keys_and_never_mutates_it` (top-level keys read are a subset of `OBSERVATION_KEYS`, observation unchanged); `test_same_seed_same_trace_and_no_ambient_state`; `test_decision_depends_on_own_observation_only_across_other_seat_inputs` |
| 5 | Selectable by name wherever baseline-4 is, defaults unchanged | partly | runner: `modes.make_controller("baseline-disguise")` (the runner takes objects); server: `--rival baseline-disguise`, `Match(rival=...)`; web: `make_game(rival=...)`, `?play=` and `?rival=` in `web/keys.js`. Defaults pinned by `test_modes_registry_and_defaults_unchanged`, `test_server_accepts_the_name_and_keeps_the_default`, `test_web_bridge_builds_the_rival_by_name_and_default_is_baseline4`, `test_page_query_play_and_rival_select_the_name`. **Not in the hosted build**: see Known limitations 1 |
| 6 | Distinct behaviour vs baseline-4 on the same seeds, tuning/validation only | yes | B2: all six starts under 50 (24 max) against 88 for baseline-4, lower mean suspicion, disguise lasts longer before it first breaks; V7: disguised for a larger share of 1,800 frames, same number of uniforms taken; strike from a disguise: wins from a disguised start with the draw beside the target |
| 7 | 2-3 recorded episodes under `evidence/T43/` as JSON/text | yes | 3 fixed starts plus one synthetic strike start, both controllers, with input lists and hashes; `test_committed_episodes_replay_exactly` replays them |
| 8 | Failing tests first | yes | commit 9cac308 (then 65f8fde) |
| 9 | Full suite once at the end | yes | below |

Measured values (`evidence/T43/summary.txt`): B2-b max suspicion 88 (baseline-4) vs 24; V7-3 (1,200
frames) disguised 0.78 vs 0.88, baseline-4 strikes at 793 and mine never finds the rival; D1-b and the
synthetic strike start are identical for both.

## Tests run
```
uv run --frozen --all-extras pytest -q -rfs    (clean committed tree at 65f8fde, run once, waited for)
2810 passed, 33 skipped, 6 xfailed, 21 warnings in 475.94s (0:07:55)
```
Load average 4.15 at start, 4.44 at the end (one suite at a time; other agents were running).
Skips are the usual ones (original Level 1 not fetched, PIL missing, pinned T22 and T28 lines).
Targeted runs during development: `tests/test_t43_baseline_disguise.py` 22 passed.

## Findings
- [minor] Web build: `tools/web/build.py` `AGENT_MODULES` does not list `disguise_baseline.py`, so the
  hosted page's `?play=baseline-disguise` would fail to import in the browser. Fix is one name added to
  that tuple. The path is not in the T43 write set, so I did not edit it (`tools/web/build.py:57`).
  Python-side paths (pygame-free bridge, server, tests) work; the Pyodide archive is the only gap.
- [minor] Weak evidence for "takes a uniform early": baseline-4 already takes the uniform at the same
  frame on D1 and F5 starts when a guard is in the room. The specialist's measured edge is keeping the
  disguise (suspicion, no needless draw on a guard, no leaps under a guard's eye), not speed to the uniform.
- [minor] SEARCH is inherited and can pace one room for the rest of a duel when no guard or rival is in
  view (V7-1, V7-2, V7-7: 3,600 frames, no uniform). An attempt to commit SEARCH to one side made D1-b,
  F5-a and V7-8 lose their wins against a waiting rival, so I removed it. Not fixed; it lives in
  `agents/macros.py`, which is frozen for baseline-4.
- [minor] First strike while disguised: the draw is beside the target for both controllers on the
  synthetic start (the jump approach ends adjacent). A draw-range override I tried made no measurable
  difference and was dropped.

## Known limitations
1. Hosted (Pyodide) build does not include the module (above). Needs a one-line edit to `tools/web/build.py`
   under a brief that permits it.
2. `evaluation/controllers.py` (configuration letters S and M) has no entry for it, so the evaluation suite
   cannot select it by name; not a permitted path. For the ML Agent (M2), the factory is
   `agents.disguise_baseline.make_disguise_baseline()`.
3. It is not a menu mode (`MODE_IDS` stays `ai, baseline, human`, manifest and chooser unchanged); the
   online lobby cannot pick it, only `--rival` for the default room.
4. Constants are the bot's own: `CALM = 35` is a margin under the B2 "low" line (50, decision #58), not a
   new B2 criterion; I did not choose a threshold for Saad.
5. Draws against a rival that is also disguised are not addressed beyond baseline-4's tells.

## Unresolved findings
The web-build gap and the SEARCH pacing above.

## Requested next action
Commit to review: 65f8fde on task/T43
What changed: a new scripted opponent `baseline-disguise`, registered by name (modes, server `--rival`,
web bridge and query), with baseline-4 untouched and pinned by hash and traces.
How to check it: `uv run --frozen pytest -q tests/test_t43_baseline_disguise.py tests/test_t43_evidence.py`;
`uv run --frozen python -m tests.test_t43_evidence` regenerates the evidence; B2-b both controllers:
`from tests.test_t43_support import play, scenarios` and `play(make_baseline, scenarios("tuning.json")["B2"], "B2-b", frames=600)`.
What I am unsure about: (a) hidden-information tests are the T05 style (imports, keys read, no mutation,
determinism), there is no seat-B-sees-a-disguised-A comparison because the controller reads nothing the
observation does not carry; (b) whether QA wants the web build line added under this task; (c) the
`_moving` filter treats any guard with a recent motion record as "moving", which can include a patrolling
guard that paused; it only matters to when a disguised seat strikes a guard-looking suspect.
Touches the knowledge boundary or AI seat: yes (a new scripted seat controller and an AI-seat registration;
no observation, action or vocabulary change). Gate 2 applies by the brief (baseline change).

## Student decision required
None.
