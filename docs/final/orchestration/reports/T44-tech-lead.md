---
handoff_id: HO-T44-tech-lead
task_id: T44
date: 2026-12-03 (ET)
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/T44.md@edb0bde
source_branch: task/T44
source_commit: 60a6dbc
reviewed_commit: n/a
verdict: n/a
---

# T44: tech-lead report

Status: done, with the full suite pending (the orchestrator holds the single full-suite slot, #190).

## Work completed
Built `agents/weapon_baseline.py` (`baseline-weapon`, `kind: scripted`): baseline-4's policy plus one
override, and an executor that plays three existing macros differently (as `DisguiseExecutor` does).
It retrieves a lost sword (FOLLOW with a scripted-only `fetch` flag: walk to the nearest loose sword,
DOWN), throws the sword when the throw cannot be blocked (R-V08) and then fetches it, draws from 8
cells (baseline-4: 5), and sweeps when disarmed with a target beside it. Failing tests were committed
first (351b048: the byte-identity pins passed, the new-behaviour tests failed on the missing module), then the module, registrations, MACROS.md section and evidence (60a6dbc). No engine,
observation, action-contract or macro-vocabulary change. Pickup and throw were possible with the
existing inputs, so nothing needed a stop.

## Paths
Created: `agents/weapon_baseline.py`, `tests/test_t44_baseline_weapon.py` (30 tests),
`tests/test_t44_support.py`, `tests/test_t44_evidence.py`,
`docs/final/orchestration/evidence/T44/{episodes.json,summary.txt}`, this report.
Changed: `agents/modes.py` (EXTRA_RIVALS row and `make_controller` branch), `web/bridge.py` (`RIVALS`,
rival branch), `web/keys.js` (`?play=` and `?rival=` names), `server/__main__.py` (help text only;
`--rival` choices come from `RIVAL_IDS`), `tools/web/build.py` (`AGENT_MODULES`),
`docs/final/MACROS.md` (new section). Not touched: baseline-4 sources, `agents/disguise_baseline.py`,
`pop/**`, `agents/rl/**`, `tools/rl/**`, `evaluation/**`, existing tests.

## Acceptance criteria → evidence
| # | Criterion (from the brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | `baseline-weapon`: sword pickup, fights armed, throws where inputs allow, retrieves | Yes | `test_it_retrieves_a_dropped_sword_and_baseline4_does_not`, `..._throws_the_sword_at_an_unarmed_rival_and_then_fetches_it`, `..._does_not_throw_into_a_block`, `..._sweeps_not_waits` |
| 2 | baseline-4 and baseline-disguise unchanged byte for byte | Yes | `test_existing_baselines_are_byte_identical` (4 source hashes), `..._baseline4_decisions_are_identical_on_fixed_seeds` (4 traces), `..._baseline_disguise_decisions_are_identical_on_fixed_seeds` (4 traces); hashes taken at 07a141e |
| 3 | No engine, observation, macro-vocabulary or action-contract change | Yes | `git diff --name-only 07a141e..HEAD` lists no `pop/**`; `MACROS`/`RESERVED` in `agents/macros.py` untouched (hash pinned) |
| 4 | Own-seat observation only; hidden-information tests as for baseline-4 | Yes | import allowlist test, key-read spy test (reads a subset of `OBSERVATION_KEYS`, observation not mutated), other-seat-independence test |
| 5 | Selectable by name wherever baseline-4 is; defaults unchanged | Yes | tests: `modes.make_controller`/`make_seat_rival`, `Match(rival=...)`, `--rival` choices, `web.bridge.make_game`, `keys.js` parseOptions (node, skipped if absent); `MODE_IDS` and manifest unchanged |
| 6 | In `AGENT_MODULES`; test that the built archive loads it | Yes | `test_build_ships_the_module_and_the_archive_loads_it` (builds, unpacks, `python -I` makes the game with `rival='baseline-weapon'` and ticks 30 frames) |
| 7 | Distinct behaviour vs baseline-4 on the same seeds, tuning/validation only | Yes | below; never `evaluation/heldout/**`, never H7 |
| 8 | 2-3 fixed-seed episodes in `evidence/T44/`, at least two differing | Yes | 3 episodes, all 3 differ; `test_committed_episodes_replay_exactly`, `test_at_least_two_recorded_episodes_differ_from_baseline4` |
| 9 | Report whether arena duels give the same hash across seeds | Yes | below |

Distinct behaviour (from `evidence/T44/summary.txt`, seed 0):
- Fetch start (A disarmed, sword four cells ahead, B in the next room): baseline-weapon armed at
  frame 30, one kneel; baseline-4 never armed (armed frames 0).
- Throw start (B unarmed, four cells ahead): baseline-weapon 1 throw, 1 kneel, 2 lunges, 1 sweep;
  baseline-4 0 throws, 3 lunges. Both win as A.
- Validation-b V7-4 against baseline-4: baseline-weapon wins (won:A, 1 throw, 1 kneel, 5 lunges, 7
  sweeps); baseline-4 as A loses (won:B, 1 lunge, 4 sweeps). This is incidental; diversity, not
  dominance, is the aim.
- Across all 8 V7 starts x {stand-in, baseline-4} at 1,200 frames the trace differs in 3 of 16 runs
  (V7-4, V7-5 vs baseline-4; V7-6 vs the stand-in) and baseline-4 never throws.

Arena duels (T43 Gate 2 note): holds for T44. Final-state hash over seeds 0 to 3 is one value for
baseline-weapon (A) vs baseline-4 (B) and one value for baseline-4 vs baseline-4. The seed reaches the
engine RNG only for a dropped sword's resting cell (R-V07) and these duels drop none. Not changed (no
engine change in T44).

