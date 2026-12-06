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
    from pathlib import Path
    for f in ("play.py", "web/bridge.py", "server/match.py"):
        assert "air_attack(" in Path(f).read_text(), f
