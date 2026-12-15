"""TUT-1-c1 Part B: the tutorial lesson panel's Skip and Back buttons.

The server ops already exist (`{"type": "tutorial", "op": "skip" | "back"}`). The page may send
only those two ops and never a step number, a seat or a completion.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
NODE = shutil.which("node")
needs_node = pytest.mark.skipif(NODE is None, reason="node not installed")


def node_json(expr: str):
    code = (f"const K = require({json.dumps(str(WEB / 'keys.js'))});"
            f"process.stdout.write(JSON.stringify({expr}));")
    out = subprocess.run([NODE, "-e", code], capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


def test_the_panel_has_skip_and_back_buttons_beside_exit():
    html = (WEB / "online.html").read_text()
    block = html.split('<div class="tut-buttons">', 1)[1].split("</div>", 1)[0]
    for ident in ("tut-back", "tut-skip", "tut-exit"):
        assert f'id="{ident}"' in block, ident
    assert ">Back<" in block and ">Skip<" in block


def test_the_page_sends_only_the_skip_and_back_ops_for_a_tutorial():
    js = (WEB / "online.js").read_text()
    ops = re.findall(r'type:\s*"tutorial"([^}]*)\}', js)
    assert ops, "no tutorial message sent"
    assert {re.search(r'op:\s*"(\w+)"', o).group(1) for o in ops} == {"skip", "back"}
    for o in ops:                       # nothing but the op: no step, seat, row or completion
        assert set(re.findall(r"(\w+)\s*:", o)) == {"op"}, o
    assert "complete" not in js.lower().replace("completed", "")


@needs_node
@pytest.mark.parametrize("lesson, back_off, skip_off", [
    ({"phase": "practice", "index": 1, "total": 12}, True, False),    # first: no Back
    ({"phase": "practice", "index": 5, "total": 12}, False, False),
    ({"phase": "practice", "index": 12, "total": 12}, False, False),  # last: Skip goes to the recap
    ({"phase": "recap", "index": 13, "total": 12}, False, True),      # recap: nothing to skip to
])
def test_lesson_buttons_state(lesson, back_off, skip_off):
    v = node_json(f"K.lessonButtons({json.dumps(lesson)})")
    assert v == {"backDisabled": back_off, "skipDisabled": skip_off}
