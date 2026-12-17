"""PT-7 part 2: guard combat, two hearts (R-V16, #254, #259, #264.1/.3/.5, #278).

Hearts are private (`Guard._hearts`): the tests read the underscore field, the way an
evaluator-only probe would; no seat can. Post (5,5) at room 2 row 0 puts a guard at col 5
facing right with a rival behind it at col 4.
"""

from __future__ import annotations

import json

from pop import arena
from pop import versus as V
from pop import guards as G
from pop.versus import VersusEpisode

AWAY = {"A": (1, 2, 2, +1), "B": (3, 2, 7, -1)}


def episode(a=None, b=None, posts=None, seed=0) -> VersusEpisode:
    starts = dict(AWAY)
    if a:
        starts["A"] = a
    if b:
        starts["B"] = b
    ep = VersusEpisode(arena.situation("A"), starts, seed,
                       guard_posts=arena.GUARD_POSTS if posts is None else posts)
    # GH1 (#346): the default is one heart now. These tests exercise the multi-heart
    # hit mechanism (push, turn, recovery), which stays in the engine, so give two.
    for g in ep._duel.guards.values():
        g._hearts = 2
    return ep


def run(ep, n):
    for _ in range(n):
        ep.tick()


def draw_sword(ep, seat):
    ep.step(seat, "DRAW")
    run(ep, V.DRAW_FRAMES + 1)


def lunge_from_behind(posts=None, g_name="g"):
    ep = episode(posts=posts or {"g": (2, 0, (5, 5))}, a=(2, 0, 4, +1))
    draw_sword(ep, "A")
    ep.step("A", "LUNGE")
    run(ep, V.LUNGE_WINDUP + 2)
    return ep, ep._duel.guards[g_name]


def test_default_is_one_heart():
    assert G.GUARD_HEARTS == 1                # GH1 (#346); was 2 (#264.3)
    ep = VersusEpisode(arena.situation("A"), dict(AWAY), 0, guard_posts=arena.GUARD_POSTS)
    assert all(g._hearts == 1 for g in ep._duel.guards.values())


def test_one_standing_hit_costs_a_heart_pushes_and_turns_the_guard():
    ep, g = lunge_from_behind()
    assert not g.downed and g._hearts == 1
    assert g.col == 6                         # pushed one cell away from the attacker
    assert g.facing == -1                     # turned to face the attacker (hit from behind)
    assert g.invulnerable > 0 and g.action is None and g.attack is None


def test_recovery_is_the_twelve_invulnerable_frames():
    ep, g = lunge_from_behind()
    left = g.invulnerable
    cell = g.cell
    for _ in range(left):
        assert g.action is None and g.attack is None
        ep.tick()
    assert g.invulnerable == 0 and g.cell == cell


def test_hit_from_the_front_pushes_away_from_the_attacker():
    ep = episode(posts={"g": (2, 0, (4, 6))})
    g = ep._duel.guards["g"]
    g.col = 5
    ep._duel.rivals["A"].kid.col = 6
    ep._duel._hit_guard(g, -1)
    assert (g.col, g.facing, g._hearts) == (4, +1, 1)


def test_a_second_hit_after_the_window_downs_it_for_good():
    ep, g = lunge_from_behind()
    run(ep, V.INVULNERABLE_FRAMES + 1)
    ep._duel._hit_guard(g, +1)
    assert g.downed and g.uniform
    run(ep, 300)
    assert g.downed
    assert ep.observe("A")["figures"][0]["posture"] == "downed"


def test_a_lunge_inside_the_window_does_nothing_and_is_resolved():
    ep = episode(posts={"g": (2, 0, (5, 5))}, a=(2, 0, 4, +1))
    g = ep._duel.guards["g"]
    g.invulnerable = 60
    draw_sword(ep, "A")
    ep.step("A", "LUNGE")
    run(ep, V.LUNGE_WINDUP + 6)
    assert g._hearts == 2 and g.col == 5 and not g.downed
    assert ep._duel.rivals["A"].attack is None or ep._duel.rivals["A"].attack["resolved"]


