# D1-c: a new throwing rule for baseline-weapon (proposal)

Task D1-cP (tech-lead, proposal only; decision #202 item 7). Base `experiment/scroll` 852d1d7.
Optional: this does not block training readiness. No change to `agents/` or any production code
was made. No H7, no heldout file, no training, no paid call. Dev scenarios only (`tuning`,
`tuning_ledge`, `validation_b`), seed 0, the same 94 conditions per controller as T44 and T44-c1
(47 against the start's stand-in, 47 against baseline-4). Needs Saad's approval before anyone
implements it (it changes a baseline's play style and edits existing tests, see "What it touches").

Consumed: `reports/T44-eval.md@c4d56d6`, `reports/T44-c1-bug-fix.md@3c2d7c2`,
`reports/T44-c1-eval.md@f04df58`.

## 1. What the problem actually is (a correction to the framing)

T44-c1 left D1-c and D1-c-B open as "the seat throws at an unarmed baseline-4, which draws, and the
seat is lost at once". Re-running them shows that is only half true:

- **D1-c is not a throw-caused loss.** Baseline-4 itself loses D1-c and D1-c-B against baseline-4
  (final hearts 0 to 3). The weapon seat loses the same duel, taking one heart off the rival with
  its throw (0 to 2). Disabling the throw would not rescue it. The D1-c trace
  (`d1c`-guard start, seat A): the seat is already on 2 hearts from the guard, sheathes, draws at frame
  180, throws at frame 186 at an unarmed rival three cells ahead facing it, hits (rival 3 to 2
  hearts), and is then disarmed beside a rival that draws within 12 frames and stands on the sword's
  cell. The two-cell danger rule correctly refuses to kneel, and the seat is killed at frame 301.
  Baseline-4 on the same start is killed too.
- **The throw-caused regressions are three other runs.** Comparing each throw run with
  baseline-4's result on the same start, seat and opponent (all dev, seed 0):

| run | baseline-4 | baseline-weapon (current) |
| --- | --- | --- |
| B2-a, seat A vs baseline-4 | draw, time up (3 to 3) | lost 0 to 3 |
| B2-a-B, seat B vs baseline-4 (mirror) | draw, time up (3 to 3) | lost 0 to 3 |
| F5La, seat A vs baseline-4 | draw, time up (2 to 2) | lost 0 to 2 |

  In all three the target is an **unarmed rival that faces the thrower** (B2-a at frame 150, F5La at
  frame 216). The throw costs the seat its only weapon for one heart, the rival draws and takes
  the sword's cell, and the seat cannot get its sword back (hearts are not visible on other
  figures, so the seat cannot know the throw is not lethal).
- **Throws also pay.** V7-4 (baseline-4 wins, the weapon seat wins 3 to 0) and V7-5 (draw to win)
  go the other way, and 12 of 17 throw runs reach the same result class as baseline-4 (mostly wins against
  the passive stand-in, where a throw only changes how the win comes).

Counted fairly (counterfactual: the same controller with the throw switched off, which reproduces
baseline-4's tally exactly, 35 wins, 34 draws, 25 losses): the current rule gives 37 W, 30 D, 27 L.
It adds 2 wins and 2 losses and removes 4 draws. Throwing is a variance-adding gamble, not a clear
gain, and the losing cases are one recognisable situation.

## 2. Evidence for the rule (dev scenarios only)

Candidate rules were run as scratch subclasses of `WeaponExecutor` (not committed to `agents/`;
`d1c/var.py`, raw rows `d1c/rows.json`, table `d1c/summary.txt`). Every candidate keeps all of
the current gates (range 3 to 6, wall, R-V08 block test, `_recoverable`, two hearts, four throws
per match) and adds one more.

| candidate | extra gate | throw runs | independent situations | W / D / L (94) | throw-caused losses |
| --- | --- | --- | --- | --- | --- |
| V7 never throw | none thrown | 0 | 0 | 35 / 34 / 25 | 0 (equals baseline-4) |
| V0 current | none | 17 | 12 | 37 / 30 / 27 | 3 |
| V1 full hearts only | own hearts 3 | 13 | 10 | 37 / 30 / 27 | 3 |
| V4 no other armed figure in view | none other armed | 17 | 12 | 37 / 30 / 27 | 3 |
| V2 armed targets only | target is armed | 4 | 3 | 36 / 33 / 25 | 0 |
| **V6 target not facing the thrower** | target faces away or sideways | **7** | **6** | **37 / 33 / 24** | **0** |

"Independent situations" merges a start with its seat-swapped mirror and counts opponent kinds
separately; "throw-caused loss" is a loss where baseline-4 on the same start, seat and opponent did
not lose. Hearts taken off the rival over all 94: baseline-4 123, V0 129, V6 127, V2 125. Hearts
lost: baseline-4 104, V0 108, V6 100, V2 105.

What the table says: hearts gating (V1) and other-figure gating (V4) change nothing, because the
bad throws are at a lone unarmed rival at full hearts. The bad throws all share one visible fact,
the target faces the thrower and is unarmed. A target whose back is turned (or that faces away)
cannot block (R-V08), is not about to turn and take the sword's cell, and gives the seat the one
or two free frames a retrieval needs. V6 keeps 7 of the 17 throws, removes all three throw-caused
losses, and does not lose a single win the current rule has (W stays 37).

Per changed run, V6 against V0 (`d1c/summary.txt`): B2-a and mirror loss to draw; F5La loss to win
(the seat now plays on armed, a path effect, not evidence about the rule); V7-5 win to draw (the
throw there was a win against a rival facing it); D1-c and D1-c-B still throw (at a later frame, when
the rival is not facing the seat; I did not trace why) with hearts 0 to 3 instead of 0 to 2, matching baseline-4; seven stand-in
throws are dropped (they were wins either way).

## 3. The proposed rule

> **R-W1 (flank throw).** `baseline-weapon` throws its sword only at a target that is **not facing
> it** (the target's visible `facing` is not toward the thrower), in addition to every existing
> throw condition. A target that faces the thrower is fought as baseline-4 fights it (walk up,
> lunge).

Why this and not the alternatives:

- It uses only attributes any seat sees (`facing`, already in `FIGURE_KEYS`, `pop/versus.py:55`, and
  already used by the R-V08 block test). It adds no observation, macro, action or hidden-information
  dependence. The hearts of a target are not observable, so rules that need "can it still die" are
  not available.
- It is a one-line condition next to the existing `faces_me` test in `WeaponExecutor._can_throw`.
- It gives the specialist a clear and explainable identity: "throws only at a rival whose back is
  turned". V2 (armed targets only) is safer on dev (4 throw runs) but leaves almost no behaviour to
  distinguish the opponent from baseline-4, and an armed target's block test already removes most
  of them. V1 and V4 do nothing for the regressions.
- It does not make the throw safe in general: it keeps the 7 runs above, including the D1-c start
  (no throw-caused loss, since baseline-4 also loses it) and F5Lb vs baseline-4, which is a
  draw at 3 to 2 against baseline-4's 1 to 2.

Not proposed: raising `THROW_MIN` to 5 or more removes every throw on dev (V3, 0 throw runs); a
stand-in-only rule; any hearts rule (hearts of others are hidden).

## 4. Acceptance criteria an implementation is tested against

Implementation, if approved, would be a Tech Lead task with the usual chain (failing test first, QA,
Evaluation Specialist Gate 2, Gate 3). The criteria, with the numbers measured above as expectations
on the dev set at seed 0 (descriptive, not statistical):

1. **Rule unit tests** (`tests/test_t44c2_flank_throw.py`, new, red before the change). With
   range 3 to 6, armed, two or more hearts, clear line, and a recoverable landing: THROW is chosen
   when the target faces away or sideways, left and right mirrored; no THROW when the target faces
   the thrower, whether the target is armed or not, whether in the thrower's stance or another.
   Every other existing gate still refuses on its own (wall, range 2 and 7, last heart, one heart,
   knocked-down target, disguised seat, a fifth throw, unrecoverable landing).
2. **No throw into a facing target on the dev set.** Over the 94 conditions, for every THROW the
   recorded rival (read from the opposite seat's own observation in the test hook) is not facing
   the thrower at the frame the THROW input is issued.
3. **No throw-caused loss on the dev set.** Zero runs where the weapon seat loses and baseline-4
   on the same start, seat and opponent does not lose. Expected 0 (V6 measured 0, current 3).
4. **Not weaker than baseline-4 overall.** Weapon W minus L over the 94 at least baseline-4's
   (35 minus 25 = 10); expected 13 (37 minus 24). Reported, not a statistical claim; seed 0 only,
   and scripted seeds are not independent trials (T44 arena finding).
5. **Still a distinct opponent.** At least 5 of 94 conditions with a THROW and a trace different
   from baseline-4, in at least 4 independent starts after merging mirrors. Expected 7 of 94 in 5
   to 6 situations. Zero throws fails the criterion (the opponent would be baseline-4).
6. **No regression of T44-c1.** `tests/test_t44c1_recovery.py` (5 cases) and the recovery,
   `PATIENCE` and `_recoverable` behaviour unchanged. No weapon run ends with the seat disarmed and
   sweeping for more than the existing QA bound (150 sweeps).
7. **Nothing else moves.** Baseline-4, baseline-disguise and the engine are byte-identical (frozen
   file tests, trace and final-state hashes of the 188 baseline-4 and disguise rows equal to
   `rows_c1.json`). The macro vocabulary, observation, interface and PPO action contract are
   unchanged. Hidden-information tests (junk-key injection, key spy, import ban) pass.
8. **Determinism and fallback.** Same seed and actions give the same trace; fallback path
   untouched.
9. **Docs.** `docs/final/MACROS.md` and the `agents/weapon_baseline.py` docstring describe the new
   condition; a `docs/RULE_SOURCE_MAP.md` row is not needed for a scripted baseline unless the
   orchestrator wants one (no engine rule changes).

## 5. What it touches (needs approval)

- `agents/weapon_baseline.py` (one condition), `docs/final/MACROS.md`, new tests, a Tech Lead report.
- **Existing tests that assert a throw at a target that faces the thrower would change** (a
  protected change, Saad's approval needed): `tests/test_t44_baseline_weapon.py`
  `test_it_throws_the_sword_at_an_unarmed_rival_and_then_fetches_it` (the rival faces the thrower),
  possibly `test_on_validation_starts_the_play_differs_and_includes_throws` (needs 3 throws on V7 at
  1200 frames; V6 measured 2 throw runs on V7 over the full duration, not re-measured at 1200), and
  the committed T44 evidence episodes (`evidence/T44/episodes.json`, the "throw" episode has an
  unarmed rival facing the thrower), which would have to be regenerated, so
  `test_committed_episodes_replay_exactly` and `test_at_least_two_recorded_episodes_differ_from_baseline4`
  are affected. These are known costs, not verified failures: I did not run the suite on a patched
  baseline (no production edit was allowed).
- Gate 2 (Evaluation Specialist) applies: a baseline's behaviour changes.

## 6. Expected effect on specialist divergence

- Divergence from baseline-4 (trace differs, of 94 conditions): 17 now, 7 expected (18 % to 7 %).
  Baseline-disguise stays at 20. Independent situations: 12 now, 6 expected (11 to 5 by the
  Evaluation Specialist's start-only count).
- It stays throw-only divergence (N2): the weapon specialist is baseline-4 plus an occasional flank
  throw plus retrieval. That is thinner than today. If the 10 % weapon share in the proposed
  training mix is meant to give the policy a visibly different opponent, this rule roughly halves
  how often the difference shows (about one start in thirteen). Choosing the rule trades diversity
  for removing three recognisable throw-caused losses.
- Expected strength: no increase in dominance (W 37, same as now; L 27 to 24).

## 7. Options for Saad

1. **Adopt R-W1 (recommended, weakly).** Expected: 7 throw runs, 0 throw-caused losses, specialist
   still distinct but thinner.
2. **Leave the throw as is.** 17 throw runs, 3 throw-caused losses (two are one start and its
   mirror). Accept that D1-c is not a defect (baseline-4 loses it too).
3. **V2, armed targets only.** Safest, 4 throw runs, weakest identity.

## 8. Limitations and what I did not verify

- 94 dev conditions, seed 0, mirrors counted twice; scripted seeds are not independent trials.
  The counts are descriptive, with 3 versus 0 throw-caused losses (two of them one start and its
  mirror) a small sample. A rule that fits the 3 regressions is by construction good on the set
  it was chosen from; the validation starts (`validation_b`) are in the same 94, so there is no
  held-out check and none was made (heldout and H7 not read).
- The V0 scratch variant reproduces the current rule exactly: all 94 weapon trace hashes equal
  `rows_c1.json` (`d1c/chk.py`), and it has the T44-c1 count of 17 throw runs.
- The variants were scratch subclasses with a wrapper over `_can_throw`; the final implementation
  should be tested again as a real change.
- The D1-c trace for the weapon seat was read from the own and the other seat's observation in a
  scratch hook (the other seat's view is used only for the analysis, never by a controller).
- Throw behaviour against the PPO policy and against a human is not measured.

Scratch material: `docs/final/orchestration/proposals/d1c/` (`var.py`, `ana.py`, `cmp.py`, `det.py`,
`thr.py`, `ev.py`, `chk.py`, `rows.json`, `summary.txt`). Run from the project root with `PYTHONPATH=.`.
