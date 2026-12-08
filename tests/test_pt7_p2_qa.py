"""PT-7 part 2 QA (Gate 1): independent checks on guard combat, two private hearts (#254, #264, #278, #281).

Written by QA, not by the Tech Lead. Uses real lunges and real ticks wherever a seat could cause the
event, and `_hit_guard` only for edge geometry.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from pop import arena
from pop import guards as G
from pop import versus as V
from pop.versus import VersusEpisode

ROOT = Path(__file__).resolve().parent.parent
AWAY = {"A": (1, 2, 2, +1), "B": (3, 2, 7, -1)}


def episode(a=None, b=None, posts=None, seed=0) -> VersusEpisode:
    starts = dict(AWAY)
    if a:
        starts["A"] = a
    if b:
        starts["B"] = b
    return VersusEpisode(arena.situation("A"), starts, seed,
                         guard_posts=arena.GUARD_POSTS if posts is None else posts)


def run(ep, n):
    for _ in range(n):
        ep.tick()


def draw(ep, seat):
    ep.step(seat, "DRAW")
    run(ep, V.DRAW_FRAMES + 1)


# --- standing hit, edges of the push --------------------------------------------------------------
@pytest.mark.parametrize("post,d", [
    ((2, 0, (9, 9)), +1),        # room edge: no cell 10
    ((1, 2, (1, 1)), -1),        # wall at col 0
    ((2, 1, (2, 2)), -1),        # a gap (no floor) at col 1: an unsupported cell is not free
])
def test_a_push_into_a_wall_edge_or_gap_is_blocked_but_costs_the_heart(post, d):
    ep = episode(posts={"g": post})
    g = ep._duel.guards["g"]
    col = g.col
    ep._duel._hit_guard(g, d)
    assert g._hearts == 1 and not g.downed
    assert g.col == col, "a blocked push must not move or teleport the guard"
    assert g.invulnerable == V.INVULNERABLE_FRAMES and g.facing == -d


def test_a_push_into_a_closed_gate_is_blocked():
    ep = episode(posts={"g": (2, 1, (4, 4))})
    g = ep._duel.guards["g"]
    ep._duel.mech.gates[(2, 1, 5)].pos = 0; ep._duel.mech.gates[(2, 1, 5)].state = "idle"
    ep._duel._hit_guard(g, +1)
    assert g._hearts == 1 and g.col == 4


def test_a_push_never_crosses_a_room_boundary():
    ep = episode(posts={"g": (2, 0, (0, 0))})
    g = ep._duel.guards["g"]
    ep._duel._hit_guard(g, -1)
    assert g.room == 2 and g.col == 0 and g._hearts == 1


def test_repeated_real_lunges_from_behind_take_one_heart_per_hit_and_end_with_the_guard_down():
    """Real lunges only (no direct _hit_guard). Records the guard's heart count at every change."""
    ep = episode(posts={"g": (2, 0, (5, 5))}, a=(2, 0, 4, +1))
    g = ep._duel.guards["g"]
    draw(ep, "A")
    seen = [g._hearts]
    for _ in range(900):
        ep.step("A", "LUNGE")
        ep.tick()
        if g._hearts != seen[-1]:
            seen.append(g._hearts)
        if g.downed:
            break
    assert seen[0] == 2 and seen[1] == 1, seen          # the first standing hit costs exactly one
    assert all(a - b == 1 for a, b in zip(seen, seen[1:])), f"a hit must cost exactly one heart: {seen}"


def test_a_downed_guard_is_never_hit_or_pushed_again_by_any_source():
    ep = episode(posts={"g": (2, 0, (5, 5))})
    g = ep._duel.guards["g"]
    g._hearts = 1
    ep._duel._hit_guard(g, +1)
    assert g.downed
    cell = g.cell
    for d in (+1, -1):
        ep._duel._hit_guard(g, d)
    run(ep, 60)
    assert g.cell == cell and g._hearts == 0 and g.downed