def test_a_thrown_sword_costs_one_heart_and_pushes():
    ep = episode(a=(4, 2, 7, -1))
    draw_sword(ep, "A")
    ep._duel.rivals["A"].stance = "low"
    g = ep._duel.guards["barracks"]
    col = g.col
    ep.step("A", "THROW")
    run(ep, V.THROW_RELEASE + 4)
    assert not g.downed and g._hearts == 1
    assert g.invulnerable > 0 and g.col <= col      # pushed with the flight, away from the thrower


def test_a_blocked_push_still_costs_the_heart():
    posts = {"g": (2, 0, (5, 5)), "h": (2, 0, (6, 6))}
    ep, g = lunge_from_behind(posts)
    assert g._hearts == 1 and g.col == 5 and not g.downed


def test_a_standing_rival_blocks_the_push_too():
    ep = episode(posts={"g": (2, 0, (5, 5))}, a=(2, 0, 4, +1), b=(2, 0, 6, -1))
    g = ep._duel.guards["g"]
    ep._duel._hit_guard(g, +1)
    assert g._hearts == 1 and g.col == 5


def test_a_knocked_down_guard_takes_no_heart_no_push():
    ep = episode(posts={"g": (2, 0, (5, 5))}, a=(2, 0, 4, +1))
    g = ep._duel.guards["g"]
    g.knocked_down = 40
    draw_sword(ep, "A")
    ep.step("A", "LUNGE")
    run(ep, V.LUNGE_WINDUP + 6)
    assert g._hearts == 2 and g.col == 5
    g.knocked_down = 0
    ep._duel._hit_guard(g, +1)
    assert g._hearts == 1


def test_a_sweep_still_knocks_a_standing_guard_down_even_inside_the_window():
    ep = episode(posts={"g": (2, 0, (5, 5))}, a=(2, 0, 4, +1))
    g = ep._duel.guards["g"]
    g.invulnerable = 30
    ep.step("A", "SWEEP")
    run(ep, V.SWEEP_FRAMES)
    assert g.knocked_down > 0 and g._hearts == 2


def test_a_knockdown_from_behind_also_turns_the_guard():
    ep = episode(posts={"g": (2, 0, (5, 5))}, a=(2, 0, 4, +1))
    g = ep._duel.guards["g"]
    assert g.facing == +1
    ep.step("A", "SWEEP")
    run(ep, V.SWEEP_FRAMES)
    assert g.knocked_down > 0 and g.facing == -1


def test_a_guard_is_never_disarmed():
    ep, g = lunge_from_behind()
    g.sword, g.stance = "drawn", "mid"
    run(ep, 30)
    assert g.sword == "drawn"


def test_rig_and_floor_falls_down_a_guard_at_once_with_two_hearts():
    ep = episode(posts={"g": (4, 0, (5, 5))})
    ep._duel.mech.touch_loose((4, 0, 5))
    run(ep, 30)
    g = ep._duel.guards["g"]
    assert g.downed and g._hearts == 2


def test_spikes_never_harm_a_guard():
    ep, g = lunge_from_behind()
    assert g._hearts == 1 and not g.downed
    run(ep, 5)
    assert not g.downed


def test_displaced_guard_walks_back_to_its_post():
    ep = episode(posts={"g": (2, 0, (5, 5))})
    g = ep._duel.guards["g"]
    ep._duel._hit_guard(g, +1)
    assert g.col == 6
    last = g.col
    for _ in range(80):
        ep.tick()
        assert abs(g.col - last) <= 1               # no teleport
        last = g.col
    assert g.col == 5 and (g.c0, g.c1) == (5, 5)


def test_a_stuck_guard_adopts_its_cell_as_its_post():
    ep = episode(posts={"g": (2, 0, (5, 5)), "h": (2, 0, (4, 4))})
    g, h = ep._duel.guards["g"], ep._duel.guards["h"]
    ep._duel._hit_guard(g, +1)
    h.col, h.pause = 5, 100000                      # something now stands in the way back
    run(ep, V.INVULNERABLE_FRAMES + 30)
    assert g.col == 6 and (g.c0, g.c1) == (6, 6)


def test_chase_wander_is_unchanged_without_a_hit():
    ep = episode(posts={"g": (2, 0, (5, 5))})
    g = ep._duel.guards["g"]
    g.col = 7                                       # outside the post, never hit
    run(ep, 20)
    assert g.col >= 7 and (g.c0, g.c1) == (5, 5)


