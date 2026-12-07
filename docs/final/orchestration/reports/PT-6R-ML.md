---
handoff_id: HO-PT-6R-ML-ml-agent
task_id: PT-6R-ML
date: 2026-12-06 ET
from: ml-agent
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-6R-ML.md@d5f9b6c; reports/PT-6R-RR-rules-reviewer.md@d5f9b6c; reports/PT-456-ML.md@89056f8; reports/PT-456-eval.md@dc649e4; DECISIONS #259 (main 4c36c9d, via the coordinator's message)
source_branch: ml/PT-6R-ML
source_commit: 4568dbff5a10e0ce5e3db8bee5fe8a70dc24be36 (engine measured; experiment/scroll). The work is this report only; no repository production change.
reviewed_commit: n/a
verdict: n/a
scope: measured impact of the revised spike rules (R-V-new-1, -2, -3) on TR-2, TR-1 and the scripted baselines, development starts only
next_action: Evaluation Specialist reads sections 1 to 5 before any re-measurement or H7 disclosure text; Tech Lead reads finding F2 (baselines)
student_decision_required: no
---

# PT-6R-ML: ML Agent report (impact of the revised spike rules)

Status: done. Investigation only. No training, no optimiser step, no weights change, no `evaluation/heldout/**`, no H6/H7, no paid call. Every number is a scratch measurement on engine 4568dbf with a monkeypatch model of the rule, sealed weights, development starts. They are not claims about any criterion and not the real fix.

