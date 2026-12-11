---
handoff_id: HO-RC4-DK-eval
task_id: RC4-DK-eval
date: 2026-12-09
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/RC4-DK-eval.md@50bbc00; reports/RC4-DK-qa.md@d64250a (gate/RC4-DK-qa); reports/RC4-DK-r1-tech-lead.md@e1c061e; PLAYTEST-RC4-2026-12-08.md#289-#290@50bbc00
source_branch: gate/RC4-DK-eval
source_commit: see the final message (my commit holding evaluation/rc4_dk_eval.py, evaluation/results/rc4_dk/ and this report)
reviewed_commit: e1c061e575ec1d0fdf70b3ca061059ce698e3c9b (base 25f7f06)
verdict: ACCEPT WITH NOTES
---

# RC4-DK-eval: evaluation-specialist report (Gate 2)

Status: done. No training, no H6/H7, no `--live`, no running server or `../sm-play-rc4` touched. Base was extracted with `git archive 25f7f06` to a scratch directory and run beside the branch with identical inputs.

## Headline

1. **TR-2 and every bot can never play a KICK, on base or branch.** No macro maps to `KICK` (macro vocabulary is 8 macros plus a masked `RIG_TRAP`; the string `KICK` appears nowhere under `agents/`). Across 224 standard-set games and a 358-decision probe, `KICK` was in a seat's own legal list at **1,794 decisions** and was chosen **0 times**. So #290.5's "TR-2 and the other bots actually execute dive kicks" cannot be satisfied by observation: the kick is a human-only move today. What can be measured is (a) what the new rule does to kicks, with a scripted attacker, and (b) how TR-2 and the bots fare as defenders. Both are below.
2. **Nothing changed for the AI outside the kick.** 224 standard-tuning games (TR-2 greedy and sampled, four bots, seats and orders swapped) give byte-identical decision chains (every observation digest, legal-list digest, input) and final states on base and branch. Observation key set and legal vocabulary identical. TR-2 weights hash verified and the policy runs with 0 fallbacks, 0 policy errors, 0 aborts.
3. **The kick itself changed as #290.1 says, and it fires in 1,474 scripted kicks (1,980 scenarios, base and branch).** Details and one consequence for Saad in "Reach" below.

## Work completed

- Read both reports and #289/#290; diffed 25f7f06..e1c061e (touches only `pop/versus.py`, `pop/display_view.py`, `render/*`, `play.py`, docs, tests; nothing under `agents/`, `pop/observation.py`, `interface.py`, `seats.py`, `versus_runner.py`, `tools/`, `evaluation/`).
- Wrote `evaluation/rc4_dk_eval.py`: a per-frame harness (the 6-frame runner cannot press KICK at an exact motion frame) where a scripted attacker issues raw engine inputs (`JUMP_x`, or `x` then `RUN_JUMP_x`, then `KICK` at the first legal frame, the midpoint of the legal window, or the last frame) and the defender is a real controller asked every 6 frames through `observe()` and its legal list, as in play. Modes: `kick`, `parity`, `opportunity`, `compare`.
- Ran base and branch on the same specs, 1,980 kick scenarios each, a second branch run to check determinism (1,980/1,980 identical final-state hashes), plus parity and TR-2 criteria blocks.

## Paths

`evaluation/rc4_dk_eval.py`; results `evaluation/results/rc4_dk/` (`k_base.json`, `k_branch.json`, `p_base.json`, `p_branch.json`, `o_branch.json`, `tr2_base/`, `tr2_branch/`, `analysis/*.py` that print every table below); this report.

## Acceptance criteria → evidence

| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1a | Scripted attacker, early/mid/late presses, standing and running, vs TR-2, spk4, baseline-disguise | Met | 1,980 scenarios per side. Family "a": defenders `tr2g` (greedy), `tr2s` (sampled T=1.0, seeds 1-3), `spk4` (`baseline-weapon-spk4`), `dis` (`baseline-disguise`), `b4` (`versus-baseline`); standing and running; presses early/mid/late; both attacker seats; both directions; defender 2-5 cells ahead; start phase 0 and 3 frames. 1,080 kicks played in family "a" alone. |
| 1b | TR-2 and each bot as attacker where flip+KICK is legal: how often KICK chosen, outcome | Met, result is zero | `opportunity` mode hands the attacker seat to the controller from the first decision after a scripted flip begins: 358 decisions with `KICK` legal (tr2g 40, tr2s 190, b4 32, dis 32, spk4 32, wpn 32), 0 KICK answers. Standard-set games add 1,436 more KICK-legal decisions, 0 KICK. 1,083 flip inputs were issued in those games, so the window is reached constantly and never used. No outcome to report. |
| 1c | Kicks near spikes, gates, walls, guards, downed opponents | Met | Table "Environment" below, base vs branch, 6 games per case (3 presses x 2 seats). |
| 1d | Base vs branch, seat-swapped, fixed seeds, counts | Met | Every spec run on both; seats A/B and both facings enumerated; seeds fixed (1, and 1-3 for sampled). |
| 2 | Observation and legal set unchanged; TR-2 hash `254690a8...` verified; TR-2 loads and runs without fallbacks | Met | `shasum -a 256 agents/rl/weights/ppo-scroll-run-3.json` = `254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab`; `load_net(path, sha)` accepts it; 0 fallbacks / policy errors / aborts in 336 TR-2 games per side (128 in the parity set, 208 in the criteria blocks). `observe()` key paths: 66 on both sides, same hash `e868e45768c6a8c7`, over 960 observations in kick games; no `flip` or kick key in a seat observation; legal vocabulary identical. Diff 25f7f06..e1c061e is empty for `agents/` and the observation, interface and seats modules. |
| 3 | Other TR-2/bot outcome changes on the standard tuning set (not H7) | Met, none | 224 parity games and 208 TR-2 criteria-block games (`greedy-b4` 80, `greedy-spec` 128): all identical on base and branch. |
| 4 | Does TR-2 need anything before TR-3; what must TR-3 learn | Met | "TR-3" section. |

## Tests run

```
PYTHONPATH=<branch> uv run python evaluation/rc4_dk_eval.py kick --out k_branch.json      # 1980 scenarios, 0 errors
PYTHONPATH=<base 25f7f06> uv run python evaluation/rc4_dk_eval.py kick --out k_base.json  # 1980 scenarios, 0 errors
PYTHONPATH=<each> uv run --extra train python evaluation/rc4_dk_eval.py parity --out ...  # 224 games each side
uv run --extra train python -m evaluation.tr2_eval run --block greedy-b4|greedy-spec ...  # 80 + 128 games each side
SDL_VIDEODRIVER=dummy uv run --extra train --extra play pytest -q -p no:cacheprovider tests/test_rl_policy.py tests/test_rl_encoder.py tests/test_rc4_dk.py tests/test_leakage.py tests/test_t28_leaks.py
58 passed in 4.59s
```
I did not run the full suite (QA has: 4284 passed, 71 skipped, 49 xfailed on a clean tree at e1c061e).

## Results

### Parity on the standard tuning set (item 3)
224 games per side: the 8 tuning pairs x 2 seats x 2 orders = 32 combos, each with TR-2 greedy vs `versus-baseline`, vs `baseline-disguise`, vs spk4; TR-2 sampled vs `versus-baseline`; and spk4, `baseline-disguise` and `baseline-weapon` each vs `versus-baseline`. Result: **224/224 identical** (decision chain = per-decision observation digest + legal digest + input; final state hash), 0 diverged, 0 fallbacks, 0 aborted. `KICK` inputs 0 / 0; flip inputs 1,083 / 1,083; seat decisions with `KICK` legal 1,436 / 1,436. Separately the TR-2 criteria tool (`evaluation.tr2_eval`, greedy-b4 80 conditions and greedy-spec 128 games, the SD-1 development conditions) is 208/208 identical on state hash and result (TR-2 b4: 54 win / 20 loss / 6 draw; spec: 82 / 42 / 4), 0 policy errors. These are equivalence checks, not strength claims.

### Reach (scripted attacker, passive defender on a clean 10-cell bridge, 2-7 cells away; hits/kicks, 4 games per cell)
Defender distance is counted from the cell where the attacker started the run or flip (col 1). Standing take-off is col 1; the running flip takes off at col 3.

| jump, press | base: distances hit | branch: distances hit |
| --- | --- | --- |
| standing, early | 2 | 2, 3, 4 |
| standing, mid | 2 | 3, 4 |
| standing, late | 2 | 3, 4 |
| running, early | 3, 4 | 3, 4, 5 |
| running, mid | 3, 4 | 4, 5, 6 |
| running, late | 3, 4 | 6, 7 |

