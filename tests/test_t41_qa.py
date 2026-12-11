"""T41 Gate 1 (QA): independent checks of the encoder boundary, the weights guard and the H7 rule.

Written by QA, not by the Tech Lead. Nothing here trains, generates H7 data or calls a model.
"""

from __future__ import annotations

import copy
import hashlib
import math
import random
import warnings

import pytest

from agents.rl import policy as pol
from agents.rl.encoder import N_FEATURES, Encoder
from evaluation import h7_decision as D
from pop.versus import arena_episode

KEEP = {"view", "tiles", "edges", "me", "figures", "swords", "suspicion"}


def _drive(seed, seat, frames=900):
    """A real engine, random legal inputs on both seats, so the window really scrolls."""
    ep, rng = arena_episode(seed), random.Random(seed)
    out = []
    for f in range(frames):
        if f % 6 == 0:
            for s in "AB":
                legal = ep.legal_actions(s)
                if legal:
                    ep.step(s, rng.choice(legal))
            out.append((ep.observe(seat), tuple(ep.legal_actions(seat))))
        ep.tick()
        if ep.outcome()["status"] == "terminal":
            break
    return out


@pytest.mark.parametrize("seat", ["A", "B"])
# RC4-DK-r1 (#290.2): seed 0 -> 1. Under the new dive kick, seed 0's random game ends at frame 107
# (A kicks at the end of a flip whose landing cell is spikes, and dies: R-V10 plus R-V-PT6a),
# 18 observations instead of 42, and seat B never leaves one window. The camera is unchanged.
@pytest.mark.parametrize("seed", [1, 3])
def test_encoder_depends_only_on_the_seats_own_observation_history_on_a_scrolling_game(seed, seat):
    hist = _drive(seed, seat)
    origins = {(o["view"]["left"], o["view"]["top"]) for o, _ in hist}
    assert len(origins) > 1, "the window never scrolled: this test would be vacuous"
    a, b = Encoder(), Encoder()
    for obs, legal in hist:
        stripped = {k: copy.deepcopy(v) for k, v in obs.items() if k in KEEP}
        xa = a.encode(obs, legal)
        assert len(xa) == N_FEATURES and all(math.isfinite(v) for v in xa)
        assert xa == b.encode(stripped, legal)


def test_changing_every_non_whitelisted_field_cannot_change_the_output():
    hist = _drive(1, "A", 300)
    a, b = Encoder(), Encoder()
    for obs, legal in hist:
        tweaked = copy.deepcopy(obs)
        for k in list(tweaked):
            if k not in KEEP:
                tweaked[k] = {"junk": 1} if isinstance(tweaked[k], dict) else "x"
        tweaked["seed"], tweaked["id"], tweaked["trap_owner"] = 99, "B", "A"
        assert a.encode(obs, legal) == b.encode(tweaked, legal)


def test_seed_does_not_leak_into_features():
    xs = []
    for seed in (0, 7):
        e, run = Encoder(), []
        ep = arena_episode(seed)
        for f in range(120):
            if f % 6 == 0:
                run.append(e.encode(ep.observe("B"), tuple(ep.legal_actions("B"))))
            ep.tick()
        xs.append(run)
    assert xs[0] == xs[1]


def test_without_view_the_encoder_fails_instead_of_guessing_a_position():
    obs, legal = _drive(0, "A", 12)[0]
    del obs["view"]
    with pytest.raises(KeyError):
        Encoder().encode(obs, legal)


def test_shipped_weights_file_is_unchanged_and_loads_with_the_warning_and_is_flagged():
    p = pol.SHIPPED_WEIGHTS
    before = p.read_bytes()
    assert hashlib.sha256(before).hexdigest() == pol.SHIPPED_SHA256
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        net = pol.load_net(p, pol.SHIPPED_SHA256)
    assert net.encoder_valid is False
    assert any("not valid for this encoder" in str(x.message) for x in w)
    assert p.read_bytes() == before


# ---- the H7 rule, re-derived here with its own Wilson ----------------------------------------
def _wil(score, n=16, z=1.959963984540054):
    p = score / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return c - h, c + h


def _rows(w, d, l):
    res = ["win"] * w + ["draw"] * d + ["loss"] * l
    return [{"start": f"s{i // 2}", "subject_seat": "AB"[i % 2], "result": r, "policy_errors": 0}
            for i, r in enumerate(res)]


def test_h7_rule_matches_an_independent_wilson_for_every_result_including_the_draw_cap():
    for w in range(17):
        for d in range(17 - w):
            l = 16 - w - d
            for ref in (-16, -8, -2, 0, 3, 8, 16):
                lo, hi = _wil(w + d / 2)
                if hi < 0.5:
                    want = "FAIL"
                elif w - l >= ref and lo >= 0.25 and w >= 4:
                    want = "ACCEPT"
                else:
                    want = "INCONCLUSIVE"
                rw = max(0, ref)
                rl = rw - ref
                got = D.decide(_rows(w, d, l), _rows(rw, 16 - rw - rl, rl))["outcome"]
                assert got == want, (w, d, l, ref)


@pytest.mark.parametrize("w,d,l,want", [(0, 16, 0, "INCONCLUSIVE"), (3, 10, 3, "INCONCLUSIVE"),
                                        (4, 8, 4, "ACCEPT"), (4, 6, 6, "INCONCLUSIVE")])
def test_h7_draw_cap_examples_against_a_zero_reference(w, d, l, want):
    assert D.decide(_rows(w, d, l), _rows(8, 0, 8))["outcome"] == want


def test_h7_error_or_abort_beats_any_score_and_mismatched_reference_is_refused():
    bad = _rows(16, 0, 0)
    bad[3]["policy_errors"] = 1
    assert D.decide(bad, _rows(8, 0, 8))["outcome"] == "FAIL"
    other = _rows(8, 0, 8)
    other[0]["start"] = "zz"
    with pytest.raises(D.ProtocolError):
        D.decide(_rows(8, 0, 8), other)
    with pytest.raises(D.ProtocolError):
        D.decide(_rows(8, 0, 8)[:15], _rows(8, 0, 8))


def test_completion_floor_numbers_equal_decision_186():
    from tools.rl import completion as C
    assert (C.MIN_UPDATES, C.MIN_STEPS, C.SIGNAL_WINDOW, C.WALL_CAP_SECONDS) == (100, 50_000, 20, 5100)
    base = {"stopped": "max_iters", "policy_errors": 0, "weights_sha256": "x",
            "final_check_vs_baseline_tuning_pure_python": {"failed": False}}
    log = [{"train_win_rate_vs_baseline": 0.2 if i < 20 else 0.6, "policy_errors": 0}
           for i in range(100)]
    assert C.assess({**base, "updates": 100, "steps": 50_000}, log)["successful"] is True
    assert C.assess({**base, "updates": 99, "steps": 50_000}, log)["successful"] is False
    assert C.assess({**base, "updates": 100, "steps": 49_999}, log)["successful"] is False
    flat = [{"train_win_rate_vs_baseline": 0.4, "policy_errors": 0} for _ in range(100)]
    assert C.assess({**base, "updates": 100, "steps": 50_000}, flat)["successful"] is False
    assert C.assess({**base, "stopped": "policy_error", "updates": 100, "steps": 50_000},
                    log)["successful"] is False
