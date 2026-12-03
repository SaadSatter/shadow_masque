"""M3-F Gate 2 (evaluation-specialist): do the new diagnostics measure what they claim, on the real
engine? Tuning starts only. No training, no held-out."""

import math

import pytest

from tools.rl import diagnostics as diag
from tools.rl import env, ppo, train

SIZES = (train.N_FEATURES, 8, 8, len(train.MACRO_SLOTS))


@pytest.fixture(scope="module")
def params():
    return ppo.init_params(SIZES, seed=3)


def test_order_label_is_which_start_the_learner_gets_not_move_order(params, monkeypatch):
    seen = []
    real = env.VersusEpisode

    def spy(situation, place, *a, **k):
        seen.append(dict(place))
        return real(situation, place, *a, **k)

    monkeypatch.setattr(env, "VersusEpisode", spy)
    a, b = env.TUNING_STARTS[0]
    for first in (True, False):
        for seat in ("A", "B"):
            seen.clear()
            ep = env.play_episode(params, env.baseline_opponent(), (a, b), 4, seat, 11,
                                  max_frames=120, learner_first=first)
            assert seen[0][seat] == (a if first else b)
            assert diag.episode_record(ep, 0, seat, "g")["order"] == ("first" if first else "second")


def test_decision_index_to_frame_cadence_and_frames_since_seen(params):
    for seat, first in (("A", True), ("B", False)):
        ep = env.play_episode(params, env.baseline_opponent(), env.TUNING_STARTS[1], 5, seat, 7,
                              max_frames=360, learner_first=first)
        d = ep["diag"]
        # one decision per 6 frames, first at frame 0: decisions == ceil(frames / 6)
        assert d["decisions"] == math.ceil(ep["frames"] / 6)
        r = diag.episode_record(ep, 0, seat, "g")
        last = d["last_rival_sight_decision"]
        if last is None:
            assert r["frames_since_rival_seen"] is None
        else:
            assert 0 <= r["frames_since_rival_seen"] <= ep["frames"]
            if last == d["decisions"]:
                assert r["frames_since_rival_seen"] <= 6


def test_time_up_after_sight_partition_on_synthetic_records():
    base = {"result": "draw", "steps": 1, "frames": 3600, "actions": {}, "shaping": {}, "pair": 0,
            "seat": "A", "order": "first", "opponent": "baseline", "group": "g",
            "frames_since_rival_seen": None, "max_unseen_gap_frames": None, "rival_in_view_share": None,
            "first_rival_sight_frame": None, "sight_to_end_frames": None}
    recs = [dict(base, end="time_up", seen_rival=True), dict(base, end="time_up", seen_rival=False),
            dict(base, end="aborted", seen_rival=True), dict(base, end="both_died", seen_rival=True)]
    c = diag.cell(recs, False)
    assert (c["stalemates"], c["time_up_after_sight"], c["no_rival_sight_time_up"], c["aborts"]) == (2, 1, 1, 1)
