"""BL3 (Saad, 2026-12-15): three selectable scripted rivals under the Baseline button.

Hunter, Skirmisher and Disarmer (agents/baseline_trio.py). Offline and deterministic: no network,
no keys, no weights. The scripted comparison uses the tuning scenarios only; the held-out set is
never loaded here.
"""

from __future__ import annotations

import ast
import json
import re
from pathlib import Path

import pytest

from agents import modes
from agents.modes import make_controller as _agents_controller
from server import baseline_trio
from server.baseline_trio import CHOICES as BASELINE_CHOICES
from pop import arena
from pop.seats import WaitController
from pop.versus import VersusEpisode
from pop.versus_runner import VersusLimits, VersusRunner

ROOT = Path(__file__).resolve().parent.parent
NAMES = ("baseline-hunter", "baseline-skirmisher", "baseline-disarmer")


def make_controller(name):
    """The new styles come from server/baseline_trio.py, every other id from agents/modes.py."""
    return baseline_trio.make_controller(name) if name in NAMES else _agents_controller(name)


def _runner(factory, ctrls, frames):
    return VersusRunner(factory, ctrls, limits=VersusLimits(max_frames=frames), copy_mode="json",
                        threaded=False, clock=lambda: 0.0)


def arena_duel(ctrl_a, ctrl_b, seed, frames=600, place=None):
    place = place or arena.STARTS
    return _runner(lambda: VersusEpisode(arena.situation("A"), place, 0, 3600, arena.GUARD_POSTS),
                   {"A": ctrl_a, "B": ctrl_b}, frames).run(seed)


# --- registration and the fixed allow-list ------------------------------------------------------
def test_the_three_ids_are_the_allow_list_and_are_not_menu_modes():
    assert BASELINE_CHOICES == NAMES
    assert modes.MODE_IDS == ("ai", "baseline", "human")             # the menu keeps its three modes
    assert [m["id"] for m in modes.manifest_modes()] == ["ai", "baseline", "human"]
    for n in NAMES:
        assert n not in modes.RIVAL_IDS                                # agents/ is untouched (TR-3 pin)
        assert baseline_trio.LABELS[n].endswith("(scripted)")


def test_agents_tree_is_untouched():
    """tests/test_TR3_FINAL.py pins a hash of every agents/*.py file: this task adds none there."""
    import subprocess
    out = subprocess.run(["git", "diff", "--name-only", "ddb6320", "--", "agents", "pop"],
                         cwd=ROOT, capture_output=True, text=True).stdout.split()
    out = [n for n in out if n != "pop/versus.py"]          # SWEEP-FACE (#347, #350)
    assert out == [], out


@pytest.mark.parametrize("name", NAMES)
def test_factory_builds_a_fresh_labelled_scripted_controller(name):
    a, b = make_controller(name), make_controller(name)
    assert a is not b and a.kind == "scripted" and a.name == name


def test_the_server_offers_exactly_these_ids_and_refuses_others():
    from server.modes import BASELINE_CHOICES as SERVER_CHOICES, ROOM_MODE_IDS, make_match
    assert SERVER_CHOICES == NAMES
    for n in NAMES:
        assert n in ROOM_MODE_IDS
        assert make_match(n).rival == n
    for bad in ("baseline-kick-v1", "baseline-weapon", "baseline-4-spk1", "baseline-x", "BASELINE-HUNTER", ""):
        assert bad not in ROOM_MODE_IDS


def test_the_server_refuses_an_unlisted_mode_in_create():
    from server.app import OnlineServer
    from server.modes import make_match
    srv = OnlineServer(make_match("baseline"), match_factory=lambda code, mode=None: make_match(mode or "baseline"))
    room, res = srv._create(0.0, "baseline-kick-v1")
    assert room is None and res["code"] == "bad_mode"
    room, res = srv._create(0.0, "baseline-skirmisher")
    assert res["ok"] and room.match.rival == "baseline-skirmisher"


