"""FREEZE-TR3-qa: one game through tr2_eval.play_game must feed BOTH snapshot captures.

pt6_eval and tr3_criteria each replace tr2_eval.VersusRunner at import time; the last import wins, so the
other module's capture dict stays empty (KeyError 'snap' / assert 'snap' in {}). Finding F1."""
from pathlib import Path

import pytest

from evaluation import pt6_eval as P
from evaluation import tr2_eval as T
from evaluation import tr3_criteria as C

ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.xfail(strict=True, reason="FREEZE-TR3-F1: the two module-level T.VersusRunner overrides clobber each other")
def test_one_game_fills_both_capture_dicts():
    net = T.load_checkpoint(ROOT / P.WEIGHTS, P.SHA)
    P._LAST.clear()
    C._CUR.clear()
    n, sha = net
    T.play_game(T.Game("pt6", T.conditions()[0], "b4", "G", T.GREEDY_SEED), n, sha, max_frames=60)
    assert "snap" in P._LAST and "snap" in C._CUR
