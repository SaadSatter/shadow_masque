"""QA for PT-1-fix (#228 O1, O4), reduced by PT-1R (#240 to #242): the band, the sight cut-off
and the exit extrapolation are gone. What is kept, repointed at the display observation
(pop/display_view.py): a disguised flip draws as a plain one with guard keys only, the draw
does not mutate the observation, and the web page still parses #rrggbbaa."""
from __future__ import annotations

import copy
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

from pop.display_view import display_observation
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
        out.append(display_observation(duel, observer))   # PT-1R: the human viewport
    return out


def _flip_poses(observations):
    res = []
    for o in observations:
        for f in o["figures"]:
            m = f["motion"]
            if m and m["effect"] == "flipped":
                res.append((versus_view.pose(f, o["room"], {}, "q"), f, o))
    return res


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
        _flip_poses([o])
        assert json.dumps(o, sort_keys=True) == snap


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
