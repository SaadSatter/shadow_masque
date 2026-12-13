---
handoff_id: HO-PT-7-p1-qa2
task_id: PT-7-p1-qa2
date: 2026-12-08 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
consumed: docs/final/orchestration/reports/PT-7-p1-impl-tech-lead.md (r2 section) @ dab7c21 on task/PT-7-p1-impl; brief docs/final/orchestration/tasks/PT-7-p1-qa2.md @ 41cd371 (main)
reviewed_commit: dab7c21d459369831bd15585e8b5afacde379576
source_commit: see branch head of gate/PT-7-p1-qa2
verdict: ACCEPT WITH NOTES
next_action: Gate 2 (Evaluation Specialist) on spk3; Saad to rule on the disguised+drawn roll and the R-V21 gap
---

# PT-7-p1-qa2: QA of r2 (spk3, disguised+drawn, replay note)

## Acceptance criteria -> evidence
| # | Criterion | Met | Evidence |
| --- | --- | --- | --- |
| 1 | spk2 byte-identical to 3c6ebcd, incl. reverted commits | yes | blob hash of `agents/protected_aware.py` f85cdf2d = 3c6ebcd blob; `git diff 3c6ebcd 826da3a / 787125f / HEAD -- agents/protected_aware.py` empty (the d6eaa48 hold-back commit was reverted by 787125f). Test `test_spk2_blob_is_unchanged...` |
| 2 | spk3 = spk2 + only the hold-back | yes | `HoldAwareWeaponExecutor` overrides exactly reset, step, _just_risen, _attack; Baseline subclass has no own members (test) |
| 3 | HOLD_FRAMES justification | yes (argued, not swept) | 6 == SWEEP_FRAMES == decision interval, <= INVULNERABLE_FRAMES; the Tech Lead states it was not swept |
| 4 | Registration and identity | yes | `make_scripted`, `modes.make_controller`, describe() = spk3 / agents.hold_aware; not in SPIKE_AWARE, PROTECTED_AWARE, SPECIALISTS |
| 5 | Survey rerun, all dev starts, both seats | yes, reproduced exactly | my run of `tools.pt7_spk_survey`: 156 runs per bot. spk2 max 194 sweeps (V7-2 B b4), 3 runs >150, 35 draws, 352 knockdowns, 204 lunges, 295 hearts landed, 114 taken, 55 no-strike, 1 run >=20 knockdowns. spk3 max 138 (V7-7 B stand-in), 0 >150, 34 draws, 131 knockdowns, 210 lunges, 293 landed, 118 taken, 55 no-strike, 0 >=20. All identical to the report. Bot wins (own seat): 96 vs 95 |
| 6 | 138/137 stand-in runs and 55 no-strike runs | scrutinised, see Notes | |
| 7 | Disguised+drawn reachable, no engine change | yes | `git diff 3c6ebcd..dab7c21` empty for pop/ render/ server/ web/ play.py evaluate.py tools/rl. Reproduced by real actions (TAKE then DOWN pickup; only the prior disarm state set directly): disguised stays True, sword drawn; a sweep on it makes the randrange(4) roll and drops the sword. R-V21 gap confirmed (`BREAKS_DISGUISE` lacks pickup) |
| 8 | Replay note, no evidence regenerated | yes | note at end of VERSUS_SPEC.md and row R-V-PT7d; the diff touches no evidence or traces directory |
| 9 | Edited spk2 test one-token change legitimate | yes | spk3 -> spk4 in a does-not-exist parametrisation; spk3 now exists, intent unchanged |
| 10 | Full suite once, clean tree | yes | below |

## Tests
Full suite on clean committed tree dab7c21 (shared .venv):
`4129 passed, 65 skipped, 42 xfailed, 10 warnings in 415.85s`. Separated: passed 4129; skipped 65; xfailed 42; excluded 0; failed 0. Matches the Tech Lead's counts. (My untracked QA file was created after collection began; it is not in this count.)
My new `tests/test_pt7_p1_qa2.py`, run alone: `7 passed in 16.40s` (structure, spk2 blob, hold constant, 156-run generalisation with bound 150 and engagement floors, two disguised+drawn reproductions, no-engine-change diff). Not in the full-suite count; the next full run will be 4136 passed if nothing else changes.

## Findings
Notes only; no blocker or major.
1. [minor, reproduced] The 138/137-sweep stand-in runs (V7-7 seat B, V7-8 seat A; also F5La 73) are not engagement. Probe of V7-7 B: the bot is armed and adjacent to an armed standing guard at (1,3) and sweeps it for the whole run (138 SWEEP, 419 WAIT) with no knockdown and no hearts landed; the rival stand-in is in another row. spk2 did the same (185). spk3 only trims it, 138 is within 12 of the bound. Not a knockdown chain, but a pointless loop for Gate 2 to weigh (guard fights are PT-7 part 2).
2. [minor, reproduced] Disguised rival with a drawn sword gets the disarm roll (engine unchanged); strict xfail records it. Rule decision for Saad. R-V21 says drawing breaks the disguise, a pickup does not: existing gap, not fixed.
3. [minor, unverified concern] spk3's own tests were written after its code (Tech Lead says so). My independent survey and the V7-2 B spk2-control test mean the hold is what removes the chain, so I do not consider this blocking. HOLD=6 is argued, not swept.
4. [info] 55 no-strike runs are the same in both bots (far start or unreachable); both bots win ~95 to 96 of 156 runs for the bot's seat; 34 draws remain.

## Not checked
Gate 2 questions (stun lock for the AI seat, TR-2 re-measurement); held-out and H7 starts (not touched by design); browser build; CI files (no workflow changes in the diff); the spk2 pending counterparts naming spk2 vs spk3 (orchestrator's call).
