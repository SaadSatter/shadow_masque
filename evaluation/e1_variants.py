"""R2 start jitter and R3 decision noise (E1-D4, decision #202). VALIDATION ONLY, and unrun here.

Nothing in this module plays a game, opens a file, or touches a held-out set. The tests run it on
synthetic starts. A real use is a later, separately authorised task.

R2, start jitter. A variant moves ONE rival one column either way inside its room. It is a
sensitivity check on a known validation start, not an unseen cell, so every variant carries its
parent id and clusters with it. Before a variant is generated its cell must clear a keep-out:
  s2    the S2 keep-out (decision #175): cells one column either way of any training cell
  used  the used cells U (tuning, default, H6, training, ledge scenarios)
  h7    every rival cell of H7
The caller passes the three sets as room cells `(room, row, col)`; this module cannot read H7 and
never looks for it. It FAILS CLOSED: a missing or empty set is an error (an unverified keep-out
would be silently permissive), a rejected cell is listed with its reason (never dropped quietly),
and `verify_variants` re-checks every emitted start and raises on any violation. The rival
separation (9 world columns) and guard keep-out (5 columns) of decision #165 must still hold.
No engine variation and no held-out expansion.

R3, decision noise. `NoisyController` wraps a controller and, with probability e = 0.05 per
decision, returns a uniformly random legal input instead. e is a constant: it is never an
argument, never tuned on results. It sees only what a seat sees: the observation and the legal
list. The inner controller is always consulted first, so its own state advances identically.
It is a different opponent from baseline-4 (noise breaks stalemates), so it is reported
separately and never used on H7.
"""

from __future__ import annotations

import hashlib
import random
from dataclasses import dataclass, replace

from evaluation import SCHEMA_VERSION, spec
from pop import arena
from pop import tiles as T
from pop.window import build_world

NOISE_E = 0.05                    # fixed before any run (E1-D4); never tuned on results
SEP_COLS = 9                      # decision #165: minimum rival separation at the start (world columns)
GUARD_KEEPOUT = 5                 # decision #165: sight 4 plus margin 1 (same or adjacent world row)
JITTER = (-1, 1)
_ORIGINS = {room: xy for room, xy in build_world(arena.LINKS).origins}


class JitterError(RuntimeError):
    """A keep-out is missing or violated. The generator stops; it never relaxes a rule."""


@dataclass(frozen=True)
class KeepOut:
    """Room cells `(room, row, col)` that no variant may occupy."""
    s2: frozenset
    used: frozenset
    h7: frozenset

    def sets(self):
        return (("s2", self.s2), ("used", self.used), ("h7", self.h7))


@dataclass(frozen=True)
class Variant:
    parent: str
    seat: str
    delta: int
    start: spec.Start


def _check_keepout(keepout) -> None:
    if not isinstance(keepout, KeepOut):
        raise JitterError("keep-out not supplied: jitter refuses to run without it")
    for name, cells in keepout.sets():
        if not cells:
            raise JitterError(f"keep-out set {name!r} is empty: it must be verified before any "
                              "jitter variant is generated (fails closed)")


def _world(room: int, row: int, col: int) -> tuple[int, int]:
    x0, y0 = _ORIGINS[room]
    return x0 + col, y0 + row


def _gap(x: int, c0: int, c1: int) -> int:
    return 0 if c0 <= x <= c1 else min(abs(x - c0), abs(x - c1))


def rules_ok(start: spec.Start) -> bool:
    """Decision #165 still holds: rivals at least 9 world columns apart, every guard span at least
    5 columns from a rival on the same or an adjacent world row, and no rival on a guard's span."""
    for s in "AB":                       # PT-6 (#258): a start on a spike cell is fatal on frame 1
        room, row, col = start.rivals[s][:3]
        if arena.ROOMS[room][row][col] == T.SPIKES:
            return False
    (ax, ay), (bx, by) = (_world(*start.rivals[s][:3]) for s in "AB")
    if abs(ax - bx) < SEP_COLS:
        return False
    for room, row, (c0, c1), _facing in start.guards.values():
        gx0, gy = _world(room, row, c0)
        gx1 = gx0 + (c1 - c0)
        for x, y in ((ax, ay), (bx, by)):
            if y == gy and gx0 <= x <= gx1:
                return False
            if abs(y - gy) <= 1 and _gap(x, gx0, gx1) < GUARD_KEEPOUT:
                return False
    return True


