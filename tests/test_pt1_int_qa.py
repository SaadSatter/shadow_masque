"""PT-1-INT QA: PT-1 (sight bands), PT-2 and PT-3 (hearts) in the merged tree.

Combined-payload probes: both features present together on the web payload and the
online server wire, and nothing hidden in either (out-of-sight rival, disguise, seed).
"""
import json
from pathlib import Path

from pop.versus import arena_episode
from server.match import TICK_S, Match
from web import bridge

ROOT = Path(__file__).resolve().parents[1]


def make(ep=None, seat="A", seed=3):
    return bridge.WebGame(mode="human_vs_ai", seed=seed, human_seat=seat, art=bridge.load_art(),
                          rival=bridge.IdleRival(), episode=ep)


def _band_count(draws):
    n = 0
    for d in draws:
        for v in d.values() if isinstance(d, dict) else d:
            if isinstance(v, str) and v.startswith("#") and len(v) == 9:
                n += 1
                break
    return n


def _wire_without_own_flag(p):
    """Serialise, dropping only the seat's own `me.disguised` (its own state, allowed)."""
    p = json.loads(json.dumps(p))
    p["seat_view"]["me"].pop("disguised", None)
    p["hud"].pop("disguised", None)
    return json.dumps(p)


def test_play_py_keeps_both_features_and_the_import_union():
    src = (ROOT / "play.py").read_text()
    for needle in ("from render import draw_list", "from render.anim import COL_W",
                   "UNSEEN_ALPHA, FollowCamera, unseen_columns", "sight_edges(obs)",
                   "episode_hearts(", "draw_opponent_hearts(", "for k in unseen_columns(obs)"):
        assert needle in src, needle


def test_web_payload_has_bands_and_hearts_together():
    p = make().tick()
    assert p["hud"]["opponent_hp"] == 3 and p["hud"]["opponent_max_hp"] == 3
    assert _band_count(p["draw"]) >= 1, "no 8-digit-colour unseen band in draw list"


def test_out_of_sight_rival_position_and_disguise_change_nothing_on_the_wire():
    wires = []
    for col, dis in ((7, False), (9, False), (7, True), (5, True)):
        ep = arena_episode(3)
        b = ep._duel.rivals["B"]
        assert b.kid.room != ep._duel.rivals["A"].kid.room
        b.kid.col = col
        b.disguised = dis
        wires.append(json.dumps(make(ep).tick(), sort_keys=True))
    assert len(set(wires)) == 1


def test_wire_does_not_carry_seed_identity_or_owner():
    for seat in ("A", "B"):
        s = _wire_without_own_flag(make(seat=seat, seed=123457).tick())
        assert "123457" not in s
        for bad in ("disguised", "owner", "identity", "rng", "seed"):
            assert bad not in s, bad


def test_server_wire_both_seats_same_features_no_hidden_keys():
    m = Match(seed=11)
    m.join(None, 0.0)
    m.join(None, 0.0)
    m.episode._duel.rivals["A"].kid.hp = 2
    now = 0.0
    for _ in range(3):
        now += TICK_S
        m.advance(now)
    for seat, opp in (("A", 3), ("B", 2)):
        st = [x for x in m.drain(seat) if x["type"] == "state"][-1]
        assert set(st) <= {"type", "seat", "rival", "seat_view", "draw", "hud", "outcome"}
        assert st["hud"]["opponent_hp"] == opp
        s = _wire_without_own_flag(st)
        assert "seed" not in s and "disguised" not in s and "owner" not in s
        assert _band_count(st["draw"]) >= 1
