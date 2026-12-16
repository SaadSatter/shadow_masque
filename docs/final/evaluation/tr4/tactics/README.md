# TR-4 tactical combat playtest

The tactical variant adds a 28-input PPO policy for close engagements and a
separate learned throw decision. It uses the existing TR-4 controller for
navigation and can plan a path to a visible sword after a throw. Inputs come
from the current seat's observation and legal-action list. Both seats use the
existing engine and six-frame decision cadence.

The melee policy trained for 35 PPO updates and 980 duels, with 8,449 tactical
choices. The league included frozen TR-4, rolling copies of the learning policy,
TR-3, Hunter, Skirmisher, Disarmer, and the spike-aware weapon specialist. Most
training games start within four columns on a variety of arena floors. Some use
the existing arena training pairs. [PPO log](melee-training.jsonl)

An early checkpoint threw frequently and lost more duels. A 30-update pilot
that only learned when to throw reverted to the existing behavior in the
close-start comparison. [Throw-only PPO log](throw-only-training.jsonl)

The throw policy uses paired Monte Carlo rollouts. For each pair, both games
use the same start, opponent, and seed. At the first eligible shot, one game
throws and the other follows the melee policy. A regression estimates the
difference in return from observation features. Terminal outcome dominates the
return, with small adjustments for damage and finishing the engagement armed.
There were 320 paired conditions, 240 eligible positions, and 12 positive
returns. The conservative fitted policy selected four of those positions.
These four were one matchup condition repeated with two engine seeds and both
seat IDs. [Paired rollout data](paired-throws.json)

The combat meter counts a throw when the engine releases the blade and a hit
when a rival loses a heart to that projectile. Rearming counts any sword
picked up after a release. The hit and pickup counters are runner-side
measurements used for training and evaluation.

## Close-start comparison

Each cell used the same 40 games, with both seats and both starting slots.
These starts were used in training. Both matrices used accelerated inference
for development.

| Opponent | Current TR-4 W–D–L | Tactical TR-4 W–D–L |
| --- | --- | --- |
| Current TR-4 | 8–24–8 | 14–24–2 |
| Hunter | 28–0–12 | 32–2–6 |
| Skirmisher | 31–2–7 | 30–2–8 |
| Disarmer | 34–0–6 | 36–2–2 |

Against Skirmisher the tactical variant landed 12 of 16 throws and rearmed
six times. The current rival landed 8 of 12 throws with zero rearms. Neither
released a sword in its 40 close-start matches against current TR-4.
[Current rival](current-close-starts.json) · [Tactical rival](tactics-close-starts.json)

## Arena starts excluded from training

Both rivals played each of 24 separate start pairs in all four seat and start
assignments. The control and tactical results here both use accelerated
inference. The 192 tactical games completed with zero aborts or fallbacks.

| Opponent | Current TR-4 W–D–L | Tactical TR-4 W–D–L |
| --- | --- | --- |
| Current TR-4 | 21–54–21 | 54–36–6 |
| Skirmisher | 72–0–24 | 78–0–18 |

Against Skirmisher, the tactical fighter landed 30 of 36 throws and rearmed
12 times. The current fighter landed 2 of 4 throws and never rearmed. Against
current TR-4, the tactical fighter released two throws and landed neither.
The close-combat gains in that matchup came from other decisions.
[Current rival](current-arena-starts.json) · [Tactical rival](tactics-arena-starts.json)

The wider seven-opponent standard-library run was stopped before completion.
Seven targeted tests passed, including a real engine throw and sword recovery
and a standalone browser archive load. A TR-3 timing regression failed during
the concurrent test run and passed on its isolated rerun. The full pytest run
was interrupted. The local browser build `e369e9b9` served both checkpoint
hashes, and a WebSocket AI room returned seat A's own state.

## Play

```sh
SM_RIVAL=tr4-tactics uv run --extra online python -m server --lan --rival ai
```

The tactical playtest loads the TR-4 base weights, the melee checkpoint and
the throw checkpoint by SHA-256. Its desktop equivalent uses
`SM_RIVAL=tr4-tactics uv run --extra play python play.py --mode ai`.
