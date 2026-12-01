"""T28-prep Step B (decisions #169, #176): eight ledge tuning scenario starts, two per kind
(D1, B2, I3, F5), authored once by the written `tn|` rule (`tools/eval/h7_rule.py`) and committed
in `evaluation/scenarios/tuning_ledge.json` before any run. They are validation, never training
or held-out. Nothing here generates an H7 or validation-batch start.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import pytest

from evaluation import manifest, spec
from evaluation.t28prepdist import reach_counts as R
from tools.eval import h7_rule as H

PATH = Path("evaluation/scenarios/tuning_ledge.json")


def raw():
    return json.loads(PATH.read_text())


def scenarios():
    return spec.load_scenario_file(PATH, "tuning")


def new_training_cells():
    return H.new_training_cells()


def test_the_file_is_exactly_what_the_written_tn_rule_produces():
    assert raw() == H.author_ledge_scenarios()


def test_eight_starts_two_per_kind_all_in_the_tuning_split():
    sc = scenarios()
    assert set(sc) == {"D1L", "B2L", "I3L", "F5L"}
    assert {k: len(v.starts) for k, v in sc.items()} == {"D1L": 2, "B2L": 2, "I3L": 2, "F5L": 2}
    assert raw()["split"] == "tuning"
    assert {v.kind for v in sc.values()} == {"disguise", "blend", "identify", "fight"}


def test_every_start_validates_and_the_subject_stands_on_a_ledge():
    for sc in scenarios().values():
        for st in sc.starts:
            room, row, col, _ = st.rivals[st.subject]
            assert row in (0, 1), (sc.id, st.id)            # upper or mid floor of its room
            assert spec._floor_ok(room, row, col)


def test_subject_cells_are_among_the_twelve_new_training_ledge_cells():
    cells = new_training_cells()
    assert len(cells) == 12
    for sc in scenarios().values():
        for st in sc.starts:
            assert R.wc(*st.rivals[st.subject][:3]) in cells, (sc.id, st.id)


def test_other_rival_cells_come_from_the_new_cells_except_the_two_identify_decoys():
    cells = new_training_cells()
    outside = []
    for sc in scenarios().values():
        for st in sc.starts:
            other = "B" if st.subject == "A" else "A"
            c = R.wc(*st.rivals[other][:3])
            if c not in cells:
                outside.append((sc.id, st.id, c))
    assert [o[0] for o in outside] == ["I3L", "I3L"], outside   # disclosed: costs two pool cells


def test_guard_posts_are_new_inside_one_room_and_on_the_subjects_floor():
    old = H.old_posts()
    for sc in scenarios().values():
        for st in sc.starts:
            for name, (room, row, (c0, c1), _) in st.guards.items():
                post = (R.wc(room, row, c0)[1], R.wc(room, row, c0)[0], R.wc(room, row, c1)[0])
                assert post not in old, (st.id, name)
                assert R.wc(room, row, c1)[0] - R.wc(room, row, c0)[0] == c1 - c0   # one room
                assert room == st.rivals[st.subject][0] and row == st.rivals[st.subject][1]


def test_scenario_guard_posts_join_the_used_posts_of_the_h7_rule():
    used = H.used_posts()
    for sc in scenarios().values():
        for st in sc.starts:
            for (room, row, (c0, c1), _) in st.guards.values():
                assert (R.wc(room, row, c0)[1], R.wc(room, row, c0)[0], R.wc(room, row, c1)[0]) in used


def test_the_ledge_scenarios_are_not_in_the_old_tuning_file_or_the_frozen_h6():
    assert set(scenarios()).isdisjoint(set(manifest.load_tuning()))
    assert set(scenarios()).isdisjoint(set(manifest.load_heldout()))


def test_start_ids_are_unique_across_the_file():
    ids = [st.id for sc in scenarios().values() for st in sc.starts]
    assert len(ids) == len(set(ids)) == 8


@pytest.mark.parametrize("sid", [f"{k}{i}" for k in ("D1L", "B2L", "I3L", "F5L") for i in ("a", "b")])
def test_every_ledge_start_runs_in_the_engine_with_its_monitor(sid):
    from evaluation import monitors
    sc = scenarios()[sid[:-1]]
    st = next(s for s in sc.starts if s.id == sid)
    monitor = spec.make_monitor(sc, st)
    ep = spec.episode_factory(sc, st.id)()
    ep.reset(3)
    for frame in range(1, 91):
        for seat in ("A", "B"):
            ep.step(seat, "WAIT")
        ep.tick()
        monitor.observe(frame, monitors.extract_state(ep._duel.snapshot()))
    assert monitor.frames == 90 and monitor.result()["reason"]


def test_the_d1_scenarios_use_the_sight_reading():
    sc = scenarios()["D1L"]
    assert spec.make_monitor(sc, sc.starts[0]).on_screen == "sight"
    assert Counter(s.other_controller for s in sc.starts) == {"wait": 2}
