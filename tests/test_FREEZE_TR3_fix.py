"""FREEZE-TR3-fix: both capture hooks fill in either import order, and a reload does not double-wrap."""
import importlib
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

_PROG = """
import sys
from pathlib import Path
order = sys.argv[1]
if order == "pt6_first":
    from evaluation import pt6_eval as P
    from evaluation import tr3_criteria as C
else:
    from evaluation import tr3_criteria as C
    from evaluation import pt6_eval as P
from evaluation import tr2_eval as T
n, sha = T.load_checkpoint(Path(P.WEIGHTS), P.SHA)
T.play_game(T.Game("pt6", T.conditions()[0], "b4", "G", T.GREEDY_SEED), n, sha, max_frames=60)
assert "snap" in P._LAST and "snap" in C._CUR and "det" in C._CUR
print("OK")
"""


@pytest.mark.parametrize("order", ["pt6_first", "tr3_first"])
def test_both_captures_fill_in_either_import_order(order):
    env = dict(os.environ, PYTHONPATH=str(ROOT))
    r = subprocess.run([sys.executable, "-c", _PROG, order], cwd=ROOT, capture_output=True, text=True, env=env)
    assert r.returncode == 0 and "OK" in r.stdout, r.stderr[-800:]


def test_reload_does_not_double_wrap():
    from evaluation import pt6_eval as P
    from evaluation import tr2_eval as T
    from evaluation import tr3_criteria as C
    before = T.VersusRunner
    importlib.reload(P)
    importlib.reload(C)
    assert T.VersusRunner is before
    mro = T.VersusRunner.__mro__
    assert sum("_pt6_capture" in vars(c) for c in mro) == 1
    assert sum("_tr3_capture" in vars(c) for c in mro) == 1