def test_the_page_list_matches_the_python_list():
    text = (ROOT / "web" / "keys.js").read_text()
    block = text[text.index("const BASELINE_CHOICES"):text.index("function opensBaselineChoice")]
    assert tuple(re.findall(r'id: "([^"]+)"', block)) == NAMES


def test_the_match_labels_the_rival_with_its_honest_name_and_uses_the_chosen_style():
    from server.modes import make_match
    for n in NAMES:
        m = make_match(n, seed=0)
        g = m._new_game()
        assert g.rival_label == baseline_trio.LABELS[n]
        assert g.rival.inner.controller.name == n
        m.close()


# --- the default baseline and the pins are untouched ------------------------------------------
def test_the_default_baseline_is_still_baseline_4():
    from agents.macros import MacroExecutor
    from agents.versus_baseline import VersusBaseline
    c = make_controller("baseline")
    assert type(c.policy) is VersusBaseline and type(c.executor) is MacroExecutor


def test_no_other_file_imports_the_new_one_and_it_stays_clean():
    for path in list((ROOT / "agents").rglob("*.py")) + list((ROOT / "pop").glob("*.py")):
        assert "baseline_trio" not in path.read_text(), path
    src = (ROOT / "server" / "baseline_trio.py").read_text()
    assert "KICK" not in src                                          # only two files may name it (#292.1)
    tree = ast.parse(src)
    mods = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            mods += [a.name for a in n.names]
        elif isinstance(n, ast.ImportFrom):
            mods.append(n.module or "")
    banned = [m for m in mods if m.startswith(("pop.versus", "pop.engine", "pop.game", "pop.observation",
                                               "pop.interface", "render", "pygame", "time", "random"))]
    assert not banned, banned


# --- deterministic ---------------------------------------------------------------------------
@pytest.mark.parametrize("name", NAMES)
def test_same_seed_same_trace(name):
    def once():
        res = arena_duel(make_controller(name), make_controller("baseline"), 3, frames=420)
        return [(r["frame"], r["input"]) for r in res["traces"]["A"]], res["frames"]
    assert once() == once()


# --- the opening against the guard (orchestrator note, SPK-DEATH) --------------------------------
# `baseline-4-spk1` as seat B dies at frame 87 in the Pit Hall (guard beside it, spikes behind). These
# three must live through the opening against an idle rival on several seeds, in either seat.
@pytest.mark.parametrize("name", NAMES)
@pytest.mark.parametrize("seat", ("A", "B"))
@pytest.mark.parametrize("seed", (0, 1, 2, 3))
def test_survives_the_opening_against_the_guard(name, seat, seed):
    other = "B" if seat == "A" else "A"
    res = arena_duel(make_controller(name) if seat == "A" else WaitController(),
                     make_controller(name) if seat == "B" else WaitController(), seed, frames=600)
    assert res["winner_seat"] != other, (name, seat, seed, res["frames"])
    assert res["frames"] > 150 or res["winner_seat"] == seat


# --- the styles ---------------------------------------------------------------------------------
def inputs(res, seat):
    return [r["input"] for r in res["traces"][seat]]


@pytest.mark.parametrize("seat", ("A", "B"))
def test_hunter_finds_and_beats_an_idle_rival_across_rooms(seat):
    other = "B" if seat == "A" else "A"
    ctrls = {seat: make_controller("baseline-hunter"), other: WaitController()}
    res = _runner(lambda: VersusEpisode(arena.situation("A"), arena.STARTS, 0, 3600, arena.GUARD_POSTS),
                  ctrls, 1500).run(1)
    assert res["winner_seat"] == seat


def test_skirmisher_throws_at_an_armed_rival_from_range_and_keeps_its_throw_legal():
    place = {"A": (2, 0, 1, +1), "B": (2, 0, 5, -1)}               # four cells apart in the Gatehouse
    res = arena_duel(make_controller("baseline-skirmisher"), make_controller("baseline"), 1, 240, place)
    ins = inputs(res, "A")
    assert "THROW" in ins
    sources = {r["source"] for r in res["traces"]["A"]}
    assert "fallback" not in sources


