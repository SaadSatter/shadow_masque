"""PT-9 (#258): the gameplay instructions panel. Every key it shows is checked against the
real mappings (web/bridge.py KEY_MAP / RIG_KEYS / seat_input, play.VERSUS_KEYS, keys.js)."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

import play
from web import bridge

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(NODE is None, reason="node not installed")


def _node(expr: str):
    code = (f"const K = require({json.dumps(str(WEB / 'keys.js'))});"
            f"process.stdout.write(JSON.stringify({expr}));")
    out = subprocess.run([NODE, "-e", code], capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


_CACHE: dict = {}


def help_data():
    if "h" not in _CACHE:
        _CACHE["h"] = _node("K.HELP")
    return _CACHE["h"]


def test_schemes_equal_the_bridge_mappings():
    h = help_data()
    for seat in ("A", "B"):
        assert h["schemes"][seat] == {**bridge.KEY_MAP[seat], "rig": bridge.RIG_KEYS[seat]}


def test_schemes_equal_play_py_versus_keys():
    for seat in ("A", "B"):
        shown = help_data()["schemes"][seat]
        for logical, name in play.VERSUS_KEYS[seat].items():
            assert shown[logical] == name


def test_every_shown_key_is_a_physical_key_the_page_sends():
    names = set(_node("Object.values(K.CODE_TO_KEY).concat(Object.values(K.RIG_CODE_TO_KEY))"))
    for seat in ("A", "B"):
        for name in help_data()["schemes"][seat].values():
            assert name in names


def _flip(action: str) -> str:
    return action.replace("LEFT", "RIGHT")


def test_every_control_row_matches_seat_input():
    rows = help_data()["controls"]
    assert len(rows) >= 14
    for row in rows:
        held = set(row["held"])
        got = bridge.seat_input(held, row.get("shift", False), armed=row.get("armed", False),
                                running=row.get("running"))
        assert got == row["action"], row["name"]
        if row.get("mirror"):
            swap = {"left": "right", "right": "left"}
            held2 = {swap.get(k, k) for k in held}
            run2 = swap.get(row.get("running"), row.get("running"))
            got2 = bridge.seat_input(held2, row.get("shift", False), armed=row.get("armed", False),
                                     running=run2)
            assert got2 == _flip(row["action"]), row["name"]


def test_required_controls_are_listed():
    names = " ".join(r["name"].lower() for r in help_data()["controls"])
    for need in ("run", "careful step", "hop", "flip", "lunge", "block", "sweep", "dive kick",
                 "throw", "draw", "sheathe", "pick up", "uniform", "trap"):
        assert need in names, need


def test_dive_kick_wording_and_air_conversion():
    html = _node("K.helpHtml()")
    assert "During a flip, press F to dive kick." in html
    assert "During a flip, press . to dive kick." in html
    assert "Vertical hops do not support dive kicks" in html
    assert "in the air, F kicks" not in html
    # INT-89-fix (#253, #257, #264 item 6): the attack key becomes KICK only in the air, through
    # web.bridge.air_attack (replaces the old `act == "LUNGE" and "KICK" in legal` source line).
    for atk in ("LUNGE", "THROW", "SWEEP"):
        assert bridge.air_attack(atk, ["KICK", "LUNGE"]) == "KICK"
        assert bridge.air_attack(atk, ["LUNGE"]) == atk  # on the ground: unchanged
    assert bridge.air_attack("RUN_LEFT", ["KICK"]) == "RUN_LEFT"
    assert bridge.air_attack(None, ["KICK"]) is None
    # and WebGame.tick applies it (through the kick latch) rather than leaving attacks as-is
    src = (WEB / "bridge.py").read_text()
    assert "self.kick_latch.apply(seat, act, legal" in src
    assert "out = air_attack(act, legal)" in src


def test_html_shows_both_schemes_with_real_key_labels():
    html = _node("K.helpHtml()")
    for token in ("WASD", "Arrow", "Left Shift", "Right Shift"):
        assert token in html
    for seat in ("A", "B"):
        for name in help_data()["schemes"][seat].values():
            label = help_data()["labels"].get(name, name)
            assert label.lower() in html.lower(), name


def test_rules_sections_are_not_pending_after_pt6_pt7():
    h = help_data()
    ids = {s["id"] for s in h["rules"]}
    assert {"hearts", "knockdowns", "spikes", "guards", "disguise"} <= ids
    for s in h["rules"]:
        assert s["pending"] is False, s["id"]
    html = _node("K.helpHtml()")
    assert "to be updated once PT-6 and PT-7 are approved" not in html
    assert "help-pending" not in html
    # the approved PT-6/PT-7 rule text is what the panel shows (#274, #279, #284)
    text = {s["id"]: s["text"] for s in h["rules"]}
    assert "2 hearts" in text["guards"] and "downs it for the rest of the duel" in text["guards"]
    assert "A careful step is not safe" in text["spikes"] and "whether the spikes are out or not" in text["spikes"]
    assert "Each downed guard gives one uniform" in text["disguise"]
    for phrase in ("Current behaviour", "to be updated", "pending"):
        assert phrase.lower() not in html.lower(), phrase


def test_spike_text_states_current_engine_behaviour():
    # pop/engine.py Game._enter: arriving by run or jump kills; by careful step does not.
    spikes = next(s for s in help_data()["rules"] if s["id"] == "spikes")
    text = spikes["text"].lower()
    assert "run" in text and "careful" in text and "land" in text


@pytest.mark.parametrize("page", ["index.html", "online.html"])
def test_pages_have_a_panel_outside_the_canvas_that_never_shrinks_it(page):
    html = (WEB / page).read_text()
    assert "<aside" in html and 'id="help"' in html
    assert "SMKeys.helpHtml()" in html
    # the panel is a sibling of the game column, not inside the #game element Phaser fills
    stage = html[html.index('id="stage"'):html.index("<aside")]
    assert 'id="game"' in stage
    # layout: the game column does not shrink and the panel wraps below when there is no room
    assert "flex-wrap: wrap" in html
    assert re.search(r"#stage\s*\{[^}]*flex:\s*0 0 auto", html)
    # nothing sizes the canvas from the panel
    assert not re.search(r"#game[^{]*canvas[^{]*\{[^}]*(max-width|width\s*:)", html)
