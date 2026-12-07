"""PT-DK-fix regression: one helper turns an attack key into KICK in the air (#253)."""
import pytest

from web.bridge import air_attack


@pytest.mark.parametrize("act", ["LUNGE", "THROW", "SWEEP"])
def test_attack_becomes_kick_when_kick_is_legal(act):
    assert air_attack(act, ["KICK", act]) == "KICK"


@pytest.mark.parametrize("act", ["LUNGE", "THROW", "SWEEP"])
def test_attack_unchanged_on_the_ground(act):
    assert air_attack(act, [act, "LEFT"]) == act


@pytest.mark.parametrize("act", [None, "LEFT", "JUMP_RIGHT", "DRAW"])
def test_non_attacks_unchanged_even_with_kick_legal(act):
    assert air_attack(act, ["KICK"]) == act


def test_three_input_sites_use_the_helper():
    import ast
    from pathlib import Path
    for f in ("play.py", "web/bridge.py", "server/match.py"):
        tree = ast.parse(Path(f).read_text())
        calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call)
                 and (getattr(n.func, "id", None) == "air_attack"
                      or getattr(n.func, "attr", None) == "air_attack")]
        assert calls, f"{f}: no executable air_attack(...) call"