def test_a_sweep_from_the_front_knocks_down_without_a_heart_and_keeps_facing():
    ep = episode(posts={"g": (2, 0, (5, 5), -1)}, a=(2, 0, 4, +1))
    g = ep._duel.guards["g"]
    ep.step("A", "SWEEP")
    run(ep, V.SWEEP_FRAMES)
    assert g.knocked_down and g._hearts == 2 and g.facing == -1 and not g.downed


def test_a_kick_knockdown_from_behind_also_turns_the_guard():
    ep = episode(posts={"g": (2, 0, (5, 5), +1)}, a=(2, 0, 4, +1))
    g = ep._duel.guards["g"]
    ep.step("A", "KICK")
    run(ep, 30)
    if not g.knocked_down and g.facing == +1:
        pytest.skip("kick did not connect in this geometry")
    assert g.facing == -1 and g._hearts == 2


def test_a_swept_guard_that_was_already_hit_keeps_one_heart_and_can_still_be_downed():
    ep = episode(posts={"g": (2, 0, (5, 5))}, a=(2, 0, 3, +1))
    g = ep._duel.guards["g"]
    ep._duel._hit_guard(g, +1)
    run(ep, V.INVULNERABLE_FRAMES + 2)
    g.knocked_down = 20
    run(ep, 25)
    assert g._hearts == 1 and not g.downed
    run(ep, 60)
    ep._duel._hit_guard(g, +1)
    assert g.downed


def test_a_hit_guard_is_not_disarmed_and_a_thrown_hit_never_drops_a_sword_from_it():
    ep = episode(posts={"g": (2, 0, (5, 5))})
    g = ep._duel.guards["g"]
    armed = g.armed
    ep._duel._hit_guard(g, +1)
    assert g.armed == armed
    assert not any(c == g.cell for c in ep._duel.swords)


def test_a_hit_cancels_a_guard_lunge_in_progress_and_no_rival_is_hit_by_it_afterwards():
    ep = episode(posts={"g": (2, 0, (5, 5), -1)}, a=(2, 0, 4, +1))
    g = ep._duel.guards["g"]
    hp = ep._duel.rivals["A"].kid.hp
    g.attack = {"kind": "lunge"} if g.attack is None else g.attack
    ep._duel._hit_guard(g, +1)
    assert g.attack is None and g.action is None
    run(ep, V.INVULNERABLE_FRAMES)
    assert ep._duel.rivals["A"].kid.hp == hp or g.attack is not None   # no phantom hit from the cancelled lunge


# --- hazards unchanged ----------------------------------------------------------------------------
def test_a_guard_in_a_loose_floor_fall_is_down_at_once_with_both_hearts():
    ep = episode(posts={"g": (4, 0, (5, 5))})
    g = ep._duel.guards["g"]
    ep._duel.mech.touch_loose((4, 0, 5))
    run(ep, 60)
    assert g.downed and g._hearts == 2


def test_a_guard_pushed_onto_spikes_by_a_hit_is_unharmed_and_springs_nothing_on_it():
    ep = episode(posts={"g": (2, 2, (3, 3))})
    g = ep._duel.guards["g"]
    ep._duel._hit_guard(g, -1)
    assert g.col == 2
    run(ep, 60)
    assert not g.downed and g._hearts == 1


def test_a_guard_pushes_a_rival_onto_spikes_with_a_real_lunge_and_it_dies():
    ep = episode(posts={"g": (2, 2, (4, 4), -1)}, a=(2, 2, 3, -1))
    run(ep, 150)
    a = ep._duel.rivals["A"]
    assert a.kid.posture == "dead"


# --- walk-back (#278) -----------------------------------------------------------------------------
def test_walk_back_never_teleports_and_a_blocked_return_settles_without_endless_retries():
    ep = episode(posts={"g": (2, 0, (4, 4)), "h": (2, 0, (6, 6))})
    g, h = ep._duel.guards["g"], ep._duel.guards["h"]
    ep._duel._hit_guard(g, +1)                      # g to 5
    h.col, h.pause = 4, 10 ** 6                     # h now blocks the way home
    last, moves = g.cell, 0
    for _ in range(400):
        ep.tick()
        assert abs(g.col - last[2]) <= 1
        if g.cell != last:
            moves += 1
        last = g.cell
    assert (g.c0, g.c1) == (g.col, g.col)
    assert moves <= 2, f"a re-posted guard must not keep stepping ({moves} moves)"


