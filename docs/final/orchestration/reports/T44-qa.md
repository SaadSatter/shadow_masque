---
handoff_id: HO-T44-qa
task_id: T44
date: 2026-12-03 (ET)
from: qa
to: evaluation-specialist
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/T44-tech-lead.md@cbc6c9d
source_branch: gate/T44-qa
source_commit: the branch head that adds this file
reviewed_commit: cbc6c9d
verdict: ACCEPT WITH NOTES
---

# T44 QA (Gate 1)

Checked out `gate/T44-qa` from cbc6c9d (confirmed with `git rev-parse HEAD`). Load average 11.3 at the start (shared machine); no timing-sensitive result below.

## Verdict: ACCEPT WITH NOTES
No blocker or major finding reproduced. Full suite not run (orchestrator holds the slot, #190).

## Acceptance criteria -> evidence
| # | Criterion | Met | Evidence |
| --- | --- | --- | --- |
| 1 | pickup, armed fight, throw, retrieve | Met | My probe (seeds 5 and 9, a different start from the tech lead's): A disarmed, sword five cells ahead, B in another room. baseline-weapon first DOWN at frame 18, armed 67 frames, `won:A`; baseline-4 armed 0 frames, `draw:time_up`. Dev tests for throw, no-throw-into-block and sweep pass. |
| 2 | baseline-4 / baseline-disguise byte-identical | Met | `git diff 07a141e..cbc6c9d` shows no change to `agents/versus_baseline.py`, `disguise_baseline.py`, `baseline.py`, `macros.py`, `agents/rl`, `pop/`. My `test_frozen_files_equal_the_base_commit_byte_for_byte` (9 files read from the base commit) passes; the dev's 4 source-hash and 8 trace-identity tests pass. |
| 3 | No engine/observation/macro/action-contract change | Met | Same diff; `MACROS`/`RESERVED` asserted unchanged (`test_macro_vocabulary_unchanged`). See ruling 1. |
| 4 | Own-observation only | Met | I injected junk keys (`_seed`, `_other`, `_trap_owner`, `_game_state`, `_rooms`) into every observation: inputs identical to the clean run (`test_hidden_keys_in_the_observation_change_nothing`). The dev's import-allowlist and key-spy tests pass. The module imports only `agents.*` and `pop.seats.WAIT`. |
| 5 | Selectable by name, defaults unchanged | Met | `RIVAL_IDS` gains it, `MODE_IDS` stays 3 (`test_default_rival_ids_and_modes_unchanged`); server `--rival` choices come from `RIVAL_IDS`; `web/bridge.RIVALS` and `keys.js` `?play=`/`?rival=` (node tests ran, not skipped). |
| 6 | In `AGENT_MODULES`; archive loads it | Met | Dev test passes. I also built `web/dist` and loaded `?play=baseline-weapon` in headless Chromium (below). |
| 7 | Distinct vs baseline-4, tuning/validation only | Met | Dev evidence (3 of 3 differ) plus my probe. No heldout/H7: `test_committed_evidence_names_no_heldout_or_h7`; helpers read only `tuning*`/`validation_b.json` and synthetic starts. |
| 8 | 2-3 recorded episodes, >=2 differ | Met | `evidence/T44/episodes.json` replays exactly (dev test passes); 3 of 3 differ. |
| 9 | Arena same-hash note | Met | Reported in the handoff (1 hash over seeds 0-3, both pairings); I did not re-derive it. |

## Real browser
Built with `python3 tools/web/build.py --out <scratch>`, served with `http.server`, loaded `/?play=baseline-weapon` in cached Playwright 1.49.1 plus Chromium headless shell 1255. Result: status `ready`, no console or page errors, the page shows the label "Baseline, weapon specialist (scripted)", and the frame counter advanced 1 to 38 with D held. The game ran against the weapon rival inside Pyodide, so `agents/weapon_baseline.py` was imported from `game.zip`. Screenshot: `docs/final/orchestration/evidence/T44/browser-baseline-weapon.png`. Pyodide and Phaser come from the CDN, so this needed network. The stock `smoke.cjs` was not run (it hard-codes `?play=baseline`); I used my own equivalent script.

## Rulings on the two flags
1. **`fetch` on FOLLOW is not a CQ-1 change.** `MACROS` and `RESERVED` are byte-identical to the base and asserted. `agents/macros.py` documents that a policy's `params` "may carry `suspects` and any executor parameter", and the stock executor already reads `direction`, `side`, `keep` and `prefer` that way. The seat interface is `decide(obs, legal) -> input`: a seat submits only legal raw inputs, never macros or params. The PPO policy's action space does not contain `fetch`, and the stock `MacroExecutor` ignores it, so nothing a seat can submit changed. DRAW, THROW, DOWN and SWEEP are existing inputs. Note: it is a scripted-only executor parameter, now documented in MACROS.md; if CQ-1 later freezes the parameter set, record it.
2. **`agents/modes.py` edit is registration only.** The diff is 4 lines: one `EXTRA_RIVALS` row and an `if m.id == "baseline-weapon"` branch in `make_controller` that calls `make_weapon_baseline()`. The other non-module edits (`web/bridge.py`, `web/keys.js`, `server/__main__.py` help text, `tools/web/build.py` module list) are also registration. Confirmed.

## Failing-tests-first
351b048 adds only `tests/test_t44_baseline_weapon.py` and `tests/test_t44_support.py` before the module (60a6dbc). The byte-identity pins were green then by design; the behaviour tests could only fail (module missing). I did not re-run 351b048.

## Skips (5), itemised
Targeted run: `208 passed, 5 skipped, 1 warning in 49.67s` (the handoff's file list). All five are missing optional packages in this worktree venv; none is a T44 test:
1. `tests/test_gate_t14_qa_bridge.py:185`: no `yaml`
2. `tests/test_web_build.py:122`: no `PIL.Image`
3. `tests/test_t22fix1_server_play.py:36`: no `pygame`
4. `tests/test_t22fix1_server_play.py:46`: no `pygame`
5. `tests/test_t22fix1_server_play.py:56`: no `pygame`

The tech lead's claim that they are existing, non-T44 skips is correct. The pygame server-play and PIL art checks were not exercised here; the orchestrator's full-suite run in a full environment should cover them. The one warning is the existing PPO-weights encoder notice.

My own tests: `uv run pytest -q tests/test_t44_qa.py` gives `16 passed` (9 frozen files, vocabulary, hidden-key injection, determinism for both seats and for a reused controller, legal-list fuzz, evidence hygiene, defaults).

## Findings
| id | sev | finding |
| --- | --- | --- |
| N1 | minor | `agents/weapon_baseline.py` `ARM_RANGE = 8`: the rival is visible only within 4 columns (#155), so the earlier draw is inert. Probe: armed rival 7 cells away, both controllers first DRAW at frame 78. The handoff discloses this. The style difference comes from fetch, throw and sweep. |
| N2 | minor | Throws are rare in full duels (V7: traces differ in 3 of 16 runs). Disclosed. The Evaluation Specialist should judge whether this is enough diversity for the pool. |
| N3 | note | The fetch rule skips a sword with a standing figure between seat and sword; disclosed. |
| N4 | note | `smoke.cjs` is hard-wired to `?play=baseline`, so CI has no browser coverage of the new name. Not required by the brief (the archive-load test is). |

## Not checked
Full suite (slot held, #190); the arena same-hash claim; win rate against the PPO policy (not asked); re-execution of 351b048; the stock `smoke.cjs`; the three skipped dependency areas (yaml, PIL, pygame).

## Requested next action
Evaluation Specialist gate (baseline change), then Gate 3. No defect handoff (no REJECT).
