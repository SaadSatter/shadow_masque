"""LURK-SPK1 QA (independent): game-level evidence that baseline-lurk-spk1 dies on spikes less than the
historical baseline-lurk and is otherwise the same bot. Dev starts only; no training, no paid call."""
from __future__ import annotations

import pytest

from tests.lurk_spk1_qa_survey import run_one, survey
from tests.test_t44c1_qa import _all_starts

# Starts where the historical lurk steps onto spikes against baseline-4-spk1 (found by the survey).
HIST_SPIKE_DEATHS = (("tuning", "I3-b", "A"), ("tuning", "I3-a", "B"), ("tuning_ledge", "I3Lb", "B"),
                     ("validation_b", "V7-8", "A"))
# Residual spike deaths of lurk-spk1 (identical inputs to the historical lurk; retreat onto a spike cell
# directly behind the kid, not a careful step or climb forward). Reported as finding F1.
RESIDUAL = {("tuning_ledge", "D1Lb", "B"), ("validation_b", "V7-2", "B")}


def _scn(fn, sid):
    return next(k for f, k, i in _all_starts() if (f, i) == (fn, sid))


@pytest.mark.parametrize("fn,sid,seat", HIST_SPIKE_DEATHS)
def test_spk1_survives_where_the_historical_lurk_steps_onto_spikes(fn, sid, seat):
    r = run_one(fn, _scn(fn, sid), sid, seat, "b4s1", "spk1")
    assert not r["me_spike"], (r["me_term"], r["last_inputs"])


# TR3-D6-r2 (#264.6): V7-8 A is no longer a historical spike death (dies stabbed after guard combat, 0b628b2;
# LURK-FINAL-qa@99a3090). Kept in HIST_SPIKE_DEATHS for the survives test above.
_HIST_STILL_SPIKE = tuple(x for x in HIST_SPIKE_DEATHS if x != ("validation_b", "V7-8", "A"))


@pytest.mark.parametrize("fn,sid,seat", _HIST_STILL_SPIKE)
def test_the_historical_lurk_does_die_there_so_the_test_above_is_red_on_it(fn, sid, seat):
    r = run_one(fn, _scn(fn, sid), sid, seat, "b4s1", "hist")
    assert r["me_spike"], (r["me_term"], r["last_inputs"])


@pytest.fixture(scope="module")
def rows():
    return survey()


def test_survey_covers_every_dev_start_both_seats_both_opponents(rows):
    assert len(rows) == len(_all_starts()) * 2 * 2 == 156


def test_spk1_dies_on_spikes_strictly_less_than_the_historical_lurk(rows):
    hist = sum(r[4]["hist"]["me_spike"] for r in rows)
    new = sum(r[4]["spk1"]["me_spike"] for r in rows)
    assert (hist, new) == (11, 2), (hist, new)   # was (6, 2); LURK-FINAL-qa@99a3090
    assert new < hist


def test_no_spk1_death_follows_a_careful_step(rows):
    bad = [r[:4] for r in rows if r[4]["spk1"]["me_spike"]
           and any(i.startswith("STEP") for i in r[4]["spk1"]["last_inputs"])]
    assert not bad, bad


def test_the_only_remaining_spk1_spike_deaths_are_the_two_known_residuals(rows):
    left = {(r[0], r[1], r[2]) for r in rows if r[4]["spk1"]["me_spike"]}
    assert left == RESIDUAL, left
    for r in rows:                                   # and they are identical to the historical lurk
        if (r[0], r[1], r[2]) in RESIDUAL and r[3] == "b4s1":
            assert r[4]["hist"]["inputs"] == r[4]["spk1"]["inputs"]


def test_lurking_is_otherwise_unchanged_most_traces_are_identical_and_every_diff_is_spike_related(rows):
    diff = [r for r in rows if r[4]["hist"]["inputs"] != r[4]["spk1"]["inputs"]]
    assert len(rows) - len(diff) == 144 and len(diff) == 12   # was 149/7; LURK-FINAL-qa@99a3090
    for r in diff:
        h = r[4]["hist"]["inputs"]
        s = r[4]["spk1"]["inputs"]
        i = next(k for k, (a, b) in enumerate(zip(h, s)) if a != b)
        assert h[i][0] == s[i][0] and i > 0          # same decision frame; they agree on everything before it
        assert r[4]["hist"]["me_spike"] or h[i][1] in ("LEFT", "RIGHT"), (r[:4], h[i], s[i])


def test_the_spk1_bot_never_makes_the_opponent_die_on_spikes_more_than_the_historical_one(rows):
    assert sum(r[4]["spk1"]["opp_spike"] for r in rows) == sum(r[4]["hist"]["opp_spike"] for r in rows) == 0


def test_same_seed_twice_is_deterministic():
    fn, sid = "tuning", "I3-b"
    x = run_one(fn, _scn(fn, sid), sid, "A", "b4s1", "spk1")
    y = run_one(fn, _scn(fn, sid), sid, "A", "b4s1", "spk1")
    assert x["inputs"] == y["inputs"] and x["result"] == y["result"]
