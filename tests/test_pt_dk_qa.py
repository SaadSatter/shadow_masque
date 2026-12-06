"""PT-DK-qa (#252): can a human perform the dive kick through the real front ends?

Every test drives KICK only through key state, never `ep.step(seat, "KICK")`:
  * the hosted page and the online server: physical key names -> `WebGame.press`
    -> `WebGame.tick` (web/bridge.py), also through `server.match.Match`;
  * the desktop window: play.py `versus_main` with `pygame.key.get_pressed`
    replaced by a scripted key state (the loop itself, `versus_input` and the
    LUNGE -> KICK substitution run unchanged).

Tick 0 is the first tick at which a key is held. `script` maps a tick to the
set of physical keys held from that tick on (until the next entry).
Strict xfails are findings (see reports/PT-DK-qa.md); each carries its id.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

from pop import arena
from pop.versus import VersusEpisode
from web.bridge import WebGame

ROOT = Path(__file__).resolve().parent.parent
FLIP = {"d", "w"}                 # seat A: right + up = a standing flip to the right


def episode(a_col: int = 2, b_col: int = 4, b_face: int = -1, seed: int = 0) -> VersusEpisode:
    """Both rivals in room 1, row 2 (the arena's own layout), close enough to kick."""
    starts = {"A": (1, 2, a_col, +1), "B": (1, 2, b_col, b_face)}
    return VersusEpisode(arena.situation("A"), starts, seed, 3000, arena.GUARD_POSTS)


class Trial:
    def __init__(self):
        self.effects: list = []
        self.legal_kick: list[int] = []
        self.b_down = False
        self.b_sword = None
        self.a_sword = None
        self.draw_imgs: set = set()


def play_web(script: dict, ep: VersusEpisode | None = None, n: int = 40,
             mode: str = "human_vs_ai", seat: str = "A") -> Trial:
    ep = ep or episode()
    g = WebGame(mode=mode, seed=0, human_seat=seat, episode=ep)
    keys: set = set()
    out = Trial()
    other = "B" if seat == "A" else "A"
    for t in range(n):
        if t in script:
            keys = set(script[t])
        g.press({k: True for k in keys})
        if "KICK" in ep.legal_actions(seat):
            out.legal_kick.append(t)
        payload = g.tick()
        mv = ep.observe(seat)["me"]["motion"]
        out.effects.append(mv["effect"] if mv else None)
        out.b_down = out.b_down or bool(ep._duel.rivals[other].knocked_down)
        out.draw_imgs |= {d["img"] for d in payload["draw"] if "img" in d}
    out.b_sword = ep._duel.rivals[other].sword
    out.a_sword = ep._duel.rivals[seat].sword
    return out


def kicked(t: Trial) -> bool:
    return "dive_kick" in t.effects


# --- the documented way: jump, let go of the jump keys, press the attack key -------
def test_standing_flip_then_attack_key_in_second_half_is_a_dive_kick_that_knocks_down():
    t = play_web({0: FLIP, 1: set(), 7: {"f"}})
    assert kicked(t) and t.b_down
    assert "rival/dive_kick" in t.draw_imgs          # the draw list shows the kick strip


def test_kick_is_legal_only_in_the_second_half_of_a_12_frame_flip():
    # R-V10 / pop/versus.py:693-695 airborne_jump(): busy, _airborne (engine.py:263, from
    # `depart`) and effect in JUMPS. Measured: ticks 7..12 of a flip that starts on tick 1.
    t = play_web({0: FLIP, 1: set()})
    assert t.legal_kick == [7, 8, 9, 10, 11, 12]
    assert not any(e == "dive_kick" for e in t.effects)       # nothing pressed, nothing kicked


@pytest.mark.parametrize("start", [2, 7, 12])
def test_attack_key_held_from_before_the_window_still_kicks_when_it_opens(start):
    assert kicked(play_web({0: FLIP, 1: set(), start: {"f"}}))


def test_attack_key_pressed_after_the_window_closes_does_nothing():
    assert not kicked(play_web({0: FLIP, 1: set(), 13: {"f"}}))


def test_single_tick_tap_of_attack_inside_the_window_kicks():
    assert kicked(play_web({0: FLIP, 1: set(), 9: {"f"}, 10: set()}))


def test_direction_plus_attack_in_the_air_kicks():
    # holding the direction (no Up) and pressing attack: LUNGE -> KICK (web/bridge.py:303)
    assert kicked(play_web({0: FLIP, 1: {"d"}, 7: {"d", "f"}}))


def test_running_flip_kicks_once_up_is_released():
    t = play_web({0: {"d"}, 5: {"d", "w"}, 13: {"d"}, 14: {"d", "f"}}, episode(1, 7))
    assert kicked(t) and t.legal_kick[:2] == [13, 14]


@pytest.mark.parametrize("prep, jump_at, f_at", [
    ({0: {"g"}, 1: set()}, 14, 22),                         # sword drawn (G)
    ({0: {"g"}, 1: set(), 14: {"f", "w"}, 15: set()}, 40, 48),   # sword thrown: unarmed
])
def test_kick_works_with_sword_drawn_and_with_no_sword(prep, jump_at, f_at):
    script = dict(prep)
    script[jump_at] = FLIP
    script[jump_at + 1] = set()
    script[f_at] = {"f"}
    t = play_web(script, episode(2, 5), n=80)
    assert kicked(t)
    assert t.a_sword in ("drawn", "none")


def test_second_key_set_arrows_and_period_kick_too():
    t = play_web({0: {"right", "up"}, 1: set(), 7: {"."}})
    assert kicked(t) and t.b_down


def test_local_two_player_seat_b_kicks_with_its_own_keys():
    # local mode: seat B (arrows + period) is the jumper, seat A idles as the target
    assert "dive_kick" in _b_effects({0: {"right", "up"}, 1: set(), 7: {"."}}, ep_b())


def ep_b() -> VersusEpisode:
    return VersusEpisode(arena.situation("A"), {"A": (1, 2, 4, -1), "B": (1, 2, 2, +1)}, 0, 3000,
                         arena.GUARD_POSTS)


def _b_effects(script: dict, ep: VersusEpisode, n: int = 40) -> list:
    g = WebGame(mode="local_two_players", seed=0, human_seat="A", episode=ep)
    keys: set = set()
    out = []
    for t in range(n):
        if t in script:
            keys = set(script[t])
        g.press({k: True for k in keys})
        g.tick()
        mv = ep.observe("B")["me"]["motion"]
        out.append(mv["effect"] if mv else None)
    return out


# --- the online server path (no sockets): keys message -> Match -> WebGame ---------
def _online(seat_keys: dict, n: int = 40, seat: str = "A") -> list:
    from server.match import Match, TICK_S
    m = Match(episode=episode(2, 4))
    a, b = m.join(None, 0.0), m.join(None, 0.0)
    assert a["seat"] == "A" and b["seat"] == "B"
    now, effects = 0.0, []
    for t in range(n):
        if t in seat_keys:
            m.receive(seat, json.dumps({"type": "keys", "keys": sorted(seat_keys[t])}), now)
        now += TICK_S
        m.advance(now)
        mv = m.episode.observe(seat)["me"]["motion"]
        effects.append(mv["effect"] if mv else None)
    return effects


@pytest.mark.parametrize("flip_keys, attack", [({"d", "w"}, "f"), ({"right", "up"}, ".")])
def test_online_both_key_sets_kick_for_seat_a(flip_keys, attack):
    assert "dive_kick" in _online({0: flip_keys, 1: set(), 7: {attack}})


def test_online_seat_b_kicks_with_either_key_set():
    # seat B online: its own arrows/period, and seat A's WASD/F are renamed into B's set (#55)
    from server.match import Match, TICK_S

    def run(flip, attack):
        ep = VersusEpisode(arena.situation("A"), {"A": (1, 2, 4, -1), "B": (1, 2, 2, +1)}, 0, 3000,
                           arena.GUARD_POSTS)
        m = Match(episode=ep)
        m.join(None, 0.0)
        m.join(None, 0.0)
        now, eff = 0.0, []
        for t in range(40):
            keys = {0: flip, 1: set(), 7: {attack}}
            if t in keys:
                m.receive("B", json.dumps({"type": "keys", "keys": sorted(keys[t])}), now)
            now += TICK_S
            m.advance(now)
            mv = m.episode.observe("B")["me"]["motion"]
            eff.append(mv["effect"] if mv else None)
        return eff

    assert "dive_kick" in run({"right", "up"}, ".")
    assert "dive_kick" in run({"d", "w"}, "f")


# --- the desktop window: play.py's real loop, scripted key state --------------------
def drive_play(script: dict, ep_factory, on_frame=None, extra=("--scale", "1", "--placeholder")):
    """Run play.py `versus_main` (local two-player window, --screenshot fast loop, 60 frames)
    with pygame's key state replaced by `script` {frame: {pygame key names}}. Returns the
    episode the window drove."""
    pygame = pytest.importorskip("pygame")
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    import play
    import pop.versus as V
    box = {}
    held = {"keys": set()}

    class Pressed:
        def __getitem__(self, code):
            return pygame.key.name(code) in held["keys"]

    orig = (pygame.key.get_pressed, pygame.key.get_mods, pygame.display.flip, V.arena_episode)
    frame = {"n": 0}

    def flip():
        orig[2]()
        if on_frame:
            on_frame(frame["n"], pygame.display.get_surface())
        frame["n"] += 1
        if frame["n"] in script:
            held["keys"] = set(script[frame["n"]])

    def make(seed=0, *a, **k):
        box["ep"] = ep_factory()
        return box["ep"]

    held["keys"] = set(script.get(0, set()))
    pygame.key.get_pressed = lambda: Pressed()
    pygame.key.get_mods = lambda: 0
    pygame.display.flip = flip
    V.arena_episode = make
    shot = ROOT / "traces" / "pt-dk-test.png"
    shot.parent.mkdir(exist_ok=True)
    try:
        rc = play.main(["ARENA", "--versus", *extra, "--screenshot", str(shot)])
    finally:
        pygame.key.get_pressed, pygame.key.get_mods, pygame.display.flip, V.arena_episode = orig
        shot.unlink(missing_ok=True)
    assert rc == 0
    return box["ep"]


def _kick_in_log(ep) -> bool:
    return any(a == "KICK" for _, s, a in ep.log if s == "A")


def test_desktop_window_dive_kick_with_wasd_f():
    ep = drive_play({0: {"d", "w"}, 1: set(), 8: {"f"}, 11: set()}, lambda: episode(2, 4))
    assert _kick_in_log(ep)


# --- findings -----------------------------------------------------------------------
@pytest.mark.xfail(strict=True, reason="DK-1: attack with Up held is THROW, so KICK is unreachable "
                   "while the jump key is still down (web/bridge.py seat_input, play.py versus_input)")
@pytest.mark.parametrize("keys", [{"d", "w", "f"}, {"right", "up", "."}])
def test_dk1_attack_while_jump_keys_still_held_should_kick(keys):
    t = play_web({0: keys - {"f", "."}, 7: keys})
    assert kicked(t)


@pytest.mark.xfail(strict=True, reason="DK-1: same through the online keys message")
def test_dk1_online_attack_while_jump_keys_held_should_kick():
    assert "dive_kick" in _online({0: {"d", "w"}, 7: {"d", "w", "f"}})


@pytest.mark.xfail(strict=True, reason="DK-1: same through play.py's desktop loop")
def test_dk1_desktop_attack_while_jump_keys_held_should_kick():
    ep = drive_play({0: {"d", "w"}, 8: {"d", "w", "f"}}, lambda: episode(2, 4))
    assert _kick_in_log(ep)


@pytest.mark.xfail(strict=True, reason="DK-1b: armed, Up held + attack in the air queues THROW "
                   "(legal for a standing armed rival even mid-flip), not KICK")
def test_dk1b_armed_attack_with_up_held_in_the_air_should_kick_not_queue_a_throw():
    ep = episode(2, 6)
    g = WebGame(mode="human_vs_ai", seed=0, human_seat="A", episode=ep)
    script = {0: {"g"}, 1: set(), 14: FLIP, 15: set(), 22: FLIP | {"f"}, 23: set()}
    keys: set = set()
    for t in range(40):
        keys = set(script.get(t, keys))
        g.press({k: True for k in keys})
        g.tick()
    acts = [a for _, s, a in ep.log if s == "A"]
    assert "KICK" in acts and "THROW" not in acts


@pytest.mark.xfail(strict=True, reason="DK-2: a vertical hop (UP) has no airborne frames the kick "
                   "can use (motion effect 'none', not in JUMPS)")
def test_dk2_vertical_jump_should_allow_a_dive_kick():
    t = play_web({0: {"w"}, 1: set(), 5: {"f"}})
    assert kicked(t)


def test_dk3_no_controller_macro_or_baseline_can_emit_kick():
    """TR-2 (agents/rl via agents/macros.py) and every scripted baseline never emit KICK, so
    the AI cannot kick in any situation; humans can (above). Pins the fact, not a defect in
    itself: the balance question is whether it should."""
    for p in sorted((ROOT / "agents").rglob("*.py")):
        assert "KICK" not in p.read_text(), p
    from agents.macros import MACROS
    assert "KICK" not in MACROS


# --- the page's own key mapping (node, no browser) ----------------------------------
@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_page_maps_f_and_period_codes_to_the_attack_keys():
    code = ("const k=require(%s);let h={};h=k.applyKey(h,'KeyD',true);h=k.applyKey(h,'KeyW',true);"
            "h=k.applyKey(h,'KeyF',true);h=k.applyKey(h,'Period',true);"
            "process.stdout.write(JSON.stringify(k.gameKeys(h)))" % json.dumps(str(ROOT / "web" / "keys.js")))
    out = subprocess.run([shutil.which("node"), "-e", code], capture_output=True, text=True)
    assert json.loads(out.stdout) == [".", "d", "f", "w"]