## Work completed
Built a scratch model of the revised rules (headline = #259 as decided: any rival occupancy of a spike cell kills, sprung or not; guards immune; guards spring spikes). It is played through `evaluation/tr2_eval.py` for TR-2, TR-1 and five scripted baselines, in four modes: `none` (engine as is), `push` (the earlier PT-6 push-only variant), `r1` (new rule, guards do not spring) and **`r1g` (headline: new rule plus guards spring)**. `r1` is comparison only. The model reproduces the PT-456 numbers exactly in `none` and `push` (TR-2 greedy-b4 79W 1L / 75W 5L; sampled-problem 461W 19L / 298W 182L), which validates the harness. A cell-level reachability analysis of the arena under the new rule was also run.

## Paths
- This report. Scratch (outside git): `/private/tmp/claude-501/s/244113509349/scratchpad/pt6r/` : `model.py` (rule model), `run.py`, `all.sh`, `agg.py`, `agg.txt` (all tables), `reach.py` (reachability), `out/*.json` (per-game rows), `src/` (engine 4568dbf from `git archive`, untouched).
- Reproduce: `cd .../pt6r/src && uv run --frozen --all-extras python -I ../run.py ../out/X.json MODE tr2|tr1|base BLOCKS`, then `python3 ../agg.py`. Deterministic (greedy seed 10000, sampled seeds 60000-60019).
- TR-2: `agents/rl/weights/ppo-scroll-run-3.json` sha256 `254690a8...6ebab` (verified). TR-1: `/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-run-03ead03/tools/rl/logs/scroll-run-2/weights.json` sha256 `a6fac3c8596ffc8031bcb8a313953685cbcd9d5bba3fe4b438e8f2ee4b89eb45` (verified by `shasum -a 256`; matches PT-456-eval).

## The scratch model (what it does, what it does not)
- Death route is logged by context. Routes: walk (LEFT/RIGHT move), runup (first cell of a run-jump), step (careful step), jump_land (landing of a jump or flip), climb, fall, push (hit push or block recoil), standing (on the cell at the end of a tick, not just arrived).
- R-V-new-1: after `_enter` (any `how`), after `Duel._push`, and an end-of-`Duel.tick` check for a standing, non-airborne rival on a spike cell, all kill with `died:spikes`, regardless of `mech.spikes[cell]`. Terminal state is recomputed so a double death gives `draw:both_died`.
- R-V-new-2: guards immune (already true in code; nothing changed).
- R-V-new-3 (`r1g`): standing or walking (not downed) guards add their own cell and the two neighbours to the `near` set passed to `mech.tick`.
- #259 "protected hit on a downed rival: no push" is **not modelled**: PT-7 protected hits do not exist at 4568dbf (hits push as before), so push deaths here may be slightly overcounted against the final engine.
- Not modelled: PT-4/PT-5 (sword flight, gate cut-off) and PT-7. All other engine behaviour is as at 4568dbf.

## 1. TR-2 and TR-1 (headline `r1g`, versus `none` and `push`)
Spike deaths counted per game (a game can have several: one per dead rival, max 2). "learner" = TR seat, "opp" = baseline-4 or the specialist. W/D/L from the TR seat.

| Subject, block (games) | mode | W / D / L | mean frames | games with a spike death | learner deaths by route | opp deaths by route |
| --- | --- | --- | --- | --- | --- | --- |
| TR-2 greedy-b4 (80) | none | 79/0/1 | 677 | 6 | 0 | walk 2, jump_land 4 |
| | push | 75/0/5 | 581 | 22 | push 4 | walk 2, jump 2, push 14 |
| | **r1g** | **70/0/10** | **260** | **49** | step 7, push 2 | step 24, push 12, walk 2, jump 2 |
| TR-2 greedy-spec (128) | none | 128/0/0 | 607 | 12 | 0 | walk 4, jump 8 |
| | push | 124/0/4 | 462 | 46 | push 4 | push 34, others 8 |
| | **r1g** | **116/2/10** | **174** | **90** | step 12 | step 48, push 24, walk 4, jump 4 |
| TR-2 greedy-lurk (80) | none | 68/10/2 | 1185 | 0 | 0 | 0 |
| | push | 65/10/5 | 1141 | 11 | push 3 | push 8 |
| | **r1g** | **59/4/17** | **749** | **28** | step 15, push 1 | step 6, push 6 |
| TR-2 sampled-problem (480) | none | 461/0/19 | 680 | 1 | 0 | jump 1 |
| | push | 298/0/182 | 600 | 175 | push 165 | push 9, jump 1 |
| | **r1g** | **385/0/95** | **235** | **325** | step 24, push 58 | step 240, push 3 |
| TR-2 sampled-collateral (1,440) | none | 1402/5/33 | 614 | 99 | fall 1 | walk 20, jump 78 |
| | push | 1350/5/85 | 521 | 422 | push 57, fall 1 | push 303, walk 20, jump 41 |
| | **r1g** | **1265/2/173** | **232** | **866** | step 136, push 20, fall 1 | step 405, push 243, walk 20, jump 41 |
| TR-1 greedy-b4 (80) | none | 73/6/1 | 1164 | 4 | 0 | jump 4 |
| | push | 73/6/1 | 976 | 24 | 0 | push 22, jump 2 |
| | **r1g** | **75/2/3** | **352** | **54** | step 2 | step 32, push 18, jump 2 |
| TR-1 greedy-spec (128) | none | 120/8/0 | 1184 | 8 | 0 | jump 8 |
| | push | 120/8/0 | 875 | 50 | 0 | push 46, jump 4 |
| | **r1g** | **124/0/4** | **227** | **100** | step 4 | step 60, push 32, jump 4 |
| TR-1 greedy-lurk (80) | none | 2/78/0 | 3520 | 0 | 0 | 0 |
| | push | 2/78/0 | 3520 | 0 | 0 | 0 |
| | **r1g** | **6/72/2** | **3265** | **6** | step 2 | step 4 |
| TR-1 sampled-problem (480) | none | 242/228/10 | 2438 | 17 | jump 3 | jump 14 |
| | push | 229/226/25 | 2415 | 64 | jump 3, push 18 | jump 14, push 29 |
| | **r1g** | **429/27/24** | **800** | **303** | step 14, jump 3, push 3 | step 249, push 28, jump 6 |
| TR-1 sampled-collateral (1,440) | none | 1379/25/36 | 900 | 85 | jump 1 | jump 84 |
| | push | 1355/17/68 | 702 | 439 | push 40 | push 358, jump 41 |
| | **r1g** | **1329/15/96** | **276** | **955** | step 77, push 11 | step 517, push 314, jump 41 |

Route totals for the learner under `r1g` over all blocks: TR-2 step 194, push 81, fall 1; TR-1 step 97, push 14, jump 3. Zero deaths by `climb` or `standing` for any subject in any block (the per-frame check never fired alone; arrival hooks and pushes covered every case seen). Falls: one TR-2 landing on spikes, already deadly today.

Reading, with the label "fixed policy against a non-adapting opponent":
- Spike death becomes the norm in games rather than a rarity: games with a spike death rise from 0.002 to 0.68 per game (TR-2 sampled-problem), mean game length falls from about 680 to about 235 frames (TR-2) and from about 2,440 to 800 (TR-1 problem block).
- **The scripted opponent is the main victim** (F2): baseline-4 dies by a careful step onto spikes in 240 of 480 TR-2 problem games. Its planner treats a careful step as safe (`agents/baseline.py:164`, `how in ("run","jump")`). That is why TR-2's problem-block record under the new rule (385W 95L) is better than under the push-only rule (298W 182L), not a sign of the learner changing.
- TR-2 still dies: learner deaths under `r1g` are step 24 and push 58 in the problem block; losses 19 to 95. Losses at greedy-b4 go from 1 to 10 of 80 (training combos and V7: not split here).
- TR-1 is hit by the careful step rule as well (greedy-b4 1 to 3 losses) but gains many wins, mainly because the opponent dies (problem block 242W 228D 10L to 429W 27D 24L).
- Comparison with the push-only variant: new rule kills the learner less by push (TR-2 problem 165 to 58) because the games end earlier, and adds step deaths. Total TR-2 learner spike deaths in the problem block: 165 (push) vs 82 (new).

## 2. Which starts change (against `none`, same game ids)
Games whose W/D/L differs from `none`, under `r1g` (starts with most changes shown):
- TR-2 greedy-b4: 9 of 80 in 6 starts (p02f 2, p04l 2, p11f 2, V7-3, V7-5, V7-6). greedy-spec: 12 in 3 starts (p02f, p04l, p11f). greedy-lurk: 15 in 8 starts. sampled-problem: 80 in 3 starts (V7-5 51, V7-1 27, p04f 2). sampled-collateral: 164 in 20 starts (p04l 39, p11f 39, p02f 30, p13f 9, V7-3 8, V7-4 7).
- Push-only variant for the same TR-2 blocks changed p11l (105 of 480) and V7-5 (48) first. The new rule moves the damage to V7-5, V7-1 and the p02f/p04l/p11f starts, and p11l no longer appears.
- TR-1 greedy-b4: 6 in 3 starts (p04f, p05f, p11l). greedy-spec: 12 in p04f, p05f, p11l. sampled-problem: 206 in 4 starts (p04f 110, p11l 79, V7-1 12, V7-5 5). sampled-collateral: 117 in 27 starts (p05f 38 first).
- The starts that change are largely those whose route to the opponent crosses a spike row (arena rooms 2, 4, 5). Per-start tables are in `agg.txt`.

## 3. Scripted baselines (each seat plays the named controller against baseline-4; 80 conditions x 2 seats = 160 games)
| Controller (160) | mode | W/D/L | mean frames | games with spike death | ctl deaths by route |
| --- | --- | --- | --- | --- | --- |
| baseline-4 | none | 70/20/70 | 831 | 8 | jump 4 |
| | push | 72/16/72 | 580 | 76 | push 34, jump 4 |
| | **r1g** | **72/16/72** | **447** | **116** | step 30, push 24, jump 4 |
| disguise | none | 66/20/74 | 912 | 12 | jump 8 |
| | **r1g** | **72/16/72** | **447** | **116** | step 30, push 24, jump 4 |
| weapon | none | 74/18/68 | 750 | 8 | jump 4 |
| | **r1g** | **70/18/72** | **454** | **114** | step 32, push 24, jump 4 |
| lurk | none | 64/64/32 | 2138 | 8 | 0 |
| | **r1g** | **108/38/14** | **1011** | **102** | step 4, push 2 |
| wait-only | none | 12/46/102 | 1330 | 8 | 0 |
| | **r1g** | **94/18/48** | **531** | **106** | push 14 |

Symmetry (baseline-4 vs baseline-4: 58 deaths each seat) means the step death hits both baselines equally. The lurk and wait baselines gain wins because the baseline-4 opponent steps onto spikes. Push-only rows are in `agg.txt`.

## 4. Effect of R-V-new-3 (guards spring spikes): off vs on
Identical W/D/L, deaths by route and game length for every subject and block (`r1` and `r1g` rows above and in `agg.txt`). Reason: lethality is occupancy-based and does not read the spike timer, and neither TR checkpoint's encoder nor the scripted baselines read `spikes_sprung` (grep of `agents/rl/encoder.py` finds no spike reference; baselines use tile geometry). What changes is the amount of sprung time: mean `spikes` frames sprung per game rises, for example TR-2 greedy-lurk 139 to 576, TR-1 greedy-lurk 736 to 3,190, baseline-4 vs baseline-4 129 to 183. That is an observation and rendering difference only (`spikes_sprung`), and the leak test the reviewer asked for is a Tech Lead test, not measured here. So on these policies the guard-spring choice has no measured outcome effect.

## 5. Arena rooms: are any routes forced over spikes?
Cell-level state graph built by driving the engine (one rival, all ten movement actions from every reachable standing or hanging state, 32 training cells plus 16 V7 start cells as roots, initial mechanics, plates and loose floors not triggered, no opponent action, no guards). 162 cells reachable under `r1g`.
- The only cells lost are the 4 spike cells themselves: (2,2,2), (2,2,7), (4,2,6), (5,2,3). **No room and no non-spike cell becomes unreachable. No start pair becomes disconnected** (16 training pairs, 8 V7 starts).
- Crossing a spike cell on its own row now needs a jump or flip over it (jump-over edges found: room 2 col 2 and col 7, 2 each; room 4 col 6, 9; room 5 col 3, 9). Walking and careful steps over them end in death.
- With every jump over a spike removed, three training pairs are connected only one way: (1,2,8) to (4,2,4) (B cannot reach A's cell), (2,2,6) to (5,2,4) (B cannot), and (5,2,5) to (1,2,9) (A cannot). All 8 V7 starts stay connected both ways. These are pairs where a route requires a flip over a spike, so a policy or baseline that never flips over spikes cannot take that route (the other route may be a one-way drop). Not a disconnection.
- Limits: static one-rival model, no plate or gate state change, no guard blocking; the real game can differ.

## 6. #260 additions: grounded vs airborne, both-direction routes, exploration, route completion, combat
**Grounded vs airborne.** The model kills only for a grounded rival: at the end of a move (arrival: walk, run-up, step, jump or flip landing, climb, fall landing, push) and in the end-of-tick check, which requires `posture == "standing"` and `not _airborne`. A rival in flight over a spike cell, or falling past it, is not touched. Evidence from the engine: in the reachability graph under the new rule every jump-over edge listed in section 5 (room 2 cols 2 and 7, 2 each; room 4 col 6, 9; room 5 col 3, 9) ends alive at the far side, while a landing on the cell (`jump_land`, 41 to 78 opponent deaths per collateral block) and a step onto it still die. I did not inspect a per-frame position during a flip; the claim rests on those end states.

**Required routes from both spawns, both directions.** Arena spawns A (1,2,2) and B (3,2,7), and every other start cell used in development (32 training cells, 16 V7 cells): all 16 training pairs and all 8 V7 starts are connected from each side to the other's cell, in both directions, under the new rule (`reach.json`, `chk.py`; same as today). Where a route needs a flip over a spike, the flip works (previous paragraph); no route needs a walk or careful step across one. This is the static cell graph of section 5 (initial mechanics, one rival, no guards, no plate effects): not a proof for every plate and gate state.

**Exploration, route completion, combat, win rate** (TR-2 and TR-1 sealed weights, `none` vs headline `r1g`, same game ids, fixed policy against a non-adapting opponent). "Sighted" = fraction of games where the seat saw a rival (exploration/discovery proxy); "decisive" = game ended by a kill rather than time-up (route completion proxy); hearts per game for each side; spike death rate per game for each side.

| Subject, block | mode | win / draw / loss | sighted | median first sight (frames) | decisive | hearts lost: TR / opp | spike death/game: TR / opp |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TR-2 greedy-b4 (80) | none | .988/0/.013 | 1.00 | 126 | 1.00 | 0.51 / 1.95 | 0 / .075 |
| | r1g | .875/0/.125 | .56 | 60 | 1.00 | 0.23 / 1.06 | .113 / .500 |
| TR-2 greedy-spec (128) | none | 1.00/0/0 | 1.00 | 126 | 1.00 | 0.45 / 1.98 | 0 / .094 |
| | r1g | .906/.016/.078 | .48 | 60 | .984 | 0.09 / 0.95 | .094 / .625 |
| TR-2 greedy-lurk (80) | none | .850/.125/.025 | .89 | 294 | .875 | 0.65 / 1.75 | 0 / 0 |
| | r1g | .738/.050/.212 | .76 | 246 | .950 | 0.46 / 1.36 | .200 / .150 |
| TR-2 sampled-problem (480) | none | .960/0/.040 | 1.00 | 138 | 1.00 | 1.15 / 1.94 | 0 / .002 |
| | r1g | .802/0/.198 | .46 | 120 | 1.00 | 0.47 / 0.60 | .171 / .506 |
| TR-2 sampled-collateral (1,440) | none | .974/.003/.023 | .99 | 126 | .997 | 0.53 / 1.95 | .001 / .068 |
| | r1g | .878/.001/.120 | .56 | 60 | .999 | 0.27 / 1.11 | .109 / .492 |
| TR-1 greedy-b4 (80) | none | .912/.075/.013 | .85 | 300 | .925 | 0.44 / 1.81 | 0 / .050 |
| | r1g | .938/.025/.037 | .39 | 78 | .975 | 0.12 / 0.85 | .025 / .650 |
| TR-1 greedy-spec (128) | none | .938/.062/0 | .88 | 336 | .938 | 0.36 / 1.84 | 0 / .062 |
| | r1g | .969/0/.031 | .31 | 72 | 1.00 | 0.03 / 0.77 | .031 / .750 |
| TR-1 greedy-lurk (80) | none | .025/.975/0 | .03 | 408 | .025 | 0.03 / 0.12 | 0 / 0 |
| | r1g | .075/.900/.025 | .03 | 408 | .100 | 0.03 / 0.12 | .025 / .050 |
| TR-1 sampled-problem (480) | none | .504/.475/.021 | .57 | 426 | .525 | 0.47 / 1.43 | .006 / .029 |
| | r1g | .894/.056/.050 | .44 | 252 | .944 | 0.36 / 0.70 | .042 / .590 |
| TR-1 sampled-collateral (1,440) | none | .958/.017/.025 | .94 | 216 | .983 | 0.55 / 1.88 | .001 / .058 |
| | r1g | .923/.010/.067 | .44 | 84 | .990 | 0.17 / 0.93 | .061 / .606 |

Reading. (1) Sighting falls sharply (TR-2 near 1.00 to 0.46 to 0.56; TR-1 0.94 to 0.44): the game ends before the rivals meet, because the scripted opponent dies on spikes (F2) or a rival dies early. Discovery and initiation measures from TR-2-V are therefore not comparable across the rule change; they are conditional on sighting. (2) Combat is shorter and cheaper (hearts lost by both fall), as fewer sword fights occur; combat performance under the new rule is mostly not measured because fewer games reach a fight. (3) Learner-initiated share is among sighted games only and varies (TR-2 problem .72 to .65; TR-1 collateral .29 to .11). (4) TR-1's win rate on the problem block rises (.50 to .89) because the opponent dies, TR-2's falls (.96 to .80) because the learner dies by push or step more often than before in the games that matter. These are measurements, not a ranking and not criterion results. (The earlier tables use the same games; the second run of `none` and `r1g` reproduces the same W/D/L counts.) Baselines: W/D/L and length are in section 3; the scripted controllers have no sighting or hearts fields in this harness, so those are not reported for them.

## Acceptance criteria to evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Scratch model: every rival occupancy lethal (all routes plus per-frame), guards immune, with and without R-V-new-3 | Met | model section; modes r1 and r1g; headline r1g per #259 |
| 2 | Spike deaths per game and by route for TR-2, TR-1, scripted baselines | Met | sections 1, 3 |
| 3 | W/D/L, episode length, starts that change | Met | sections 1 to 3, `agg.txt` |
| 4 | Arena rooms with routes forced over spikes | Met (static model) | section 5 |
| 5 | Compare to the push-only PT-6 variant | Met | sections 1, 2, 3 (`push` rows; harness reproduces PT-456 numbers) |
| 6 | No training, weights, heldout, H7 | Met | none touched; engine copy via `git archive` |

## Tests run
No repository test run: only scratch scripts via `uv run --frozen --all-extras python -I`, policy forward passes only. Full suite not run (brief: read-only; no repository file other than this report changed).

## Findings
- **[major, design consequence] F1 The new rule changes TR-2's development record across many starts** (reproduced: greedy-b4 79W 1L to 70W 10L; sampled-problem 461W 19L to 385W 95L; collateral 33 to 173 losses of 1,440). The TR-2-V picture and the control cannot be read against the pre-rule numbers; both arms need re-measurement on the real engine. TR-1 is affected too (collateral 36 to 96 losses).
- **[major] F2 The scripted baselines do not know a careful step now kills.** baseline-4 (and the disguise, weapon, lurk, wait-only variants that reuse its movement) dies by `step` onto spikes in about 25 to 50 percent of games (TR-2 problem block 240 of 480; baseline-vs-baseline 30 per seat in 160). `agents/baseline.py:164` and `agents/macros.py:212` model spikes as lethal only for run and jump. As the opponent dies, TR results improve. The baselines need updating (Tech Lead) before any opponent-based measurement is trusted, and the comparison would then change again. I did not change them.
- **[minor] F3 R-V-new-3 has no measured outcome effect** for these policies (section 4); it is a visibility and disguise-tell choice.
- **[minor] F4 `climb`, `standing` and per-frame-only deaths never occurred** in about 12,000 games: the arrival hooks cover them. The reviewer's test list (climb onto spikes, standing when sprung) will need hand-built tests, not these games.
- No unverified claim about the real fix: the model is a monkeypatch.

## Known limitations
- Monkeypatch model, not the Bug Fix agent's code. PT-4, PT-5, PT-7 not present. #259 "no push by a protected hit on a downed rival" not modelled, so push deaths may be overstated for the final engine.
- Fixed policies and non-adapting scripted opponents; TR-2 and TR-1 are not retrained. Baselines not updated for the new rule (F2).
- Route label `walk` includes LEFT/RIGHT moves; `runup` the first cell of a run-jump. A death inside a nested fall started by a jump is labelled `fall`.
- Reachability (section 5) is static and approximate.
- Per-game W/D/L changes are counted by game id against `none`; they include games that change for reasons other than a death the new rule causes (the games diverge once any spike death occurs).
- Wall times observed on a shared machine; TR-1 2,208 games took about 7 minutes per mode with parallel jobs.

## Unresolved findings
F1 and F2 need decisions and work from others (Evaluation Specialist, Tech Lead); none are mine to fix.

## Requested next action
Evaluation Specialist: read sections 1, 2, 4 and F1/F2 before deciding on the re-measurement and the H7 disclosure 7 text. Tech Lead: F2 (update the scripted baselines' spike model for the new rule, with tests) before opponent-based re-measurement. The real fixes should be compared against these scratch numbers (the harness in the scratch directory reproduces them).

## Student decision required
None new. For Saad's information (not asked): under the decided rule the sealed TR-2 loses more development games than today and the scripted opponents die by stepping onto spikes, so any candidate-versus-control comparison depends on baseline updates and a re-measurement.
