"""PT-DK-fix3 (#255): the kick latch. Input mapping only."""
from web.bridge import KickLatch


def test_latch_blocks_held_attack_until_released_then_allows_fresh_press():
    L = KickLatch()
    held = {"attack", "up"}
    assert L.apply("A", "THROW", ["KICK", "THROW"], held) == "KICK"
    assert L.apply("A", "THROW", ["THROW"], held) is None
    assert L.suppresses("A", "THROW", held)
    assert L.apply("A", None, ["THROW"], set()) is None
    assert L.apply("A", "THROW", ["THROW"], held) == "THROW"      # fresh press: ground unchanged


def test_latch_is_per_seat_and_ignores_non_attacks():
    L = KickLatch()
    L.apply("A", "LUNGE", ["KICK"], {"attack"})
    assert L.apply("B", "LUNGE", ["LUNGE"], {"attack"}) == "LUNGE"
    assert L.apply("A", "RUN_LEFT", ["RUN_LEFT"], {"attack", "left"}) == "RUN_LEFT"
