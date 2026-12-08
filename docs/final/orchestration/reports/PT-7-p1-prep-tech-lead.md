---
handoff_id: HO-PT-7-p1-prep-tech-lead
task_id: PT-7-p1-prep
date: 2026-12-07 ET
from: tech-lead
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-7-p1-prep.md@05a16b7 (main); DECISIONS-2026-11-28.md #248, #250, #251, #254, #259, #264, #266 to #272@05a16b7; reports/PT-7-RR-rules-reviewer.md@05a16b7; reports/PT-47-INV-tech-lead.md@e9eb09c (origin/task/PT-47-INV-r2); reports/PT-7-eval.md@6be53c1 (origin/gate/PT-7-eval)
source_branch: task/PT-7-p1-prep
source_commit: 706c125ca7cf7493f9000772844376317c0a608a (base; report-only task, no engine, test or doc edit committed)
reviewed_commit: n/a
verdict: n/a
scope: implementation brief, files and rows, new tests and affected-test inventory for PT-7 part 1 (a, b, d, e) plus the #266 D1b weapon-bot correction, on int/PT-6-on-scroll 706c125
next_action: orchestrator takes sections 1, 5 and 6 to Saad, then dispatches PT-7 part 1 with section 1 as the brief
student_decision_required: yes (section 6; none blocks starting the engine part)
---

# PT-7-p1-prep: Tech Lead report (planning only)

Status: done. Nothing committed except this report. The scratch variant lived as an uncommitted edit to `pop/versus.py` and was reverted (`git status` clean; the diff is kept outside git at `/private/tmp/claude-501/s/244113509349/scratchpad/p7/variant_part1.diff`). No paid call, no training, no H7.

Limit stated up front: a full-suite run with the variant started, but the machine was at load 24 to 58 and it was at 20 percent after 57 minutes, so I stopped it. The inventory in section 4 comes from 2 targeted runs (27 files and 14 files, 483 plus 228 tests) chosen from the PT-47-INV groups, not from every test. Files outside those lists were not run with the variant. Section 4 says which.

## 1. Brief text for the implementation (PT-7 part 1)

Base: int/PT-6-on-scroll 706c125 (or its successor once Saad approves the PT-6 merge). Write set: `pop/versus.py`, new tests, `docs/RULE_SOURCE_MAP.md` rows, `docs/final/VERSUS_SPEC.md`, `agents/` for the new bot only, your report. Guards (part 2) are out of scope.

Order: failing tests first (commit 1), rows (commit 2), engine (commit 3), mechanical test updates (commit 4, each cited by decision), new bot (commit 5), report.

Rules, all in `Duel` / `Rival` only, never `Game` (frozen midterm path stays untouched):

