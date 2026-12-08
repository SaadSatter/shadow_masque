---
handoff_id: HO-PT-7-p2-prep-tech-lead
task_id: PT-7-p2-prep
date: 2026-12-08 ET
from: tech-lead
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-7-p2-prep.md@377e61e (main); DECISIONS-2026-11-28.md #251, #254, #259, #264, #266 to #276@377e61e; reports/PT-7-p1-prep-tech-lead.md@task/PT-7-p1-prep (format and inventory method); pop/versus.py and pop/guards.py@3c6ebcd (task/PT-7-p1-impl, read only)
source_branch: task/PT-7-p2-prep
source_commit: 3c6ebcdb78b52444535afa9161b28e68ff86b05e (base; report-only task, no engine, test or doc edit committed)
reviewed_commit: n/a
verdict: n/a
scope: implementation brief, files and rows, new tests, affected-test inventory, ML/eval implications, effort and deferral plan for PT-7 part 2 (guard combat, 2 hearts) on task/PT-7-p1-impl 3c6ebcd
next_action: orchestrator takes sections 1, 5 and 6 to Saad; after approval dispatch PT-7 part 2 from the accepted PT-7 part 1 (with spk3) candidate
student_decision_required: yes (section 7; none blocks starting)
---

# PT-7-p2-prep: Tech Lead report (planning only)

Status: done. Nothing committed except this report. The scratch variant was an uncommitted edit to `pop/guards.py` and `pop/versus.py` and was reverted (`git status` clean at 3c6ebcd). The diff is kept outside git at `/private/tmp/claude-501/s/244113509349/scratchpad/p7p2_variant.diff` (41 lines). No paid call, no training, no H7. I did not touch `task/PT-7-p1-impl`.

## 1. Brief text for the implementation (PT-7 part 2)

Base: the accepted PT-7 part 1 candidate (3c6ebcd plus spk3). Write set: `pop/guards.py`, `pop/versus.py`, new tests, `docs/RULE_SOURCE_MAP.md` rows, `docs/final/VERSUS_SPEC.md` section 4, `docs/final/GDD.md` (guard line), your report. Not in scope: `agents/**`, observation schema, macros, legal actions, `agents/rl/**`, `tools/rl/**`, frozen midterm files.

Order (same as part 1): failing tests (commit 1), rows (2), engine (3), mechanical test updates (4, each cited by decision), report.

Rules, all in `Duel` / `Guard` only (never `Game`):

