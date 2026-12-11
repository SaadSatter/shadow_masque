"""TR3-D6 (#284): `python -m tools.rl.train_tr3`, the TR-3 entry point.

Same trainer, same parser and flags as `tools.rl.train`, plus one switch, `--redistribute-no-snapshot`:
while the self-play pool is empty, the snapshot weight is spread proportionally over the other kinds
instead of being played by baseline-4 (a documented departure from the TR-2 recipe). It lives here, in a
`TrainConfig` subclass, so `TrainConfig`, its `asdict`, `build_parser` and every TR-2 draw stay
byte-identical. PPO hyperparameters, rewards, architecture, encoder and action contract are not touched.
"""
from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from pathlib import Path

from tools.rl import train


@dataclass
class TR3Config(train.TrainConfig):
    redistribute_no_snapshot: bool = False
    snapshot_integrity: bool = True      # #286: gate before self-play admission (tools/rl/snapshot_gate.py)
    vocab: str = "tr2"                   # TR3-WIRE: "tr3" = 263 features, 11 macros (agents/rl/tr3.py); "tr2" = unchanged


def build_parser():
    ap = train.build_parser()
    ap.add_argument("--redistribute-no-snapshot", action="store_true",
                    help="while the snapshot pool is empty, spread its weight over the other kinds (#284)")
    ap.add_argument("--vocab", choices=("tr2", "tr3"), default="tr3",
                    help="action vocabulary: tr3 = THROW and KICK added (263 features, 11 macros; default here), "
                         "tr2 = the sealed 8-macro, 251-feature vocabulary")
    return ap


def config_from_args(a) -> TR3Config:
    base = train.config_from_args(a)
    return TR3Config(**{**base.__dict__, "redistribute_no_snapshot": a.redistribute_no_snapshot,
                       "vocab": a.vocab})


def main() -> None:
    a = build_parser().parse_args()
    if Path(a.out).exists():     # decision #290: the D6 run never overwrites or reuses an output directory
        print(f"REFUSED: --out {a.out} already exists; choose a new directory (the TR-3 run never reuses one).",
              file=sys.stderr)
        sys.exit(2)
    try:
        summary = train.train(config_from_args(a))
    except train.TrainingError as e:
        print(f"TRAINING STOPPED: {e}", file=sys.stderr)
        sys.exit(2)
    print(json.dumps(summary, indent=1))
    if summary["stopped"] == "final_check_policy_error":
        print("TRAINING FAILED THE FINAL CHECK: the exported policy raised inference errors.",
              file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
