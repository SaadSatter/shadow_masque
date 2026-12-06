"""PT-3-c1 (#232): two guards around the display-only opponent hearts."""

from __future__ import annotations

import ast
import json
from pathlib import Path

import pytest

from pop.versus import arena_episode
from web import bridge

ROOT = Path(__file__).resolve().parents[1]
AI_SIDE = ("agents", "pop", "tools/rl")
DISPLAY = {"render", "web"}
# The one display-layer import that already exists on the AI side (found by this guard,
# PT-3-c1): agents/modes.py imports web.bridge.SeatControllerRival lazily, to subclass the
# seat adapter. It reads no HUD payload. Any other edge fails the test.
KNOWN_EDGES = {("agents/modes.py", "web.bridge")}


def _imported_roots(path: Path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                yield a.name
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            yield node.module


def test_ai_side_code_never_imports_the_display_layer():
    files = [p for d in AI_SIDE for p in (ROOT / d).rglob("*.py")]
    assert files, "no source files found: the guard would pass vacuously"
    bad = [f"{p.relative_to(ROOT)} imports {m}" for p in files for m in _imported_roots(p)
           if m.split(".")[0] in DISPLAY
           and (p.relative_to(ROOT).as_posix(), m) not in KNOWN_EDGES]
    assert not bad, bad


def _is_plain_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


@pytest.mark.parametrize("mode", bridge.MODES)
@pytest.mark.parametrize("seat", ("A", "B"))
def test_opponent_hud_values_are_small_non_negative_ints(mode, seat):
    max_hearts = 3
    other = "A" if seat == "B" else "B"
    for hp in (3, 2, 1, 0):
        ep = arena_episode(4)
        ep._duel.rivals[other].kid.hp = hp
        g = bridge.WebGame(mode=mode, seed=4, human_seat=seat, art=bridge.load_art(),
                           rival=bridge.IdleRival() if mode == "human_vs_ai" else None,
                           episode=ep)
        for _ in range(3):
            p = json.loads(json.dumps(g.tick()))
            huds = [s["hud"] for s in p["seats"].values()] if "seats" in p else [p["hud"]]
            for h in huds:
                for k in ("opponent_hp", "opponent_max_hp"):
                    assert _is_plain_int(h[k]), (k, h[k])
                    assert 0 <= h[k] <= max_hearts, (k, h[k])
                assert h["opponent_hp"] <= h["opponent_max_hp"]
