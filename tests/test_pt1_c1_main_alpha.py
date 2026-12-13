"""PT-1-c1: the hosted page's own drawer (web/main.js) parses "#rrggbbaa" like web/draw.js."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

WEB = Path(__file__).resolve().parents[1] / "web"
NODE = shutil.which("node")


def _helper(src: str, name: str) -> str:
    m = re.search(r"function " + name + r"\(hex\) \{.*?\n    \}", src, re.S)
    assert m, name
    return m.group(0)


def test_main_js_colour_and_alpha_match_draw_js():
    main, draw = (WEB / "main.js").read_text(), (WEB / "draw.js").read_text()
    for name in ("colour", "alpha"):
        assert _helper(main, name) == _helper(draw, name)
    assert "setFillStyle(colour(d.color), alpha(d.color))" in main


@pytest.mark.skipif(NODE is None, reason="node not installed")
def test_main_js_helpers_parse_rrggbbaa():
    src = (WEB / "main.js").read_text()
    script = (_helper(src, "colour") + "\n" + _helper(src, "alpha") + "\n" + r"""
process.stdout.write(JSON.stringify(['#000000','#00000073','#ff8040ff'].map(h=>[colour(h),alpha(h)])));
""")
    out = subprocess.run([NODE, "-e", script], capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    c = json.loads(out.stdout)
    assert c[0] == [0, 1]
    assert c[1][0] == 0 and abs(c[1][1] - 0x73 / 255) < 1e-9
    assert c[2] == [0xFF8040, 1]
