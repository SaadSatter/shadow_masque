"""Portable canonical form for the M3 equivalence digests (CI-T-c1, decision #217).

Discrete fields stay bit-exact: task fields, features, masks, actions, rewards, terminal,
outcome, status, frames, snapshot_sha, fallbacks, seeds, opponent choice, RNG-driven stream.
Float outputs of the network (logps, values, advantages, returns, parameters) and the float
values in the log rows are rounded to FLOAT_DECIMALS before hashing: BLAS summation order moves
them by about 1 ulp (1e-16 relative) between macOS, Linux and numpy versions, never by 1e-6.
"""
from __future__ import annotations

import numpy as np

FLOAT_DECIMALS = 6
# Keys whose float content is network arithmetic (platform sensitive). Everything else is exact.
ROUNDED_KEYS = frozenset({"logps", "values", "logp", "adv", "ret", "params"})


def _r(v: float) -> float:
    return round(float(v), FLOAT_DECIMALS) + 0.0          # + 0.0 folds -0.0 into 0.0


def canon(x, rounded: bool = False):
    """Hashable canonical form. `rounded` is True below a ROUNDED_KEYS key."""
    if isinstance(x, np.ndarray):
        if rounded and x.dtype.kind == "f":
            y = (np.round(x, FLOAT_DECIMALS) + 0.0).astype(x.dtype)
            return ("nd", x.dtype.str, x.shape, y.tobytes())
        return ("nd", x.dtype.str, x.shape, x.tobytes())
    if isinstance(x, dict):
        return tuple((k, canon(v, rounded or k in ROUNDED_KEYS))
                     for k, v in sorted(x.items(), key=lambda kv: str(kv[0])))
    if isinstance(x, (list, tuple)):
        return tuple(canon(v, rounded) for v in x)
    if rounded and isinstance(x, (float, np.floating)):
        return _r(x)
    return x


def round_floats(x):
    """Round every float in a JSON-like structure (used for log rows)."""
    if isinstance(x, float):
        return _r(x)
    if isinstance(x, dict):
        return {k: round_floats(v) for k, v in x.items()}
    if isinstance(x, list):
        return [round_floats(v) for v in x]
    return x
