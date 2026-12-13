"""RC4-THROW-eval (Gate 2), independent boundary probes. Evaluation only: no engine change, dev geometry,
no network, no held-out data.

Questions: do the display-only keys (epilogue, impacts, died_at, death_age, epilogue_done) ever reach a
seat's AI observation, its legal list, the encoder's input vector or the online seat_view while the
duel is live, in whole games between the real controllers (TR-2 and the scripted bots), and does the
post-terminal epilogue change anything a seat is given?
"""

from __future__ import annotations

import copy
import hashlib
import json

import pytest

from agents import modes
from agents.rl.encoder import Encoder
from pop import arena
from pop import versus as V
from pop.display_view import display_observation
from pop.versus import VersusEpisode

SECRET = {"death_age", "epilogue", "impacts", "died_at", "epilogue_done"}


def keys_of(x, acc=None):
    acc = set() if acc is None else acc
    if isinstance(x, dict):
        for k, v in x.items():
            acc.add(k)
            keys_of(v, acc)
    elif isinstance(x, (list, tuple)):
        for v in x:
            keys_of(v, acc)
    return acc


def armed_episode(a, b, hp_b):
    ep = VersusEpisode(arena.situation("A"), dict(arena.STARTS, A=a, B=b), 0)
    for s in "AB":
        ep.step(s, "DRAW")
    for _ in range(V.DRAW_FRAMES + 1):
        ep.tick()
    ep._duel.rivals["B"].kid.hp = hp_b
    return ep


def play_game(a_ctl, b_ctl, a=(1, 2, 1, +1), b=(1, 2, 6, -1), hp_b=1, max_frames=1500):
    """Whole game, a decision every 6 frames, as the runner does. Returns the episode and, per decision,
    each seat's (observation, legal) copies and the encoder features TR-2 would see."""
    ep = armed_episode(a, b, hp_b)
    ctl = {"A": a_ctl, "B": b_ctl}
    for s, c in ctl.items():
        if hasattr(c, "reset"):
            c.reset(7)
    seen = []
    while ep.outcome()["status"] == "ongoing" and ep.outcome()["frames"] < max_frames:
        if ep.outcome()["frames"] % 6 == 0:
            for s in "AB":
                obs, legal = copy.deepcopy(ep.observe(s)), tuple(ep.legal_actions(s))
                seen.append((s, obs, legal))
                if legal:
                    act = ctl[s].decide(obs, legal)
                    if act:
                        ep.step(s, act)
        ep.tick()
    return ep, seen


@pytest.mark.parametrize("thrower", ["baseline-weapon-spk2", "baseline-weapon-spk4"])
@pytest.mark.parametrize("target", ["ai", "baseline"])
def test_whole_games_no_display_key_in_any_observation_or_legal_list(thrower, target):
    ep, seen = play_game(modes.make_controller(thrower), modes.make_controller(target))
    assert seen
    for seat, obs, legal in seen:
        assert not (keys_of(obs) & SECRET), (seat, keys_of(obs) & SECRET)
        assert not (keys_of(list(legal)) & SECRET)
        assert set(obs) <= V.OBSERVATION_KEYS, set(obs) - V.OBSERVATION_KEYS


def test_a_throw_really_happens_in_the_probe_games():
    """The probe above is only meaningful if throws occur; weapon bots throw at dist 3 to 6 on a mover."""
    ep, _ = play_game(modes.make_controller("baseline-weapon-spk2"), modes.make_controller("baseline"))
    thrown = [r for r in ep.log if r[1] == "A" and r[2] == "THROW"]
    assert thrown, "no throw in the probe game: choose another geometry"