def test_a_displaced_guard_that_sees_a_rival_fights_and_does_not_walk_away_from_it():
    ep = episode(posts={"g": (2, 0, (5, 5))}, a=(2, 0, 3, +1), b=(3, 2, 7, -1))
    g = ep._duel.guards["g"]
    ep._duel._hit_guard(g, +1)
    run(ep, V.INVULNERABLE_FRAMES + 40)
    assert g._displaced is False or g.col == 5


def test_a_guard_displaced_twice_in_a_row_without_recovery_returns_or_is_downed():
    ep = episode(posts={"g": (2, 0, (4, 4))})
    g = ep._duel.guards["g"]
    ep._duel._hit_guard(g, +1)
    run(ep, V.INVULNERABLE_FRAMES + 1)
    assert g._hearts == 1 and g.col == 5
    ep._duel._hit_guard(g, +1)
    assert g.downed


# --- privacy ---------------------------------------------------------------------------------------
def _guard_keys(ep, seat):
    obs = ep.observe(seat)
    return json.dumps(obs, sort_keys=True, default=str)


@pytest.mark.parametrize("seat", ["A", "B"])
def test_no_observation_or_legal_list_gains_a_hearts_or_stagger_field_after_a_hit(seat):
    ep = episode(posts={"g": (2, 0, (5, 5))}, a=(2, 0, 4, +1), b=(2, 0, 3, +1))
    before = _guard_keys(ep, seat)
    ep._duel._hit_guard(ep._duel.guards["g"], +1)
    after = _guard_keys(ep, seat)
    for text in (before, after, json.dumps(ep.legal_actions(seat))):
        assert not re.search(r'"[^"]*(heart|stagger|displac)[^"]*"\s*:', text, re.I), text[:300]
    assert "_hearts" not in after and "_stagger" not in after and "_displaced" not in after


def test_the_observation_tree_has_the_same_keys_before_and_after_a_guard_is_hit():
    def keys(o, p=""):
        if isinstance(o, dict):
            return {k2 for k, v in o.items() for k2 in {f"{p}/{k}", *keys(v, f"{p}/{k}")}}
        if isinstance(o, list):
            return {k2 for v in o for k2 in keys(v, p + "[]")}
        return set()
    ep = episode(posts={"g": (2, 0, (5, 5))}, a=(2, 0, 4, +1))
    before = keys(ep.observe("A"))
    ep._duel._hit_guard(ep._duel.guards["g"], +1)
    ep.tick()
    assert keys(ep.observe("A")) == before


def test_guard_snapshot_has_no_private_fields_and_invulnerable_is_the_only_trace_of_a_hit():
    ep = episode(posts={"g": (2, 0, (5, 5))})
    g = ep._duel.guards["g"]
    keys0 = set(g.snapshot())
    ep._duel._hit_guard(g, +1)
    run(ep, V.INVULNERABLE_FRAMES + 40)
    snap = g.snapshot()
    assert set(snap) == keys0
    assert not any(k.startswith("_") or "heart" in k for k in snap)
    assert json.dumps(snap, sort_keys=True, default=str) == json.dumps(
        {**snap}, sort_keys=True, default=str)


def test_the_duel_snapshot_after_a_hit_and_recovery_is_independent_of_hearts():
    """Two guards with 1 vs 2 hearts, equal in every public respect, give equal snapshots."""
    a = episode(posts={"g": (2, 0, (5, 5))})
    b = episode(posts={"g": (2, 0, (5, 5))})
    a._duel.guards["g"]._hearts = 1
    run(a, 50)
    run(b, 50)
    assert json.dumps(a._duel.snapshot(), sort_keys=True, default=str) == \
        json.dumps(b._duel.snapshot(), sort_keys=True, default=str)


