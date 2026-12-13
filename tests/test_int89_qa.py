"""INT-89-qa: combined PT-8 + PT-9 integration probes (#262, #263).

The panel and the in-page hint share one dive-kick sentence, and the sentence is true: with
the jump keys still held, the attack key kicks through the page bridge, the online match and
the desktop loop. The old PT9-QA-1 xfail ("tell the player to release Up") is retired: PT-DK
made releasing unnecessary, so the panel must not demand it.
"""
from __future__ import annotations

import pathlib

import pytest

import test_pt_dk_qa as Q

ROOT = pathlib.Path(__file__).resolve().parents[1]
KEYS_JS = (ROOT / "web" / "keys.js").read_text()


def test_hint_and_panel_use_the_same_dive_kick_sentence():
    for key in ("F", "."):
        sentence = f"During a flip, press {key} to dive kick."
        assert KEYS_JS.count(sentence) == 1, key           # the in-page hint
    assert 'return "During a flip, press " + keyLabel(SCHEMES[seat].attack) + " to dive kick."' in KEYS_JS  # the panel


def test_no_wording_asks_the_player_to_release_the_jump_keys():
    low = KEYS_JS.lower()
    assert "release up" not in low and "let go of" not in low


@pytest.mark.parametrize("keys", [{"d", "w", "f"}, {"d", "w", "s", "f"}, {"right", "up", "."}])
def test_panel_sentence_is_true_through_the_page_bridge_with_jump_keys_held(keys):
    base = keys - {"f", "."}
    assert Q.kicked(Q.play_web({0: base, 7: keys}))


@pytest.mark.parametrize("flip, attack", [({"d", "w"}, "f"), ({"right", "up"}, ".")])
def test_panel_sentence_is_true_online_with_jump_keys_held(flip, attack):
    assert "dive_kick" in Q._online({0: flip, 7: flip | {attack}})


def test_panel_sentence_is_true_on_the_desktop_loop_with_jump_keys_held():
    ep = Q.drive_play({0: {"d", "w"}, 8: {"d", "w", "f"}}, lambda: Q.episode(2, 4))
    assert Q._kick_in_log(ep)


def test_vertical_hop_still_never_kicks_as_the_panel_says():
    assert "Vertical hops do not support dive kicks." in KEYS_JS
    assert not Q.kicked(Q.play_web({0: {"w"}, 7: {"w", "f"}}))
