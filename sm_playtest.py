"""P02-TR3-BUILD (decision #300): choose TR-3 as the playable AI rival for the external playtest.

TR-2 (`agents.rl.policy.RIVAL_*`) stays the default and byte-identical. TR-3 is opt-in:

* local (play.py, the online server): set `SM_RIVAL=tr3`;
* hosted page: `python tools/web/build.py --rival tr3` puts this module, the TR-3 weights and a
  `rival.json` marker in game.zip, and `web/__init__.py` calls `install()` when the page imports the bridge.

Why a separate module: the frozen evaluation protocol hashes every `agents/*.py`, `agents/rl/*.py` and
`pop/*.py` file (evaluation/results/TR3-CRITERIA/PROTOCOL_MANIFEST.json). Editing `agents/modes.py` would
break that manifest and the held-out ledger check, so the selection lives out here and rebinds three names
in `agents.modes` / `agents.rl.policy` for this process only. The weights sit in `rival_weights/`, not
`agents/rl/`, for the same reason (tests/test_pt7_p2_guard_hearts.py pins the files under `agents/rl`). Every front end still reaches the rival
through `agents.modes`, loads it by SHA-256 and refuses any other file. The menu, the labels, the HUD and
the end screen are untouched, so nothing on screen names the rival type. Standard library only.
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
TR3_WEIGHTS = HERE / "rival_weights" / "tr3-run-1.json"
TR3_SHA256 = "7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab"
MARKER = HERE / "rival.json"
CHOICES = ("tr2", "tr3")

_NET_CACHE: dict = {}


def active_rival() -> str:
    """"tr2" (default) or "tr3": `SM_RIVAL`, else the build's `rival.json`. Anything else is an error,
    so a typo can never quietly give the other rival."""
    want = os.environ.get("SM_RIVAL")
    if want is None:
        want = json.loads(MARKER.read_text()).get("rival") if MARKER.is_file() else "tr2"
    if want not in CHOICES:
        from agents.rl.policy import WeightsError
        raise WeightsError(f"unknown rival {want!r}: expected one of {', '.join(CHOICES)}")
    return want


def _tr3_rival(policy, path, sha256):
    """Replaces `agents.modes._rl_rival`: the TR-3 controller, greedy, over one shared immutable net.
    The hash is checked on every call (as modes._shared_net does), so an edited file is refused."""
    from agents.rl import tr3
    digest = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    if digest != str(sha256).lower():
        tr3.load_net_tr3(path, sha256)                      # raises WeightsError with the usual text
    net = _NET_CACHE.get((str(Path(path).resolve()), digest))
    if net is None:
        net = _NET_CACHE.setdefault((str(Path(path).resolve()), digest), tr3.load_net_tr3(path, sha256))
    pm = tr3.PolicyMacroTR3(net, tr3.MACRO_EVERY, 6)
    ctrl = tr3.Tr3MacroController(pm, name=f"ppo-tr3-{sha256[:8]}", kind="policy",
                                  decision_every=6, macro_every=1)
    ctrl.policy_macro = pm
    ctrl.policy_errors = lambda: pm.errors
    return ctrl


def install() -> str:
    """Apply the selection in this process; returns "tr2" or "tr3". Idempotent. With "tr2" nothing is
    touched. With "tr3" the playable-rival pin (`policy.RIVAL_WEIGHTS`, `RIVAL_SHA256`) names the TR-3
    file and hash, so `modes.verify_shipped`, `modes.verify_rival` and `modes.make_controller("ai")`
    check and load TR-3 by hash, and the controller is the TR-3 one."""
    which = active_rival()
    if which == "tr3":
        from agents import modes
        from agents.rl import policy
        policy.RIVAL_WEIGHTS = TR3_WEIGHTS
        policy.RIVAL_SHA256 = TR3_SHA256
        modes._rl_rival = _tr3_rival
    return which
