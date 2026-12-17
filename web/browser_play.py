"""The browser-only page's picks (WEB-PARITY): the online lobby's choices, run in the page.

The hosted GitHub Pages build has no server, so Pyodide runs here what `server/match.py` runs for the
online lobby. The controller code is the server's own, copied byte for byte into the archive as
`web/srv/` (tools/web/build.py): the AI picker (`ai_trio`: Aggressive = TR-4 Pressure, Average = TR-4
Tactics, Easy = TR-3), the baseline styles (`baseline_trio`) and the tutorial (`tutorial`). Every weights
file is loaded only after its SHA-256 matches the pin (a wrong or missing file raises, never a
substitute). Standard library only; nothing here changes a rule or the engine.

Seats are as online: a rival hook sees only its own seat's observation and legal list, and the page
receives only the human seat's payload. The server's 0.04 s limit runs the rival on a worker thread,
which Pyodide cannot start, so here the answer is timed after the fact (Saad, 2026-12-16: "Yes, that's
fine"): an answer that took longer than the budget is dropped as no input for that decision and logged
as `"source": "fallback"`, like a failed one. The log goes to the browser console only (web/main.js).
"""

from __future__ import annotations

import json
import time

from .bridge import make_game

BUDGET_S = 0.04                       # the server's budget (server/rival.py DEFAULT_BUDGET_S)
TICK_S = 1.0 / 12


class MeasuredRival:
    """`TimeLimitedRival`'s interface without a thread: time the answer, drop a late one."""

    def __init__(self, inner, budget_s: float = BUDGET_S):
        self.inner = inner
        self.budget_s = budget_s
        self.slow = 0                              # answers replaced by WAIT
        self.fallback_log: list[dict] = []         # chronological: the inner's entries and ours
        self._seen = 0                             # how much of the inner's own log is copied
        self._frame = 0

    @property
    def label(self) -> str:
        return getattr(self.inner, "label", "AI rival")

    def reset(self, seed: int) -> None:
        if hasattr(self.inner, "reset"):
            self.inner.reset(seed)
        self.slow = 0
        self.fallback_log = []
        self._seen = 0
        self._frame = 0

    def close(self) -> None:
        pass

    def _copy_inner_log(self) -> None:
        log = list(getattr(self.inner, "fallback_log", None) or [])
        if len(log) < self._seen:                  # the inner restarted its own counters
            self._seen = 0
        self.fallback_log.extend(log[self._seen:])
        self._seen = len(log)

    def __call__(self, observation: dict, legal: list[str]):
        self._frame += 1
        start = time.perf_counter()
        try:
            answer = self.inner(observation, legal)
        except Exception:
            self._copy_inner_log()
            self.fallback_log.append({"frame": self._frame, "seat": "B", "source": "fallback",
                                      "reason": "controller_failed_no_input"})
            return None
        self._copy_inner_log()
        if time.perf_counter() - start > self.budget_s:
            self.slow += 1
            self.fallback_log.append({"frame": self._frame, "seat": "B", "source": "fallback",
                                      "reason": "slow_answer_replaced_by_wait"})
            return None                            # no input this decision; the late answer is dropped
        return answer


class TutorialRoom:
    """The practice room on a page: the server's own `TutorialMatch`, one tick per call, with its
    lessons and checks. The page may press keys and ask `op("skip" | "back")`; the lesson view it gets
    back is the same fixed text, numbers and flag as online."""

    def __init__(self, seed: int = 0):
        from .srv.tutorial import TutorialMatch
        self.seed = seed
        self.match = TutorialMatch(seed=seed)
        self._t = 0.0
        self._last: dict | None = None
        self.match.join(None, 0.0)                 # the one seat; the room starts playing at once
        self._drain()

    def _drain(self) -> None:
        for msg in self.match.drain("A"):
            if msg.get("type") == "state":
                self._last = msg

    def press(self, keys) -> None:
        names = sorted(str(k) for k, v in dict(keys).items() if v)[:16]
        self.match.receive("A", json.dumps({"type": "keys", "keys": names}), self._t)

    def op(self, name: str) -> None:
        self.match.receive("A", json.dumps({"type": "tutorial", "op": str(name)}), self._t)
        self._drain()

    def rematch(self) -> None:
        """R: start the current lesson's stage again (a lesson never leaves anything behind)."""
        self.match._stage_now()
        self._drain()

    def tick(self) -> dict:
        self._t += TICK_S                          # the same additions as the match's own schedule
        self.match.advance(self._t)
        self._drain()
        msg = self._last or {}
        out = {"mode": "human_vs_ai", "seat": "A", "rival": ""}
        out.update({k: msg[k] for k in ("seat_view", "draw", "hud", "outcome", "tutorial") if k in msg})
        return out

    def tick_json(self) -> str:
        return json.dumps(self.tick(), separators=(",", ":"))


def make_pick_game(kind: str, choice: str | None, seed: int = 0):
    """What the page calls for a pick. `kind` is "ai", "baseline" or "tutorial"; `choice` one of the
    fixed ids of the online lobby. Anything else is an error."""
    if kind == "tutorial":
        return TutorialRoom(seed)
    if kind == "ai":
        from .srv import ai_trio as trio
    elif kind == "baseline":
        from .srv import baseline_trio as trio
    else:
        raise ValueError(f"unknown pick {kind!r}")
    if choice not in trio.CHOICES:
        raise ValueError(f"unknown {kind} choice {choice!r}; choose one of {', '.join(trio.CHOICES)}")
    g = make_game("human_vs_ai", "A", seed, "baseline")
    inner = trio.make_seat_rival(choice)           # hash-checked; raises on a wrong or missing file
    g.rival_label = inner.mode_label               # the honest name, as the online lobby shows
    g.rival = MeasuredRival(inner)
    return g
