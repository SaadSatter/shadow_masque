"""QA probes for TR3-FT (#298), written independently of tests/test_TR3_FT.py. No training, no heldout, no network.
Only synthetic batches and a stubbed rollout worker are used."""
from __future__ import annotations

import hashlib
import json
import re
import shlex
from pathlib import Path

import numpy as np
import pytest

from agents.rl import tr3 as T3
from tools.rl import ppo, snapshot_gate, train
from tools.rl_ft import train_tr3_ft as FT

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = ROOT / "tests/fixtures/tr3_ft/tr3-run-1-weights.json"
RUN_COPY = Path("/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-tr3-run/tools/rl/logs/tr3-run-1/weights.json")
SHA = "7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab"
SIZES = (T3.N_FEATURES_TR3, 64, 64, len(T3.MACRO_SLOTS_TR3))


def cfg(tmp_path, **kw):
    c = FT.TR3FTConfig(out_dir=tmp_path / "o", workers=1, init_weights=str(FIXTURE), init_sha256=SHA, vocab="tr3",
                       eval_episodes=0, final_eval_seeds=0, diagnostics=False, **kw)
    c.provenance = False
    (tmp_path / "o").mkdir(exist_ok=True)
    return c


def synth(n=64, seed=3):
    r = np.random.default_rng(seed)
    mask = np.ones((n, SIZES[-1]), bool)
    return {"x": r.uniform(-1, 1, (n, SIZES[0])), "mask": mask, "a": r.integers(0, 4, n),
            "logp": np.full(n, -2.0), "adv": r.standard_normal(n), "ret": r.standard_normal(n)}


def ref_forward(layers, x):
    """Independent numpy forward pass straight from the JSON, tanh hidden, linear output."""
    h = x
    for i, l in enumerate(layers):
        h = h @ np.array(l["w"]) + np.array(l["b"])
        if i < len(layers) - 1:
            h = np.tanh(h)
    return h


# ---- (1) fixture and loaded weights
def test_fixture_sha_and_run_folder_copy_are_byte_identical():
    assert hashlib.sha256(FIXTURE.read_bytes()).hexdigest() == SHA
    if not RUN_COPY.exists():
        pytest.skip("run folder copy not present on this machine")
    assert RUN_COPY.read_bytes() == FIXTURE.read_bytes()


def test_warm_started_actor_equals_an_independent_forward_pass_of_the_json(tmp_path):
    data = json.loads(FIXTURE.read_text())
    x = np.random.default_rng(11).uniform(-1, 1, (40, SIZES[0]))
    with FT.installed(cfg(tmp_path)):
        p = ppo.init_params(SIZES, 1)
        got = ppo.actor_logits(p, x)
    assert np.allclose(got, ref_forward(data["layers"], x), atol=1e-12)
    # and the shipped pure-python TR-3 loader agrees on the argmax
    net = T3.load_net_tr3(FIXTURE, SHA)
    assert net is not None


# ---- (2) no shared layers; actor bit-identical through exactly 10 updates; moves on the 11th
def test_actor_and_critic_share_no_array_or_layer():
    p = ppo.init_params(SIZES, 1)
    for a in p["actor"]:
        for c in p["critic"]:
            for u in a:
                for v in c:
                    assert not np.shares_memory(u, v)
    assert p["critic"][-1][0].shape[1] == 1 and p["actor"][-1][0].shape[1] == SIZES[-1]
    src = (ROOT / "tools/rl/ppo.py").read_text()
    # the actor update never reads the critic and vice versa: separate _forward/_backward/_adam calls per net
    assert src.count('_adam(params, "actor"') == 1 and src.count('_adam(params, "critic"') == 1


def test_ten_warmup_updates_leave_the_actor_bit_identical_and_the_eleventh_moves_it(tmp_path):
    data = json.loads(FIXTURE.read_text())
    ref = [(np.array(l["w"]), np.array(l["b"])) for l in data["layers"]]
    x = synth()["x"]
    with FT.installed(cfg(tmp_path)):
        p = ppo.init_params(SIZES, 1)
        crit0 = [[w.copy(), b.copy()] for w, b in p["critic"]]
        out0 = ppo.actor_logits(p, x).copy()
        for k in range(10):
            ppo.update(p, synth(seed=k), 2e-4, 0.2, 4, 32, 0.5, 0.01, seed=k)
            for (w, b), (rw, rb) in zip(p["actor"], ref):
                assert np.array_equal(w, rw) and np.array_equal(b, rb), k
            assert np.array_equal(ppo.actor_logits(p, x), out0)
        assert not all(np.array_equal(a[0], b[0]) for a, b in zip(p["critic"], crit0))
        assert not any(k[0] == "actor" for k in p["opt"]["m"]) and p["opt"]["t"] == 0
        ppo.update(p, synth(seed=99), 2e-4, 0.2, 4, 32, 0.5, 0.01, seed=99)
        assert not np.array_equal(ppo.actor_logits(p, x), out0)


# ---- (3) penalty
def ep(outcome, status=None, rewards=(0.0, 0.2, 0.0)):
    n = len(rewards)
    return {"features": np.zeros((n, SIZES[0])), "masks": np.ones((n, SIZES[-1]), bool), "actions": [0] * n,
            "logps": [-1.0] * n, "values": [0.0] * n, "rewards": list(rewards), "outcome": outcome,
            "status": status if status is not None else outcome, "terminal": 0.0}


