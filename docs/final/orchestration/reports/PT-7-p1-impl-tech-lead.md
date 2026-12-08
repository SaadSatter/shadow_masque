---
handoff_id: HO-PT-7-p1-impl-tech-lead
task_id: PT-7-p1-impl
date: 2026-12-08 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-7-p1-impl.md@f0e5c6e (main); reports/PT-7-p1-prep-tech-lead.md@b4f1a10 (origin/task/PT-7-p1-prep); DECISIONS-2026-11-28.md #248, #250, #251, #254, #259, #264, #266, #268, #270 to #274@5dce0af (main)
source_branch: task/PT-7-p1-impl
source_commit: ddd289c (last work commit; base be6afaf)
reviewed_commit: n/a
verdict: n/a
scope: PT-7 part 1 engine rules (a, b, d, e), the new sword bot baseline-weapon-spk2, test updates inside #266 D4 / #270, rows and spec
next_action: QA on ddd289c, then Gate 2 (Evaluation Specialist); PT-7 part 2 (guards) is the orchestrator's to dispatch
student_decision_required: yes (one finding, below)
---

# PT-7-p1-impl: Tech Lead report

Status: done. Branch `task/PT-7-p1-impl` from `origin/experiment/scroll` be6afaf (merge commit of PR #74). No squash, no rebase. No paid call, no training, no H7.

## Work completed
- Failing tests first (f690d5f, 007808a), then the engine (e94b5d0), the bot (e44ea96), and the mechanical test updates, rows and spec (ddd289c).
- `pop/versus.py` only, `Duel` and `Rival` (nothing in `Game`):
  (a) a body with `knocked_down > 0`, rival or guard, is protected: a lunge on it is spent (resolved, no effect, no recoil on the attacker); a kick or sweep on it is spent (no counter refresh, no cancel, no roll, no drop); a thrown sword is harmless and rests where it met the body (no hit on a rival, no `knock_out()` on a guard). Hazards are untouched.
  (b) the guaranteed kick disarm is gone. On each applied kick or sweep on a `Rival`: `cancel`, then if its sword is `drawn` one `rng.randrange(4) == 0`, on success `drop_sword(behind=True)` (its `choice((1, 2))` follows), then the knockdown. No draw for a sheathed, unarmed or disguised rival (none is `drawn`), for a guard, or for a blocked kick or sweep.
  (d) the R-V07 disarm needs `not other.knocked_down` (#273 "Block it while down"); a queued stance change is otherwise untouched.
  (e) the counter stays 10; the documented protection is 9 contact frames (a spy test on `_contacts` asserts it).
- Simultaneous kick and lunge: today's effect order kept (#273). One consequence I decided: effects are decided on the frame's start state, so two kicks or sweeps decided in the same frame would both apply. The second now sees `knocked_down` already set and is refused (no second roll). Documented in R-V12.
- New bot `baseline-weapon-spk2` in the new file `agents/protected_aware.py`: `baseline-weapon-spk1` plus no LUNGE or SWEEP at a figure whose posture is `knocked_down` (executor `_attack` waits; policy `_favours` is false for a knocked-down guard; a STRIKE whose only suspects are knocked-down figures becomes WAIT). Registered in `evaluation/controllers.make_scripted` (version `spk2`, `bot_module agents.protected_aware` written into artifacts by `describe`) and in `agents/modes.py` (`EXTRA_RIVALS`, `make_controller`). `PROTECTED_AWARE` is a separate tuple, so `SPIKE_AWARE` (the spk1 tests) and `SPECIALISTS` are unchanged. The locked files, `agents/weapon_baseline.py` and `agents/spike_aware.py` are byte-identical to be6afaf (a test hashes them against the base commit); `agents/rl/**` is untouched and a test checks nothing there imports the new module.

## Paths
Changed: `pop/versus.py`; new `agents/protected_aware.py`; edited `agents/modes.py` and `evaluation/controllers.py` (registration, as the brief says "via make_scripted"; neither is in the plan's file list, so QA should look at them); `docs/RULE_SOURCE_MAP.md` (R-V07, R-V10, R-V11, R-V12 rewritten; new R-V-PT7a roll, R-V-PT7b notes, R-V-PT7c bot; placeholder ids), `docs/final/VERSUS_SPEC.md` (R-V07, R-V10 to R-V12).
Tests, new: `tests/test_pt7_p1_protected_body.py` (26), `tests/test_pt7_p1_spk2_bot.py` (17, one of them xfail), `tests/test_pt7_p1_spk2_counterparts.py` (2 xfail pending, 1 pass).
Tests, edited: `tests/test_swordplay.py` (the 2 contradicting functions), `tests/test_t44_qa.py` and `tests/test_t44c1_qa.py` (`VERSUS_REPIN` f6d20e6 -> e94b5d0, history in a comment), `tests/test_M3_qa_equivalence.py` (GOLDEN train, updates and rows regenerated, greedy unchanged, old values in a comment; `test_M3F_followups` reads the same GOLDEN), `tests/test_t43_baseline_disguise.py` and `tests/test_t44_baseline_weapon.py` (new `*_TRACES_PT7` dicts, PT6 dicts kept as history; only the 2 keys that changed differ), `tests/conftest.py` (`PRE_PT7_HISTORY`, 4 ids, reasons, skip marker; same mechanism as #271).

## Acceptance criteria → evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Failing tests first | yes | f690d5f: 13 of 26 failed on the be6afaf engine (the other 13 pin behaviour that stays); 007808a: 3 of 13 failed |
| 2 | (a) protected body | yes | `test_pt7_p1_protected_body.py`: lunge, kick, sweep, thrown sword, guard stab, downed guard |
| 3 | (b) 25 percent roll, order, no guaranteed disarm | yes | scripted-rng tests assert the call log `[randrange(4), choice((1, 2))]`; one test against `random.Random(3)` |
| 4 | (d) disarm needs a not-downed disarmer | yes | control (a standing defender disarms) and the downed-defender test |
| 5 | (e) 9 contact frames | yes | spy test; constant stays 10 |
| 6 | Kick + lunge keeps today's order | yes | determinism test; no reordering code |
| 7 | spk2 bot, locked files unchanged | yes | `test_pt7_p1_spk2_bot.py`: byte hashes vs be6afaf, no LUNGE or SWEEP at a held-down body, spk1 control still strikes |
| 8 | Change only the 2 direct contradictions | yes | `test_swordplay.py`: the lunge test renamed and flipped (hp stays 3), the dive-kick test split into a successful and a failed roll |
| 9 | D4-kind: re-pin, goldens, hashes, old values kept | yes | see Paths |
| 10 | Competence failures to history with reasons, bars unchanged, pending spk2 counterparts | yes | 4 ids in `PRE_PT7_HISTORY`, thresholds untouched; counterparts only for the 2 weapon-bot ids (disguise and baseline-4 are not spk2 scope, #273) |
| 11 | RULE_SOURCE_MAP rows | yes | placeholder ids R-V-PT7a to c |
| 12 | Full suite once on a clean committed tree | yes | below |

## Tests run
Environment: the main checkout's `.venv` (the worktree has none); no `uv`; machine load about 5; one pytest at a time.
```
.venv/bin/python -m pytest -q -p no:cacheprovider -rf     (tree clean at ddd289c)
4115 passed, 65 skipped, 41 xfailed, 10 warnings in 407.51s (0:06:47)
```
Separated: passed 4115; skipped 65; xfailed 41; excluded 0; failed 0. Of the skips, 4 are the new `PRE_PT7_HISTORY` ids (a skip is not a pass) and 26 are the earlier `PRE_PT6_HISTORY`; the rest are older. Of the xfails, 3 are new: 2 pending spk2 counterparts (`run=False`) and 1 finding (below).

Exploratory run, not the reported result: a full run on e44ea96 with the doc edits still uncommitted listed 19 failures: 4 M3 goldens, 3 ledger tests that refuse a dirty tree (they passed on the clean tree), 2 `pop/versus.py` pins, 6 fixed-seed hash ids (t43 two, t44 four), 4 competence ids (t43 two, t44c1 two). The 2 swordplay contradictions had been fixed before it. All 19 are accounted for in Paths; none was a surprise against the prep inventory.

## Findings
[major] The new bot still sweeps in a chain at V7-2 seat B: 194 sweeps against the historical bound of 150 (spk1: 513; historical weapon bot: 3). At V7-7 seat B the picture is the intended one: spk1 457, spk2 12. spk2 no longer strikes a protected body; it sweeps the baseline-4 stand-in again each time it rises, unarmed. Reproduce: `tests/test_pt7_p1_spk2_bot.py::test_the_new_bot_sweep_chain_at_v7_2_seat_b_is_a_known_finding` (xfail, non-strict, reason in the decorator). I did not change the bot, because #273 limits spk2 to "no strike on a protected downed body". This is a consequence of the rules (a body that has just risen can be swept again at once, and a sweep needs no sword), not an engine defect. Gate 2 should check whether it is a stun lock for the AI seat too.
[minor] Two attackers on one standing body in one frame is tested for determinism only, not a specific result (none was specified, #273).
[minor] Leak coverage is the observation key sets after a roll and a downed guard's posture. No observation field was added, so nothing new is observable, but there is no dedicated downed-disguised-rival versus downed-guard comparison beyond the existing disguise tests, which pass.
No other findings. Checked: no change to the observation schema, macros or legal actions; `pop/` still does not import pygame (suite).

## Known limitations
- The roll draws on the duel rng, so every duel with a kick or sweep on a drawn rival has a shifted RNG stream and older traces replay differently. Same seed and actions still replay identically. Older evidence must be labelled pre-PT-7.
- The 4 competence tests moved to history have no passing replacement; the spk2 counterparts are pending until the final re-measurement (#270).
- The regenerated M3 digests and fixed-seed hashes are consistency pins, not rule assertions.
- `tests/conftest.py`, `agents/modes.py` and `evaluation/controllers.py` were edited. If the orchestrator reads the permitted paths narrowly, those three need a ruling.

## Unresolved findings
The V7-2 seat B sweep chain above.

## Requested next action
QA on `task/PT-7-p1-impl` @ ddd289c (read this report at its own commit), then the Evaluation Specialist for Gate 2 (the AI seat's gameplay dynamics change: re-measure TR-2 and the baselines, keeping historical and revised rules separate, on an idle machine). PT-7 part 2 (guards) is excluded here.

## Student decision required
Whether the V7-2 seat B sweep chain of `baseline-weapon-spk2` is acceptable for a development opponent, or whether spk2 should also hold back from sweeping a body that has just risen. Not answered here.
