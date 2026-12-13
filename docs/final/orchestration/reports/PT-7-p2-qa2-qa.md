---
handoff_id: HO-PT-7-p2-qa2-qa
task_id: PT-7-p2-qa2
date: 2026-12-08 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: reports/SPK4-tech-lead.md@5a278d5 (task/SPK4; work 3412234, token fix acf9835); reports/PT-7-p2-qa.md@09ba565 (gate/PT-7-p2-qa); docs/final/orchestration/tasks/PT-7-p2-qa2.md (main)
source_branch: gate/PT-7-p2-qa2
source_commit: see the branch head (tests + report in one commit)
reviewed_commit: 5a278d59968396fe1215ebc854e4d17422cd4e3b
verdict: ACCEPT WITH NOTES
scope: re-check QA-PT7p2-1 with spk4 (fix cycle 1)
next_action: orchestrator Gate 3; Gate 2 decision for a new baseline; Saad to see the two notes
student_decision_required: no
---

# PT-7-p2-qa2: QA report (Gate 1, re-check)

Status: done. Verdict ACCEPT WITH NOTES: QA-PT7p2-1 is closed for spk4; no blocker or major finding; two notes for Saad.

Note on the file name: the brief asked for `reports/PT-7-p2-qa2.md`; the protocol names it `<TASK-ID>-qa.md`, so it is `PT-7-p2-qa2-qa.md`.

## Work completed
Re-ran my 936-run harness (`loops.py`, unchanged) with spk4 added: 7 bots x 156 = 1092 runs (all dev starts, both seats, stand-in and baseline-4). Wrote 11 new tests (`tests/test_pt7_p2_qa2.py`), checked scope and byte-identity against 09ba565, rechecked the intermittent M3 test, ran the full suite once.