Branch max reach from the take-off cell is 4 (standing) and 5 (running), as approved in #290.1. The kick lands 1-3 cells (standing) or 1-4 (running) beyond where the flip had got to, never past the flip's own landing, and hits only the cell beyond. Base landed 1 cell ahead of take-off every time. Seats A and B give identical counts for the same direction (143 / 163 hits of 270 kicks per direction in family "a").

**Consequence for Saad (not a defect, it follows #290.1):** a standing kick on a rival 2 cells ahead now connects only if KICK is pressed at the first legal frame; at mid or late presses the rival is behind the start cell and is flown over (0/4). Base hit exactly that distance at every press. A running kick has a similar gap (distance 3 missed at mid and late). The useful range moves outward and depends on press timing; a human who learned the old timing will miss close rivals.

### Kicks against TR-2 and the bots as defenders (family "a")
Defender within 2-5 cells, free to act, attacker unarmed. Hit = defender knocked down inside the kick window (`knocked_down` read from the engine snapshot, within 7 ticks of the press). Counts are enumerated cases, not random samples, so no Wilson intervals are quoted.

| defender | standing hits / kicks, base -> branch | running hits / kicks, base -> branch |
| --- | --- | --- |
| TR-2 greedy | 26/96 -> 70/96 | 36/60 -> 24/60 |
| TR-2 sampled (3 seeds) | 78/288 -> 210/288 | 108/180 -> 72/180 |
| versus-baseline | 16/96 -> 56/96 | 28/60 -> 24/60 |
| baseline-disguise | 16/96 -> 56/96 | 28/60 -> 24/60 |
| spk4 | 16/96 -> 56/96 | 20/48 -> 20/48 |

TR-2 does not dodge better than the bots (greedy 70/96 vs 56/96 standing); none of them react to an incoming flip in a way that avoids the kick. 0 attacker deaths in the kick window, 0 defender fallbacks, 0 harness errors. A kick costs no heart (0 hearts lost in every row); only a knockdown. Disarm was not measured (defenders start unarmed here).

### Environment (family "c"; 6 games per case: 3 presses x 2 seats; base -> branch)
| Hazard | Result |
| --- | --- |
| Spikes, clean floor (room 5 col 3, room 4 col 6), 48 kicks each side | attacker died on spikes 24 -> 12. Base died whenever the fixed +1 landing hit the spikes; branch dies only when the kick lands on them (take-off col 9 left in room 4, col 0 right in room 5: 6 of 6), and flies over spikes it does not land on (take-off col 1 / col 8: lands 3 past, no death). Landing on spikes remains fatal. |
| Spikes plus holes (room 2 row 2), 24 kicks | died on spikes 6 -> 6; branch also lands in the cols 4-5 holes and falls in the cases that start next to them (labelled, not a defect). |
| Barred gate (room 2 row 1 col 5, barred by harness), 24 kicks | gate cell never entered or crossed on either side; branch lands at most at col 4 (rightward) or col 6 (leftward). |
| Walls (room 1 col 0, room 3 col 9), 48 kicks | no wall cell entered; branch stops at col 1 / col 8 (offsets 3, 2, 1 from take-off cols 4, 3, 2 and 5, 6, 7). |
| Guards (room 4, guard patrols cols 1-8), 28 kicks (many scenarios end before a flip: the guard reaches and fells the attacker) | guard knocked down by the kick 12 -> 20 of 28; attacker deaths 2 -> 0 (both base deaths were the old +1 landing on spikes). |
| Downed opponent (harness forces 40 frames of knockdown), 42 kicks | 0 hearts lost; knockdown timer never increased or reset on either side (42/42). |
| Room edge (room 6, kick near col 9), 48 kicks | branch flights cross into the neighbouring room and land there (offsets -6 to -8 within the room grid), no crash, no out-of-grid cell, no death. |

### Determinism and replay
Two branch runs of the full 1,980-scenario kick set: 1,980/1,980 identical final-state hashes. The standard-set decision chains are stable base to branch. I did not add a runner trace replay; existing replay tests are in the suite QA ran.

## Leak findings
None found. Probed: seat `observe()` key paths over 960 kick-game observations (identical hash on base and branch, no `flip`, kick or take-off key); legal-list vocabulary; the 224-game digest chain; `git diff` of observation, interface, seats, runner and `agents/` is empty. `plan["flip"]` is display-only (QA verified it appears only in the display observation).

## Baseline fairness
Unchanged. The bots have the same macros as TR-2, and none has KICK. The new rule affects bots and TR-2 identically as defenders (table above), and identically as attackers (they cannot kick).

## Reward and training method
Not changed or run. TR-2 weights untouched.

## Checkpoint reproducibility
`ppo-scroll-run-3.json` SHA-256 `254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab`, loads only with that hash, matches the brief. Not re-derived (no training).

## Train / held-out separation
Not touched. Only `TUNING_STARTS` and the SD-1 development conditions were used; no read of `evaluation/heldout/`.

## Evaluation validity and confounds
- Scripted attackers and passive defenders are deterministic enumerations of the kick rule, not outcome estimates; they measure the rule's geometry, not who wins duels.
- Forced states (knocked-down defender, barred gate) are harness-side edits, labelled above. The defender is a real controller using only its own observation.
- Room geometry limits some cases (run-ups need floor; flips from spike-adjacent cells were skipped when impossible: "no flip possible" cases are in `analysis/cfam.py` output). 506 of 1,980 scenarios had no kick for that reason or because the defender won first.
- The base-vs-branch comparison is exact for the standard set; family "a" differences are caused by the rule, so changed state hashes there (about 70%) are expected. No changed state hash in any scenario without a kick (0 of 1,980).
- Not measured: disarm of an armed rival, art or animation, browser, macOS rendering.

## Local inference performance
Not measured; inference code and weights unchanged. (Label: not measured.)

## Replay and fallback
Fallbacks: 0 across 336 TR-2 games per side (128 parity, 208 criteria blocks), the other 96 parity games and 1,980 scenarios. Aborted: 0. No replay-as-evidence used.

## TR-3 (item 4)
**Does TR-2 need anything first?** No technical change: hash, observation and legal set, and all 336 TR-2 standard-set games are unchanged. The TR-2 checkpoint remains valid as the frozen control on the new rule for everything except kicks.

**What TR-3 must face:**
1. TR-2 was trained and evaluated in a world where nobody kicks. The kick is now a long-reach (2-7 cells depending on timing) knockdown it has never seen; as a defender it is knocked down as often as or more often than the bots (70/96 standing). TR-3's opponent pool needs a kicking opponent (training-only; never H7 or the frozen scripted opponents) or the claim "TR-3 handles the dive kick" will be unsupported. Whether a knockdown actually costs a duel is not measured here (the scripted attacker is unarmed; the follow-up lunge is the cost).
2. TR-3 cannot kick itself. `KICK` is not a macro and not in the 9-slot encoder vocabulary. Adding it changes the macro vocabulary and observation boundary, which needs Saad's approval (CQ-1) and invalidates TR-2's encoder. If Saad wants the rival to kick, that is a design decision to take before TR-3, not something TR-3 can learn from today's action space.
3. The new timing dependence of reach (press early for 2, press late for 4 or more) is information a policy would need to read from its own observation (`me.motion.frame` is present; the flip target is `motion.to`). That is allowed and already visible; no new field needed.

## Findings
- [note, for Saad] Reach and timing now depend on press time (table above); old 2-cell kicks are missed at mid/late presses. Matches #290.1; confirm intended when you playtest.
- [note] The AI cannot kick, so the #290.5 expectation that TR-2 "executes" dive kicks cannot hold on the current action space (0 of 1,794). Reported as a finding, not a failure of the branch.
- [note, unverified] Art, animation and visible-pose coherence are outside this gate (QA also did not see it; #290.3 pending).
- No blocker, major or minor defect found.

## Known limitations
Machine was loaded by a concurrent QA run; all numbers are counts, not timings. Seat-swap is covered by enumeration (both seats, both facings), not by a duel win-rate. Held-out set and H7 untouched by design.

## Unresolved findings
None that block. The two notes above are for Saad and Gate 3.

## Requested next action
Orchestrator (Gate 3): record ACCEPT WITH NOTES; put the two notes (reach/timing change; AI cannot kick) in front of Saad with the art check (#290.3) and human playtest (#290.5) before TR-3. Read `reports/RC4-DK-eval.md` and `evaluation/results/rc4_dk/` on `gate/RC4-DK-eval`.

## Student decision required
None new. Saad's decision (not mine): whether the rival should be able to dive kick (CQ-1, macro vocabulary) before TR-3, and whether the new reach timing is as intended.
