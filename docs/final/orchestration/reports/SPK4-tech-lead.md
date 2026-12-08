---
handoff_id: HO-SPK4-tech-lead
task_id: SPK4
date: 2026-12-08 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/SPK4.md@c69240f (main); reports/PT-7-p2-qa.md@09ba565 (gate/PT-7-p2-qa)
source_branch: task/SPK4
source_commit: 3412234821a08484564b0a7dfeb1883423baa5c3
reviewed_commit: n/a
verdict: n/a
---

# SPK4: tech-lead report

Status: done, with one existing-test contradiction needing sign-off (below).

## Work completed
Added the scripted bot `baseline-weapon-spk4` (decision #282): spk3 plus one rule. Against a guard it has seen knocked down and that is now up (after spk3's own 6-frame hold), it lunges instead of sweeping. A failing test was committed first (`tests/test_spk4_bot.py`, 10 failures against the base), then the bot. It reads only its own seat's observation (the same per-cell "seen knocked down" memory spk3 keeps); it never reads hearts. No engine change.

First attempt returned a bare LUNGE. That still looped at D1-c: a guard mirrors the rival's stance after a delay and blocks a same-height lunge (R-V05, R-V15). The final rule uses the base's own lunge path (change stance first if heights match, then lunge), minus the sweep.

## Paths
- New: `agents/lunge_aware.py` (subclasses spk3's executor, overrides `_attack` and one helper), `tests/test_spk4_bot.py`.
- Registration, explicit by name: `agents/modes.py` (`EXTRA_RIVALS` row, `make_controller` branch), `evaluation/controllers.py` (`LUNGE_AWARE`, `make_scripted` branch; `describe()` records `version spk4`, `bot_module agents.lunge_aware`).
- Scope: `git diff --name-only 09ba565..HEAD` is exactly the four files above (plus this report). `pop/**`, spk2, spk3, spk1, `agents/macros.py`, `baseline.py`, `versus_baseline.py`, `weapon_baseline.py`, `disguise_baseline.py` and `agents/rl/**`, `tools/rl/**` byte-identical to 09ba565 (tested). The QA strict xfails for spk2/spk3 are unchanged (8 still xfail).

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | New bot, new file, spk3 plus only the lunge rule | yes | `agents/lunge_aware.py`; test `spk4_overrides_only_the_attack_choice` |
| 2 | spk2, spk3, locked files, agents/rl byte-identical | yes | 8 per-file hash tests vs 09ba565; no older module imports the new one; `git diff` over `pop agents/rl tools/rl` empty |
| 3 | Registered explicitly, identity in artifacts | yes | `test_the_name_is_registered_resolved_and_recorded` (version spk4, module, not in menu `MODE_IDS`, not in other groups) |
| 4 | Failing test first: D1-a/D1-c loop ends decisively | yes | commit before the bot: 10 failed; after: 8 loop tests (D1-a, D1-c, both seats, stand-in and baseline-4) pass |
| 5 | 936-run harness, spk4 vs spk3, no new time-up guard loops | yes | below |
| 6 | V7-7, V7-8, F5La reported | yes | below |
| 7 | spk2/spk3 strict xfails stay; spk4 counterparts pass | yes | `tests/test_pt7_p2_qa.py` untouched (8 xfailed); counterparts in `test_spk4_bot.py` |
| 8 | Full suite once, clean tree, counts separated | yes | below |

## Harness comparison (QA's `loops.py`, base 09ba565, all starts x both seats x stand-in and baseline-4)
The 936 runs are 156 per bot x 6 bots. Only spk3 and spk4 were re-run (156 each); the other four bots are not affected by a new file. Raw TSVs (scratch, not committed): `/private/tmp/claude-501/s/244113509349/scratchpad/spk4/{spk3,spk4}.tsv`.

| | spk3 | spk4 |
| --- | --- | --- |
| time_up draws | 41 | 27 |
| runs with more than 30 guard attacks | 12 | 0 |
| most guard attacks in one run | 140 | 29 |
| teleports | 0 | 0 |
| won:A / won:B | 63 / 52 | 69 / 60 |

15 rows differ, all other rows identical:
- D1-a, D1-c, D1-a-B, D1-c-B x two opponents (8 rows): 72-73 attacks and 1800-frame draws become 10 attacks and decisive wins (frames 393-713).
- V7-7 B stand-in: 140 attacks, time_up 3600 -> 5 attacks, won:A at 436. V7-8 A stand-in: 139 attacks, time_up -> 9 attacks, won:B at 453.
- F5La A (stand-in and baseline-4): 73 attacks, time_up -> 8 attacks, won:B at 179.
- B2-c A and B2-c-B B stand-in: draw at 1200 -> decisive win at 965 (no longer a draw).
- I3-a B baseline-4: 14 -> 15 attacks, same winner, frame 299 -> 311 (the only run that got slower).
No new time-up and no new loop. The 27 remaining draws are identical to spk3's (guard attacks 0 to 9; they are not guard loops).

## Tests run
```
uv run --all-extras pytest -q -p no:cacheprovider -rf     (clean tree at 3412234, before this report was added)
2 failed, 4215 passed, 69 skipped, 50 xfailed, 10 warnings in 725.21s (0:12:05)
FAILED tests/test_pt7_p1_qa2.py::test_no_engine_files_changed_by_r2
FAILED tests/test_pt7_p1_spk2_bot.py::test_other_spk2_names_do_not_exist[baseline-weapon-spk4]
```
Separated against QA's 09ba565 run (2 failed, 4193 passed, 69 skipped, 50 xfailed):
- Failure 1, `r2`: the known INT-76-fix item (the diff of `pop/` against 3c6ebcd), unchanged and not caused by this task.
- Failure 2 is caused by this task (below). QA's second failure (M3 train hash, intermittent) did not recur.
- Passed +22 = the 22 new tests in `tests/test_spk4_bot.py`; skipped 69 and xfailed 50 unchanged.

## Findings
[minor] `tests/test_pt7_p1_spk2_bot.py:53` lists `baseline-weapon-spk4` among names that must not exist (it guarded against a spk4 being registered by accident). The brief requires registering that exact name, so this existing test must fail. I did not edit it: existing tests need Saad's approval. Sign-off needed (the same route as #264.6): drop `"baseline-weapon-spk4"` from that parametrize list. Nothing else changes.

Notes:
- The new rule keys on figure kind `guard`, which a disguised rival also shows (R-V18), so spk4 also lunges a disguised rival that it saw knocked down and that has risen. That matches what a seat can know; the bot is not told which is which.
- QA's loop counter shares one "last attack" across guards, so at multi-guard V7 starts it over-counts (67 at V7-8 A against 9 per guard in the harness). My V7-7/V7-8/F5La tests assert a decisive end only for that reason.

## Known limitations
Bot-only fix: it does not change the guard rule, so spk2 and spk3 still loop (kept on purpose). No retraining, no `--live`, no browser run. The Gate 2 question (is a second real hit too rare in duels) is untouched.

## Unresolved findings
The one existing-test contradiction above.

## Requested next action
Commit to review: 3412234821a08484564b0a7dfeb1883423baa5c3 on task/SPK4
What changed: new scripted bot `baseline-weapon-spk4`: spk3, but a risen (previously knocked-down) guard is lunged (stance changed first when heights match) instead of swept. Registered by name only; the engine and all older bots are untouched.
How to check it: `uv run --all-extras pytest -q tests/test_spk4_bot.py tests/test_pt7_p2_qa.py` (22 passed; 8 xfailed); `PYTHONPATH=. uv run --all-extras python <QA loops.py> baseline-weapon-spk3,baseline-weapon-spk4` for the table; single run: `inv.py tuning D1 D1-c A standin baseline-weapon-spk4`.
What I am unsure about: whether memory by cell is enough in rooms with several guards (V7 starts pass); the I3-a B slowdown (12 frames) is unexplained but harmless; sign-off on the one existing test.
Touches the knowledge boundary or AI seat: no (scripted baseline, reads only its own observation). Gate 2 applies: no, unless Saad wants spk4 evaluated as a baseline change (a baseline is listed under the Evaluation Specialist gate in CLAUDE.md, so the orchestrator should decide).

## Student decision required
none.

## Addendum: existing-test change (orchestrator ruling under #264.6)
- `tests/test_pt7_p1_spk2_bot.py::test_other_spk2_names_do_not_exist`, parametrize token: old `"baseline-weapon-spk4"` -> new `"baseline-weapon-spk5"`, with a CHANGED comment citing #282. Nothing else changed. Commit acf9835.
- Full suite once on a clean tree at acf9835:
```
uv run --all-extras pytest -q -p no:cacheprovider -rf
1 failed, 4216 passed, 69 skipped, 50 xfailed, 10 warnings in 713.79s (0:11:53)
FAILED tests/test_pt7_p1_qa2.py::test_no_engine_files_changed_by_r2
```
- Separated: the only failure is the known `r2` item (base predates INT-76). The spk4-name failure is gone (passed 4215 -> 4216). Skipped 69 and xfailed 50 unchanged. The minor finding above is resolved by this ruling.
