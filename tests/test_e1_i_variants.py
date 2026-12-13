"""E1-I: R2 jitter generator and R3 noise wrapper (validation only, unrun except here)."""

from __future__ import annotations

import json
from collections import Counter

import pytest

from evaluation import controllers, e1_variants as V, spec

# world columns of the arena rooms are checked by V.rules_ok; this start is a legal one
RAW_START = {"id": "T-1", "rivals": {"A": [5, 0, 1, -1], "B": [2, 0, 2, 1]},
             "hearts": {"A": 3, "B": 3}, "disguised": {"A": False, "B": False}, "guards": {}}
FAR = frozenset({(9, 9, 9)})


def parsed(raw=RAW_START):
    return spec.parse_start(raw)


def keepout(**over):
    base = dict(s2=frozenset({(1, 0, 0)}), used=frozenset({(1, 0, 1)}), h7=FAR)
    base.update(over)
    return V.KeepOut(**base)


def test_the_keepout_must_be_supplied_complete_and_non_empty():
    for field in ("s2", "used", "h7"):
        with pytest.raises(V.JitterError, match="keep-out"):
            V.jitter_starts([parsed()], keepout(**{field: frozenset()}))
    with pytest.raises(V.JitterError, match="keep-out"):
        V.jitter_starts([parsed()], None)


def test_variants_move_one_rival_one_column_and_keep_the_rest():
    out = V.jitter_starts([parsed()], keepout())
    assert out and all(v.parent == "T-1" for v in out)
    for v in out:
        diffs = [s for s in "AB" if v.start.rivals[s] != parsed().rivals[s]]
        assert len(diffs) == 1 and diffs == [v.seat]
        d = diffs[0]
        assert abs(v.start.rivals[d][2] - parsed().rivals[d][2]) == 1
        assert v.start.rivals[d][:2] == parsed().rivals[d][:2] and v.start.rivals[d][3] == parsed().rivals[d][3]
        assert v.start.guards == parsed().guards and v.start.hearts == parsed().hearts
    assert len({v.start.id for v in out}) == len(out) and all(v.start.id.startswith("T-1-j") for v in out)


def test_every_variant_is_a_legal_start():
    for v in V.jitter_starts([parsed()], keepout()):
        spec.validate_start(v.start)


@pytest.mark.parametrize("which", ["s2", "used", "h7"])
def test_each_keepout_set_blocks_its_cells_and_lists_the_rejection(which):
    base = V.jitter_report([parsed()], keepout())
    cell = base["variants"][0].start.rivals[base["variants"][0].seat][:3]
    res = V.jitter_report([parsed()], keepout(**{which: frozenset({cell})}))
    assert all(v.start.rivals[v.seat][:3] != cell for v in res["variants"])
    assert any(r["cell"] == cell and r["reason"] == f"{which} keep-out" for r in res["rejected"])
    assert len(res["variants"]) == len(base["variants"]) - 1


def test_verify_variants_fails_closed_on_a_violation():
    out = V.jitter_starts([parsed()], keepout())
    V.verify_variants(out, keepout())                                  # clean: no raise
    bad = keepout(h7=frozenset({out[0].start.rivals[out[0].seat][:3]}))
    with pytest.raises(V.JitterError, match="keep-out"):
        V.verify_variants(out, bad)


def test_the_rival_separation_and_guard_distance_rules_still_hold():
    # world separation must stay >= 9 columns and a guard span >= 5 columns from a rival (#165)
    for v in V.jitter_starts([parsed()], keepout()):
        assert V.rules_ok(v.start)
    close = spec.parse_start({**RAW_START, "id": "T-2", "rivals": {"A": [2, 0, 2, 1], "B": [2, 0, 4, -1]}})
    assert not V.rules_ok(close)
    guarded = {**RAW_START, "id": "T-3", "guards": {"g1": [5, 0, [6, 8], -1]}}
    assert V.rules_ok(spec.parse_start({**guarded, "rivals": {"A": [5, 0, 1, -1], "B": [2, 0, 2, 1]}}))
    assert not V.rules_ok(spec.parse_start({**guarded, "rivals": {"A": [5, 0, 2, -1], "B": [2, 0, 2, 1]}}))


