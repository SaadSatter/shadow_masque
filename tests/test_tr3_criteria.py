"""TR3-CRITERIA: protocol shape, C9 detector, refusals, manifest. Unit level; at most one short game."""
import inspect

import pytest

from evaluation import tr2_eval as T
from evaluation import tr3_criteria as C


def test_conditions_exclude_v7_and_count():
    cs = C.conditions()
    assert len(cs) == 64 and all(c.set == "train" for c in cs)
    assert not any(c.start.startswith("V7") for c in cs)


def test_game_budget():
    assert len(C.games(("b4s1",))) == 704
    assert len(C.games()) == 11 * 704
    assert C.PROTOCOL["games_per_opponent"] == 704


def test_lurk_spk1_is_in_the_protocol():
    assert "lurks1" in C.MEASURED_NOW and C.OPPONENTS["lurks1"][0] == "baseline-lurk-spk1"
    assert C.factory("lurks1")().name == "baseline-lurk-spk1"


def test_no_heldout_or_v7_path_in_protocol():
    blob = repr(C.PROTOCOL)
    assert "heldout" not in blob and "validation_b" not in blob and "V7" not in blob.replace("V7 excluded", "")


def test_protocol_sha_stable():
    assert C.protocol_sha() == C.protocol_sha() and len(C.protocol_sha()) == 64


def test_start_labels():
    assert {C.start_label(c) for c in C.conditions()} == {"tuning", "other_train"}


def test_detector_counts_onsets_not_frames():
    d = C.GuardSweepDetector()
    for kd in (0, 10, 9, 8, 0, 10, 9, 0):
        d.feed({"g1": {"knocked_down": kd}, "g2": {"knocked_down": 0}})
    assert d.summary("A")["kd_guard_max"] == 2 and d.onsets["g2"] == 0


def test_detector_threshold_20_and_ignores_private_fields():
    d = C.GuardSweepDetector()
    for _ in range(20):
        d.feed({"g1": {"knocked_down": 10, "_hearts": 99}})
        d.feed({"g1": {"knocked_down": 0}})
    assert d.summary("A")["sweep_loop"] is True
    d2 = C.GuardSweepDetector()
    for _ in range(19):
        d2.feed({"g1": {"knocked_down": 10}})
        d2.feed({"g1": {"knocked_down": 0}})
    assert d2.summary("A")["sweep_loop"] is False


def test_detector_source_reads_no_private_guard_fields():
    src = inspect.getsource(C.GuardSweepDetector)
    for f in ("_hearts", "_stagger", "_displaced", '"target"', '"action"', '"cooldown"'):
        assert f not in src


def test_sweep_stats_severity():
    s = C.sweep_stats([0, 3, 20, 30, 41])
    assert (s["n"], s["affected"], s["severity_max"], s["severity_median"]) == (5, 3, 41, 30)


def test_checkpoint_hash_required_and_heldout_refused():
    with pytest.raises(T.RefusedError):
        T.load_checkpoint(C.TR2_WEIGHTS, "")
    with pytest.raises(T.RefusedError):
        T.load_checkpoint("evaluation/heldout/H7.json", C.TR2_SHA)


def test_one_game_has_detector_and_snapshot():
    net, sha = T.load_checkpoint(C.TR2_WEIGHTS, C.TR2_SHA)
    T.OPPONENTS["b4s1"] = C.factory("b4s1")
    g = T.Game("tr3c", C.conditions()[0], "b4s1", "G", C.GREEDY_SEED)
    r = T.play_game(g, net, sha)
    assert r["policy_errors"] == 0 and "snap" in C._CUR
    assert C._CUR["det"].summary(g.cond.seat)["kd_guard_max"] >= 0
