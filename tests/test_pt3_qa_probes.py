"""PT-3 QA probes (independent): wire leak, seat swap, determinism."""
import json

from pop.versus import arena_episode
from web import bridge


def make(mode, seed, ep=None, seat="A"):
    return bridge.WebGame(mode=mode, seed=seed, human_seat=seat, art=bridge.load_art(),
                          rival=bridge.IdleRival() if mode == "human_vs_ai" else None, episode=ep)


def test_disguise_flip_changes_nothing_on_the_other_seats_wire():
    outs = []
    for flag in (False, True):
        ep = arena_episode(7)
        ep._duel.rivals["B"].disguised = flag
        outs.append(json.dumps(make("human_vs_ai", 7, ep).tick(), sort_keys=True))
    assert outs[0] == outs[1]


def test_only_two_int_hud_keys_added_and_not_in_seat_view():
    g = make("human_vs_ai", 4)
    p = g.tick()
    extra = {k for k in p["hud"] if "opponent" in k}
    assert extra == {"opponent_hp", "opponent_max_hp"}
    assert all(type(p["hud"][k]) is int for k in extra)
    assert "opponent" not in json.dumps(p["seat_view"])


def test_seat_swap_each_seat_sees_the_other():
    for seat, own, opp in (("A", 1, 3), ("B", 3, 1)):
        ep = arena_episode(2)
        ep._duel.rivals["A"].kid.hp = 1
        h = make("human_vs_ai", 2, ep, seat).tick()["hud"]
        assert (h["hp"], h["opponent_hp"]) == (own, opp)


def test_determinism_same_seed_same_wire():
    a = [json.dumps(make("human_vs_ai", 9).tick(), sort_keys=True) for _ in range(2)]
    assert a[0] == a[1]
