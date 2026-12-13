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

---

# r2 (decisions #275, #276): `baseline-weapon-spk3`

consumed: docs/final/orchestration/tasks/PT-7-p1-spk2r.md@377e61e (incl. "Amendment (#276)")
source_branch: task/PT-7-p1-impl (worked on local branch `local/PT-7-p1-r2`, base 3c6ebcd)

## What changed
- spk2 is NOT modified. I first implemented the hold-back in `agents/protected_aware.py` (before #276 arrived), then restored it: `git diff 3c6ebcd -- agents/protected_aware.py` is empty, and a test pins its bytes to 3c6ebcd. The intermediate commits stay in history (no rewrite); the revert commit is explicit.
- New bot `baseline-weapon-spk3` (`agents/hold_aware.py`, version `spk3`, registered in `agents/modes.py` and `evaluation/controllers.py` as `HOLD_AWARE`; `describe()` records `version=spk3`, `bot_module=agents.hold_aware`). It is spk2 plus one rule: after a figure seen knocked down is seen standing again at the same cell, no LUNGE or SWEEP at it for `HOLD_FRAMES = 6`. The rise falls between two decisions, so the executor counts decisions: a strike is allowed once `(k-1) * 6 >= 6`, so at least 6 frames have passed (6 to 11 in practice, k = 2).
- Why 6: not from results. A sweep takes 6 frames (`SWEEP_FRAMES`), the bot decides every 6 frames, and the engine gives a risen body no invulnerability (R-V06's 12 frames follow a hit, not a knockdown). One decision interval is the smallest non-zero hold; a test asserts `0 < HOLD <= INVULNERABLE_FRAMES` and `HOLD == SWEEP_FRAMES`. I did not try other values, so "smallest that removes the chain" is argued, not swept; the only measurement is that 6 does.
- The spk2 test that asserted `baseline-weapon-spk3` does not exist now names `baseline-weapon-spk4` (existing test of this task, one-token edit).
- Test order: the failing tests (hold-back, V7-2 B) were committed first against spk2 and watched failing; after #276 they were moved to `tests/test_pt7_p1_spk3_bot.py` against the new bot. The spk3 file was written after the spk3 code, not before it, so spk3's own failing-first is by the earlier spk2 commit only.

## Side by side, spk2 vs spk3 (`uv run python -m tools.pt7_spk_survey`)
All 39 development starts (tuning, tuning_ledge, validation_b) x seats A and B x opponents stand-in and baseline-4 = 156 runs per bot, full 3,600-frame limit, seed 0. Never held-out or H7. Per-run TSV is regenerable with the tool; not committed.

| Measure | spk2 | spk3 |
| --- | --- | --- |
| Max sweeps in one run (bound 150, not lowered) | 194 (V7-2 B b4) | 138 (V7-7 B stand-in) |
| Runs over 150 | 3 (194 V7-2 B b4; 185 V7-7 B stand-in; 182 V7-8 A stand-in) | 0 |
| Time-limit draws | 35 | 34 |
| Wins (either seat) | 121 | 122 |
| Lunges issued | 204 | 210 |
| Knockdowns made | 352 | 131 |
| Hearts landed on the opponent | 295 | 293 |
| Hearts taken | 114 | 118 |
| Runs with no sweep and no lunge | 55 | 55 |
| Runs with 20 or more knockdowns | 1 | 0 |

136 of 156 runs are identical in sweeps, lunges, knockdowns, hearts and result. The 20 that differ are listed by the tool; in the chain cases (V7-2 B b4: 194 sweeps, 194 knockdowns, draw -> 10 sweeps, 10 knockdowns, win for the bot) the chain is gone and the duel ends. In several other runs the hold shifts timing and the winner flips (for example tuning D1-c seat A b4 and V7-1 seat A b4: A wins under spk2, B under spk3; B2-b and V7-7 A b4 flip the other way). Engagement overall is unchanged: hearts landed 295 -> 293, lunges 204 -> 210. Fastest repeat knockdown: 18 frames under spk2 in most runs, 18 to 42 under spk3 (a knockdown lasts 10).
Honest caveats: 55 runs of both bots never strike at all (stand-in start far away, or unreachable), and the 34 time-limit draws of spk3 are mostly those plus the three non-knockdown sweep-at-stand-in runs (V7-7 B and V7-8 A stand-in at 138 and 137 sweeps, F5La at 73, no knockdowns, no hits): spk3 is under the bound there but still sweeps for most of the run. Those are not a chain of knockdowns; they were already so under spk2 (185, 182, 97) and spk3 only trims them. Not fixed (out of scope of the correction, and 138 is close to 150).

## Disguised rival with a drawn sword (#276)
Reachable. A disarmed rival can TAKE a downed guard's uniform (TAKE sheathes only a sword it holds), walk onto its dropped sword and pick it up with DOWN: `_pickup` sets `sword = "drawn"` and does not clear `disguised` (`BREAKS_DISGUISE` has no pickup). A kick or sweep on that rival then makes the PT-7 disarm roll like any drawn rival; the rival drops the sword and stays disguised. The brief said to test "no disarm roll occurs" if reachable. The engine does roll, so I did not change it (no new disguise mechanics): `tests/test_pt7_p1_disguised_drawn.py` has a reachability test, a characterisation of today's roll, and the "no roll" test as a strict xfail for Saad's decision. Noted in `docs/RULE_SOURCE_MAP.md` row `R-V-PT7d`. Related existing gap, not fixed: R-V21 lists drawing as breaking the disguise, but a pickup-draw does not.

## Historical replay note
Added to the end of `docs/final/VERSUS_SPEC.md` and `R-V-PT7d`: PT-7 changes RNG consumption, so pre-PT-7 traces and recordings do not replay on the current engine; preserved with their engine references; nothing regenerated.

## Tests (clean committed tree, shared `.venv` python because this worktree's `uv` env lacks numpy)
```
.venv/bin/python -m pytest -q -p no:cacheprovider -rf
4129 passed, 65 skipped, 42 xfailed, 10 warnings in 421.76s (0:07:01)
```
Separated: passed 4129; skipped 65; xfailed 42; excluded 0; failed 0. Against 3c6ebcd (4115 / 65 / 41): +14 passed, +1 xfail (the strict no-roll xfail). The two `test_qa_T08_probes` ledger failures seen in an earlier exploratory run were not in this one; that earlier run was on a mid-state with uncommitted-tree ledger checks and is not the reported result. The two pending spk2 counterparts and the V7-2 spk2 xfail from 3c6ebcd are unchanged.

## Scope
`git diff --name-only 3c6ebcd..HEAD`: `agents/hold_aware.py`, `agents/modes.py`, `evaluation/controllers.py`, `docs/RULE_SOURCE_MAP.md`, `docs/final/VERSUS_SPEC.md`, `tests/test_pt7_p1_spk3_bot.py`, `tests/test_pt7_p1_spk2_bot.py` (token edit), `tests/test_pt7_p1_disguised_drawn.py`, `tools/pt7_spk_survey.py`, this report. Locked files, spk1, spk2 and `weapon_baseline.py` are byte-identical to 3c6ebcd.

## Unsure
- 6 frames is argued from timing and verified to work, not swept; spk3 trims but does not remove the 138-sweep stand-in runs.
- The spk2 counterpart pending tests still name spk2; whether they should now follow spk3 is the orchestrator's call.
- Gate 2: yes (AI-seat gameplay dynamics for a scripted opponent; baseline version added).
