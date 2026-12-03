"""Seeded policy sampling at inference (M4-FA, Option A; experimental, off by default).

Standard library only, so it could load in the browser build, but nothing ships it: decision #202
D5 keeps greedy as the only deployed mode and "sampled not deployable". `PolicyMacro` takes an
optional `SeededSampler`; with `sampler=None` (the default) the greedy `Net.act` path runs
unchanged.

Seed derivation (M4-T 3.5 with the T6 fix). Each decision draws from its own generator,
`random.Random(derive_seed(episode_seed, seat, decision_index))`, one draw per decision, so the
stream is stateless in the decision index: a replay can start at any decision and a draw in one seat
never shifts the other seat's stream. The key is a fixed-width, length-prefixed encoding, so two
different triples never give the same bytes:

    b"shadow-masque/sample/v1" | episode_seed (8 bytes, big-endian, unsigned)
                               | len(seat) (1 byte) | seat (utf-8) | decision_index (8 bytes)

The decision index counts the seat's own policy decisions (macro choices) in the episode, not
frames. Never `hash()`, the global `random` or wall time. Latency is measured only through an
injected `clock` callable (this module imports no `time`) and never feeds a choice.

Float caveat (M4-T 3.5): `math.exp` equality across platforms is not guaranteed; results are
reproducible on one Python build and platform only. Not tested across platforms.
"""

from __future__ import annotations

import hashlib
import math
import random

from agents.rl.encoder import MACRO_SLOTS

DOMAIN = b"shadow-masque/sample/v1"
WAIT = MACRO_SLOTS.index("WAIT")
U64 = 2 ** 64


def _uint(name: str, v) -> int:
    if type(v) is not int:
        raise TypeError(f"{name} must be an int")
    if not 0 <= v < U64:
        raise ValueError(f"{name} out of range for 8 bytes")
    return v


def encode_key(episode_seed: int, seat: str, decision_index: int) -> bytes:
    """Fixed-width, length-prefixed, so distinct triples never share bytes (T6)."""
    if type(seat) is not str:
        raise TypeError("seat must be a str")
    s = seat.encode("utf-8")
    if len(s) > 255:
        raise ValueError("seat name too long")
    return (DOMAIN + _uint("episode_seed", episode_seed).to_bytes(8, "big")
            + bytes([len(s)]) + s + _uint("decision_index", decision_index).to_bytes(8, "big"))


def derive_seed(episode_seed: int, seat: str, decision_index: int) -> int:
    return int.from_bytes(hashlib.sha256(encode_key(episode_seed, seat, decision_index)).digest()[:8], "big")


def masked_probs(logits, mask, temperature: float) -> list[float]:
    """Softmax of logits / T over the masked-in macros; masked-out slots are exactly 0.0.
    All masked: empty-support, returned as all zeros (the caller falls back to WAIT)."""
    allowed = [i for i, ok in enumerate(mask) if ok]
    p = [0.0] * len(mask)
    if not allowed:
        return p
    for i in allowed:
        v = logits[i]
        if v != v or v == math.inf or v == -math.inf and all(logits[j] == -math.inf for j in allowed):
            # NaN, +inf, or no finite logit at all: refuse, so the seat answers a labelled WAIT
            # fallback instead of a silent last-slot pick (QA-M4FA-1). A lone -inf is a zero weight.
            raise ValueError("non-finite logit among allowed macros")
    top = max(logits[i] for i in allowed) / temperature
    if not math.isfinite(top):
        # finite logits over a tiny temperature overflow to inf (EVAL-M4FA-1); inf - inf would
        # make every probability NaN and a silent last-slot pick. Refuse: labelled WAIT fallback.
        raise ValueError("scaled logit overflow (temperature too small for the logits)")
    w = {i: math.exp(logits[i] / temperature - top) for i in allowed}
    total = sum(w.values())
    if not math.isfinite(total) or total <= 0:
        raise ValueError("softmax normaliser not finite and positive")
    for i in allowed:
        p[i] = w[i] / total
    return p


def sample_index(logits, mask, temperature: float, seed: int) -> int:
    """One inverse-CDF draw in fixed slot order. All masked: the existing `WAIT` rule."""
    p = masked_probs(logits, mask, temperature)
    allowed = [i for i, ok in enumerate(mask) if ok]
    if not allowed:
        return WAIT
    u = random.Random(seed).random()
    acc = 0.0
    for i in allowed:
        acc += p[i]
        if u < acc:
            return i
    return allowed[-1]


def _summary(xs: list[float]) -> dict | None:
    if not xs:
        return None
    s = sorted(xs)
    return {"n": len(s), "mean": sum(s) / len(s), "median": s[len(s) // 2], "max": s[-1]}


class SeededSampler:
    """Per-seat sampler. `reset(episode_seed)` at each episode; `act(net, x, mask)` per decision."""

    def __init__(self, temperature: float, seat: str, clock=None) -> None:
        if type(temperature) not in (int, float) or not math.isfinite(temperature) or temperature <= 0:
            raise ValueError("temperature must be a finite number > 0")
        encode_key(0, seat, 0)                       # validates the seat name
        self.temperature, self.seat, self.clock = float(temperature), seat, clock
        self.episode_seed = 0
        self.decisions = 0
        self.fallbacks = 0
        self.fallback_events: list[dict] = []
        self.latencies: list[float] = []

    def reset(self, episode_seed: int) -> None:
        self.episode_seed = _uint("episode_seed", episode_seed)
        self.decisions, self.fallbacks = 0, 0
        self.fallback_events, self.latencies = [], []

    def derive(self, decision_index: int) -> int:
        return derive_seed(self.episode_seed, self.seat, decision_index)

    def act(self, net, x, mask) -> int:
        """Sample one macro. Raises whatever the net raises; see `act_safe`."""
        t0 = self.clock() if self.clock else None
        a = sample_index(net.logits(x), mask, self.temperature, self.derive(self.decisions))
        self.decisions += 1                          # only a completed decision advances the index
        if self.clock:
            self.latencies.append(self.clock() - t0)
        return a

    def note_fallback(self, reason: str) -> None:
        """A sampler or policy error answered with WAIT: labelled and counted for this seat (T7)."""
        self.fallbacks += 1
        self.fallback_events.append({"seat": self.seat, "source": "fallback", "macro": "WAIT",
                                     "decision": self.decisions, "reason": reason})

    def act_safe(self, net, x, mask) -> int:
        try:
            return self.act(net, x, mask)
        except Exception as exc:                     # the seat must not stop
            self.note_fallback(type(exc).__name__)
            return WAIT

    def stats(self) -> dict:
        return {"mode": "sampled", "seat": self.seat, "temperature": self.temperature,
                "decisions": self.decisions, "fallbacks": self.fallbacks,
                "latency_s": _summary(self.latencies)}