## Paths
- `tests/test_pt7_p2_qa2.py` (new, mine). No production file or existing test touched.
- Scratch (uncommitted): `/private/tmp/claude-501/s/244113509349/scratchpad/qa2/{all.tsv,cmp.py,c2.py,full.txt}`.
- Scope, `git diff --name-only 09ba565..5a278d5`: `agents/lunge_aware.py`, `agents/modes.py`, `evaluation/controllers.py`, `tests/test_pt7_p1_spk2_bot.py`, `tests/test_spk4_bot.py`, the SPK4 report. Nothing in `pop/`, `agents/rl/`, `tools/rl/`, `render/`, `server/`, `web/`, `.github/`, `ci/`.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | QA-PT7p2-1 closed for spk4; harness rerun with spk4; no new time-up guard loops | yes | table below. spk4: 0 runs with more than 30 guard attacks (spk3 12, spk2 12), max 29 (spk3 140, spk2 185). 27 time_up draws, all also draws for spk3 on the same start, none with more than 9 guard attacks, so none is a guard loop. No spk4 draw that spk3 did not also draw |
| 2 | spk4 vs spk3 and the other bots compared | yes | below. The other six bots' 936 rows are identical to my previous head run (0 diffs), so spk4 changed nothing for them |
| 3 | spk4 = spk3 + only the rising-guard rule (+ stance change); no engine change; spk1/2/3, locked files, agents/rl, tools/rl byte-identical | yes | `git diff 09ba565..5a278d5` over `pop agents/rl tools/rl` empty; my `test_spk2_and_spk3_sources_are_byte_identical...` passes; TL's 8 hash tests pass; TL's `spk4_overrides_only_the_attack_choice` passes (executor overrides only `_risen_guard`, `_attack`); I read the 58-line module: it calls `super()._attack` first (so the hold-back still applies) and only replaces SWEEP |
| 4 | spk5 token edit is the only existing-test change, a #282 direct contradiction | yes | `git diff -U0 09ba565 5a278d5 -- tests/test_pt7_p1_spk2_bot.py`: one line removed (`baseline-weapon-spk4` in the parametrize), one added (`...-spk5`), plus a 2-line comment citing #282; no other existing test file changed (`test_pt7_p2_qa2.py::test_the_only_existing_test_changed...`). The old test asserted that spk4 must not exist; #282 requires it: a direct contradiction, signed off under #264.6 as the TL recorded |
| 5 | Strict xfails for spk2/spk3 remain; spk4 counterparts pass | yes | `tests/test_pt7_p2_qa.py` untouched; `pytest tests/test_spk4_bot.py tests/test_pt7_p2_qa.py`: 49 passed, 8 xfailed (xfailed strictly, not xpassed) |
| 6 | Intermittent M3 test rechecked: several isolated runs + one full suite, no other suite running | yes | 4 isolated runs passed (6.7, 3.7, 4.2, 4.2 s); the whole file passed (4 passed); full suite: it passed. No other pytest was running (`pgrep` empty before each run) |
| 7 | Full suite once on a clean tree; only known failure is `test_no_engine_files_changed_by_r2` | yes | below |
| 8 | Stance-change-before-lunge checked; disguised-rival side effect checked, as findings for Saad | yes | N1 and N2 below (not defects; neither contradicts #282) |

## Harness results (1092 runs; the 156 starts x seat x opponent rows per bot)
| bot | draws (time_up) | runs with >30 guard attacks | max attacks | teleports | won:A / won:B |
| --- | --- | --- | --- | --- | --- |
| versus-baseline | 19 | 1 | 52 | 0 | 79 / 58 |
| baseline-weapon | 19 | 1 | 52 | 0 | 74 / 63 |
| baseline-disguise | 20 | 1 | 52 | 0 | 78 / 58 |
| spk1 | 32 | 1 | 52 | 0 | 67 / 57 |
| spk2 | 42 | 12 | 185 | 0 | 57 / 57 |
| spk3 | 41 | 12 | 140 | 0 | 63 / 52 |
| **spk4** | **27** | **0** | **29** | 0 | 69 / 60 |

Totals: 200 draws over the 1092 runs = 173 (previous six-bot head run, 936 runs) + 27 (spk4). The base engine (8babd41) had 162 draws in 936. spk4 vs spk3: 15 rows differ, same as the TL listed: D1-a, D1-c, D1-a-B, D1-c-B x two opponents (8 rows: 72-73 attacks and 1800-frame draws become 10 attacks and a decisive win, frames 393 to 713); V7-7 B and V7-8 A stand-in (140/139 attacks, 3600-frame draw, to 5 and 9 attacks and a win by 436 and 453); F5La A x two opponents (73 attacks, draw, to 8, win at 179); B2-c A and B2-c-B B stand-in (draw at 1200 to a win at 965); I3-a B baseline-4 (14 to 15 attacks, 299 to 311 frames, same winner: the only slower run). Numbers match the TL's table independently.

## Tests run
```
uv run --all-extras pytest -q -p no:cacheprovider tests/test_pt7_p2_qa2.py
11 passed

uv run --all-extras pytest -q -p no:cacheprovider tests/test_spk4_bot.py tests/test_pt7_p2_qa.py
49 passed, 8 xfailed

uv run --all-extras pytest -q -p no:cacheprovider -rf     (gate/PT-7-p2-qa2 = 5a278d5 + my test file; no other suite running)
1 failed, 4227 passed, 69 skipped, 50 xfailed, 10 warnings in 720.01s (0:12:00)
FAILED tests/test_pt7_p1_qa2.py::test_no_engine_files_changed_by_r2
```
Separated: the single failure is the known `r2` item (diff of `pop/` against 3c6ebcd, fixed on experiment/scroll by INT-76), not caused by this task. Versus the TL's run at acf9835 (1 failed, 4216 passed, 69 skipped, 50 xfailed): +11 passed = my 11 new tests; skipped 69 and xfailed 50 unchanged; 0 skipped by me. M3 train hash did not fail.

## Findings (none reproduced as defects)
[note] N1 stance change before the lunge (`agents/lunge_aware.py:46-50`). When heights match, the bot changes stance (STANCE_UP unless the guard is already high, else STANCE_DOWN) and lunges on a later decision. This costs at least one decision (6 frames) per approach, which is the only reason I3-a B was 12 frames slower; the guard then mirrors stance after its delay, so the stance change is a gamble on timing, not a guarantee. It did not produce a loop in any of the 156 spk4 runs (max 29 attacks). Verified by unit tests (`test_stance_change_comes_before_the_lunge_when_heights_match`). Consistent with #282 (it reuses the base bot's own lunge path).
[note] N2 disguised-rival side effect (`agents/lunge_aware.py:36-37`). The rule keys on `kind == "guard"`, which a disguised rival also shows (R-V18), and on the per-cell "seen knocked down" memory. So spk4 lunges a risen disguised rival it saw knocked down, where spk3 would sweep. Reproduced at unit level (`test_finding_for_saad_...`); the bot learns nothing hidden (it reads only its own seat's observation; `test_spk4_source_reads_no_private_state`). It does not contradict #282 ("lunge a risen guard"). For Saad: acceptable (a bot that cannot tell them apart treats both alike) unless he wants a distinct behaviour for a disguised rival. Not exercised at game level: the harness has no start where a disguised rival is knocked down and rises opposite spk4.
[note] N3 the spk4 draws that remain (27) are the same starts as spk3's non-loop draws (guard attacks 0-9). Not a guard loop; they are not attributable to this task.

## Known limitations
spk2 and spk3 still loop on the engine (kept on purpose, strict xfails remain). Gate 2 question (is a second real hit too rare in duels) untouched. If Saad wants a rule or monitor change instead, spk4 does not decide that.

## Not checked
Not run: a disguised-rival game-level scenario (N2), the TR-2 pipeline, `--live`, browser. A baseline change is listed under the Evaluation Specialist gate in CLAUDE.md; whether spk4 needs it is the orchestrator's call.

## Unresolved findings
None blocking. Notes N1, N2, N3 only. M2 (intermittent M3 test): in this cycle it passed in 4 isolated runs, 1 whole-file run and the full suite (it failed once in my earlier cycle's full run, and not in the TL's two). Still unexplained; keep an eye on it at Gate 3.

## Requested next action
Orchestrator: Gate 3 / decide on Gate 2 for the spk4 baseline; show N2 to Saad.

## Student decision required
None.
