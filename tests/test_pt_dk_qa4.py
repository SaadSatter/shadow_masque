"""PT-DK-qa4: DK-6 -- #256 approved keeping a visible helper call in play.py."""
import ast
from pathlib import Path

import pytest


def _real_air_attack_calls(path):
    tree = ast.parse(Path(path).read_text())
    return [n for n in ast.walk(tree) if isinstance(n, ast.Call)
            and getattr(n.func, "id", getattr(n.func, "attr", None)) == "air_attack"]


@pytest.mark.xfail(strict=True, reason="DK-6: play.py has only a comment naming air_attack, no call")
def test_play_py_has_a_real_air_attack_call():
    assert _real_air_attack_calls("play.py"), "no executable air_attack(...) call in play.py"


def test_play_py_routes_through_kicklatch_apply():
    tree = ast.parse(Path("play.py").read_text())
    assert any(isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "apply"
               and getattr(n.func.value, "id", "") == "kick_latch" for n in ast.walk(tree))
