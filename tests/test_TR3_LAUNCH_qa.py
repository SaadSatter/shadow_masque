"""TR3-LAUNCH-qa (Gate 1, independent): the snapshot gate, the stop rule, the redistribution percentages and the
D6 command. Tiny stubs only (ppo.update stubbed, max_iters small, 20 frames). No training run, no heldout, no --live."""
from __future__ import annotations

import copy
import json
import subprocess
import sys

import numpy as np
import pytest

from agents.rl.encoder import MACRO_SLOTS, N_FEATURES
from tools.rl import env, ppo, snapshot_gate, train, train_tr3

SIZES = (N_FEATURES, 8, 8, len(MACRO_SLOTS))
RIG = MACRO_SLOTS.index("RIG_TRAP")
D6_MIX = ("baseline-4-spk1=20,baseline-disguise-spk1=15,baseline-weapon-spk4=20,"
          "baseline-lurk-spk1=20,snapshot=25")
D6_ARGV = ["--out", "tools/rl/logs/scroll-run-4", "--seed", "0", "--seconds", "5100", "--workers", "2",
           "--opponent-mix", D6_MIX, "--redistribute-no-snapshot", "--broad-eval-every", "25",
           "--broad-eval-seeds", "1"]


def _good():
    return ppo.actor_dict(ppo.init_params(SIZES, 11))


def _bad(fn):
    d = copy.deepcopy(_good())
    fn(d)
    return d


# ---------------------------------------------------------------- 5a: each check rejects its crafted snapshot
@pytest.mark.parametrize("label,fn,needle", [
    ("NaN first-layer weight", lambda d: d["layers"][0]["w"][3].__setitem__(2, float("nan")), "finite"),
    ("NaN last-layer weight", lambda d: d["layers"][2]["w"][1].__setitem__(4, float("nan")), "finite"),
    ("-inf bias", lambda d: d["layers"][0]["b"].__setitem__(0, float("-inf")), "finite"),
    ("NaN only in the RIG_TRAP output bias", lambda d: d["layers"][2]["b"].__setitem__(RIG, float("nan")), "finite"),
    ("transposed first layer",
     lambda d: d["layers"][0].__setitem__("w", [list(r) for r in zip(*d["layers"][0]["w"])]), "shape"),
    ("wrong hidden width", lambda d: d.__setitem__("sizes", [N_FEATURES, 16, 8, len(MACRO_SLOTS)]), "sizes"),
    ("extra layer", lambda d: d["layers"].append(copy.deepcopy(d["layers"][-1])), "layer"),
    ("bool weight", lambda d: d["layers"][0]["w"][0].__setitem__(0, True), "load"),
    ("None weight", lambda d: d["layers"][1]["w"][0].__setitem__(0, None), "load"),
    ("missing layers key", lambda d: d.pop("layers"), "load"),
    ("wrong format string", lambda d: d.__setitem__("format", "sm-ppo-mlp-2"), "format"),
])
def test_shape_and_finite_checks_reject(label, fn, needle):
    ok, reason = snapshot_gate.check_snapshot(_bad(fn), SIZES)
    assert (not ok) and needle in reason, (label, ok, reason)


def test_finite_weights_with_overflowing_logits_are_rejected_as_bad_logits():
    def f(d):
        for l in d["layers"]:                                 # every parameter finite; the saturating hidden
            l["w"] = [[1e308] * len(r) for r in l["w"]]       # layers feed the output sum, which overflows to inf
    d = _bad(f)
    assert all(np.isfinite(v) for l in d["layers"] for r in l["w"] for v in r)
    ok, reason = snapshot_gate.check_snapshot(d, SIZES)
    assert not ok and reason.startswith("policy"), reason


@pytest.mark.parametrize("junk", [None, 3, [], "x", {}, {"format": "sm-ppo-mlp-1"}])
def test_garbage_is_data_not_a_crash(junk):
    ok, reason = snapshot_gate.check_snapshot(junk, SIZES)
    assert not ok and reason


