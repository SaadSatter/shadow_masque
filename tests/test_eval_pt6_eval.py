"""PT-6-eval (Evaluation Specialist): plumbing checks for evaluation/pt6_eval.py.

Development starts only; no held-out file is opened; no training; no network."""

from pathlib import Path

import pytest

from evaluation import pt6_eval as P
from evaluation import tr2_eval as T

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def net():
    return T.load_checkpoint(ROOT / P.WEIGHTS, P.SHA)


def _game(net, bots, opp="b4", cond=0):
    n, sha = net
    for k, (_, fac) in P.table(bots).items():
        T.OPPONENTS[k] = fac
    g = T.Game("pt6", T.conditions()[cond], opp, "G", T.GREEDY_SEED)
    r = T.play_game(g, n, sha)
    return r, P.cause(P._LAST["snap"], g.cond.seat), P.cause(P._LAST["snap"], "B" if g.cond.seat == "A" else "A")


def test_pt6_eval_never_reads_or_names_heldout_data():
    src = (ROOT / "evaluation" / "pt6_eval.py").read_text()
    assert "H7.json" not in src and "H6.json" not in src and "heldout/" not in src


def test_the_checkpoint_loads_only_with_its_recorded_sha(net):
    with pytest.raises(Exception):
        T.load_checkpoint(ROOT / P.WEIGHTS, "0" * 64)


def test_a_game_is_deterministic_and_records_a_death_cause(net):
    a = _game(net, "hist")
    b = _game(net, "hist")
    assert a[0]["state_hash"] == b[0]["state_hash"] and a[1:] == b[1:]
    assert a[0]["result"] in ("win", "loss", "draw")


def test_spk1_opponents_are_the_spike_aware_classes(net):
    names = {k: v[0] for k, v in P.table("spk1").items()}
    assert names == {"b4": "baseline-4-spk1", "dis": "baseline-disguise-spk1", "wpn": "baseline-weapon-spk1"}
    assert {v[0] for v in P.table("hist").values()}.isdisjoint(names.values())
