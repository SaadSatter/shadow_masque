# TR-4 Pressure playtest

TR-4 Pressure follows opponents that try to hold a gap and switches tactics
when repeated moves fail to change its position. It can take a visible route
around an obstacle or use a safe flip to flank in a congested lane. The new
controller gets the same observations, legal inputs, six-frame decision
interval and 3,600-frame limit as TR-4 Tactics.

## Training

The sparring rival retreats inside a configurable gap of two to four cells and
fights when it cannot retreat along visible ground. The league mixed it with
frozen TR-4 Tactics, rolling challenger snapshots, Hunter, Skirmisher and
Disarmer. PPO received +1 for a win, −1 for a loss, and −0.85 for any draw.
Damage dealt, damage taken and rearming contributed smaller intermediate
rewards. Throwing by itself carried a cost.

The first 30 updates trained pursuit with the existing tactical policy
initialization. The second 25 updates initialized from the first run's
update 20 and trained with the flank and repetition logic. The first run
played 600 games and the second 500. Both logged zero fallbacks. The deployed
checkpoint is update 20 of the second run, chosen using the development
comparison. Its SHA-256 is
`9522cb4ba0eddbab913278efbd7cf187b4b078dc15c8b8177a12e96fd525bd22`.
[First training log](routing-ppo.jsonl) · [Second training log](pressure-ppo.jsonl)

## Arena starts excluded from training

Each matchup used 24 arena starts, both seats, and both starting slots. The
96 games per matchup share start pairs and are correlated. The PPO candidate
was frozen before these runs. Both comparison arms used accelerated local
inference. A standard-library spot check reproduced all 24 selected trace
hashes using the web and desktop controller factories.

| Opponent | Tactics W–D–L | Pressure W–D–L | Tactics timeouts | Pressure timeouts |
| --- | ---: | ---: | ---: | ---: |
| TR-4 Tactics | 4–88–4 | 44–36–16 | 88 | 4 |
| Three-cell evader | 56–26–14 | 76–4–16 | 18 | 0 |

Of the 88 conditions that previously timed out against Tactics, Pressure
won 40, lost 12, double-KOed 32, and timed out in 4. Against the evader,
it won 16 of the 18 previous timeouts and double-KOed in the other two.
Over the entire Tactics matchup, mean duration fell from 278 to 49 seconds
of game time. Pressure landed 10 sword throws in that matchup, compared with
zero by the Tactics control. Both 192-game matrices completed with zero
fallbacks. [Control games](control-arena.json) · [Pressure games](candidate-arena.json)

## Play

The opt-in fighter is selectable with `SM_RIVAL=tr4-pressure` and runs in
the browser preview at [localhost:8799](http://127.0.0.1:8799/). Choose
**AI Model**. Local build `79ee9072` served the pinned pressure checkpoint
and a WebSocket AI room returned only the player seat's state in the smoke
test.

```sh
SM_RIVAL=tr4-pressure uv run --extra online python -m server --lan --rival ai
```