def test_valid_and_zero_weight_snapshots_are_admitted():
    assert snapshot_gate.check_snapshot(_good(), SIZES) == (True, "ok")
    z = _bad(lambda d: [l.update(w=[[0.0] * len(r) for r in l["w"]]) for l in d["layers"]])
    assert snapshot_gate.check_snapshot(z, SIZES)[0]


# ---------------------------------------------------------------- 5b: trainer wiring with tiny stubs
def _cfg(out, **kw):
    return train_tr3.TR3Config(out_dir=out, max_iters=kw.pop("max_iters", 8), max_frames=20, final_eval_seeds=0,
                               eval_episodes=0, workers=1, hidden=(8, 8), episodes_per_iter=2,
                               snapshot_every=kw.pop("snapshot_every", 5), diagnostics=False,
                               opponent_mix=(("baseline-4-spk1", 1.0), ("snapshot", 1.0)),
                               redistribute_no_snapshot=True, **kw)


def _stub(monkeypatch, corrupt):
    real = ppo.actor_dict
    st = {"u": 0}

    def upd(*a, **k):
        st["u"] += 1
        return {}

    def ad(params):
        d = real(params)
        if corrupt(st["u"]):
            d["layers"][2]["w"][0][1] = float("nan")
        return d
    monkeypatch.setattr(ppo, "update", upd)
    monkeypatch.setattr(ppo, "actor_dict", ad)


def _rows(p):
    return [json.loads(x) for x in (p / "log.jsonl").read_text().splitlines()]


def test_rejection_logs_invalid_fallback_never_redistributed(tmp_path, monkeypatch):
    _stub(monkeypatch, lambda u: u == 5)
    train.train(_cfg(tmp_path, max_iters=9))
    rows = _rows(tmp_path)
    for i, r in enumerate(rows, start=1):
        assert r["opponent_substituted"] == {}
        if i <= 5:                                    # normal pre-snapshot: redistributed only
            assert (r["opponent_redistributed"], r["opponent_invalid_fallback"]) == (2, 0)
        else:                                         # after the rejection: fallback only, never both
            assert (r["opponent_redistributed"], r["opponent_invalid_fallback"]) == (0, 2)
    assert rows[-1]["invalid_fallback_episodes_total"] == 8 and rows[-1]["snapshot_pool_size"] == 0


def test_stop_rule_n2_raises_and_exports_no_weights(tmp_path, monkeypatch):
    _stub(monkeypatch, lambda u: True)
    with pytest.raises(train.TrainingError, match="persistent snapshot validation failure"):
        train.train(_cfg(tmp_path, max_iters=40))
    s = json.loads((tmp_path / "summary.json").read_text())
    assert s["stopped"] == "snapshot_invalid_persistent" and s["updates"] == 10 and s["weights_sha256"] is None
    assert not (tmp_path / "weights.json").exists() and not (tmp_path / "weights.failed.json").exists()
    assert len((tmp_path / "snapshot_rejections.jsonl").read_text().splitlines()) == 2


def test_stop_rule_k15_exact_with_a_rare_snapshot_schedule(tmp_path, monkeypatch):
    _stub(monkeypatch, lambda u: True)
    with pytest.raises(train.TrainingError, match="no valid snapshot by update 15"):
        train.train(_cfg(tmp_path, max_iters=40, snapshot_every=1000))
    s = json.loads((tmp_path / "summary.json").read_text())
    assert s["updates"] == 15 and s["weights_sha256"] is None and not (tmp_path / "weights.json").exists()


def test_one_invalid_then_valid_does_not_stop(tmp_path, monkeypatch):
    _stub(monkeypatch, lambda u: u == 5)
    s = train.train(_cfg(tmp_path, max_iters=12))
    assert s["stopped"] == "max_iters" and s["snapshots_rejected"] == 1 and (tmp_path / "weights.json").exists()
    assert _rows(tmp_path)[-1]["snapshot_pool_size"] == 1                # the update-10 snapshot was admitted


