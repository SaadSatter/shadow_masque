---
handoff_id: HO-PT-6R-STARTS-ml-agent
task_id: PT-6R-STARTS
date: 2026-12-06 ET
from: ml-agent
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-6R-STARTS.md@4fa980c; reports/PT-6R-eval.md@faa4840 (gate/PT-6R-eval); reports/PT-6R-ML.md@2fa2ab4
source_branch: ml/PT-6R-STARTS
source_commit: faa4840 (base; this report plus scratch scripts and result text under docs/final/evaluation/pt6r-starts/; no production, test, tool or weights change)
reviewed_commit: n/a
verdict: n/a
scope: why TR-2 loses at p11l/A, p11l/B and V7-5/B under the revised spike rules (#258 to #260): geometry, frame traces, seat/role/mirror comparisons, TR-1 and scripted baselines in the same placement, and a stand-clear probe; per-condition conclusion (learned weakness, inherent disadvantage, or both)
next_action: Orchestrator takes sections 7 and 8 to Saad (the guard-push rule question, the reference-per-start question, and what to do about TR-2 exposure). Tech Lead needs finding S4 and section 5 when updating the baseline planner
student_decision_required: yes
---

# PT-6R-STARTS: ML Agent report (why TR-2 loses at three start conditions)

Status: done. Investigation only. No training, no optimiser step, no weights change, no `evaluation/heldout/**` file read, no H6/H7, no paid call, no full test suite (the brief says read-only and the user said not to run it). Every number is a policy forward pass or a scripted-controller game on development starts (the 80 SD-1 conditions, V7 = `validation_b`) on engine 4568dbf with the ML Agent's scratch rule model (`pt6r/model.py`, headline `r1g`, unchanged) and, where labelled, the Evaluation Specialist's scratch step-aware planner patch. Nothing here is a criterion result, a claim about the shipped engine, or a claim about the real fix.

## Labels used throughout
- **Revised** = scratch `r1g` rule model (any rival occupancy of a spike cell kills, guards immune and spring spikes) plus the scratch step-aware planner patch (`step`), which is what PT-6R-eval called the corrected baseline. It also reaches the TR macro executor (it inherits the same `RoomView._enter`), so TR-2 and TR-1 no longer plan a careful step onto spikes. Headline for this report.
- **Historical** = engine 4568dbf as is (`none`), planners unchanged. Kept in separate tables.
- Games: TR rows are 20 sampled seeds (60000 to 60019) times three opponents (baseline-4, disguise, weapon) = 60 per condition. **Effective sample is smaller**: baseline-4 and weapon opponents play identical games at p11l, and all three play identical games at V7-5, so the 60 games are 20 seeds with 3 to 10 distinct trajectories per cell (`tables.txt`, "distinct outcomes"). Scripted controllers are deterministic: one distinct game per matchup however many seeds are asked. No intervals computed; they would overstate precision.
- Reproduction check: the three TR-2 loss counts under the revised model (42, 44, 48 of 60) equal the PT-6R-eval per-start tables exactly.

## Work completed
1. Built a per-frame tracing harness (`trace.py`) on top of the PT-6R-ML model: both rivals' cell, posture, facing, hearts, attack, stance every frame, both guards, and every hit or blocked-attack recoil with the reason (guard or rival).
2. Located the three conditions in the arena (section 1) and traced every spike death in the 180 TR-2 and 180 TR-1 games (sections 2, 3).
3. Compared the same placements with the seat label swapped, the roles swapped, and mirrored (section 4), and put TR-1 and the scripted controllers in the same placement (section 5).
4. Ran the scripted stand-clear probe (section 6) and the 2x2 (rule x planner) for the scripted baseline to separate rule effects from planner effects (section 5).
5. Wrote the per-condition conclusions (section 7).

## Paths
- This report. A one-line pointer at `docs/final/orchestration/reports/PT-6R-STARTS.md` (the name the brief gave).
- `docs/final/evaluation/pt6r-starts/`: scripts `trace.py` (harness), `s1.sh` to `s5.sh` (the run stages), `tab.py`, `analyze.py`, `fatal_detail.py`, `tail.py`, `arrive.py`, `show.py`; results `tables.txt` (W/D/L per condition and opponent for every run), `analyze.txt`, `fatal.txt` (who killed whom, from where, how it arrived), `traces.txt` (three frame-by-frame traces), `arrive.txt` (arrival timing).
- Scratch (outside git): `/private/tmp/claude-501/s/244113509349/scratchpad/pt6r-starts/` (per-game JSON including full per-frame trajectories, about 330 MB). The scripts use that absolute path and the PT-6R-ML scratch engine copy `.../pt6r/src` and `.../pt6r/model.py`; they are evidence, not a supported tool.
- TR-1 weights `/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-run-03ead03/tools/rl/logs/scroll-run-2/weights.json` (sha256 `a6fac3c8...eb45`); TR-2 `agents/rl/weights/ppo-scroll-run-3.json` (`254690a8...6ebab`). Both hashes are enforced by `load_checkpoint` in every run.

## 1. Geometry: spike cells, spawns, contact points
Cell notation (room, row, col), row 0 on top. Spike cells: (2,2,2), (2,2,7), (4,2,6), (5,2,3). **All 134 TR-2 losses at the three conditions end at one spike, (5,2,3) in the Pit Hall (room 5)**, by one push from (5,2,2) in the +1 direction (`fatal.txt`: 42, 44, 48 of 48, pushdir +1, victim cell (5,2,2)). No other spike appears in any loss.

Pit Hall (room 5), `____L__t_#` / `__.__P___#` / `___^__r__#`:
- The only way from the middle row (row 1) to the bottom row (row 2) without a long detour is the one-cell gap at (5,1,2). It drops to (5,2,2), the cell directly west of the spike (5,2,3). A rival that drops there cannot choose another landing cell.
- The Pit Hall guard patrols row 2, columns 1 to 8, and crosses the spike cell (guards are immune). Its west end is column 1, the cell next to (5,2,2). A guard at column 1 facing east that stabs a rival standing at (5,2,2) pushes it one cell east onto the spike: instant death at any hearts.
- Room 4 is the exact mirror (gap (4,1,7), landing (4,2,7), spike (4,2,6), guard east end column 8). The same hazard appeared there in a few games (3 TR-2 and 1 TR-1 deaths at (4,2,7), pushed -1).
- (5,2,2) is therefore a lethal cell for anyone standing there when an attacker is at column 1 (or any cell west of it). It is symmetric in the rules and asymmetric in who is forced to use it.

Starts (arena set; V7 uses its own guard posts):
| Condition | TR cell | Opponent cell | Rooms to Pit Hall (TR / opponent) | First frame in room 5 (median) |
| --- | --- | --- | --- | --- |
| p11l/A and p11l/B | (1,1,5) | (6,2,6) | 4 (1,2,6,5) / 1 | TR 103, opponent 19 (`arrive.txt`) |
| V7-5/B | (6,1,8) | (4,0,6) | 1 / 2 (4,6,5) | TR 19, opponent 55 |
| p11f/A, p11f/B (role swap of p11l) | (6,2,6) | (1,1,5) | 1 / 4 | TR 19 |
| V7-5/A (role swap of V7-5/B) | (4,0,6) | (6,1,8) | 2 / 1 | TR 127 (34 of 60 games) |

p11l/A and p11l/B have identical placements (the TR is at (1,1,5) in both; only the seat letter differs). V7-5/A and V7-5/B are the role swap of each other. p11f is the role swap of p11l.

Timing: the Pit Hall guard starts at (5,2,8) walking west and is at its west end, column 1, from about frame 104 to 118 (and again later). In p11l the TR arrives at room 5 on row 1 at about frame 103 and drops at about frame 120. The opponent, 1 room away, is in room 5 at frame 19 and at (5,2,2) at frame 23, when the guard is at column 7, and takes a guard hit at frame 39 (hearts 3 to 2) in all 120 p11l games. The guard phase at the drop is deterministic: the late arrival always meets the guard at its west turn.

## 2. Frame-by-frame traces of representative losses (revised, TR-2)
Full traces in `traces.txt`. Tuple order is (frame, rival A, rival B, guards); each rival is (room, row, col, facing, posture, hearts, attack, stance, knocked). TR is A at p11l/A and B at V7-5/B.

**(a) p11l/A seed 60000 vs baseline-4, loss at frame 126 (30 of the 42 losses are this shape).**
```
frame  TR (A)                     opponent (B)               guard (pit hall)
102    (6,1,9) stand 3 hearts     (5,2,6) stand 2 hearts     (5,2,2)
104    (5,1,3) stand              (5,2,6)                     (5,2,1)     TR enters room 5 on row 1, guard at its west end
106-118 (5,1,3) waits             (5,2,6) -> (5,2,5)         (5,2,1)     guard stands at column 1 for 14 frames
120    (5,1,2) fall               (5,2,5)                     (5,2,1)     TR drops through the gap
122    (5,2,2) stand              (5,2,5)                     (5,2,1)     lands next to the guard
126    (5,2,3) DEAD, hp 0         (5,2,5) 2 hearts            (5,2,1)     guard stab pushes TR +1 onto the spike
```
Landing to death: 4 frames. The opponent never touched the TR; the win is credited to it.

**(b) p11l/A seed 60001 vs disguise opponent, loss at frame 177 (the rival-hit shape, 12 of 42).** The TR has dropped through the gap at frame 132 and stands at (5,2,1), the safe west side, from 137 to 153, with the opponent above it on row 1. At frame 156 the TR steps east to (5,2,2) while the opponent drops through the gap; the opponent lands at (5,2,1), west of the TR, at 159. The TR turns to face it at 165, and at 177 the opponent lunges and pushes it onto the spike. The TR left a safe cell for the spike-adjacent one at the moment the opponent was falling in behind it.

**(c) V7-5/B seed 60000 vs baseline-4, loss at frame 105 (all 48 losses are this trajectory).**
```
frame  opponent (A)                TR (B)
56     (5,2,1)                     (5,1,4)  fights the room-5 row-1 guard (lunge, sweep)
77     (5,1,3)                     (5,2,2)  TR has dropped to the landing cell; opponent is above it
83-86  (5,1,2) fall -> (5,2,1)     (5,2,2)  opponent drops, lands on the cell WEST of the TR (its own cell is taken)
88-102 (5,2,1), turns toward TR    (5,2,2)  TR waits 31 frames at the cell next to the spike
105    (5,2,1) lunge               (5,2,3) DEAD, hp 3 -> pushed onto the spike at full hearts
```
The TR did not lose hearts in the fight that killed it. In all 48 losses the victim cell is (5,2,2), the push is +1, the attacker is the rival (not a guard), and the TR has spent exactly 31 frames at (5,2,2).

## 3. What the 134 TR-2 deaths look like (`fatal.txt`)
| Condition | TR-2 revised W/D/L (n=60) | losses by guard stab / rival hit | arrival at (5,2,2) | frames at (5,2,2) before the hit |
| --- | --- | --- | --- | --- |
| p11l/A | 18 / 0 / 42 | 30 / 12 | 30 by the gap drop, 12 walking | 4 (median), up to 118 |
| p11l/B | 16 / 0 / 44 | 34 / 10 | 34 by the drop, 10 walking | 4 (median), up to 118 |
| V7-5/B | 12 / 0 / 48 | 0 / 48 | 48 by the drop | 31 (all) |

So 64 of the 86 p11l losses are guard stabs: the guard, immune to spikes, pushes the rival onto them. At V7-5/B every loss is a rival's lunge. In both, the TR stands on (5,2,2) with its back to the spike and an attacker coming from the west. TR-2 wins at p11l when it does not die: 18 of 18 non-spike games are wins (no draws at all).

## 4. Seat-swapped, role-swapped and mirrored comparisons
Revised (TR-2, 60 games each; historical in section 8):
| Comparison | Result | Reading |
| --- | --- | --- |
| p11l/A vs p11l/B (same placement, seat letter swapped) | 18W 42L vs 16W 44L; guard 30 vs 34 | no seat effect: the 2-game difference is within what 20 seeds with 6 distinct trajectories give. The placement is what matters |
| p11l (TR at (1,1,5)) vs p11f (TR at (6,2,6), role swap) | 18W 42L and 16W 44L vs 60W 0L and 57W 3L | the same two start cells give the (6,2,6) side 117 of 120 wins and the (1,1,5) side 34 of 120 |
| V7-5/B vs V7-5/A (role swap) | 12W 48L vs 49W 11L | the other side is not spike-bound: 9 of its 11 losses involve no spike (existing weakness, 9 of 60 historically too); 2 are pushes |
| V7-5 cells with the arena's default guards instead of V7's (`V7-5a`, no V7 guards) | /B 57W 3L; /A 50W 1D 9L | the V7-5/B loss depends on V7's room-5 row-1 guard `v75-g2` (it holds the TR on row 1 until the opponent is at the gap). With the arena's guards the same cells are 57W 3L |
| mirrored p11l (rooms 1<->3, 4<->5, col c -> 9-c, facing flipped) | TR-2 60W 0L for both seat letters in 36 frames; baseline-4 as the subject also 60W | **not an equivalent test**: in the mirrored start the scripted opponent (its SEARCH heads east into room 5) is the one that meets the Pit Hall guard and is stabbed onto the spike at frame 36, in all 120 games. The arena rooms 2 and 6 are not mirror-symmetric and the scripted search has a direction bias, so a mirror cannot isolate the spawn |
| mirrored V7-5 cells with arena guards (`V7-5am`) | /B 12W 48L, /A 51W 6D 3L | the 48 losses have **0 spike deaths**: 33 are guard stabs at (5,2,5), 15 at (5,2,1). Baseline-4 also loses 60 of 60 there. A different (non-spike) placement disadvantage, outside this task, noted only because it looks like the V7-5/B number |

## 5. TR-1 and the scripted baselines in the same placement
TR-1 (revised, 60 games; `tables.txt`):
| Condition | TR-1 revised | TR-2 revised |
| --- | --- | --- |
| p11l/A | 45W 13D 2L | 18W 0D 42L |
| p11l/B | 38W 14D 8L | 16W 0D 44L |
| V7-5/B | 48W 0D 12L (all spike: 9 pushes at (5,2,2), 3 jump landings on (5,2,3)) | 12W 0D 48L |
TR-1 falls into the same hazard, much less often at p11l (it plays slower: 13 and 14 draws; its 2 p11l/A losses are jump landings on (5,2,3), its 6 p11l/B spike deaths are 5 pushes at (5,2,2), 2 of them guard stabs after a gap drop, and one push at (4,2,6/7); `fatal.txt`) and 4 times less often at V7-5/B (12 against 48 losses, 9 pushes at (5,2,2) and 3 jump landings).

Scripted controllers in the same cell (deterministic, effectively one game per matchup; revised rule, step-aware planner):
| Controller (seat at the TR's cell) vs opponent | p11l (1,1,5) | p11f (6,2,6) | V7-5/B cell | V7-5/A cell |
| --- | --- | --- | --- | --- |
| baseline-4 vs baseline-4 | L at frame 210, **0 spike deaths** (guard hits then the opponent) | W at 210 | D (time up) | D |
| baseline-4 vs disguise | L at 663, dies by the spike push | | D | D |
| baseline-4 vs weapon | L at 210, no spike death | | L at 585, dies on the spike | D |
| disguise, weapon controllers vs baseline-4 | L at 210 | | D | |

Does the scripted baseline also lose there? At p11l yes, but not through the spike (it dies to the guard and a sword fight at 210 frames). Whether it wins or loses at p11 is decided by the planner version, not by the rule (2x2, baseline-4 vs baseline-4, `tables.txt`):
| Rule | Planner | p11l | p11f | V7-5/A, V7-5/B |
| --- | --- | --- | --- | --- |
| historical | unchanged | **W** (183 frames) | L | D |
| historical | step-aware | L (210) | W | D |
| revised | unchanged | W (33; the opponent steps onto a spike) | L (33; the subject steps onto a spike) | A: W, B: L (99) |
| revised | step-aware | L (210) | W | D |
So the step-aware planner alone reverses which placement baseline-4 wins at p11; the lethal-spike rule adds no change on top of it. The scripted reference at p11 is a path artefact of the planner and not evidence about the spawn.

## 6. Stand-clear probe: is each start winnable?
Probe: the TR's own macro planner (the executor's `FieldView`) refuses to stand on, or land on, any cell directly beside a spike (columns +-1 of a spike on the same row). The policy is unchanged; only the executor's cost model has the constraint. It is a diagnostic constraint, not a policy and not a candidate. Opponents are not constrained. Revised, 60 games each (`clr_*`):
| Condition | TR-2 revised | TR-2 + stand-clear | TR-1 revised | TR-1 + stand-clear |
| --- | --- | --- | --- | --- |
| p11l/A | 18W 42L | **59W 1D 0L** | 45W 13D 2L | 52W 8D 0L |
| p11l/B | 16W 44L | **57W 1D 2L** | 38W 14D 8L | 49W 11D 0L |
| V7-5/B | 12W 48L | **60W 0D 0L** | 48W 12L | 57W 3D 0L |
Controls (not problem starts in this report): with stand-clear TR-2 is p11f/A 60W, p11f/B 59W 1D, V7-5/A 55W 5L (49W 11L without), V7-1/A 57W 3L (47W 13L without), p04f/A 57W 1D 2L (56W 4L without). The constraint does not break other starts in these samples.

How the probe wins (this matters for "winnable"): at p11l the wins against baseline-4 and the weapon opponent come mostly from the **opponent** dying on the same hazard (16 and 18 of 20 games per opponent; 68 opponent deaths, all guard stabs pushing it from (5,2,2)); against the disguise opponent the wins are by combat (19 and 17 of 20, no spike death). At V7-5/B all 60 wins are by combat, 0 spike deaths. So the starts are winnable, and at p11l against the scripted opponents partly because the scripted opponent does not avoid the cell either.

The same constraint on baseline-4 does not make it win (p11l 40L 20D, V7-5/B 60L), so the probe shows winnability for the TR-2 policy only. A pure scripted agent that stays clear was not built; the baseline's loss at p11l has non-spike causes.

## 7. Conclusions per condition
| Condition | Conclusion | Confidence | Evidence |
| --- | --- | --- | --- |
| **p11l/A** (and **p11l/B**, same placement) | **Both.** Inherent: a deterministic geometry and timing hazard (the late-arriving (1,1,5) side drops through the only gap into the guard's west turn; 64 of 86 losses are guard stabs; 117 of 120 wins for the other side with the same two cells). Learned: the TR drops (or steps east) onto the spike-adjacent cell with no spike awareness; historical 60 of 60 wins, TR-2 + stand-clear 59 and 57 wins, TR-1 loses 2 and 8 of 60 | Moderate to high for the mechanism (86 of 86 losses at one cell); moderate for the split, because the probe wins partly through the scripted opponent dying at the same cell and the effective sample is about 6 distinct trajectories per cell | sections 1, 3, 4, 6 |
| **V7-5/B** | **Mainly learned weakness (positioning), inherent only in the geometry.** All 48 losses are one trajectory: the TR drops to (5,2,2), waits 31 frames at the spike-adjacent cell, and the opponent drops in on its west side. Historical 60 of 60 wins; stand-clear 60 of 60 by combat; TR-1 12 of 60 losses in the same cell. The loss depends on V7's room-5 row-1 guard (arena guards at the same cells: 57W 3L) | Moderate to high | sections 2c, 3, 4, 5, 6 |
| **Seat label** (A vs B) | No effect found (42 vs 44, 2 vs 8 TR-1 losses) | Moderate | section 4 |
| **Scripted baseline in the same placement** | Not usable as evidence about the spawn: its direction at p11 flips with the planner and not with the rule | High | section 5 |

Why "learned" is the right word and its limit: the encoder has no spike field (`agents/rl/encoder.py` has no spike reference) and the checkpoints were trained when a push onto a spike did nothing. What the evidence shows is a policy and executor with no representation of the lethal adjacent cell; it is a policy that has never seen the rule, not a policy that failed to learn it. I did not test whether a retrained policy would avoid it, and none is proposed.

## 8. Historical numbers, kept separate
Historical engine (4568dbf as is, planners unchanged, no step-aware patch), 60 games per cell, same seeds; the revised numbers are in sections 3 to 6.
| Condition | TR-2 historical | TR-1 historical | baseline-4 vs baseline-4 historical |
| --- | --- | --- | --- |
| p11l/A | 60W | 17W 43D | W |
| p11l/B | 60W | 24W 36D | W |
| p11f/A | 60W | 59W 1L | L |
| p11f/B | 57W 3L | 57W 3L | L |
| V7-5/A | 51W 9L | 48W 12D | D |
| V7-5/B | 60W | 57W 3L | D (L vs the weapon opponent) |
TR-2 at p11l: 60 of 60 historically; 60 of 60 also under the revised rule with the **unchanged** baseline (the opponent steps onto a spike at frame 33, F2); 18 of 60 only when the revised rule meets a baseline that is step-aware. V7-5/B: 48 of 60 losses under the revised rule with the baseline unchanged or step-aware alike (the spike push there needs no opponent mistake). The p11l result is therefore a joint effect of the rule and the corrected opponent.

## Acceptance criteria to evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Geometry: spike cells near spawn and contact points | Met | section 1 |
| 2 | Frame-by-frame traces of representative losses (who pushes whom, from where) | Met | section 2, `traces.txt`, `fatal.txt` |
| 3 | Seat-swapped and mirrored comparisons | Met, with a stated limit | section 4 (the p11l mirror is not an equivalent test) |
| 4 | TR-1 and scripted baselines in the same seat | Met | section 5 (baselines deterministic: one game per matchup) |
| 5 | Scripted "stand clear" probe | Met as a TR-2 and TR-1 executor constraint; a pure scripted agent that stays clear was not built | section 6 |
| 6 | Conclusion per condition with evidence and confidence | Met | section 7 |
| 7 | Historical numbers separate from revised-rule numbers | Met | section 8; labels at the top |
| 8 | No training, held-out or H7 | Met | none touched |

## Tests run
No repository test suite run (brief: read-only; user instruction: do not run the full suite). Scratch scripts only, via `uv run --frozen --all-extras python -I`: policy forward passes and scripted-controller games, about 4,050 games in total. No repository production, test, tool or weights file changed; only this report, its pointer and `docs/final/evaluation/pt6r-starts/` were added.

## Findings
- **[major] S1. At all three conditions the loss is one mechanism at one cell: a push from (5,2,2) onto the spike (5,2,3), at full hearts.** 134 of 134 TR-2 losses (86 + 48); 64 of the p11l losses are stabs by the immune Pit Hall guard, 22 by a rival, 48 at V7-5/B by a rival. Reproduce: `docs/final/evaluation/pt6r-starts/s1.sh` then `fatal_detail.py`. The cell is lethal because a clean hit pushes one cell and the rule makes any occupancy lethal at any hearts.
- **[major] S2. Both conditions are winnable by staying clear of the spike-adjacent cells** (TR-2: 59, 57 and 60 wins of 60), so neither is an unwinnable start. Evidence is the probe in section 6, which is a constrained executor and not a policy.
- **[major, design question] S3. The dominant p11l loss is a guard stab.** Guards are immune and their hits push rivals onto spikes: 64 of 86 p11l losses. Whether a guard's hit should push a rival onto a spike at full hearts is a rules decision (#259 covers protected hits on a downed rival, not guards). Not decided here; for Saad via the orchestrator.
- **[minor] S4. The scripted reference at p11 is a planner artefact.** baseline-4 at (1,1,5) wins with the old planner and loses with the step-aware planner, with or without the new rule. Any "baseline reference" per start (H7 reference arm, draw criteria, new-failing-start) must be recomputed after the baseline fix, per start, not only in aggregate.
- **[minor] S5. The V7-5/B loss depends on V7's guard placement** (`v75-g2`, room 5 row 1): with the arena's default guards at the same cells TR-2 loses 3 of 60. An H7 start near a spike with a guard in the room could behave either way; no H7 file was read.
- **[minor] S6. TR-1 is exposed to the same hazard** at a lower rate (2, 8 and 12 of 60 losses), so this is not specific to TR-2's training.
- Unverified: whether a retrained policy would avoid the cell; whether the real engine fix (not this monkeypatch) behaves the same; the PT-4/5/7 interactions (not modelled).

## Known limitations
- Scratch model of the rule and planner patch on engine 4568dbf, not the real fix. #259 "no push by a protected hit on a downed rival" is not modelled; it does not apply to guard stabs of a standing rival.
- Small effective samples: 20 seeds, 3 to 10 distinct trajectories per TR cell; baselines are single deterministic games. The p11l/V7-5 results are a heavy tail at specific starts, which is what PT-6R-eval already said.
- The stand-clear probe changes the executor's planner for the probed seat only (columns +-1 of a spike on the same row; falls and landings included). It also changes route choice (it no longer drops at the gap), so it tests "winnable by a different route", not "winnable by the same route more carefully". It has no check that a TR using it keeps other behaviours (only three control starts were run).
- The mirror is not an equivalent test (rooms 2 and 6 not symmetric, scripted search direction bias, guard phases differ).
- Hearts and sighting were not re-tabulated; the traces cover what mattered for the push.
- `fatal_detail.py` "armed or unarmed" at the moment of death is read from the stance field one tick before the push and is not reliable; I do not rely on it. "Dwell frames" counts standing frames at the victim cell before the fatal tick.
- The scripts use absolute scratch paths and the PT-6R-ML scratch engine copy; they will not run elsewhere without the same layout.

## Unresolved findings
S3 (guard-push rule) and S4 (per-start reference) need Saad via the orchestrator and the Tech Lead. S1, S2, S5, S6 are evidence for the Evaluation Specialist.

## Requested next action
Orchestrator: put S3 (do guard hits push a rival onto spikes?) and the question "what happens to TR-2's exposure at these three conditions" (disclose, or retrain with the revised rule, or an encoder spike field, which is a contract change) to Saad. This report offers no recommendation among them and does not propose training. Tech Lead: S4, per-start recomputation of the baseline-4 reference after the planner fix. Evaluation Specialist: read sections 3, 5, 6 and 8 before any H7 disclosure text that mentions TR-2 losing at starts near a spike. Read this report at the sha you record and `docs/final/evaluation/pt6r-starts/` for the data.

## Student decision required
Yes (as relayed by the orchestrator, not mine to write): (1) whether a guard's hit may push a rival onto a spike at full hearts (S3); (2) which response to TR-2's exposure at these starts Saad prefers, among disclosure, retraining or an encoder change. No Student decision is written here.

---
Leak findings: none found. The traces read the engine state in the scratch harness only; no seat observation or encoder input changed. The stand-clear probe reads the seat's own observation tiles (the executor's `FieldView`) and no other seat's information.
Baseline fairness: not fair as it stands for starts near a spike (S4, F2 in PT-6R-eval): scripted results at p11 flip with the planner.
Reward and training method: not touched; none proposed.
Checkpoint reproducibility: both checkpoints load only with their recorded hashes (enforced in every run); the three TR-2 loss counts reproduce the PT-6R-eval per-start numbers exactly.
Train / held-out separation: no `evaluation/heldout/**` file opened; V7 is a development set; the stand-clear probe was tuned on nothing (a fixed rule applied once) and no held-out scenario was used.