1. **(a) Protected body.** A body with `knocked_down > 0` (rival or guard) takes no sword damage, no push, no invulnerability and no disguise change. In `Duel._contacts`: a lunge in its active phase on a knocked-down target is spent (`resolved` stays set, no effect, no block pushback on the attacker). A kick or sweep on a knocked-down target does nothing: no counter refresh, no cancel, no roll, no drop. Decide at the contact stage on the frame's start state, as today (no seat-order advantage). In `_sword_meets`: a thrown sword reaching a knocked-down rival or guard is harmless and rests as a deflection does (no `knock_out()` for a guard). This covers guard attackers on a downed rival (`died:guard`) and rival attackers on a downed guard, because the check sits on the target.
2. **(b) Uniform 25 percent disarm.** On each applied `kicked` or `swept` effect on a `Rival`: `cancel(other.seat)`, then if `other.sword == "drawn"` one `self.rng.randrange(4) == 0`, on success `drop_sword(other, behind=True)` (its own `choice((1, 2))` draw follows), then `knocked_down = KNOCKDOWN_FRAMES`. Remove the guaranteed kick disarm. No draw for a sheathed, unarmed or disguised rival, for a guard, for a blocked kick or sweep, or for a refused re-knockdown. Integer draw only.
3. **(d) Counter-disarm.** The R-V07 disarm effect needs `not other.knocked_down`. Reproduced on this base (section 3).
4. **(e) Window.** Counter stays 10 (#254.5). Rule text says protection covers 9 contact frames after the frame of the knockdown (measured, section 3).
5. Invulnerability does not stop a kick, sweep or the roll (R-V06 note). Environmental damage is unchanged (#248): spikes, falls, crush, rig falls and `died:trap` still act on a downed body.
6. **D1b bot.** New named, versioned bot (proposal name `baseline-weapon-spk2`: spike-aware v1 behaviour plus "never strike a protected body"). `agents/weapon_baseline.py`, `agents/spike_aware.py` v1 classes and the locked files (`agents/baseline.py`, `macros.py`, `versus_baseline.py`) stay byte-identical (#268, #269). Implement by subclass in a new module.

Out of scope and not to touch: observation schema, macros, legal actions, `Guard.snapshot`, TR-2 files, `agents/rl/**`, `tools/rl/**`, `pop/situations.py`, frozen midterm tests.

## 2. Files, rows, new tests

Files: `pop/versus.py` (`_contacts` three branches and the effect application, `_sword_meets` two branches), a new module for the bot (suggest `agents/protected_aware.py`), its registration where `make_scripted` resolves `-spk1` names (`agents/spike_aware.py` `FACTORIES` is v1 and stays; add the new factory beside the resolver, which is a small edit to a PT-6 file, not a locked one: check `tests/test_pt6b_spike_aware.py:169` byte pins first), docs.

Rows (ids assigned at merge, as PT-4/5/6 did): rewrite R-V10 (knockdown 10 frames, 25 percent disarm of a drawn rival, no guarantee, `design`, Saad #248/#250/#251/#264.4, rejected: lunge-attempt design, guaranteed disarm, roll only where none today), R-V11 (same roll), R-V12 (protected: lunge, thrown sword, guard stab and second kick or sweep do nothing; 9 contact frames), new row for the shared roll with draw order, notes under R-V06 (invulnerability does not block a kick or sweep), R-V07 (second disarm source is the roll, never a guard; downed rival cannot counter-disarm), R-V08 (thrown sword harmless to a downed body), R-V18 and R-V25 (a struck disguised rival is revealed: existing behaviour, now stated), R-V-PT6d (new bot version). Locators refreshed to function level.

New tests (about 20, all failing first; the 12 `test_` functions in `origin/task/PT-7-TL:tests/test_pt7_knockdown_proposal.py` encode the superseded lunge-attempt design, so write a fresh file, do not reuse):
- Protection: lunge, thrown sword, guard stab and a second kick or sweep on a downed rival: hp unchanged, no push, no invulnerability, no counter refresh. Same on a downed guard (stays downed-by-knockdown, not `downed`). Lunge marked resolved.
- Protection ends: first contact frame after the 9 (counter 0) the same lunge hits.
- Roll: draw order `randrange(4)` then `choice((1, 2))` (assert on a recorded `Random(seed)` stream), success and failure branches by seeding, sheathed rival, disguised rival, guard and blocked kick or sweep draw nothing, a sweep on a drawn rival draws, kick and sweep share one path, determinism replay.
- Counter-disarm: downed armed rival with a queued stance change landing in the attacker's windup does not disarm it (lead 0 and 1 in section 3).
- Two attackers on one standing body in one frame (kick plus lunge): fixed order, no crash, deterministic.
- Hazards: spikes and a loose-floor fall still act on a downed body.
- Leak tests: a downed disguised rival and a downed guard observe identically after a lunge, kick and sweep (figures, posture, sword list); a failed roll changes no observation field; a sheathed or disguised rival consumes no draw; no new key in `obs`, `display_view` or the seat message.
- Bot: new bot never emits LUNGE or SWEEP at a knocked-down figure; historical weapon bot unchanged (byte pin); name resolves to the new class, unknown names fail (existing #271 test pattern); sustained-sweep-loop bound holds for the new bot on V7-7 and V7-2.

## 3. What I measured on 706c125 (scratch)

- **Counter-disarm is real.** With B armed, a queued stance change landing into A's lunge height, and B knocked down, A is disarmed by the downed B when the stance lands in A's windup (probe: lead 0 and 1 frames disarm A; with `not other.knocked_down` neither does). Reproduced in the unmodified code before I added the gate.
- **Protection window.** After a sweep applies at frame F, the counter reads 10 at the end of F, then 9 to 1 on F+1 to F+9, and 0 on F+10. Contact stages see more than 0 on F+1 to F+9: 9 frames. Matches #254.5.
- **Variant sanity.** The scratch variant of (a), (b), (d) fails exactly the two rule-contradicting swordplay tests in the targeted run and nothing in the guard, disguise, traps or PT-6 files.
- **Not prototyped:** the D1b bot. I read the code: the strike at a downed body comes from three places: `VersusBaseline.choose` (`felled` branch, `agents/versus_baseline.py:140`), `MacroExecutor._do_strike` (adjacent while the target is `knocked_down`, `agents/macros.py:582`), `MacroExecutor._attack` (`LUNGE` at a knocked-down target, `:603`), plus `_favours` for a knocked-down guard (`versus_baseline.py:212`). All are in locked files, so the new bot overrides them in subclasses. Effort and the exact seam are my estimate; the weapon bot's own `_attack` already overrides one of them.

## 4. Affected-test inventory on this base

Run: variant (a), (b), (d) applied uncommitted, targeted files only (command and results in "Tests run"). Frozen midterm tests (`tests/test_rules.py`, `test_frozen_suite.py`, `test_situations.py`, `test_level1*.py`, `pop/situations.py`) were not in my runs; PT-47-INV measured 84 of them unaffected on a nearby base and none of these rules is in `Game`. Untouchable.

**A. Directly contradict an approved rule: must change (2 functions).**
| Test | Asserts now | Rule | Change |
| --- | --- | --- | --- |
| `tests/test_swordplay.py::test_knocked_down_cannot_act_and_a_lunge_always_hits` | hp 2 after a lunge on a downed B | #248, #250, #259, #264.1 (R-V12) | hp stays 3; posture and legal-list asserts stay; rename |
| `tests/test_swordplay.py::test_dive_kick_disarms_and_knocks_down_without_a_heart` | `armed is False` after a dive kick | #251, #264.4 (R-V10) | disarm follows the seeded roll; knockdown and no heart stay. Rename, and add a seed that fails and one that succeeds |

**B. Fail, do not contradict a rule: #264.6 forbids changing them without Saad (D4-kind, 14 functions, 16 ids).**
| Group | Tests | Why | Remedy inside #266 D4 and #270 |
| --- | --- | --- | --- |
| B1 byte and git pins on `pop/versus.py` | `test_t44_qa::test_frozen_files_equal_the_base_commit_byte_for_byte[pop/versus.py]`, `test_t44c1_qa::test_untouched_files_equal_the_base_commit[pop/versus.py]` | any engine edit | re-pin `VERSUS_REPIN` (now f6d20e6) to the PT-7 part 1 merge commit, as #271 did for PT-6 |
| B2 training goldens (4) | `test_M3_qa_equivalence::{test_default_matches_aa2c0dd, test_diagnostics_off_matches_aa2c0dd, test_broad_eval_on_leaves_training_stream_and_optimiser_inputs_identical}`, `test_M3F_followups::test_default_stream_and_rows_unchanged_with_every_follow_up_on` | seeded 300-frame episodes reach a knockdown | regenerate digests with provenance, keep the old values in the test as history (#266 D4) |
| B3 baseline outcome hashes (6 ids) | `test_t43_baseline_disguise::test_baseline4_decisions_are_identical_on_fixed_seeds[key1,key3]`, `test_t44_baseline_weapon::test_baseline4_decisions_are_identical_on_fixed_seeds[key1,key3]`, `::test_baseline_disguise_decisions_are_identical_on_fixed_seeds[key1,key3]` | digests of fixed-seed games shift | re-pin, keep old digests as history (#266 D4) |

**C. Competence (historical-bot tests; per #270 and #271 become old-rules history, assertions and thresholds kept) (4 functions).**
| Test | Observed under the variant | Treatment |
| --- | --- | --- |
| `test_t43_baseline_disguise::test_d1_takes_a_uniform_early_in_every_start` | fails | add to the old-rules-history skip list with a reason; add a counterpart for the new bot (#271) |
| `test_t43_baseline_disguise::test_duels_it_keeps_the_uniform_on_longer_than_baseline4_and_takes_it_as_often` | fails | same |
| `test_t44c1_qa::test_stuck_runs_full_duration_no_endless_sweep[V7-7-B-b4]` | 457 sweeps against a bound of 150 | same; this is the weapon bot sweeping a protected body, which is what D1b removes |
| `test_t44c1_qa::test_no_start_has_a_new_sustained_sweep_loop[B]` | same 457 at V7-7 | same |

Passed under the variant in the targeted runs: `test_versus_baseline.py`, `test_gate_t05_*`, `test_rl_policy`, `test_gate_w3_qa_T07_rl`, `test_t20_qa_refused_mirror`, `test_M3_qa_metrics`, `test_gate_w3_eval_T07_probes`, `test_TR2I_lurk`, `test_t43_evidence`, `test_t44_evidence`, `test_pt6_*`, `test_pt_dk_qa5`, `test_guards`, `test_disguise`, `test_traps`, `test_eval_int_i_parity`. Many baseline competence tests are skipped as old-rules history since PT-6, so they cannot fail; that is a skip, not a pass. PT-47-INV counted 41 non-contradicting failures across all rules together on e9eb09c, mostly PT-6 and guard combat (part 2), which this base already absorbed or which part 1 does not reach.

**Not measured (honest gaps).** Tests I did not run with the variant: the rest of the 297 files, including `test_rl_train`, evidence-replay files other than t43/t44, `tests/test_t43_support`, and the three held-out and ledger tests that refuse a dirty tree (they should pass once the work is committed). Re-run them on the committed implementation. The two pt7 QA-style files from `origin/task/PT-7-TL` are not on this base.

**Defects, not rule changes.** None found in part 1 beyond the counter-disarm itself, which is the approved defect (#254.6). The weapon bot's sweep loop on a protected body is a bot stall created by the rule, not an engine defect.

## 5. ML and evaluation implications

- Contract: no observation, legal-action or macro change; `agents/rl/**` and TR-2 weights untouched; CQ-1 not engaged. Gate 2 applies (gameplay dynamics visible to the AI seat change).
- TR-2: PT-7-eval measured that 63 of 79 greedy wins become time-out draws under protection alone, and the roll recovers decisive games only partly (51 / 6 / 23 at 3-heart guards on the pre-PT engine). Those numbers pre-date PT-4/5/6 and part 1 has no guard hearts, so re-measure; do not quote them as part 1 results. Part 1 alone changes TR-2's sweep-then-stab plan to sweep-then-wait.
- RNG stream: every duel with a kick or sweep on a drawn rival shifts its stream (a kick now draws 1 or 2, a sweep draws 1 where it drew 0). Same seed and actions still replay identically; older traces replay differently. Label pre-PT-7 evidence as the R-V22a and #269 precedent does.
- Counter-disarm gate changes armed-versus-armed exchanges for every controller; direction unknown (PT-7-eval gap). Measure it separately in the re-measurement.
- Baselines: historical bots keep their results as history; the new bot gets references from the final re-measurement (#264.7, #270).

## 6. Effort, order and decisions for Saad

Effort (estimates, not measured): failing tests 2 h, engine 1 to 2 h, rows and spec 1 h, mechanical test updates 2 h, new bot with tests 3 to 4 h, report 1 h. About 10 to 12 author-hours; QA about 2 h plus Gate 2. A full suite costs 9 minutes on a quiet machine and well over 45 minutes under load (observed today: 20 percent in 57 minutes at load above 24), so QA should schedule it when the machine is idle.

Parallel: the bot module can be written alongside the engine change (disjoint files); the mechanical re-pins wait for the engine commit. Not parallel with PT-7 part 2 (same regions of `_contacts`).

Remaining decisions (all small; none blocks the engine part):
1. **Bot scope.** #266 D1b names the weapon bot only. Baseline-4 and the disguise bot share the same `felled` strike, and baseline-4-spk1 and disguise-spk1 inherit it. Should the spk2 correction cover those two as well, or only the weapon bot as written? I recommend weapon only for now and re-checking after the measurement, because the bot stall appeared only for the weapon bot.
2. **Bot name.** `baseline-weapon-spk2` is a proposal; the name is Saad's to confirm if he cares.
3. **Simultaneous attackers.** If a kick and a lunge hit one standing body in the same frame, the result depends on effect order (the hit is no-push if the knockdown applies first). Options: keep today's order (recommended, deterministic, rare) or apply hits before knockdowns. Not tested by any existing test.
4. **Counter-disarm closing method.** I gate the disarm on `not other.knocked_down` (smallest change). The alternative clears `stance_change` on knockdown, which also stops the stance landing while downed. Either is approved by #254.6; I recommend the gate.
5. **Edge to state, not decide:** a downed body can still be hurt by spikes, falls and crush (#248); a downed guard (`knocked_down`) is distinct from the permanent `downed` state, so protecting it changes only the lunge and thrown-sword paths.

## Acceptance criteria → evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Final brief text for implementation | yes | section 1 |
| 2 | Files, rows, new tests | yes | section 2 |
| 3 | Affected-test inventory on this base: contradictions vs D4-kind vs competence, historical-bot tests as history | yes within the stated run limits | section 4 |
| 4 | ML and eval implications, effort, remaining decisions | yes | sections 5, 6 |
| 5 | No engine edits committed; scratch only | yes | `git status` clean; `git diff --name-only 706c125..HEAD` shows this report only |

## Tests run
```
.venv/bin/python -m pytest -q -p no:cacheprovider -rf <27 files: swordplay, guards, disguise, versus, t19_kneel, t24, pt3_c1_guards, traps, gate_t01, qa_t02, t01, M3 x3, TR2I_lurk, t43 x2, t44 x4, pt6 x4, pt_dk_qa5, eval_int_i_parity>   (variant applied, uncommitted)
18 failed, 460 passed, 5 skipped, 27 xfailed in 160.30s (0:02:40)

.venv/bin/python -m pytest -q -p no:cacheprovider -rf <14 files: versus_baseline, gate_t05 x4, gate_w3 x3, rl_policy, t20 x2, M3_qa_metrics, t43_qa, gate_t19>   (variant applied, uncommitted)
205 passed, 23 skipped in 60.65s (0:01:00)

full suite with the variant: started, stopped at 20 percent after 57 minutes under machine load; no result line. Not run on unmodified 706c125 by me (QA owns that run).
```
The 18 failures are section 4: 2 in A, 2 plus 4 plus 6 in B (B1 2, B2 4, B3 6 ids), 4 in C. Python: the main repo's `.venv` (the worktree has none); `uv` not used.

## Findings
[major] The weapon bot sweeps a protected body for 457 sweeps at V7-7 once part 1 lands; it needs the D1b bot, not a threshold change.
[minor] `docs/RULE_SOURCE_MAP.md` has no PT-7 rows yet and locators for R-V10 to R-V12 are coarse.
[minor] Order dependence of simultaneous attackers (decision 3) is unspecified today.

## Known limitations
No full-suite result, and no run of the files listed under "Not measured". No bot prototype. Effort is estimated. Variant was my reading of the rules.

## Unresolved findings
Decisions 1 to 4 in section 6.

## Requested next action
Orchestrator: take sections 1, 5 and 6 to Saad. After approval dispatch PT-7 part 1 with section 1 as the brief, then QA and Gate 2 (Evaluation Specialist: counter-disarm and roll effect on TR-2, historical and revised rules kept separate).

## Student decision required
Section 6, decisions 1 to 4 (none blocks the engine work). Not answered here.
