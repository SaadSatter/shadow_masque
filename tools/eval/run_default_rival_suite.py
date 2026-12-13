"""Run the versus evaluation suite with the shipped default rival (TR-3) in the M seat (G4-RC, decision #323).

`tools/eval/run_versus_suite.py` builds its M seat from `evaluation/controllers.py` `make_shipped_policy`, which loads the
legacy `ppo-run-1` weights (80e4a110, encoder-invalid on the scrolling line). So `--configs MvS,SvM` there does not exercise the
rival the game ships. This driver takes the same arguments and the same plan, calls `sm_playtest.install()` (TR-3 unless
`SM_RIVAL=tr2`), and builds the M seat with `modes.make_controller("ai")` through the harness's own hook. It changes no default in
`evaluation/controllers.py`, no frozen result and no threshold, and restores the hook when it ends. It never runs the held-out
split (H7 needs Saad's separate approval).

    python3 tools/eval/run_default_rival_suite.py --split tuning --configs MvS,SvM --trials 3 --seed-key-file <outside repo>

Evidence label: regression and integrity evidence, not independent evidence of TR-3's strength.
"""

from __future__ import annotations

import contextlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from evaluation import controllers as C  # noqa: E402


def default_rival_policy():
    """A fresh controller for the rival the game ships, loaded by hash after `sm_playtest.install()`."""
    import sm_playtest
    from agents import modes
    which = sm_playtest.install()
    ctrl = modes.make_controller("ai")
    ctrl.weights_sha256 = sm_playtest.TR3_SHA256 if which == "tr3" else sm_playtest.TR2_SHA256
    ctrl.version = "tr3-run-1" if which == "tr3" else "scroll-run-3"
    return ctrl


@contextlib.contextmanager
def default_rival_in_m_seat():
    original = C.make_shipped_policy
    C.make_shipped_policy = default_rival_policy
    try:
        yield
    finally:
        C.make_shipped_policy = original


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if "heldout" in args:
        print("error: this driver never runs the held-out split (H7 needs Saad's separate approval)", file=sys.stderr)
        return 2
    from tools.eval import run_versus_suite
    with default_rival_in_m_seat():
        return run_versus_suite.main(args)


if __name__ == "__main__":
    sys.exit(main())