# ---------------------------------------------------------------- 5c: redistribution percentages
def _shares(pool, n=40000):
    mix = (("baseline-4-spk1", 20.0), ("baseline-disguise-spk1", 15.0), ("baseline-weapon-spk4", 20.0),
           ("baseline-lurk-spk1", 20.0), ("snapshot", 25.0))
    cfg = train_tr3.TR3Config(opponent_mix=mix, episodes_per_iter=n, redistribute_no_snapshot=True)
    plans, counts, unavailable = train._plan(cfg, pool, np.random.default_rng(0), 0,
                                             np.random.default_rng(0 ^ train.MIX_STREAM_XOR))
    return {k: 100.0 * v / n for k, v in counts.items()}, unavailable


def test_pre_snapshot_percentages_are_26_67_20_26_67_26_67():
    sh, un = _shares([])
    assert un == {}
    for k, want in (("baseline-4-spk1", 26.67), ("baseline-disguise-spk1", 20.0), ("baseline-weapon-spk4", 26.67),
                    ("baseline-lurk-spk1", 26.67), ("snapshot", 0.0)):
        assert abs(sh[k] - want) < 0.8, (k, sh[k], want)
    for hist in ("baseline", "baseline-disguise", "baseline-weapon", "baseline-lurk"):
        assert sh.get(hist, 0) == 0, hist                                # no historical bot is ever drawn


def test_post_snapshot_percentages_are_20_15_20_20_25():
    sh, _ = _shares([{"format": "x"}])        # a non-empty pool; _plan only embeds it
    for k, want in (("baseline-4-spk1", 20), ("baseline-disguise-spk1", 15), ("baseline-weapon-spk4", 20),
                    ("baseline-lurk-spk1", 20), ("snapshot", 25)):
        assert abs(sh[k] - want) < 0.8, (k, sh[k], want)


# ---------------------------------------------------------------- 6: the D6 command
def test_d6_command_parses_to_the_stated_config():
    a = train_tr3.build_parser().parse_args(D6_ARGV)
    cfg = train_tr3.config_from_args(a)
    assert cfg.redistribute_no_snapshot is True and cfg.snapshot_integrity is True
    assert cfg.seed == 0 and cfg.total_seconds == 5100 and cfg.workers == 2
    assert cfg.broad_eval_every == 25 and cfg.broad_eval_seeds == 1
    assert [k for k, _ in cfg.opponent_mix] == ["baseline-4-spk1", "baseline-disguise-spk1", "baseline-weapon-spk4",
                                                "baseline-lurk-spk1", "snapshot"]
    assert [w for _, w in cfg.opponent_mix] == [20, 15, 20, 20, 25]
    train.validate_sampling(cfg)


def test_d6_cli_help_lists_the_flag():
    out = subprocess.run([sys.executable, "-m", "tools.rl.train_tr3", "--help"], capture_output=True, text=True)
    assert out.returncode == 0 and "--redistribute-no-snapshot" in out.stdout


def test_scripted_names_resolve_to_distinct_fresh_controllers_without_aliasing():
    kinds = ("baseline-4-spk1", "baseline-disguise-spk1", "baseline-weapon-spk4", "baseline-lurk-spk1")
    got = {}
    for kind in kinds:
        c1 = env.make_opponent(env.specialist_opponent(kind))
        c2 = env.make_opponent(env.specialist_opponent(kind))
        assert c1 is not c2, kind                                        # fresh per episode
        got[kind] = c1
    assert [c.name for c in got.values()] == list(kinds)                 # name == requested kind
    assert len({type(c).__module__ + "." + type(c).__name__ + c.name for c in got.values()}) == 4
    hist = env.make_opponent(env.specialist_opponent("baseline-lurk"))
    assert hist.name != got["baseline-lurk-spk1"].name                   # spk1 lurk is not the historical lurk
    assert "snapshot" not in env.SPK_KINDS                               # the fifth entry is the self-play pool
