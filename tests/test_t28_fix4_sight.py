"""T28-fix4 item 2: the baseline's sight assumption is 4 columns (#161), as the engine's."""

from __future__ import annotations

from agents import macros, versus_baseline
from pop import guards


def test_baseline_sight_matches_the_engine_rule():
    assert macros.SIGHT == versus_baseline.SIGHT == guards.SIGHT_CELLS == 4


def test_figure_tracker_does_not_count_a_guard_five_columns_away_as_seeing_me():
    obs = {"me": {"row": 1, "col": 5}, "tiles": [["_"] * 10 for _ in range(3)]}
    near = {"row": 1, "col": 1, "facing": "right"}      # 4 ahead
    far = {"row": 1, "col": 0, "facing": "right"}       # 5 ahead
    assert versus_baseline.VersusBaseline._in_sight(obs, near)
    assert not versus_baseline.VersusBaseline._in_sight(obs, far)
