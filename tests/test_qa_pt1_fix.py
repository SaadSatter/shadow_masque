"""QA for PT-1-fix (#228 O1, O4), independent of the Tech Lead's seeds and cells.
Render-only: exit extrapolation, sight-edge clip, unseen-column band, web opacity parsing."""
from __future__ import annotations

import copy
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

from pop.versus import arena_episode
from render import draw_list, versus_view
from render.anim import COL_W

ROOT = Path(__file__).resolve().parent.parent
NODE = shutil.which("node")


def _run(seed, observer, o_cell, o_face, m_cell, m_face, key, frames=14, disguise=False):
    mover = "B" if observer == "A" else "A"
    ep = arena_episode(seed)
    duel = ep._duel
    for who, cell, face in ((observer, o_cell, o_face), (mover, m_cell, m_face)):
        k = duel.rivals[who].kid
        k.room, k.row, k.col = cell
        k.facing = face
    duel.rivals[mover].disguised = disguise
    out = []
    for _ in range(frames):
        if key in ep.legal_actions(mover):
            ep.step(mover, key)
        else:
            ep.release(mover)
        ep.tick()
        out.append(ep.observe(observer))
    return out


def _flip_poses(observations):
    res = []
    for o in observations:
        for f in o["figures"]:
            m = f["motion"]
            if m and m["effect"] == "flipped" and m["to"] is None:
                res.append((versus_view.pose(f, o["room"], {}, "q", versus_view.sight_edges(o)), f, o))
    return res


@pytest.mark.parametrize("seed", [5, 17, 41])
@pytest.mark.parametrize("observer", ["A", "B"])
def test_exit_right_both_seats_monotone_and_clipped(seed, observer):
    res = _flip_poses(_run(seed, observer, (2, 0, 1), 1, (2, 0, 2), 1, "RUN_JUMP_RIGHT"))
    assert res, "an exit flight must be observed"
    xs = [p.x for p, _f, _o in res if p is not None]
    assert xs and xs == sorted(xs)
    edge = (versus_view.sight_edges(res[0][2])[1] + 1) * COL_W
    assert all(x < edge for x in xs)
    cut = [p is None for p, _f, _o in res]
    assert cut == sorted(cut)


@pytest.mark.parametrize("seed", [5, 41])
@pytest.mark.parametrize("observer", ["A", "B"])
def test_exit_left_both_seats_monotone_and_clipped(seed, observer):
    res = _flip_poses(_run(seed, observer, (2, 0, 8), -1, (2, 0, 7), -1, "RUN_JUMP_LEFT"))
    assert res, "an exit flight must be observed"
    xs = [p.x for p, _f, _o in res if p is not None]
    assert xs == sorted(xs, reverse=True)
    edge = versus_view.sight_edges(res[0][2])[0] * COL_W
    assert all(x >= edge for x in xs)


def test_exit_at_clamped_window_left_edge_draws_nothing_not_in_place():
    """Original PT-1-QA-2 cells (seed 41): the observer's window is clamped, the flip
    starts at window col 0, and its flight begins one cell past it, so with sight it is
    never drawn (it is off the picture), instead of hopping in place at the edge."""
    res = _flip_poses(_run(41, "A", (2, 0, 7), -1, (2, 0, 4), -1, "RUN_JUMP_LEFT", 12))
    assert res and all(p is None for p, _f, _o in res)


def test_old_call_without_sight_still_draws_the_old_picture():
    """The PT-1-QA-2 original call shape: pose() with no sight is unchanged (in place)."""
    xs = [versus_view.pose(f, o["room"], {}, "q").x for _p, f, o in
          _flip_poses(_run(41, "A", (2, 0, 7), -1, (2, 0, 4), -1, "RUN_JUMP_LEFT", 12))]
    assert xs and len(set(xs)) == 1


def test_exit_drawing_is_a_pure_function_of_observed_fields_and_sight():
    base = _flip_poses(_run(5, "A", (2, 0, 1), 1, (2, 0, 2), 1, "RUN_JUMP_RIGHT"))
    assert base
    _p0, f0, o0 = base[0]
    a = versus_view.pose(f0, o0["room"], {}, "k", versus_view.sight_edges(o0))
    b = versus_view.pose(copy.deepcopy(f0), "other-room", {}, "z", versus_view.sight_edges(o0))
    assert a == b