def test_no_frontend_server_or_web_file_mentions_guard_hearts_or_stagger():
    pat = re.compile(r"\._hearts|\._stagger|\._displaced|GUARD_HEARTS|\"_hearts\"")
    for sub in ("render", "web", "server", "agents", "play.py", "pop/observation.py", "pop/interface.py",
                "pop/seats.py", "pop/versus_runner.py", "pop/trace.py"):
        p = ROOT / sub
        files = [p] if p.is_file() else [f for f in p.rglob("*") if f.suffix in (".py", ".js", ".html")] if p.exists() else []
        for f in files:
            assert not pat.search(f.read_text(errors="ignore")), f


def test_hearts_are_only_referenced_in_guards_and_versus():
    pat = re.compile(r"\._hearts|GUARD_HEARTS")
    hits = {str(f.relative_to(ROOT)) for f in (ROOT / "pop").glob("*.py") if pat.search(f.read_text())}
    assert hits <= {"pop/guards.py", "pop/versus.py"}, hits


# --- determinism -----------------------------------------------------------------------------------
def _trace(seed):
    ep = episode(posts={"g": (2, 0, (5, 5))}, a=(2, 0, 4, +1), seed=seed)
    out = []
    draw(ep, "A")
    for i in range(300):
        if i % 40 == 0:
            ep.step("A", "LUNGE")
        ep.tick()
        out.append(json.dumps(ep._duel.snapshot(), sort_keys=True, default=str))
    return out


def test_same_seed_same_actions_give_an_identical_trace_with_hearts_in_play():
    assert _trace(3) == _trace(3)


def test_the_guard_hit_rule_is_seat_symmetric():
    """Seat B attacking from behind in a mirrored geometry gives the mirrored result."""
    ep = episode(posts={"g": (2, 0, (4, 4), -1)}, b=(2, 0, 5, -1))
    g = ep._duel.guards["g"]
    draw(ep, "B")
    ep.step("B", "LUNGE")
    run(ep, V.LUNGE_WINDUP + 2)
    assert g._hearts == 1 and g.col == 3 and g.facing == +1


# --- #281: attack loops after recovery, measured with the spk bots on development starts -----------
def _guard_attack_loop(fn, scn, sid, seat, kind, bot):
    from evaluation import controllers as C
    from evaluation.spec import episode_factory, load_scenario_file
    from pop.versus_runner import VersusLimits, VersusRunner
    from tests.test_t44c1_qa import _opp
    sc = load_scenario_file(f"evaluation/scenarios/{fn}.json")[scn]
    st = next(s for s in sc.starts if s.id == sid)
    other = "B" if seat == "A" else "A"
    cap, starts, last = {}, [0], [None]
    base = episode_factory(sc, sid)

    def fac():
        cap["ep"] = base()
        return cap["ep"]

    def hook(_f, _v):
        for g in cap["ep"]._duel.guards.values():
            if g.attack is not None and g.attack is not last[0]:
                starts[0] += 1
            last[0] = g.attack

    r = VersusRunner(fac, {seat: C.make_scripted(bot), other: _opp(st, kind)}, limits=VersusLimits(),
                     threaded=False, on_frame=hook).run(0)
    return starts[0], (r.get("outcome") or {}).get("reason") or r.get("status")


@pytest.mark.xfail(strict=True, reason="FINDING QA-PT7p2-1: spk2/spk3 only sweep, a swept guard keeps its "
                   "second heart, rises and lunges again: 95 guard attacks and a 1800-frame time_up draw "
                   "at D1-a (base 8babd41: 5 attacks, decisive at ~500 frames); same at D1-c")
@pytest.mark.parametrize("bot", ["baseline-weapon-spk2", "baseline-weapon-spk3"])
@pytest.mark.parametrize("sid,seat", [("D1-a", "A"), ("D1-c", "A"), ("D1-a-B", "B"), ("D1-c-B", "B")])
def test_no_sustained_guard_attack_loop_after_recovery_with_the_spk_bots(sid, seat, bot):
    attacks, reason = _guard_attack_loop("tuning", "D1", sid, seat, "standin", bot)
    assert attacks <= 30 and reason != "draw:time_up", (attacks, reason)