## Tests run
Targeted only; the orchestrator holds the full-suite slot (#190), so the full suite has NOT been run.
```
uv run pytest -q tests/test_t44_baseline_weapon.py tests/test_t44_evidence.py   (part of the run below)
uv run pytest -q tests/test_t44_evidence.py tests/test_t44_baseline_weapon.py tests/test_t43_baseline_disguise.py tests/test_t43_qa.py tests/test_t43_evidence.py tests/test_t22_modes.py tests/test_web_rival.py tests/test_web_build.py tests/test_web_js.py tests/test_macros.py tests/test_versus_baseline.py tests/test_architecture.py tests/test_t22fix1_server_play.py tests/test_gate_t14_qa_bridge.py
208 passed, 5 skipped, 1 warning in 52.71s
```
The warning is the existing PPO-weights encoder notice in `test_t22_modes.py`. The 5 skips were not
itemised (they are existing skips in the files listed). `docs/final/MACROS.md` was edited after that
run (wording only, checked against a rerun of the V7 comparison: 16 runs, 3 differ).

## Findings
No findings against my own work that I can reproduce. Concerns are listed under Known limitations and in "What I am unsure about".

## Known limitations
- Retrieve and throw are available only to this scripted opponent. `FOLLOW` with `fetch` is a
  parameter of an existing macro name inside this executor; the PPO policy and its macro vocabulary
  cannot ask for it. Whether that reads as a vocabulary change is QA's and Saad's call; I judged it not
  to be (no name added, `MACROS` and `RESERVED` unchanged, no new input), and DisguiseExecutor sets the
  precedent. If QA reads it otherwise, the fix is to drop `fetch` and keep only the throw and sweep.
- The other rival is visible only within four columns and one row (#155), so throws happen at 3 or 4
  cells and the earlier draw (8 cells) rarely changes anything. Throws are rare in full duels.
- The executor's stock rule turns UP into SHEATHE while armed, so after a pickup the seat re-sheathes
  when SEARCH climbs; it is not armed all the time.
- A thrown sword that lands behind or under a standing rival is not fetched until the rival moves or is
  swept (the policy skips a sword with a standing figure between). Not tuned further.
- No measured win rate: the brief asks for diversity, and I did not run a batch against the PPO policy.
- Evidence uses synthetic one-room starts for fetch and throw, because no scenario file has a loose
  sword; the set-up edits only the start state in the test helper (`tests/test_t44_support.py`), as the
  T43 helper does for hearts and disguise.

## Unresolved findings
None from earlier tasks routed to me.

## Requested next action
Commit to review: 60a6dbc on task/T44 (the report is committed on top of it)
What changed: a new scripted opponent, `baseline-weapon`, that picks up a lost sword, throws when the
throw cannot be blocked and then fetches the sword, draws earlier and sweeps when disarmed; selectable by
name everywhere baseline-4 is (runner via `agents.modes`, server `--rival`, web `?play=`), shipped in the
web archive; baseline-4 and baseline-disguise untouched.
How to check it: `uv run pytest -q tests/test_t44_baseline_weapon.py tests/test_t44_evidence.py`;
`uv run python -m tests.test_t44_evidence` regenerates the evidence (the committed files must equal it);
play one: `uv run python -m server --rival baseline-weapon` or the hosted page `?play=baseline-weapon`.
Run the full suite once the slot is free.
What I am unsure about: (1) whether `fetch` on FOLLOW counts as a macro-vocabulary change (see Known
limitations); (2) `agents/modes.py` is the name registry, so I edited it (6 lines) although the brief
lists `agents/*.py` as "new module only"; the brief's "name registration in pop/versus_runner.py /
server/ / web/" does not name it, but `versus_runner.py` has no registry and T43 used `agents/modes.py`;
(3) the throw condition mirrors R-V08 as I read it in `pop/versus.py` (`_sword_meets`), not an
independent source; (4) full-suite interaction not run.
Touches the knowledge boundary or AI seat: yes (a new scripted AI-seat controller, baseline change: Evaluation Specialist gate applies per the brief; it reads only its own seat's observation and legal list).

## Student decision required
None.
