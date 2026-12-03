"""T43 QA (gate/T43-qa): independent checks of baseline-disguise. No network, no held-out files."""

from __future__ import annotations

import copy

import pytest

from agents.disguise_baseline import make_disguise_baseline
from agents.versus_baseline import make_baseline
from evaluation.spec import episode_factory
from tests.test_t43_support import play, scenarios


class _DeepSpy(dict):
    """Dict that records every key read at any depth (list indices collapse to `[]`)."""

    def __init__(self, data, reads, path=""):
        super().__init__({k: self._wrap(v, reads, path + "/" + str(k)) for k, v in data.items()})
        self._reads, self._path = reads, path

    @staticmethod
    def _wrap(v, reads, path):
        if isinstance(v, dict):
            return _DeepSpy(v, reads, path)
        if isinstance(v, list):
            return [_DeepSpy._wrap(x, reads, path + "[]") for x in v]
        return v

    def __getitem__(self, k):
        self._reads.add(self._path + "/" + str(k))
        return super().__getitem__(k)

    def get(self, k, default=None):
        self._reads.add(self._path + "/" + str(k))
        return super().get(k, default)


def _paths(v, path=""):
    out = set()
    if isinstance(v, dict):
        for k, x in v.items():
            out.add(path + "/" + str(k))
            out |= _paths(x, path + "/" + str(k))
    elif isinstance(v, (list, tuple)):
        for x in v:
            out |= _paths(x, path + "[]")
    return out


@pytest.mark.parametrize("group,sid,seat", [("B2", "B2-b", "A"), ("B2", "B2-c-B", "B"), ("F5", "F5-b", "A")])
def test_deep_reads_are_published_keys_only_and_observation_is_not_mutated(group, sid, seat):
    sc = scenarios("tuning.json")[group]
    ep = episode_factory(sc, sid)()
    ep.reset(0)
    c = make_disguise_baseline()
    c.reset(0)
    reads: set = set()
    published: set = set()
    for _ in range(120):
        o = ep.observe(seat)
        before = copy.deepcopy(o)
        published |= _paths(o)
        act = c.decide(_DeepSpy(o, reads), tuple(ep.legal_actions(seat)))
        assert o == before
        ep.step(seat, act)
        for __ in range(6):
            ep.tick()
    assert reads
    # a key the controller reads but the seat's own observation never carried would be a hidden read
    unknown = {r for r in reads if r not in published}
    assert not unknown, unknown
    assert not {r for r in reads if r.rsplit("/", 1)[-1] in
                ("seed", "rng", "owner", "trap_owner", "identity", "true_kind", "script", "repo")}


def test_malformed_and_empty_legal_lists_do_not_crash_and_never_invent_an_action():
    sc = scenarios("tuning.json")["B2"]
    ep = episode_factory(sc, "B2-b")()
    ep.reset(0)
    c = make_disguise_baseline()
    c.reset(0)
    o = ep.observe("A")
    legal = tuple(ep.legal_actions("A"))
    for sub in ((), legal[:1]):
        a = c.decide(copy.deepcopy(o), sub)
        assert a is None or isinstance(a, str)
        if sub and a is not None:
            assert a in legal


def test_no_shared_state_between_instances_and_runs_repeat():
    sc = scenarios("tuning.json")["B2"]
    solo = play(make_disguise_baseline, sc, "B2-b", frames=400)["trace_sha"]
    other = play(make_disguise_baseline, sc, "B2-c", frames=200)["trace_sha"]
    again = play(make_disguise_baseline, sc, "B2-b", frames=400)["trace_sha"]
    assert solo == again
    assert other != solo


@pytest.mark.parametrize("start", ["B2-b", "B2-c", "F5-b", "V7-3"])
def test_same_seed_twice_is_identical_and_seat_swap_mirrors_outcome(start):
    name = "validation_b.json" if start.startswith("V7") else "tuning.json"
    sc = scenarios(name)[start.split("-")[0]]
    a = play(make_disguise_baseline, sc, start, frames=600)
    b = play(make_disguise_baseline, sc, start, frames=600)
    assert a["trace_sha"] == b["trace_sha"] and a["final_sha"] == b["final_sha"]
    if not start.startswith("V7"):
        sw = play(make_disguise_baseline, sc, start + "-B", frames=600)
        assert sw["outcome"] == (a["outcome"] or "").replace("A", "B") or sw["outcome"] == a["outcome"]


def test_b2_suspicion_stays_under_threshold_and_never_exceeds_baseline4_on_both_seats():
    sc = scenarios("tuning.json")["B2"]
    for sid in ("B2-b", "B2-c", "B2-b-B", "B2-c-B"):
        old = play(make_baseline, sc, sid, frames=900)
        new = play(make_disguise_baseline, sc, sid, frames=900)
        assert new["susp_max"] < 50, sid
        assert new["susp_max"] <= old["susp_max"], sid


def test_default_rival_and_mode_list_are_unchanged():
    from agents import modes
    from server.match import Match
    assert modes.MODE_IDS == ("ai", "baseline", "human")
    assert type(modes.make_controller("baseline").policy).__name__ == "VersusBaseline"
    assert Match(seed=0).rival is None
    with pytest.raises(ValueError):
        Match(seed=0, rival="not-a-rival")


def test_distinct_trace_from_baseline4_where_it_should_differ():
    sc = scenarios("tuning.json")["B2"]
    a = play(make_baseline, sc, "B2-b", frames=600)["trace_sha"]
    b = play(make_disguise_baseline, sc, "B2-b", frames=600)["trace_sha"]
    assert a != b


def test_full_duel_against_baseline4_on_both_seats_completes_without_crash():
    from pop.versus import arena_episode
    from pop.versus_runner import VersusLimits, VersusRunner
    for seat in ("A", "B"):
        other = "B" if seat == "A" else "A"
        r = VersusRunner(lambda: arena_episode(3, 1500),{seat: make_disguise_baseline(), other: make_baseline()},
                         limits=VersusLimits(max_frames=1500), threaded=False).run(3)
        assert r["outcome"] is not None


@pytest.mark.xfail(strict=True, reason="QA-F1: tools/web/build.py AGENT_MODULES omits disguise_baseline.py")
def test_hosted_archive_ships_the_module_the_page_can_select():
    from tools.web import build
    assert "agents/disguise_baseline.py" in {n for n, _ in build.python_files()}