def test_a_guard_hit_pushes_a_rival_onto_spikes_and_kills_it():
    # Spikes at (2, 2, 2); the guard at col 4 faces left at the rival on col 3 (#264.1).
    ep = episode(posts={"g": (2, 2, (4, 4), -1)}, a=(2, 2, 3, -1))
    run(ep, 120)
    a = ep._duel.rivals["A"]
    assert a.kid.posture == "dead" and a.kid.cell[2] == 2


def test_a_guard_pushed_onto_spikes_is_unharmed():
    ep = episode(posts={"g": (2, 2, (3, 3))})
    g = ep._duel.guards["g"]
    ep._duel._hit_guard(g, -1)
    assert g.col == 2 and g._hearts == 1
    run(ep, 20)
    assert not g.downed


def test_hearts_never_appear_in_a_snapshot_a_trace_or_an_observation():
    ep, g = lunge_from_behind()
    assert not any("heart" in k for k in g.snapshot())
    for seat in "AB":                      # the rules text says "hearts"; the figures must not
        assert "heart" not in json.dumps(ep.observe(seat)["figures"])
        assert "_hearts" not in json.dumps(ep.observe(seat))
    assert "_hearts" not in json.dumps(g.snapshot())


def test_observation_is_identical_for_one_and_two_hearts():
    ep1 = episode(posts={"g": (2, 0, (5, 5))}, a=(2, 0, 4, +1))
    ep2 = episode(posts={"g": (2, 0, (5, 5))}, a=(2, 0, 4, +1))
    ep1._duel.guards["g"]._hearts = 1
    run(ep1, 5)
    run(ep2, 5)
    assert json.dumps(ep1.observe("A"), sort_keys=True) == json.dumps(ep2.observe("A"), sort_keys=True)
    assert json.dumps(ep1.observe("B"), sort_keys=True) == json.dumps(ep2.observe("B"), sort_keys=True)


def test_same_seed_same_actions_same_trace():
    def trace():
        ep, g = lunge_from_behind()
        run(ep, 120)
        return json.dumps([g.snapshot(), ep.observe("A")], sort_keys=True, default=str)
    assert trace() == trace()


# --- Saad #281: recovery loops, repeated displacement, hazards, leaks, TR-2 pin ----------------
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
BASE = "8babd41fc93a017b3ac550cd5e0300f92d188eb9"


def test_recovery_creates_no_attack_loop():
    """A rival that lunges at every chance: the guard never acts while recovering, never starts two
    attacks inside its cooldown, and the exchange ends with the guard down, not a loop."""
    ep = episode(posts={"g": (2, 0, (5, 5))}, a=(2, 0, 4, +1))
    g = ep._duel.guards["g"]
    draw_sword(ep, "A")
    starts, last = [], None
    for _ in range(600):
        ep.step("A", "LUNGE")
        ep.tick()
        if g._stagger:
            assert g.attack is None and g.action is None
        if g.attack is not None and g.attack is not last:
            starts.append(ep._duel.frames)
        last = g.attack
        if g.downed:
            break
    assert all(b - a >= 16 for a, b in zip(starts, starts[1:]))        # LUNGE_COOLDOWN
    assert g._hearts <= 1                                               # it took at least one heart


def test_repeated_displacement_ends_in_a_down_not_a_drift():
    ep = episode(posts={"g": (2, 0, (4, 7))})
    g = ep._duel.guards["g"]
    ep._duel._hit_guard(g, +1)
    assert g._hearts == 1
    ep._duel._hit_guard(g, +1)                       # inside the window: nothing
    assert g._hearts == 1
    run(ep, V.INVULNERABLE_FRAMES + 60)
    ep._duel._hit_guard(g, -1)
    assert g.downed and g._hearts == 0
    col = g.col
    ep._duel._hit_guard(g, -1)                       # a downed guard is never pushed again
    run(ep, 30)
    assert g.col == col and g._hearts == 0


