"""T38 Gate 2 (evaluation specialist): the human trap key leaves the AI seat's action set,
legal actions and hidden information unchanged. No production code is touched."""
from __future__ import annotations

import json
import os
import subprocess

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

from agents.macros import MACROS, RESERVED
from agents.rl import encoder
from pop import versus as V
from tests.test_traps import episode, run
from web import bridge


def payloads(ep, seat):
    g = bridge.WebGame(mode="local_two_players", seed=1, human_seat=seat, art=bridge.load_art(), episode=ep)
    return json.dumps(g._seat_payload(seat), sort_keys=True)


def test_macro_vocabulary_and_encoder_slots_unchanged():
    assert RESERVED == ("RIG_TRAP",)
    assert encoder.MACRO_SLOTS == tuple(MACROS) + tuple(RESERVED) and len(encoder.MACRO_SLOTS) == 9


def test_no_ai_boundary_file_changed_since_the_t38_base():
    out = subprocess.run(["git", "diff", "--name-only", "31522d7", "3436466", "--", "pop", "agents",
                          "tools", "server", "evaluation"], capture_output=True, text=True).stdout.split()
    assert out == []


def test_seat_b_in_sight_sees_the_same_draw_list_with_and_without_the_hidden_trap():
    """QA N3: B within 4 columns of A while A rigs. After the kneel, B's whole payload
    (draw list included) is byte-equal to the same game with the trap removed."""
    def build():
        return episode(a=(2, 0, 1, +1), b=(2, 0, 4, -1))
    with_rig, without = build(), build()
    for ep in (with_rig, without):
        assert ep.step("A", "RIG")["accepted"]
    seen = 0
    for i in range(V.RIG_FRAMES + 4):
        if i == V.RIG_FRAMES + 1:
            del without._duel.rigs[next(iter(without._duel.rigs))]
        if i > V.RIG_FRAMES + 1:
            assert payloads(with_rig, "B") == payloads(without, "B")
            seen += 1
        run(with_rig, 1)
        run(without, 1)
    assert seen >= 2
    assert '"my_traps": []' in payloads(with_rig, "B")