def test_encoder_features_identical_with_and_without_display_state():
    """The encoder (TR-2's only input) is a function of observe(); blank the display-only fields on a
    twin and the feature vector must be byte-identical, tick for tick, through a whole game."""
    a = armed_episode((1, 2, 1, +1), (1, 2, 6, -1), 1)
    b = armed_episode((1, 2, 1, +1), (1, 2, 6, -1), 1)
    ea, eb = Encoder(), Encoder()
    ca = modes.make_controller("baseline-weapon-spk2")
    cb = modes.make_controller("baseline-weapon-spk2")
    for c in (ca, cb):
        c.reset(7)
    for _ in range(400):
        if a.outcome()["status"] != "ongoing":
            break
        if a.outcome()["frames"] % 6 == 0:
            fa, fb = ea.update(a.observe("B")), eb.update(b.observe("B"))
            assert fa == fb
            for ep, c in ((a, ca), (b, cb)):
                legal = tuple(ep.legal_actions("A"))
                if legal:
                    act = c.decide(ep.observe("A"), legal)
                    if act:
                        ep.step("A", act)
        # twin b has its display-only state poisoned every tick; a is left alone
        d = b._duel
        d.impacts, d.died_at, d.epilogue = [{"cell": (9, 9, 9), "frame": 0}] * 5, {"A": 1, "B": 1}, 99
        a.tick()
        b.tick()
        d.impacts, d.died_at, d.epilogue = [], {}, 0 if d.terminal is None else d.epilogue
        assert a.outcome() == b.outcome()


def test_epilogue_leaves_every_seat_visible_thing_unchanged_after_the_end():
    ep, _ = play_game(modes.make_controller("baseline-weapon-spk2"), modes.make_controller("baseline"))
    assert ep.outcome()["status"] == "terminal"
    before = {s: (json.dumps(ep.observe(s), sort_keys=True, default=str), tuple(ep.legal_actions(s)))
              for s in "AB"}
    out0, snap0 = ep.outcome(), json.dumps(ep._duel.snapshot(), sort_keys=True, default=str)
    for _ in range(V.Duel.EPILOGUE_TICKS + 5):
        ep.epilogue_tick()
    after = {s: (json.dumps(ep.observe(s), sort_keys=True, default=str), tuple(ep.legal_actions(s)))
             for s in "AB"}
    assert before == after
    assert ep.outcome() == out0
    assert json.dumps(ep._duel.snapshot(), sort_keys=True, default=str) == snap0
    assert ep.epilogue_done


def test_epilogue_exposes_only_death_age_on_the_figures_and_nothing_hidden():
    """The display record after the end differs from the one just before it only by death_age,
    the motion frames and the impact swords. No identity, trap ownership, hearts or room data is added."""
    ep, _ = play_game(modes.make_controller("baseline-weapon-spk2"), modes.make_controller("baseline"))
    d = ep._duel
    base = {s: display_observation(d, s) for s in "AB"}
    for _ in range(V.Duel.EPILOGUE_TICKS):
        ep.epilogue_tick()
    for s in "AB":
        late = display_observation(d, s)
        added = keys_of(late) - keys_of(base[s])
        assert added <= {"death_age"}, added
        assert not (keys_of(late) & (SECRET - {"death_age"}))
        # nothing about the other seat beyond the figure fields it already had
        assert set(late) == set(base[s])


def test_wire_state_messages_have_no_display_key_until_terminal_and_only_death_age_after():
    from server.match import Match, TICK_S
    m = Match()
    m.join(None, 0.0)
    m.join(None, 0.0)
    ep, d = m.episode, m.episode._duel
    for s in "AB":
        ep.step(s, "DRAW")
    for _ in range(V.DRAW_FRAMES + 1):
        ep.tick()
    for seat, col in (("A", 1), ("B", 3)):
        k = d.rivals[seat].kid
        k.room, k.row, k.col = 2, 0, col
    d.rivals["A"].kid.facing, d.rivals["B"].kid.facing = +1, -1
    d.rivals["B"].kid.hp = 1
    d.rivals["B"].stance = "low"
    now, live, post = 0.0, [], []
    for _ in range(4):                                     # live play: the duel is not decided
        now += TICK_S
        m.advance(now)
        for s in "AB":
            live += m.drain(s)
    ep.step("A", "THROW")                                  # queued on the episode (a held-key release would drop it)
    while ep.outcome()["status"] != "terminal":
        ep.tick()
    assert d.rivals["B"].kid.hp == 0
    for _ in range(V.Duel.EPILOGUE_TICKS + 2):
        now += TICK_S
        m.advance(now)
        for s in "AB":
            for x in m.drain(s):
                (post if d.epilogue > 0 else live).append(x)
    assert live and post
    for x in live:
        assert not (keys_of(x) & SECRET), keys_of(x) & SECRET
    for x in post:
        assert not (keys_of(x) & (SECRET - {"death_age"})), keys_of(x) & SECRET