def test_a_hit_guard_still_falls_at_once_to_a_trap_or_floor():
    ep = episode(posts={"g": (4, 0, (5, 5))}, b=(4, 0, 6, -1))
    g = ep._duel.guards["g"]
    ep._duel._hit_guard(g, +1)                       # hurt, staggering; the push is blocked by B
    assert g.col == 5 and g._hearts == 1
    ep._duel.mech.touch_loose((4, 0, 5))
    run(ep, 40)
    assert g.downed


def test_a_guard_knocked_down_by_a_sweep_is_not_downed_and_rises():
    ep = episode(posts={"g": (2, 0, (5, 5))}, a=(2, 0, 4, +1))
    g = ep._duel.guards["g"]
    ep.step("A", "SWEEP")
    run(ep, V.SWEEP_FRAMES)
    assert g.knocked_down > 0 and not g.downed and g._hearts == 2
    run(ep, 20)
    assert g.knocked_down == 0 and not g.downed


def test_hearts_do_not_reach_the_observation_legal_actions_or_duel_snapshot():
    ep1 = episode(posts={"g": (2, 0, (5, 5))}, a=(2, 0, 4, +1))
    ep2 = episode(posts={"g": (2, 0, (5, 5))}, a=(2, 0, 4, +1))
    ep1._duel.guards["g"]._hearts = 1
    assert json.dumps(ep1.observe("A"), sort_keys=True) == json.dumps(ep2.observe("A"), sort_keys=True)
    assert ep1.legal_actions("A") == ep2.legal_actions("A")
    snap1 = json.dumps(ep1._duel.snapshot(), sort_keys=True, default=str)
    snap2 = json.dumps(ep2._duel.snapshot(), sort_keys=True, default=str)
    assert snap1 == snap2 and "_hearts" not in snap1


def test_the_llm_prompt_cannot_differ_with_hearts():
    from agents.model_player import ModelPlayer
    ep1 = episode(posts={"g": (2, 0, (5, 5))}, a=(2, 0, 4, +1))
    ep2 = episode(posts={"g": (2, 0, (5, 5))}, a=(2, 0, 4, +1))
    ep1._duel.guards["g"]._hearts = 1
    p = ModelPlayer(object())                       # the provider is never called
    a = p.build_user_prompt(ep1.observe("A"), ep1.legal_actions("A"))
    b = p.build_user_prompt(ep2.observe("A"), ep2.legal_actions("A"))
    assert a == b


def test_no_front_end_or_agent_reads_guard_hearts():
    for sub in ("render", "web", "agents", "server", "evaluation", "play.py"):
        path = ROOT / sub
        if path.is_file():
            files = [path]
        elif path.exists():
            files = [f for f in path.rglob("*") if f.suffix in (".py", ".js")]
        else:
            files = []
        for f in files:
            assert "._hearts" not in f.read_text(errors="ignore"), f


def test_tr2_locked_pipeline_is_byte_identical_to_the_base():
    probe = subprocess.run(["git", "cat-file", "-e", f"{BASE}^{{commit}}"], cwd=ROOT, capture_output=True)
    if probe.returncode != 0:
        pytest.skip("base commit not in this clone")
    out = subprocess.run(["git", "diff", "--name-only", BASE, "HEAD", "--", "agents/rl", "tools/rl",
                          "agents/baseline.py", "agents/macros.py", "agents/versus_baseline.py",
                          "agents/disguise_baseline.py", "pop/observation.py", "pop/interface.py",
                          "pop/seats.py", "pop/versus_runner.py"],
                         cwd=ROOT, capture_output=True, text=True)
    # #292.1 (Saad, 2026-12-09): the one new TR-3 file under agents/rl is allowed by exact path. #286, #264.6 and
    # TR3-WIRE (#287, #291): exactly the approved TR-3 trainer wiring files under tools/rl, by exact path, and nothing
    # else; their content is pinned in tests/test_lurk_spk1_bot.py::test_trainer_files_equal_the_approved_tr3_wiring.
    # Every other TR-2 file and the observation/interface files stay byte-identical to BASE.
    assert sorted(out.stdout.split()) == ["agents/rl/tr3.py", "tools/rl/diagnostics.py", "tools/rl/env.py",
                                          "tools/rl/ppo.py", "tools/rl/snapshot_gate.py", "tools/rl/train.py",
                                          "tools/rl/train_tr3.py"]