@pytest.mark.parametrize("observer", ["A", "B"])
def test_disguised_exit_identical_and_only_guard_keys(observer):
    plain_runs = _run(9, observer, (2, 0, 1), 1, (2, 0, 2), 1, "RUN_JUMP_RIGHT")
    dis_runs = _run(9, observer, (2, 0, 1), 1, (2, 0, 2), 1, "RUN_JUMP_RIGHT", disguise=True)
    plain = [None if p is None else p.x for p, _f, _o in _flip_poses(plain_runs)]
    dis = [None if p is None else p.x for p, _f, _o in _flip_poses(dis_runs)]
    assert plain and plain == dis
    for o in dis_runs:
        for f in o["figures"]:
            assert not {"owner", "seed", "identity", "disguised_as", "disguised"} & set(f)


def test_trace_byte_identical_and_draw_does_not_mutate():
    a = _run(11, "A", (2, 0, 1), 1, (2, 0, 2), 1, "RUN_JUMP_RIGHT")
    b = _run(11, "A", (2, 0, 1), 1, (2, 0, 2), 1, "RUN_JUMP_RIGHT")
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)
    for o in a:
        snap = json.dumps(o, sort_keys=True)
        draw_list.unseen_draws(o)
        _flip_poses([o])
        assert json.dumps(o, sort_keys=True) == snap


@pytest.mark.parametrize("col", [0, 1, 4, 5, 8, 9])
def test_unseen_band_is_pure_function_of_own_column(col):
    outs = []
    for cell in ((2, 0, 4), (2, 0, 9), (2, 0, 0)):
        o = _run(3, "A", (2, 0, col), 1, cell, -1, "WAIT", 2)[-1]
        outs.append(draw_list.unseen_draws(o))
    assert outs[0] == outs[1] == outs[2]
    o = _run(3, "A", (2, 0, col), 1, (2, 0, 4), -1, "WAIT", 2)[-1]
    c = o["me"]["col"]
    assert draw_list.unseen_columns(o) == [k for k in range(10) if abs(k - c) > 4]


def test_unseen_band_never_covers_a_column_where_a_figure_may_be_seen():
    for col in range(10):
        o = _run(3, "A", (2, 0, col), 1, (2, 0, 5), -1, "WAIT", 2)[-1]
        for f in o["figures"]:
            assert f["col"] not in draw_list.unseen_columns(o)


def test_band_draws_keep_the_rect_key_set_and_use_rrggbbaa():
    o = _run(3, "A", (2, 0, 1), 1, (2, 0, 9), -1, "WAIT", 2)[-1]
    ref = draw_list._rect("details", 0, 0, 1, 1, (0, 0, 0))
    bands = draw_list.unseen_draws(o)
    assert bands
    assert all(set(d) == set(ref) and len(d["color"]) == 9 for d in bands)


@pytest.mark.skipif(NODE is None, reason="node not installed")
def test_draw_js_parses_rrggbbaa_opacity():
    script = r"""
const fs = require('fs');
global.self = global;
eval(fs.readFileSync(process.argv[1], 'utf8'));
const calls = [];
function obj(kind){ const o = {kind}; const p = new Proxy(o,{get(t,k){ if(k in t) return t[k];
  return function(...a){ if(k==='setFillStyle') calls.push(a); if(k==='setStrokeStyle') calls.push(['stroke',...a]); return p; }; }}); return p; }
const scene = {add:{rectangle:()=>obj('rect'), line:()=>obj('line'), image:()=>obj('img')},
  textures:{get:()=>({has:()=>true,add(){}})}};
const d = self.SMDraw.makeDrawer(scene, 960, 0);
d.frame([{draw:[
 {rect:[0,0,10,10], color:'#000000'},
 {rect:[0,0,10,10], color:'#00000073'},
 {rect:[0,0,10,10], color:'#ff8040ff'},
 {line:[0,0,5,5], color:'#112233'}]}]);
process.stdout.write(JSON.stringify(calls));
"""
    out = subprocess.run([NODE, "-e", script, str(ROOT / "web" / "draw.js")],
                         capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    c = json.loads(out.stdout)
    assert c[0] == [0, 1]
    assert c[1][0] == 0 and abs(c[1][1] - 0x73 / 255) < 1e-9
    assert c[2] == [0xFF8040, 1]
    assert c[3] == ["stroke", 1, 0x112233]