def test_leaving_the_room_is_rejected():
    raw = {**RAW_START, "rivals": {"A": [5, 0, 0, 1], "B": [2, 0, 2, 1]}}
    res = V.jitter_report([spec.parse_start(raw)], keepout())
    assert any(r["reason"] == "leaves room" for r in res["rejected"])


def test_the_generated_file_parses_is_marked_validation_only_and_has_parents():
    doc = V.jitter_file([parsed()], keepout(), source="V7-test")
    assert doc["split"] == "tuning" and "validation only" in doc["scenarios"][0]["definition"]
    assert spec.parse_scenarios(doc)
    assert all(s["parent"] == "T-1" for s in doc["scenarios"][0]["starts"])


def test_the_generator_is_deterministic():
    a = V.jitter_file([parsed()], keepout(), source="x")
    assert json.dumps(a, sort_keys=True) == json.dumps(V.jitter_file([parsed()], keepout(), source="x"),
                                                       sort_keys=True)


def test_the_module_never_reads_a_heldout_file():
    import inspect
    src = inspect.getsource(V)
    assert "heldout" not in src.replace("held-out", "") and "open(" not in src and "read_text" not in src


# ---- R3 noise ------------------------------------------------------------------------------------
class Always:
    kind = "scripted"
    name = "inner"

    def __init__(self):
        self.calls = 0
        self.resets = []

    def reset(self, seed):
        self.resets.append(seed)

    def decide(self, observation, legal):
        self.calls += 1
        return "WAIT"


LEGAL = ("WAIT", "STEP_LEFT", "STEP_RIGHT", "STRIKE", "FLEE")


def test_noise_is_fixed_at_five_percent_and_cannot_be_tuned():
    assert V.NOISE_E == 0.05
    with pytest.raises(ValueError, match="fixed"):
        V.NoisyController(Always(), e=0.10, seed=1)


def test_noise_replaces_about_five_percent_of_decisions_with_legal_inputs():
    n = V.NoisyController(Always(), seed=7)
    n.reset(0)
    picks = Counter(n.decide({}, LEGAL) for _ in range(4000))
    changed = 4000 - picks["WAIT"]
    assert set(picks) <= set(LEGAL)
    assert 0.02 < changed / 4000 < 0.07        # about e * (1 - 1/5) = 0.04


def test_noise_is_reproducible_from_its_seed_and_differs_between_seeds():
    def run(seed):
        n = V.NoisyController(Always(), seed=seed)
        n.reset(0)
        return [n.decide({}, LEGAL) for _ in range(500)]
    assert run(3) == run(3) and run(3) != run(4)


def test_reset_restarts_the_noise_stream():
    n = V.NoisyController(Always(), seed=3)
    n.reset(0)
    a = [n.decide({}, LEGAL) for _ in range(200)]
    n.reset(0)
    assert a == [n.decide({}, LEGAL) for _ in range(200)]


def test_the_inner_controller_is_always_consulted_and_reset():
    inner = Always()
    n = V.NoisyController(inner, seed=1)
    n.reset(9)
    for _ in range(50):
        n.decide({}, LEGAL)
    assert inner.calls == 50 and inner.resets == [9]


def test_the_wrapper_is_labelled_and_described():
    n = V.NoisyController(Always(), seed=1)
    assert n.name == "inner+noise0.05" and n.kind == "scripted" and n.noise_e == 0.05
    assert controllers.describe(n)["name"] == "inner+noise0.05"


def test_a_single_legal_input_is_returned_unchanged():
    n = V.NoisyController(Always(), seed=1)
    n.reset(0)
    assert {n.decide({}, ("WAIT",)) for _ in range(100)} == {"WAIT"}


def test_noise_seed_derives_from_the_key_row_and_seat_only():
    a = V.noise_seed(b"k" * 32, "row1", "A")
    assert a == V.noise_seed(b"k" * 32, "row1", "A")
    assert a != V.noise_seed(b"k" * 32, "row1", "B") and a != V.noise_seed(b"j" * 32, "row1", "A")
    assert isinstance(a, int)


def test_the_noise_wrapper_is_built_through_the_controller_registry():
    inner = controllers.build("scripted")
    n = controllers.build_noisy(inner, seed=5)
    assert isinstance(n, V.NoisyController) and n.name.endswith("+noise0.05")
