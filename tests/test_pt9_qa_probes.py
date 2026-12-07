"""PT-9-qa: independent probes of the instructions panel's dive-kick claim and its page wiring.

The panel says "During a flip, press F to dive kick." and "Vertical hops do not support dive kicks."
These tests establish, from the engine at the reviewed base, which parts are true.
"""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from pop import arena
from pop.versus import VersusEpisode

ROOT = Path(__file__).resolve().parent.parent


def _ep() -> VersusEpisode:
    starts = {"A": (1, 2, 2, +1), "B": (1, 2, 4, -1)}
    return VersusEpisode(arena.situation("A"), starts, 0, 3000, arena.GUARD_POSTS)


def _kick_ticks(first: str, n: int = 40) -> list[int]:
    ep = _ep()
    ep.step("A", first)
    out = []
    for t in range(n):
        ep.tick()
        if "KICK" in ep.legal_actions("A"):
            out.append(t)
    return out


def _help_html() -> str:
    node = shutil.which("node")
    if node is None:
        pytest.skip("node not installed")
    code = "const k=require(%s);process.stdout.write(k.helpHtml())" % json.dumps(str(ROOT / "web" / "keys.js"))
    return subprocess.run([node, "-e", code], capture_output=True, text=True, check=True).stdout


def test_vertical_hop_never_offers_kick():
    """UP is a vertical hop. KICK is never legal during it, so the panel's sentence is accurate."""
    assert _kick_ticks("UP") == []


def test_kick_submission_during_a_hop_is_refused():
    ep = _ep()
    ep.step("A", "UP")
    for _ in range(30):
        ep.tick()
        r = ep.step("A", "KICK")
        assert not r.get("accepted"), r


def test_flip_does_offer_kick_in_its_second_half_only():
    ticks = _kick_ticks("JUMP_RIGHT")
    assert ticks, "a flip never offered KICK"
    assert ticks[0] > 0 and len(ticks) < 12


def test_panel_dive_kick_sentences_are_in_the_data():
    html = _help_html()
    assert "During a flip, press F to dive kick." in html
    assert "During a flip, press . to dive kick." in html
    assert "Vertical hops do not support dive kicks." in html


@pytest.mark.xfail(strict=True, reason="PT9-QA-1: the panel says 'press F' during a flip but not to release "
                   "Up first; attack with Up held resolves to THROW (PT-DK-qa DK-1)")
def test_panel_tells_the_player_to_release_the_jump_keys():
    html = _help_html().lower()
    assert "release" in html or "let go" in html


def test_both_pages_wire_the_panel_outside_the_game_canvas():
    for name in ("index.html", "online.html"):
        s = (ROOT / "web" / name).read_text()
        assert s.count('id="help"') == 1
        assert s.index('id="game"') < s.index('id="help"') if 'id="game"' in s else True
        assert s.index("keys.js") < s.index("SMKeys.helpHtml()"), name