1. **Hearts.** `Guard._hearts`, default 2 (`GUARD_HEARTS`, #264.3). Underscore name, so `Guard.snapshot` (which is `vars(self)` minus underscore keys) leaves it out of every snapshot, trace and observation (#254.7). Nothing reads it except `Guard.take_hit`. A leak test pins this.
2. **A standing hit.** Both guard-hit sites now call one `Duel._hit_guard(g, d)` instead of `knock_out()`: `_contacts` effect `hit` (a rival's lunge; `d` is the attacker's facing) and `_sword_meets` (a thrown sword; `d` is the flight direction). Order inside: if `g.invulnerable`, nothing (the attack still counts as resolved, as for rivals). Else one heart. If hearts reach 0: `knock_out()` (downed for good, uniform takeable, R-V16 as today). Otherwise: cancel its action and attack, face the attacker (`facing = -d`, covers a hit from behind, #254.3), recover for the 12 invulnerable frames (no new number), set `invulnerable = INVULNERABLE_FRAMES`, and push one cell away from the attacker (`d`) if `cell_free_for_guard` allows, regardless of the guard's own facing (#254.2). A blocked push is not a miss: the heart is still lost.
3. **Unchanged on purpose.** `knock_out()` direct calls stay: sprung rig or loose-floor fall (`Duel.tick`, #254.1). A guard's block (stance match) still stops the hit. A kick or sweep still knocks a standing guard down for 10 frames and is not stopped by invulnerability (R-V06 note from part 1). The knockdown protection from part 1 is untouched: a knocked-down guard takes no hit, no push, no heart (`other.knocked_down` -> `spent`, and `_sword_meets` already skips it). Guards stay non-disarmable (`("disarm", ...)` is only appended for `Rival` attackers). Guards stay immune to spikes (`_spike_check` tests rivals only), and a standing guard still springs spikes.
4. **Return to post (#254.2, #264.5).** In `Guard._decide`, patrol branch only (after sight and sheathe): if `col` is outside `[c0, c1]`, face the post (one `turned` action if needed), step toward it if `cell_free_for_guard`; if the next cell is not free, give up: `c0 = c1 = col` (the guard's post becomes the cell it stands on, which the existing patrol code already handles as a one-cell post that pauses and turns). No pathfinding, no teleport, no retry counter: one blocked step ends the attempt. Detection and combat are the existing branches above it, so a displaced guard that sees a rival at any point fights as today.
5. **Guard-pushes-rival-onto-spikes (#264.1).** No engine change: `Duel._hit` already pushes through `_push`, and `_spike_check` runs after `_contacts` every frame. The test is the deliverable.
6. **No observation change.** There is no new figure posture or field: a hit guard shows only what any figure shows (position, facing, `motion=None`). A hurt flash in the renderer would need an observation field, which is CQ-1; not proposed here.

## 2. Files, rows, new tests

Files: `pop/guards.py` (hearts field and constant, `take_hit`, stagger gate in `update`, displaced branch in `_decide`: about 25 lines), `pop/versus.py` (`_hit_guard`, two call sites: about 14 lines). Docs: VERSUS_SPEC section 4 text; GDD line that guards fall to one hit, if any.

Rows (ids at merge): rewrite R-V16 (guard: 2 hearts, hit costs one, pushed, 12 frames invulnerable, last heart downs it; trap and fall still down it at once; `design`, #254.1/.2/.3, #264.3, #264.5), R-V15 note (a hurt guard recovers 12 frames, then resumes detection and combat from its new cell), R-V13 note (displaced guard walks back, or re-posts where it is), R-V06 note (guards follow the same hit rule), R-V12 note (guards covered since part 1), R-V30 note (rig down is still instant for guards). Placeholder-id convention as in part 1.

New tests (about 22, all failing first, new file `tests/test_pt7_p2_guard_hearts.py`):
- One hit: guard not downed, hearts invisible, pushed one cell away from the attacker (from the front and from behind), faces the attacker, 12 frames invulnerable, not acting for 12 frames.
- Two hits: second hit after the invulnerable window downs it, uniform takeable; a second lunge inside the window does nothing and the lunge is marked resolved.
- Thrown sword: one throw costs a heart and pushes; a stance-matched guard still blocks.
- Blocked push: wall, closed gate, another guard, standing rival and a landing cell behind the guard: heart lost, no move.
- Knockdown protection: a knocked-down guard takes no hit, heart or push from lunge or thrown sword; after protection ends the hit costs one heart.
- Same-frame cases: kick plus lunge on one standing guard (today's order, #273), two rival lunges on one guard.
- Non-disarmable: a guard never drops its sword through a successful rival block or a disarm window.
- Hazards: a guard on a sprung loose floor or rig is downed at once with 2 hearts; spikes never harm a guard, including a pushed one.
- Return to post: pushed past `c1`, it turns, walks back and patrols again; pushed into a one-cell post, it stays; pushed against a wall, it re-posts in place and does not move or turn-loop beyond the existing pause; no teleport (every frame's cell is adjacent to the last).
- Hit from behind then engage: after recovery it faces the attacker and, if the attacker is in sight, draws and fights.
- Guard pushes a rival onto spikes: hits across a spike cell kill the rival regardless of hearts (#264.1); a protected downed rival is not pushed.
- Leaks: `Guard.snapshot` has no heart key; `observe`, `display_view` and the seat message are byte-identical between a 2-heart guard and a 1-heart guard at equal position (no new key); a disguised rival and a hit guard are distinguishable only by what was already observable; a hit disguised rival is revealed as before.
- Determinism: same seed and actions, identical trace across two runs; no RNG draw added (the push and hearts use none).

## 3. What I measured on 3c6ebcd (scratch)

- **Variant behaviour (probe script, not pytest).** A hit from behind at post (5..8): after the hit the guard stands at col 6 (pushed from 5), faces back (-1), 1 heart, `invulnerable` 12, not downed, `snapshot()` has no heart key. 80 frames later it is back at col 5, armed and engaging the rival. A guard on a one-cell post (5..5) hit from col 4 and pushed to col 6 turns on the rival, draws and then trades blocks with it: it shuttles 5, 6, 5, 6 as its own blocked lunges push it back (existing R-V05 block pushback), and A keeps 3 hearts. That is existing combat, not a loop in the new code. The blocked-step "re-post" path (rule 4, decision 3) was not exercised in a probe; it is a planned test.
- **No new RNG.** Hearts, push and return use no draw.
- **Existing chase behaviour changes slightly.** A guard that chased a rival outside its post and lost sight used to walk on in its facing direction until blocked and then bounce back. Under rule 4 it now turns and walks straight back to the post. The full-suite run below shows no test depends on the old wander.

## 4. Affected-test inventory on 3c6ebcd

Run: variant applied uncommitted. First a targeted run of 99 files (every test file that mentions guards, downed, `knock_out`, plus the pinned baseline, M3 and TR-2 files): 17 failed, 1586 passed, 49 skipped, 7 xfailed in 86 s. Then the full suite: **18 failed, 4093 passed, 69 skipped, 41 xfailed in 425 s.** The 18th is the dirty-tree refusal below. The other tests are the same on a clean tree: the failing ids were re-run on a reverted clean tree and passed (145 passed, 5 skipped, 1 xfailed).

**A. Direct contradictions of an approved rule: change only these (3 functions).**
| Test | Asserts now | Rule | Change |
| --- | --- | --- | --- |
| `tests/test_guards.py::test_one_clean_lunge_downs_a_guard_for_good` | `g.downed` after one lunge | #264.3, #254.4 (two hearts) | the first lunge leaves it standing, pushed; a second lunge after the window downs it; the downed asserts (stays downed, `posture == "downed"` in the observation) move to the second hit; rename |
| `tests/test_guards.py::test_a_thrown_sword_downs_a_guard` | `guard.downed` after one throw | #264.3 | one throw: 1 heart, not downed; two throws (window apart): downed; rename |
| `tests/test_pt4_impl_qa.py::test_a_throw_into_the_next_room_knocks_out_a_guard_there` | a throw into the next room downs the guard | #264.3 | same: the throw reaches the guard and costs one heart; second throw downs it. This is a PT-4 QA test; part 1's rule is not changed, only the guard's heart count, and it needs QA's sign-off per #264.6 |

**B. Fail, do not contradict a rule (D4-kind, 10 ids): #266 D4 and #270 remedies.**
| Group | Tests | Remedy |
| --- | --- | --- |
| B1 byte pins on `pop/versus.py` | `test_t44_qa::test_frozen_files_equal_the_base_commit_byte_for_byte[pop/versus.py]`, `test_t44c1_qa::test_untouched_files_equal_the_base_commit[pop/versus.py]` | re-pin `VERSUS_REPIN` (`e94b5d0` today in both files) to the part 2 merge commit, as for PT-6 and part 1; `pop/guards.py` is not on the pin lists today (only `pop/versus.py` fails), but check at implementation |
| B2 training goldens (4) | `test_M3_qa_equivalence::{test_default_matches_aa2c0dd, test_diagnostics_off_matches_aa2c0dd, test_broad_eval_on_leaves_training_stream_and_optimiser_inputs_identical}`, `test_M3F_followups::test_default_stream_and_rows_unchanged_with_every_follow_up_on` | regenerate digests with provenance, keep old values in the test as history. Seeded 300-frame episodes now include a guard hit |
| B3 outcome hashes (6 ids) | `test_t43_baseline_disguise::test_baseline4_decisions_are_identical_on_fixed_seeds[key1,key2]`, `test_t44_baseline_weapon::test_baseline4_decisions_are_identical_on_fixed_seeds[key1,key2]`, `test_t44_baseline_weapon::test_baseline_disguise_decisions_are_identical_on_fixed_seeds[key1,key2]` | re-pin, keep old digests as history. (Part 1 failed key1 and key3 here; the keys that move depend on the rule set, so the re-pin is done per part, not carried over.) |

**C. Environmental, not rule-related (3).** `test_qa_T08_probes` (2 ids) and `test_eval_suite::test_a_real_heldout_run_is_claimed_once_per_frozen_policy`: they refuse a dirty tree. They pass on the clean tree (the first two re-run clean; the third not re-run clean, same mechanism as in part 1's note). Expect them to pass on the committed implementation.

**D. Historical-bot competence (#270, #271).** None failed. Do not read this as "none affected": most such tests are skipped as old-rules history since PT-6 and cannot fail (the 69 skipped include them). The competence tests that do run (`test_versus_baseline`, `test_gate_t05_*`, `test_rl_policy`, `test_gate_w3_*`) passed. Not measurable here: how many baseline wins and uniform takes change; that is the evaluation re-measurement (#264.7).

**Passed unchanged, relevant to this part:** `test_guards` (13 of 15), `test_disguise`, `test_traps*`, `test_pt6_*`, `test_pt7_p1_*` (protected body: guards are covered by `knocked_down` before any heart logic), `test_swordplay`, `test_t01_*`, `test_t28_*`, `test_leakage`-family, `test_rl_*`.

**Not run:** frozen midterm suite is in the full run (it passed; none of its rules is in `Duel`). No browser or Pyodide test run. Python: the main repo's `.venv` (the worktree has none).

## 5. ML and evaluation implications

- **Contract:** no observation, legal-action or macro change; `agents/rl/**`, TR-2 weights and planner untouched; CQ-1 not engaged. Gate 2 applies (guard combat changes dynamics the AI seat sees).
- **TR-2 and disguise play.** A downed guard is the only source of a uniform. TR-2 and the baselines strike once and read "downed". With 2 hearts the first strike leaves a standing, pushed, invulnerable guard that turns on the striker, so the plan "kill guard, take uniform" costs two exchanges and exposes the striker to a guard lunge in between. Expect fewer uniform takes and later ones. PT-7-eval measured guard-hearts effects at 3 hearts on the pre-PT engine (51 / 6 / 23 decisive/draw split quoted in part 1's report); those numbers pre-date PT-4/5/6/7-p1 and 2 hearts, so re-measure, do not quote.
- **Monitors.** `evaluation/monitors.py` records `first_hit` and guard credit only when a guard is `downed` or `knocked_down > 0`. A one-heart hit sets neither, so guard-hit counts and "first guard struck" will read late or low until the monitor learns the heart state. That file is the Evaluation Specialist's, not mine; flag it for the re-measurement so the metric does not silently shift. Hearts are deliberately not in the state it reads (underscore), so a monitor that needs them requires an explicit evaluation-only accessor, which needs Saad (hearts-in-traces, #254.7).
- **Baselines.** Scripted bots re-lunge a guard on sight: the second lunge inside the 12-frame window is a wasted attack, not a stall. The stagger gives the bot a free 12 frames; no sweep-loop risk like the protected-body case, because a hit guard is not protected.
- **RNG.** No new draws; the part 1 RNG-shift note (#276.2) is unchanged. Guard displacement does change traces (positions), so pre-part-2 traces do not replay; label them historically.
- **H7.** Sealed protocol and baselines are not touched here; whether 2-heart guards change H7 comparability is the Evaluation Specialist's question, after the final candidate (#268, #274).

## 6. Effort, order, and the deferral plan

Effort (estimates, not measured): failing tests 3 h, engine 1 to 2 h, rows and spec 1 h, mechanical updates 2 h, report 1 h: about 8 to 9 author-hours; QA about 2 h plus Gate 2. Full suite on a quiet machine: 7 min (measured today, load 3 to 4). The engine edit is small (about 40 lines); most of the cost is the tests.

Order: after PT-7 part 1 and spk3 are accepted (same `pop/versus.py` neighbourhood as part 1; spk3 changes only `agents/` and docs, so there is no engine conflict, but both edit `docs/RULE_SOURCE_MAP.md` and `docs/final/VERSUS_SPEC.md`: a doc merge, not a logic one). No re-pin of `VERSUS_REPIN` until part 2 merges, as the pin test needs a commit.

**If deferred (#267): how guard vulnerability reconciles with knockdown protection.**
Today, on 3c6ebcd, a guard takes exactly one standing hit to go down for good, and while it is knocked down it takes nothing (part 1). That is already consistent: protection is a window of 9 contact frames after a knockdown, and afterwards one hit downs it. Deferring part 2 leaves the guard's vulnerability at "one hit" instead of "two hearts" and changes nothing about protection, because protection sits on the target (`knocked_down`), before any heart logic, and part 2 would add hearts only after it. So the plan: keep `knock_out()` as it is; state in R-V16 and the GDD that guards fall to one hit pending PT-7 part 2 (#264.3), that the part 1 protection applies to guards equally, that a rig or fall downs a guard at once, and that a thrown sword is harmless while it is knocked down. The only honest disclosure is that the shipped guard is easier to defeat than approved (1 hit against 2); there is no case where protection and vulnerability contradict. No push or return-to-post is shipped either, so the guard keeps its post (the existing chase-then-bounce wander stays; part 2's rule 4 would fix it).

## 7. Decisions for Saad (none blocks starting)

1. **Recovery length.** I reuse the approved 12 invulnerable frames as the time the guard does nothing. Alternative: a shorter freeze (invulnerable but acting). Longer freeze gives the player a free window; shorter lets a hit guard counter at once. Recommend the 12-frame reuse (no new number).
2. **Knockdown from behind.** #254.3 turns a guard that is hit from behind. A kicked or swept guard knocked down from behind keeps its facing and walks off after it rises. Should a knockdown also turn it? Recommend yes for consistency, small change; not done without an answer.
3. **Stuck re-post.** A displaced guard that cannot walk back keeps its current cell as a one-cell post (so it pauses and turns on the spot, as one-cell posts do today). The alternative is a private "home" flag and leaving `c0` and `c1` alone. Both satisfy #264.5; the re-post is the smaller change, but `c0`/`c1` change in `snapshot()`, so traces show it.
4. **Chase aftermath.** Rule 4 also fixes the existing wander after a chase (it turns back at once). That is a behaviour change to R-V13 that #254.2 only approves for hits. Confirm, or restrict return-to-post to hit displacement.
5. **No hurt cue.** Nothing in the observation shows that a guard has been hit (no new posture). A player sees a guard pushed and not downed, and cannot tell 1 heart from 2. Confirm that is wanted; a visible cue needs an observation field (CQ-1).
6. **Evaluation accessor for guard hearts** (section 5): none proposed; asks Saad's call only if the Evaluation Specialist needs it.

## Acceptance criteria → evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Implementation brief | yes | section 1 |
| 2 | Files and rows, new tests | yes | section 2 |
| 3 | Affected-test inventory: contradictions / D4-kind / historical-bot history | yes, measured on the full suite | section 4 |
| 4 | ML and eval implications, effort | yes | sections 5, 6 |
| 5 | Deferral plan reconciling with knockdown protection (#267) | yes | section 6 |
| 6 | Decisions for Saad | yes | section 7 |
| 7 | No engine commits, no conflict with spk3 | yes | `git status` clean; `git diff --name-only 3c6ebcd..HEAD` shows this report only |

## Tests run
```
.venv/bin/python -m pytest -q -p no:cacheprovider -rfE <99 files>   (variant applied, uncommitted)
17 failed, 1586 passed, 49 skipped, 7 xfailed, 2 warnings in 86.10s (0:01:26)

.venv/bin/python -m pytest -q -p no:cacheprovider -rfE   (full suite, variant applied, uncommitted)
18 failed, 4093 passed, 69 skipped, 41 xfailed, 10 warnings in 425.40s (0:07:05)

clean tree (variant reverted): the failing files, 9 of them (T08 probes, t43, t44, M3 equivalence, M3F, t44_qa, t44c1_qa, pt4_impl_qa, guards)
145 passed, 5 skipped, 1 xfailed in 19.13s
```
Not run: the unmodified 3c6ebcd full suite (PT-7-p1-qa owns it: 4115 passed on its candidate). One pytest at a time on my side; other agents' pytest runs shared the machine.

## Findings
[minor] `evaluation/monitors.py` guard-hit metrics key off `downed` or `knocked_down`; one-heart hits are invisible to them (section 5).
[minor] Chase aftermath wander exists today (section 3, decision 4).
[minor] `tests/test_pt4_impl_qa.py::test_a_throw_into_the_next_room_knocks_out_a_guard_there` is a PT-4 QA test and counts under category A.
No defect found in part 1's protection rules from this work.

## Known limitations
The variant is a minimal prototype (about 40 lines), not the implementation: it has no tests of its own beyond a probe script, no blocked-push or re-post case run, and no deeper stagger design. Effort is an estimate. The monitors' behaviour is read, not run.

## Unresolved findings
Decisions 1 to 6 in section 7.

## Requested next action
Orchestrator: take sections 1, 5, 6, 7 to Saad. After approval, and after PT-7 part 1 plus spk3 are accepted, dispatch PT-7 part 2 with section 1 as the brief; or defer using section 6.

Commit to review: n/a (planning only)
What changed: nothing in the repository except this report.
How to check it: read section 4; reproduce with `git apply` of the scratch diff (kept outside git) on 3c6ebcd and the full suite.
What I am unsure about: whether decision 4 should be restricted; the recovery length; effort.
Touches the knowledge boundary or AI seat: no (planning). The implementation will: yes, Gate 2 applies.

## Student decision required
none.
