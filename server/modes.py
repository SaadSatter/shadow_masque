"""The online server's room modes (T22, decisions #87 and #88): the shared mode list
(agents/modes.py) mapped to a `Match`.

    tutorial  a solo practice room, no rival (server/tutorial.py, TUT-1)
    ai        a room whose seat B is the shipped PPO rival (0.04 s budget, #45)
    baseline  a room whose seat B is the scripted baseline
    human     a two-person room (room codes, either control set per seat)

An AI room labels its rival with the honest mode name (#88) unless `neutral`.
Fallbacks stay on the server (trace and log, `"source": "fallback"`, #49).
"""

from __future__ import annotations

from agents.modes import MODE_IDS, ModeError, get

from .ai_trio import CHOICES as AI_CHOICES
from .baseline_trio import CHOICES as BASELINE_CHOICES
from .match import Match

__all__ = ["MODE_IDS", "TUTORIAL", "ROOM_MODE_IDS", "BASELINE_CHOICES", "AI_CHOICES", "rival_for", "make_match"]

# TUT-1: the solo practice room is a room mode the main menu's Tutorial button asks for. It is
# not one of the three shared game modes (agents/modes.py stays the three of T22): it has no
# rival, no duel result and no label on the mode list.
TUTORIAL = "tutorial"
# BL3: the Baseline button opens a choice of three scripted rivals. The client sends one of these
# ids as the room's `mode`; anything else is refused by the allow-list below ("bad_mode").
# AI3: the AI button opens a choice of three trained policies (Aggressive, Average, Easy), same rule.
# The plain `ai` id stays (the process-wide rival, sm_playtest / SM_RIVAL).
ROOM_MODE_IDS: tuple[str, ...] = MODE_IDS + (TUTORIAL,) + BASELINE_CHOICES + AI_CHOICES


def rival_for(mode_id: str) -> str | None:
    """The `Match.rival` value of a mode: "ai", "baseline" or None (two humans)."""
    if mode_id in BASELINE_CHOICES or mode_id in AI_CHOICES:
        return mode_id
    return get(mode_id).id if get(mode_id).ai else None


def make_match(mode_id: str, **kw) -> Match:
    """A fresh `Match` for a mode. Extra keywords go to `Match` (seed, on_finish, neutral, ...)."""
    if mode_id == TUTORIAL:
        from .tutorial import TutorialMatch
        return TutorialMatch(**kw)               # never recorded: it drops on_finish and telemetry
    kw.setdefault("honest", True)
    return Match(rival=rival_for(mode_id), **kw)
