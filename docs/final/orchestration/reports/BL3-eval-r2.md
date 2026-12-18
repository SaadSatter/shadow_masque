---
handoff_id: HO-BL3-eval-r2
task_id: BL3
date: 2026-12-15
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: reports/BL3-eval.md@e5ef082; reports/BL3-EVAL-1-bugfix.md@823b131; reports/BL3-EVAL-1-qa.md@e9b02d3
reviewed_commit: 823b131 (origin/task/TUT-1)
source_branch: gate/BL3-eval-r2
verdict: ACCEPT WITH NOTES (BL3-EVAL-1 resolved; Skirmisher capable, seat B vs spk4 near parity)
student_decision_required: no
---

# BL3 Gate 2 re-run (Evaluation Specialist)

Targeted runs only. No training, no paid calls, no H6/H7. Scratch harness outside git, arena STARTS, 1800 frames, both seats, seeds 80 to 129. Neither the fix (20 to 39), the bug-fix test (40 to 59), QA (60 to 79) nor my first report used these seeds.

## 1. Is BL3-EVAL-1 resolved? Yes, with a caveat
Skirmisher wins/losses (no draws occurred):
| Seeds | vs `baseline` A | vs `baseline` B | vs spk4 A | vs spk4 B |
| --- | --- | --- | --- | --- |
| 80-99 (20 per cell) | 19/1 | 12/8 | 15/5 | 7/13 |
| 100-129 (30 per cell) | 24/6 | 22/8 | 20/10 | 16/14 |
| Total, 50 per cell | 43/7 (86%) | 34/16 (68%) | 35/15 (70%) | 23/27 (46%) |

- Before the repair (my report): 8/12 vs default overall and 5/15 as seat B. Now 77/100 vs default and 34/50 as seat B. The defect is fixed against the default baseline in both seats.
- Against `baseline-weapon-spk4`: 58/100 overall, so above parity, but seat B is 23/50 (46%). QA saw 12/20, the bug-fix 8/12 and 9/11; pooled over all four ranges it is about 52 of 102 (roughly half). Seat B against spk4 is a coin flip, not "very capable".
- Verdict on capability: "very capable" is supported against the default baseline in both seats and as seat A against spk4. Against the strongest baseline as seat B it is at parity. Hunter and Disarmer (17 to 19 of 20 as seat B) remain stronger. Honest wording for Saad: strong against the default, competitive with the weapon baseline.

## 2. Is the style recognisable? Weakly
`decide()` outputs containing THROW, 20 seeds x both seats (40 duels) on seeds 80-99: 2 throws (2 duels) vs default, 10 throws (8 duels) vs spk4. This matches QA (2 to 11). Pre-repair QA counts were 0 and 2, so the repair did not remove throwing. Policy choices over 60 duels (seeds 100-129, per cell) are dominated by STRIKE (1324, 1741) and SEARCH, with FLEE 166 to 352 and FOLLOW (fetch) 139 to 235. So the identity in the arena is "flee when disarmed, fetch, then fight"; the throw shows in about one duel in five against spk4 and almost never against the default. The four-cell Gatehouse test still throws. I accept this as recognisable in code and in set-piece, thin in the arena; the label should not promise "throws knives" as a headline.

## 3. Hidden information and determinism: unchanged
- `git diff --name-only a3753e3 823b131`: the bug-fix report, `server/baseline_trio.py`, `tests/test_bl3_baselines.py`. Nothing under `agents/`, `pop/`, `evaluation/`.
- The source diff adds no imports and no access to engine, state, seed, trap owner or clock. The flee branch uses `disarmed(...)` and visible figures (`posture`, `armed`, distance) from the seat's own observation, as before.
- Determinism: three seeds replayed twice against spk4 gave identical result hashes (3 of 3).
- `tests/test_bl3_baselines.py` minus the 3 slow "competitive" tests: 46 passed (includes the new arena tests, the AST dead-code test, same-trace, agents-untouched, allow-list). I did not rerun the full suite; QA reported 4839 passed, 72 skipped, 49 xfailed.

## 4. N2 (pooled test could miss a seat-B-vs-spk4 regression): acceptable, with a note
The added test needs at least 20 of 40 pooled wins against each opponent. My data shows the weak cell really is seat B vs spk4 (46%), and seat A there (70%) props the pooled number up. A regression confined to seat B would pass until it fell below roughly 5 of 20 there. This is acceptable because: the bots are served only as seat B but are scripted extras outside the PPO claim; the pooled floor still catches a broad regression such as the original defect (11/40); a per-seat floor of 10 of 20 would be flaky at this cell's real rate (about 46%). Recommended, not required: a seat-B-only floor against the default baseline (where the cell is 68%, floor 10 of 20 is safe), and say plainly in the player-facing description that the Skirmisher is roughly even with the weapon baseline when it plays second.

## Not covered
No browser, Pyodide, PPO or held-out checks. Single runs, 20 to 30 duels per cell; cells can move several wins on other seeds. No claim here belongs in PPO evidence.

## Verdict
ACCEPT WITH NOTES. BL3-EVAL-1 is resolved (Skirmisher 77/100 vs default, 34/50 as seat B, up from 8/20 and 5/20). Capability against spk4 as seat B is only parity and the arena style rests on fleeing and fetching, not throwing; report both honestly. Hidden-information safety and determinism are unchanged. N2 acceptable.
