# RC4 personal playtest (Saad), 2026-12-08

Before TR-3 training. Playtest only: no gameplay code changed, no training, no H7.

## Build

- Worktree: `../sm-play-rc4`, detached HEAD (no branch created or moved).
- Engine commit: `25f7f068d7137f6ef22757a4fc60ebed5f9d15c3` = `experiment/scroll`
  after PR #79 (INT-P2 merge, #284). Server build id `34b96178`.
- AI rival: TR-2, `agents/rl/weights/ppo-scroll-run-3.json`,
  SHA-256 `254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab`
  (verified by `agents.modes.verify_rival()`; locked, unchanged).
- Scripted rival: `baseline-weapon-spk4` (`agents/lunge_aware.py`, VERSION `spk4`;
  SPK4 #282, Gate 1 c86474b, Gate 2 f4402db, merged via PR #79).
- Help panel: PT-9 help panel as merged on `experiment/scroll` (INT-89, QA passed).
  DOCS-PT9 (docs only, in QA, unmerged) is not included.
- Excluded: lurk-spk1 (`ml/LURK-SPK1`, unmerged) and TR-3 trainer changes
  (`ml/TR3-D6`, unmerged). `agents/lurk_baseline.py` on this commit is the old
  TR-2-I training opponent and is not a selectable rival.

## Servers (127.0.0.1, playtest telemetry on, logs in `../sm-play-rc4/traces/rc4/`)

| Mode | Port | Command (from `../sm-play-rc4`) |
| --- | --- | --- |
| Human vs Human | 8471 | `uv run --extra online python -m server --host 127.0.0.1 --port 8471 --rival none --playtest --telemetry-dir traces/rc4/none --trace-dir traces/rc4/online-none` |
| Human vs TR-2 | 8472 | `... --port 8472 --rival ai ...` |
| Human vs spk4 | 8473 | `... --port 8473 --rival baseline-weapon-spk4 ...` |

Existing servers (8000, 8765, RC3 8452) and all worktrees left untouched.

## Focus list

Sweeping, dive kicks, knockdown protection, disarming, two-heart guard combat,
guard recovery, lethal spikes, cross-room throws, gate collisions,
disguise-breaking sword pickup.

## Issues reported by Saad (for triage; not acted on)

| # | Mode | What Saad reported (his words) | Triage |
| --- | --- | --- | --- |
| 1 | Human vs Human (8471) | "There seems to be a slight lag, as in, if the last move to kill the rival is a sword throw, the animation stops at winding the sword" | Untriaged. To check: does the duel end (final state frozen) on the hit tick before the throw/flight frames are drawn, or is it client lag? Display-only or engine timing? |
| 1a | Human vs Human (8471) | Desired behaviour for #1: "I want it that the heath drops once the sword hits the rival" | Saad's stated requirement (design, 2026-12-08): the health loss happens when the thrown sword visibly reaches the rival, not before. Not implemented; needs a brief after triage (touches engine timing or display, rule map row, TR-3 impact check). |
| 2 | Human vs Human (8471) | "dive kick is not a dive kick, the player goes into a flipping motion and then stops midway and does a roundhouse kick" | Untriaged. Animation/art (frames chosen for the dive-kick state) or state sequence (flip state interrupted by a kick state)? Check PT-DK record (#261) for the approved dive-kick look and behaviour. |

## Saad's requirements for issues 1, 1a and 2 (decision #289, verbatim)

**Throw mechanics**
- Continue rendering after the match ends, initially targeting 8 frames, but allow enough time for the sword flight, impact, and death animation to complete. Gameplay logic must remain frozen.
- Change THROW_RELEASE to frame 4, provided this matches the actual forward arm swing.
- Synchronize displayed heart loss and the death pose with the sword's visible impact.
- Delay the victory overlay until the death animation completes.
- Ensure both short-distance and cross-room throws are tested, including fatal and non-fatal hits.

**Dive kick**
- Approve new PixelLab art for a genuine diagonal dive kick, with the attacking leg extended downward and forward.
- The kick should transition smoothly from the player's current flip position, both visually and mechanically.
- Do not snap the player back to the take-off position.
- Ensure all intended animation frames are displayed.
- The actual movement, collision detection, and attack hitbox must correspond to the displayed dive kick.
- Preserve the existing restriction against dive kicks from vertical hops.

**Validation**
- Treat the sword release timing and dive-kick positioning as rule changes.
- Update the rule map and relevant documentation.
- Test interactions with spikes, gates, walls, guards, and downed opponents.
- Preserve existing TR-2 checkpoints and legacy implementations.
- Re-evaluate the AI under the revised rules before authorizing TR-3 training.
- Require independent QA and human playtesting before final approval.

Do not start TR-3 training until these changes have passed their respective gates.

## Decision #290 (Saad, 2026-12-09, verbatim)

**1. Dive-kick rules**
- Start from the cell nearest the current visible flip position.
- Land one cell further forward, without exceeding the original flip's landing position.
- Approve the maximum attack reach of 4 cells for standing flips and 5 cells for running flips.
- The kick should only hit the cell immediately beyond its landing position.
- Preserve existing spike, gate, wall, guard, and knockdown interactions.
- Preserve the restriction against dive kicks from vertical hops.

**2. Test changes**
- Approve updating both version pins.
- Approve updating the spikes test, provided landing directly on spikes remains fatal and explicitly tested.
- Investigate the random-input scrolling failure before changing its assertion. Ensure this is an expected consequence of the new movement rather than a camera regression.
- Investigate the three unrelated failures separately. Do not weaken existing tests simply to achieve a clean run.

**3. PixelLab art**
- Approve generating the four 48×48 frames now.
- The animation should clearly resemble a diagonal diving kick rather than a roundhouse.
- Maintain the existing character style and proportions.
- Show me both the individual frames and the animation in motion before final approval.

**4. Sword throw**
- Keep THROW_RELEASE at frame 4 with the drawing fix.
- Synchronize the arm swing, sword release, visible impact, heart loss, and death animation.
- Ensure fatal throws finish animating before displaying the victory screen.

**5. Evaluation and approval**
- Require a clean full test run.
- Have QA independently verify the implementation.
- Have the Evaluation Specialist run targeted scenarios where TR-2 and the other bots actually encounter or execute dive kicks. The existing 60-seed comparison is not sufficient because none performed the action.
- Preserve TR-2 checkpoints and legacy implementations.
- Require human playtesting and my final approval before starting TR-3.

TR-3 training remains blocked until these gates are satisfied.