def test_skirmisher_does_not_throw_at_an_unarmed_rival():
    place = {"A": (2, 0, 1, +1), "B": (2, 0, 5, -1)}
    res = arena_duel(make_controller("baseline-skirmisher"), WaitController(), 1, 120, place)
    assert "THROW" not in inputs(res, "A")


def test_disarmer_sweeps_an_armed_rival_and_never_throws():
    place = {"A": (2, 0, 1, +1), "B": (2, 0, 4, -1)}
    res = arena_duel(make_controller("baseline-disarmer"), make_controller("baseline"), 1, 400, place)
    ins = inputs(res, "A")
    assert "SWEEP" in ins and "THROW" not in ins


# --- seat-swapped scripted comparison, tuning scenarios only -------------------------------------
def _tuning():
    from evaluation import manifest
    tun = manifest.load_tuning()
    assert all(sc.split == "tuning" for sc in tun.values())
    return tun


def _score(name: str, opponent: str, seeds=(1, 2)) -> tuple[int, int, int]:
    from evaluation import spec
    win = loss = draw = 0
    for sc in _tuning().values():
        for st in sc.starts:
            for seed in seeds:
                for seat in "AB":
                    ctrls = ({"A": make_controller(name), "B": make_controller(opponent)} if seat == "A"
                             else {"A": make_controller(opponent), "B": make_controller(name)})
                    res = _runner(spec.episode_factory(sc, st.id), ctrls, 1800).run(seed)
                    w = res["winner_seat"]
                    if w is None:
                        draw += 1
                    elif w == seat:
                        win += 1
                    else:
                        loss += 1
    return win, loss, draw


@pytest.mark.parametrize("name", NAMES)
def test_each_style_is_at_least_competitive_with_the_current_baseline(name):
    win, loss, draw = _score(name, "baseline")
    total = win + loss + draw
    assert total > 0
    assert win + 0.5 * draw >= 0.5 * total, (name, win, loss, draw)


# --- BL3-EVAL-1 / BL3-QA-4: the Skirmisher is capable, and its flee branch is live ---------------------
def _arena_wins(name: str, opponent: str, seeds) -> tuple[int, int]:
    """Wins and duels for `name` in both seats on the arena starts (not the tuning scenarios)."""
    win = total = 0
    for seed in seeds:
        for seat in "AB":
            ctrls = ({"A": make_controller(name), "B": make_controller(opponent)} if seat == "A"
                     else {"A": make_controller(opponent), "B": make_controller(name)})
            res = arena_duel(ctrls["A"], ctrls["B"], seed, frames=1800)
            total += 1
            win += res["winner_seat"] == seat
    return win, total


# The fix was tuned on arena seeds 20 to 39; these seeds (40 to 59) were not used for it.
@pytest.mark.parametrize("opponent", ("baseline", "baseline-weapon-spk4"))
def test_skirmisher_wins_at_least_half_the_arena_duels_in_both_seats(opponent):
    win, total = _arena_wins("baseline-skirmisher", opponent, range(40, 60))
    assert total == 40 and win >= total // 2, (opponent, win, total)


def test_skirmisher_flee_branch_is_live_and_no_dead_branch_remains():
    src = (ROOT / "server" / "baseline_trio.py").read_text()
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, (ast.If, ast.IfExp)):
            tests = node.test.values if isinstance(node.test, ast.BoolOp) else [node.test]
            assert not any(isinstance(t, ast.Constant) for t in tests), ast.get_source_segment(src, node.test)
    seen = set()
    for seed in range(20, 30):
        ctrl = make_controller("baseline-skirmisher")
        pol = ctrl.policy
        orig = pol.choose

        def spy(obs, legal, status, orig=orig):
            out = orig(obs, legal, status)
            seen.add(out if isinstance(out, str) else out[0])
            return out
        pol.choose = spy
        arena_duel(ctrl, make_controller("baseline"), seed, frames=900)
    assert "FLEE" in seen, seen
