# TR-4 six-opponent evaluation

The later [tactical combat playtest](tactics/README.md) has its own checkpoints and comparison.

TR-4 won a majority against the four playable scripted rivals, spike-aware
Lurk, and the shipped greedy TR-3. It uses a PPO actor with scripted navigation and
close-range tactics, all driven by its own observations and legal inputs.

| Opponent | Development W–D–L | Separate starts W–D–L | Separate-start win rate |
| --- | ---: | ---: | ---: |
| Default | 53–1–10 | 74–2–20 | 77.1% |
| Hunter | 51–0–13 | 79–1–16 | 82.3% |
| Skirmisher | 55–0–9 | 72–0–24 | 75.0% |
| Disarmer | 56–0–8 | 84–1–11 | 87.5% |
| Lurk (`baseline-lurk-spk1`) | 47–4–13 | 52–2–42 | 54.2% |
| TR-3 | 42–8–14 | 54–17–25 | 56.3% |

There were 384 development duels and 576 separate-start duels. All finished
with zero aborts, fallbacks, refused controller answers, or reset errors.
Both controllers played each seat and each starting position. Both used a
six-frame decision interval and the 3,600-frame game limit. The evaluation
used standard-library inference and the production factories for Default,
Hunter, Skirmisher, and Disarmer, plus the spike-aware Lurk factory.
[Development results](extended-development-results.json) · [Separate-start results](extended-separate-start-results.json)

The earlier benchmark used the four scripted opponents from the historical
TR-3 protocol. That data is preserved below. The TR-3 games used identical
seeds and conditions in both matrices and reproduced the same trace hashes.
[Historical development results](development-results.json) · [Historical separate-start results](separate-start-results.json)

The full development matrix uses the 16 league training pairs. The separate
benchmark uses 24 pairs of supported, non-spike cells in the existing arena,
drawn with Python seed `4098277` from the sorted arena's plain floors, pillars,
and torches. It excludes training cell pairs irrespective of facing and
applies the existing `rules_ok` separation and guard-distance rules. It
contains eight upper, eight lower, and eight mixed-floor pairs. Its
[fixture](starts.json) was written before the candidate was selected.
The match seed was `20000001`. The four seat and position assignments share
a start pair, so the 96 games per opponent are correlated. Against TR-3,
TR-4 won 22 of 48 games in seat B and 32 of 48 in seat A. The reported
majorities pool both seats. The frozen course H6 and H7 suites were outside
this comparison.

## Checkpoint and training

The starting actor was the earlier five-hour `league-256-run-1` export,
SHA-256 `f34cf0a9b6376c4a425675ec21c2562878ecd840b04fdf4425d6c4eaf3cb5118`.
Local PPO fine-tuning ran 40 updates and 800 episodes with 110,166 sampled
macro choices. Each update used 12 TR-3 games and two against each scripted opponent
in the historical TR-3 roster.
The terminal rewards were +1 for a win, −1 for a loss, and −0.65 for a draw,
with ±0.1 per heart exchanged and zero direct disguise reward. Training
seeds, losses, entropy, checkpoint hashes, and counts are reproducible
from the command and recorded per update in the [training log](training.jsonl).

The selected actor comes from update 20, after 400 fine-tuning episodes
and 55,701 sampled macro choices. The selection used development games.
With the search and tactical code disabled, the same update-20 actor
won 0 of 64 development games against Lurk and 5 of 64 against TR-3. Those
runs timed out 61 and 53 times respectively. The scripted components are
part of the tested rival's strength. [Actor-only results](actor-only-results.json) It has no provider, API calls,
token usage, or model-call cost.

The [weights](../../../../rival_weights/tr4-run-1.json) are
`263–256–256–11`, SHA-256
`d46adba18ac7cc4669c66afb0555cd6ff54df9e400ee38920215505f82951f10`.

## Run it

For desktop play, open the AI Model mode. For LAN play, open an AI room.

```sh
SM_RIVAL=tr4 uv run --extra play python play.py --mode ai --placeholder
SM_RIVAL=tr4 uv run --extra online python -m server --lan --rival ai
```

The normal runtime default is TR-3. The opt-in selects TR-4 for that process.

Reproduce the separate-start benchmark from the repository root.

```sh
uv run --extra train python -m tools.train_tr4 evaluate --pursuit \
  --weights rival_weights/tr4-run-1.json \
  --sha256 d46adba18ac7cc4669c66afb0555cd6ff54df9e400ee38920215505f82951f10 \
  --starts docs/final/evaluation/tr4/starts.json --seed 20000001 \
  --out /tmp/tr4-results.json
```

To rerun fine-tuning, use the verified initial league export from the earlier
local training worktree. Keep BLAS and Accelerate to one thread per worker.
The command records a new run in an unused directory.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 uv run --extra train \
  python -m tools.train_tr4 train \
  --weights ../sm-training-larger-model/tools/rl/logs/league-256-run-1/weights.json \
  --sha256 f34cf0a9b6376c4a425675ec21c2562878ecd840b04fdf4425d6c4eaf3cb5118 \
  --roster historical --seed 719 --workers 5 --updates 40 --save-every 10 --lr 0.00005 \
  --draw-reward=-0.65 --out /tmp/tr4-training
```
