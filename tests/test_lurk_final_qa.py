"""LURK-FINAL QA: baseline-lurk-spk1 on the final engine (e367e7f, guard hearts/push/knockdown turn, #278/#282).
Replaces the three stale numbers of tests/test_lurk_spk1_qa.py with the values measured on the final engine and
adds a TR-2 opponent check. Dev starts only; no training, no paid call, no held-out."""
from __future__ import annotations

import pytest

from agents.rl.policy import RIVAL_SHA256, RIVAL_WEIGHTS, make_rl_rival
from evaluation import controllers as C
from evaluation.spec import episode_factory, load_scenario_file
from pop.versus_runner import VersusLimits, VersusRunner
from tests.lurk_spk1_qa_survey import run_one, survey
from tests.test_t44c1_qa import _all_starts

RESIDUAL = {("tuning_ledge", "D1Lb", "B"), ("validation_b", "V7-2", "B")}
# Historical-lurk spike deaths on the final engine (11 runs, b4s1 and stand-in): new D1 starts, V7-8-A gone.
HIST_SPIKE_ROWS = {("tuning", "D1-a", "A", "b4s1"), ("tuning", "D1-a", "A", "standin"),
                   ("tuning", "D1-b", "A", "standin"), ("tuning", "D1-a-B", "B", "b4s1"),
                   ("tuning", "D1-a-B", "B", "standin"), ("tuning", "D1-b-B", "B", "standin"),
                   ("tuning", "I3-a", "B", "b4s1"), ("tuning", "I3-b", "A", "b4s1"),
                   ("tuning_ledge", "D1Lb", "B", "b4s1"), ("tuning_ledge", "I3Lb", "B", "b4s1"),
                   ("validation_b", "V7-2", "B", "b4s1")}


@pytest.fixture(scope="module")
def rows():
    return survey()


def test_historical_lurk_spike_deaths_on_the_final_engine(rows):
    got = {r[:4] for r in rows if r[4]["hist"]["me_spike"]}
    assert got == HIST_SPIKE_ROWS, got ^ HIST_SPIKE_ROWS


def test_spk1_spike_deaths_are_only_the_two_knockback_residuals(rows):
    assert {r[:3] for r in rows if r[4]["spk1"]["me_spike"]} == RESIDUAL
    assert not [r[:4] for r in rows if r[4]["spk1"]["me_spike"]
                and any(i.startswith("STEP") for i in r[4]["spk1"]["last_inputs"])]


def test_counts_on_the_final_engine(rows):
    assert len(rows) == 156
    assert (sum(r[4]["hist"]["me_spike"] for r in rows), sum(r[4]["spk1"]["me_spike"] for r in rows)) == (11, 2)
    diff = [r for r in rows if r[4]["hist"]["inputs"] != r[4]["spk1"]["inputs"]]
    assert len(rows) - len(diff) == 144 and len(diff) == 12
    for r in diff:      # same decision frame, agree before it; either a historical spike death or a LEFT/RIGHT step
        h, s = r[4]["hist"]["inputs"], r[4]["spk1"]["inputs"]
        i = next(k for k, (a, b) in enumerate(zip(h, s)) if a != b)
        assert h[i][0] == s[i][0] and i > 0
        assert r[4]["hist"]["me_spike"] or h[i][1] in ("LEFT", "RIGHT"), (r[:4], h[i], s[i])


def test_the_new_d1_divergences_are_a_step_turned_into_a_jump(rows):
    for r in rows:
        if r[1] in ("D1-a", "D1-a-B", "D1-b", "D1-b-B") and r[4]["hist"]["me_spike"]:
            h, s = r[4]["hist"]["inputs"], r[4]["spk1"]["inputs"]
            i = next(k for k, (a, b) in enumerate(zip(h, s)) if a != b)
            assert h[i][1].startswith("STEP_") and s[i][1] == h[i][1].replace("STEP_", "JUMP_"), (r[:4], h[i], s[i])


def test_the_lurk_never_makes_the_opponent_die_on_spikes_vs_scripted_opponents(rows):
    assert sum(r[4]["spk1"]["opp_spike"] for r in rows) == 0


def _vs_tr2(fn, scn, sid, seat):
    sc = load_scenario_file(f"evaluation/scenarios/{fn}.json")[scn]
    other = "B" if seat == "A" else "A"
    base = episode_factory(sc, sid)
    box = {}

    def factory():
        box["ep"] = base()
        return box["ep"]
    r = VersusRunner(factory, {seat: C.make_scripted("baseline-lurk-spk1"),
                               other: make_rl_rival(RIVAL_WEIGHTS, RIVAL_SHA256)},
                     limits=VersusLimits(), threaded=False).run(0)
    return r, box["ep"]._duel.rivals[seat].terminal


def test_spk1_vs_tr2_on_every_dev_start_has_no_fallback_error_or_new_spike_death():
    spikes = []
    for fn, scn, sid in _all_starts():
        for seat in "AB":
            r, term = _vs_tr2(fn, scn, sid, seat)
            for s in "AB":
                st = r["seats"][s]
                assert (st["fallbacks"], st["errors"], st["refused"], st["timeouts"]) == (0, 0, 0, 0), (fn, sid, seat, s)
            assert r["runner_terminal"] is None
            if term == "died:spikes":
                spikes.append((fn, sid, seat))
    assert spikes == [("validation_b", "V7-2", "B")], spikes


def test_same_start_twice_is_deterministic_on_the_final_engine():
    a = run_one("tuning", next(k for f, k, i in _all_starts() if (f, i) == ("tuning", "D1-a")),
                "D1-a", "A", "b4s1", "spk1")
    b = run_one("tuning", next(k for f, k, i in _all_starts() if (f, i) == ("tuning", "D1-a")),
                "D1-a", "A", "b4s1", "spk1")
    assert a["inputs"] == b["inputs"] and a["result"] == b["result"]
