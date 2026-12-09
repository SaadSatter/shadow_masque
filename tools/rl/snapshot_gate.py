"""TR3-D6-r2 (#286): integrity gate before a snapshot enters the self-play pool.

Checks only that the snapshot is a usable policy: it loads as the trainer's actor format, has the
expected architecture and shapes, every parameter is finite, and on a fixed probe set its logits are
finite and the softmax over the legal actions is a valid distribution (finite, in [0, 1], sums to 1).
There is no competence threshold: a weak or useless but valid snapshot is admitted.
"""
from __future__ import annotations

import math

import numpy as np

from agents.rl.encoder import MACRO_SLOTS, N_FEATURES
from agents.rl.policy import Net

FORMAT = "sm-ppo-mlp-1"
# #287: what "persistent" means. Training stops for investigation when this many snapshots in a row are
# invalid, or when the pool still holds no valid snapshot after this update (covers rare snapshot schedules).
MAX_CONSECUTIVE_INVALID = 2
NO_VALID_BY_UPDATE = 15
_RIG = MACRO_SLOTS.index("RIG_TRAP")
_PROBE_SEED = 0x5EED


def probe_set() -> tuple[list, list]:
    """Fixed probes: (feature vectors, legal masks). RIG_TRAP is never legal, as for the policy."""
    rng = np.random.default_rng(_PROBE_SEED)
    xs = [np.zeros(N_FEATURES)] + [rng.uniform(-1.0, 1.0, N_FEATURES) for _ in range(7)]
    xs.append(np.ones(N_FEATURES))
    n = len(MACRO_SLOTS)
    full = [i != _RIG for i in range(n)]
    wait = [s == "WAIT" for s in MACRO_SLOTS]
    alt = [(i % 2 == 0) and i != _RIG for i in range(n)]
    alt[MACRO_SLOTS.index("WAIT")] = True
    masks = [full, wait, alt, [i not in (_RIG, 0) for i in range(n)]]
    return xs, masks


def legal_probabilities(logits, mask) -> list[float]:
    """Max-shifted softmax over the legal actions only."""
    z = [v for v, ok in zip(logits, mask) if ok]
    m = max(z)
    e = [math.exp(v - m) for v in z]
    s = sum(e)
    return [v / s for v in e]


def check_snapshot(actor: dict, expected_sizes) -> tuple[bool, str]:
    """(ok, reason). `reason` is "ok" or the first failed check, prefixed by its class."""
    expected = [int(s) for s in expected_sizes]
    try:
        if not isinstance(actor, dict):
            return False, "load: snapshot is not a dict"
        if actor.get("format") != FORMAT:
            return False, f"format: {actor.get('format')!r} != {FORMAT!r}"
        if [int(s) for s in actor["sizes"]] != expected:
            return False, f"sizes: {actor['sizes']} != {expected}"
        layers = actor["layers"]
        if len(layers) != len(expected) - 1:
            return False, f"layer count: {len(layers)} != {len(expected) - 1}"
        for i, l in enumerate(layers):
            w, b = l["w"], l["b"]
            if len(w) != expected[i] or any(len(r) != expected[i + 1] for r in w) or len(b) != expected[i + 1]:
                return False, f"shape: layer {i} is not {expected[i]}x{expected[i + 1]} with bias {expected[i + 1]}"
            for v in [x for r in w for x in r] + list(b):
                if not isinstance(v, (int, float)) or isinstance(v, bool):
                    return False, f"load: layer {i} holds a non-number"
                if not math.isfinite(v):
                    return False, f"finite: layer {i} holds a non-finite parameter"
        net = Net(expected, [(l["w"], l["b"]) for l in layers])
    except Exception as e:                                       # a malformed snapshot is data, not a crash
        return False, f"load: {type(e).__name__}: {e}"
    xs, masks = probe_set()
    try:
        for x in xs:
            z = net.logits(list(x))
            if len(z) != len(MACRO_SLOTS) or not all(math.isfinite(v) for v in z):
                return False, "policy: non-finite logits on the probe set"
            for mask in masks:
                p = legal_probabilities(z, mask)
                if not all(math.isfinite(v) and 0.0 <= v <= 1.0 for v in p) or abs(sum(p) - 1.0) > 1e-9:
                    return False, "policy: invalid distribution over the legal actions"
    except Exception as e:
        return False, f"policy: {type(e).__name__}: {e}"
    return True, "ok"