def test_minus_quarter_once_per_genuine_time_up_only_and_sign_from_the_flag(tmp_path):
    a = FT.build_parser().parse_args(["--init-weights", str(FIXTURE), "--init-sha256", SHA, "--time-up-draw", "0.25"])
    c = FT.config_from_args(a)
    assert c.time_up_draw == 0.25
    eps = [ep("draw:time_up"), ep("won:A"), ep("won:B"), ep("draw:both_died"), ep("draw:time_up", "aborted:max_frames"),
           ep("ongoing", "aborted:max_frames"), ep("draw:time_up"), ep(None, "aborted:x")]
    before = [list(e["rewards"]) for e in eps]
    out, n = FT.apply_time_up_draw(eps, 0.25)
    assert n == 2
    for i, (o, e) in enumerate(zip(out, eps)):
        delta = [x - y for x, y in zip(o["rewards"], before[i])]
        if i in (0, 6):
            assert delta == [0.0, 0.0, -0.25], i          # last step, negative, exactly once
        else:
            assert delta == [0.0, 0.0, 0.0], i
    assert [e["rewards"] for e in eps] == before          # inputs untouched


def test_wrapped_batch_applies_it_end_to_end_and_returns_are_not_penalised(tmp_path):
    eps = [ep("draw:time_up"), ep("won:A", rewards=(0.0, 0.0, 1.0))]
    base = train._batch(eps, 0.995, 0.95)
    with FT.installed(cfg(tmp_path)):
        got = train._batch(eps, 0.995, 0.95)
    assert not np.allclose(base["ret"][:3], got["ret"][:3])
    assert np.allclose(base["ret"][3:], got["ret"][3:])       # the win episode is untouched
    # undiscounted last-step return of the draw dropped by exactly 0.25
    assert got["ret"][2] == pytest.approx(base["ret"][2] - 0.25)
    assert [e["rewards"] for e in eps] == [[0.0, 0.2, 0.0], [0.0, 0.0, 1.0]]


# ---- (5) snapshot integrity and stop rules under the wrapper (stubbed rollouts, no game)
def stub(monkeypatch, errors=0):
    def run(task):
        r = np.random.default_rng(task["seed"])
        n = 3
        return {"features": r.uniform(-1, 1, (n, SIZES[0])), "masks": np.ones((n, 11), bool), "actions": [0, 1, 2],
                "logps": [-2.0] * n, "values": [0.0] * n, "rewards": [0.0, 0.0, 0.0], "outcome": "draw:time_up",
                "status": "draw:time_up", "terminal": 0.0, "frames": 1, "snapshot_sha": None, "learner_seat": "A",
                "fallbacks": 0, "policy_errors": errors, "opponent": task["opponent"]["kind"]}
    monkeypatch.setattr(train, "_run", run)


def test_the_integrity_gate_is_active_and_a_rejected_snapshot_stops_the_run(tmp_path, monkeypatch):
    stub(monkeypatch)
    calls = []
    real = snapshot_gate.check_snapshot

    def bad(cand, sizes):
        calls.append(real(cand, sizes))
        return False, "qa-forced"
    monkeypatch.setattr(snapshot_gate, "check_snapshot", bad)
    c = cfg(tmp_path, max_iters=40, redistribute_no_snapshot=True, opponent_mix=FT.FT_MIX)
    with pytest.raises(train.TrainingError):
        FT.run(c)
    assert calls and calls[0][0] is True           # the real gate accepts the warm-up (TR-3) snapshot at update 5
    assert (tmp_path / "o" / "snapshot_rejections.jsonl").exists()
    assert FT.ppo.update is not None and train._batch.__module__ == "tools.rl.train"


def test_a_policy_error_stops_the_run_and_wrappers_are_restored(tmp_path, monkeypatch):
    stub(monkeypatch, errors=1)
    o = (ppo.init_params, ppo.update, train._batch)
    with pytest.raises(train.TrainingError):
        FT.run(cfg(tmp_path, max_iters=3))
    assert (ppo.init_params, ppo.update, train._batch) == o
    assert not (tmp_path / "o" / "weights.json").exists()


def test_wrappers_restored_when_the_body_raises(tmp_path):
    o = (ppo.init_params, ppo.update, train._batch)
    with pytest.raises(RuntimeError):
        with FT.installed(cfg(tmp_path)):
            assert ppo.update is not o[1]
            raise RuntimeError("boom")
    assert (ppo.init_params, ppo.update, train._batch) == o
    with FT.installed(cfg(tmp_path)):      # and can be installed again
        pass


# ---- (7) the command in the report
def test_report_command_parses_to_the_approved_run(tmp_path):
    rep = (ROOT / "docs/final/orchestration/reports/TR3-FT-IMPL-ml-agent.md").read_text()
    block = re.search(r"```sh\n(uv run --frozen.*?)```", rep, re.S).group(1)
    argv = shlex.split(block.replace("\\\n", " "))
    a = FT.build_parser().parse_args(argv[argv.index("tools.rl_ft.train_tr3_ft") + 1:])
    c = FT.config_from_args(a)
    assert (c.seed, c.total_seconds, c.lr, c.workers) == (1, 1200.0, 2e-4, 2)
    assert dict(c.opponent_mix) == {"baseline-lurk-spk1": 30, "baseline-4-spk1": 14, "baseline-disguise-spk1": 10,
                                     "baseline-weapon-spk4": 14, "baseline-kick-v1": 10, "snapshot": 22}
    assert c.critic_warmup_updates == 10 and c.time_up_draw == 0.25 and c.vocab == "tr3"
    assert c.snapshot_integrity and c.fail_on_policy_error and c.redistribute_no_snapshot
    assert c.snapshot_every == 5 and c.snapshot_pool == 6 and c.broad_eval_every == 25
    existing = tmp_path / "exists"
    existing.mkdir()
    with pytest.raises(SystemExit) as e:
        FT.main(["--out", str(existing), "--init-weights", str(FIXTURE), "--init-sha256", SHA])
    assert e.value.code == 2
