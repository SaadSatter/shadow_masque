"""PT-3-c1 QA: bypass probes for the import guard and a runtime check of what an AI seat reads."""
from __future__ import annotations

import ast
import json
import textwrap
from pathlib import Path

import pytest

from pop.versus import arena_episode
from tests.test_pt3_c1_guards import _imported_roots
from web import bridge
from agents import modes

ROOT = Path(__file__).resolve().parents[1]


def _roots(tmp_path, src):
    p = tmp_path / "m.py"
    p.write_text(textwrap.dedent(src))
    return list(_imported_roots(p))


def test_guard_sees_plain_alias_and_from_imports(tmp_path):
    assert "render.draw_list" in _roots(tmp_path, "import render.draw_list as d\n")
    assert "web" in _roots(tmp_path, "from web import bridge as b\n")
    assert "render" in _roots(tmp_path, "def f():\n    from render import draw_list\n")


@pytest.mark.xfail(strict=True, reason="PT-3-c1-QA-1: relative import `from .. import render` not seen")
def test_guard_sees_relative_import_of_display_layer(tmp_path):
    assert any(r.split(".")[0] in {"render", "web"}
               for r in _roots(tmp_path, "from .. import render\n"))


@pytest.mark.xfail(strict=True, reason="PT-3-c1-QA-2: importlib.import_module('render') not seen")
def test_guard_sees_importlib(tmp_path):
    assert any(r.split(".")[0] in {"render", "web"}
               for r in _roots(tmp_path, "import importlib\nimportlib.import_module('render')\n"))


def test_no_dynamic_import_in_ai_side_code_today():
    hits = []
    for d in ("agents", "pop", "tools/rl"):
        for p in (ROOT / d).rglob("*.py"):
            for n in ast.walk(ast.parse(p.read_text(encoding="utf-8"))):
                if isinstance(n, ast.Name) and n.id == "__import__":
                    hits.append(str(p))
                if isinstance(n, ast.Attribute) and n.attr == "import_module":
                    hits.append(str(p))
    assert not hits, hits


def test_known_edge_is_lazy_not_module_level():
    tree = ast.parse((ROOT / "agents/modes.py").read_text())
    top = [n for n in tree.body if isinstance(n, ast.ImportFrom) and (n.module or "").startswith("web")]
    assert not top


class _Spy:
    name, kind = "spy", "spy"

    def __init__(self):
        self.seen = []

    def decide(self, obs, legal):
        self.seen.append((json.loads(json.dumps(obs)), tuple(legal)))
        return "WAIT"


def test_ai_seat_through_adapter_sees_no_hud_or_opponent_keys():
    mode = "human_vs_ai"
    spy = _Spy()
    rival = modes._rival_class()(spy, "baseline")
    for seat in ("A", "B"):
        g = bridge.WebGame(mode=mode, seed=4, human_seat=seat, art=bridge.load_art(), rival=rival)
        for _ in range(12):
            g.tick()
    assert spy.seen
    blob = json.dumps(spy.seen)
    for k in ("opponent_hp", "opponent_max_hp", "hud", "episode_hearts", "_duel"):
        assert k not in blob, k
    assert not any(type(v).__name__ in ("WebGame", "VersusEpisode") for v in vars(rival).values())


def test_hud_keys_present_after_restart():
    ep = arena_episode(4)
    g = bridge.WebGame(mode="human_vs_ai", seed=4, human_seat="A", art=bridge.load_art(),
                       rival=bridge.IdleRival(), episode=ep)
    p1 = g.tick()
    g.rematch()
    p2 = g.tick()
    for p in (p1, p2):
        assert {"opponent_hp", "opponent_max_hp"} <= set(p["hud"])