def jitter_report(starts, keepout) -> dict:
    """`{"variants": [Variant...], "rejected": [{parent, seat, delta, cell, reason}...]}`.
    Order is by parent order, seat A then B, delta -1 then +1: deterministic."""
    _check_keepout(keepout)
    variants: list[Variant] = []
    rejected: list[dict] = []
    for st in starts:
        for seat in "AB":
            room, row, col, facing = st.rivals[seat]
            for delta in JITTER:
                cell = (room, row, col + delta)

                def reject(reason):
                    rejected.append({"parent": st.id, "seat": seat, "delta": delta, "cell": cell,
                                     "reason": reason})
                if not 0 <= col + delta < 10:
                    reject("leaves room")
                    continue
                if not spec._floor_ok(*cell):
                    reject("not floor")
                    continue
                hit = next((n for n, cells in keepout.sets() if cell in cells), None)
                if hit:
                    reject(f"{hit} keep-out")
                    continue
                rivals = {**st.rivals, seat: (room, row, col + delta, facing)}
                sign = "p" if delta > 0 else "m"
                cand = replace(st, id=f"{st.id}-j{seat}{sign}1", rivals=rivals)
                if rivals["A"][:3] == rivals["B"][:3]:
                    reject("both rivals on one cell")
                    continue
                if not rules_ok(cand):
                    reject("separation or guard rule (#165)")
                    continue
                variants.append(Variant(st.id, seat, delta, cand))
    verify_variants(variants, keepout)
    return {"variants": variants, "rejected": rejected}


def jitter_starts(starts, keepout) -> list[Variant]:
    return jitter_report(starts, keepout)["variants"]


def verify_variants(variants, keepout) -> None:
    """Raise `JitterError` if any variant's moved cell is in any keep-out set or breaks a rule."""
    _check_keepout(keepout)
    for v in variants:
        cell = v.start.rivals[v.seat][:3]
        for name, cells in keepout.sets():
            if cell in cells:
                raise JitterError(f"variant {v.start.id} sits in the {name} keep-out at {cell}")
        spec.validate_start(v.start)
        if not rules_ok(v.start):
            raise JitterError(f"variant {v.start.id} breaks the separation or guard rule (#165)")


def _raw(st: spec.Start, parent: str | None) -> dict:
    raw = {"id": st.id, "rivals": {s: list(v) for s, v in st.rivals.items()},
           "hearts": dict(st.hearts), "disguised": dict(st.disguised),
           "guards": {n: [g[0], g[1], list(g[2]), g[3]] for n, g in st.guards.items()}}
    if parent is not None:
        raw["parent"] = parent
    return raw


def jitter_file(starts, keepout, source: str) -> dict:
    """A scenario document (split `tuning`, the validation file shape) holding the variants only.
    The caller writes it, if a later task authorises a file; this function writes nothing."""
    report = jitter_report(starts, keepout)
    return {"schema": SCHEMA_VERSION + "/scenarios", "split": "tuning",
            "scenarios": [{"id": "R2", "name": f"R2 start jitter of {source}", "kind": "fight",
                           "definition": ("Sensitivity check (E1-D4, validation only): one rival moved one "
                                          f"column from a parent start of {source}. Not unseen starts; "
                                          "never for training; never for the sealed held-out set."),
                           "duration_frames": 3600, "params": {"win_against": "either"},
                           "starts": [_raw(v.start, v.parent) for v in report["variants"]]}]}


# ---------------------------------------------------------------------------- R3 noise
def noise_seed(seed_key: bytes, row_id: str, seat: str) -> int:
    """A noise seed from the evaluation seed key, the row id and the seat only (decision #24 style)."""
    digest = hashlib.sha256(b"e1-noise:" + bytes(seed_key) + b"|" + row_id.encode() + b"|" + seat.encode())
    return int.from_bytes(digest.digest()[:8], "big")


class NoisyController:
    """`inner` with decision noise at the fixed e = NOISE_E. Same `decide(observation, legal)`
    interface as every seat controller; the engine and the other seat are never reachable."""

    def __init__(self, inner, seed: int, e: float = NOISE_E) -> None:
        if e != NOISE_E:
            raise ValueError(f"the noise level is fixed at {NOISE_E} (E1-D4): it is never tuned")
        self._inner = inner
        self._seed = int(seed)
        self._rng = random.Random(self._seed)
        self.noise_e = NOISE_E
        self.kind = getattr(inner, "kind", "scripted")
        self.name = f"{getattr(inner, 'name', 'controller')}+noise{NOISE_E}"

    def reset(self, seed: int) -> None:
        self._rng = random.Random(self._seed)
        self._inner.reset(seed)

    def decide(self, observation: dict, legal: tuple[str, ...]) -> str:
        choice = self._inner.decide(observation, legal)
        draw = self._rng.random()                 # one draw per decision, so the stream is fixed
        pick = self._rng.random()
        if draw < self.noise_e and legal:
            ordered = sorted(legal)
            return ordered[min(int(pick * len(ordered)), len(ordered) - 1)]
        return choice
