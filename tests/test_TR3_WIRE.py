"""TR3-WIRE: the TR-3 vocabulary (263 features, 11 macros) and the kicker wired through env, train, ppo, the
snapshot gate and the criteria; TR-2 stays the default and byte-identical in behaviour. No training: the only
trainer call is `max_iters=0` on a temporary directory (investigation limit F6), and no optimiser step is taken."""
from __future__ import annotations

import hashlib
import json
import re
import shlex
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from agents.rl import encoder as E1
from agents.rl import tr3 as T3
from evaluation import tr3_criteria as C
from evaluation import tr3_thresholds as TH
from tools.rl import env, ppo, snapshot_gate, train, train_tr3

ROOT = Path(__file__).resolve().parent.parent
TR3_SIZES = (T3.N_FEATURES_TR3, 64, 64, len(T3.MACRO_SLOTS_TR3))
TR2_SIZES = (E1.N_FEATURES, 64, 64, len(E1.MACRO_SLOTS))
STARTS = env.TRAIN_STARTS[0]
D6_MIX = ("baseline-4-spk1=15,baseline-disguise-spk1=11,baseline-weapon-spk4=15,baseline-lurk-spk1=14,"
          "baseline-kick-v1=20,snapshot=25")


def _params(sizes, seed=0, bias_big=None):
    p = ppo.init_params(sizes, seed)
    if bias_big is not None:
        w, b = p["actor"][-1]
        b[:] = 0.0
        b[bias_big] = 6.0                      # a net that (almost) always picks one macro
    return p


def _play(params, opp, seed=3, frames=420, **k):
    return env.play_episode(params, opp, STARTS, seed, "A", 1, max_frames=frames, diagnostics=False, **k)


# ------------------------------------------------------------------ 1. vocabulary through env
def test_a_tr3_net_plays_with_263_features_and_11_slots_against_every_scripted_kind():
    kinds = list(env.SPK_KINDS) + list(env.KICK_KINDS) + ["baseline"]
    for kind in kinds:
        ep = _play(_params(TR3_SIZES), env.baseline_opponent() if kind == "baseline" else env.specialist_opponent(kind))
        assert ep["policy_errors"] == 0, kind
        assert ep["features"].shape[1:] == (263,) and ep["masks"].shape[1:] == (11,), kind
        assert ep["actions"] and max(ep["actions"]) < 11


def test_the_tr3_learner_can_pick_throw_and_kick_and_they_reach_the_game():
    for slot in ("THROW", "KICK"):
        a = T3.MACRO_SLOTS_TR3.index(slot)
        ep = _play(_params(TR3_SIZES, bias_big=a), env.specialist_opponent("baseline-4-spk1"), frames=900)
        assert ep["policy_errors"] == 0
        assert (not ep["masks"][:, a].any()) or a in ep["actions"], slot     # chosen whenever the mask allows it


def test_rig_trap_stays_masked_in_the_tr3_mask_and_features():
    ep = _play(_params(TR3_SIZES), env.specialist_opponent("baseline-4-spk1"), frames=600)
    rig = T3.MACRO_SLOTS_TR3.index("RIG_TRAP")
    assert not ep["masks"][:, rig].any() and rig not in ep["actions"]


def test_tr2_params_keep_the_251_feature_9_slot_path():
    ep = _play(_params(TR2_SIZES), env.baseline_opponent())
    assert ep["features"].shape[1:] == (251,) and ep["masks"].shape[1:] == (9,) and ep["policy_errors"] == 0
    assert env.vocab_for(TR2_SIZES) is T3.VOCAB_TR2 and env.vocab_for(TR3_SIZES) is T3.VOCAB_TR3


def test_an_empty_tr3_episode_has_tr3_shaped_arrays(monkeypatch):
    def boom(self, obs, legal, status):
        raise RuntimeError("no step is ever recorded")
    monkeypatch.setattr(env.TrainPolicy, "_choose", boom)           # every decision errors -> no transitions
    ep = _play(_params(TR3_SIZES), env.baseline_opponent(), frames=60)
    assert ep["features"].shape == (0, 263) and ep["masks"].shape == (0, 11) and ep["policy_errors"] > 0


def _git_archive(sha, dest):
    # G4-RC (decision #323): the same `git archive | tar -x` pipe, without a shell.
    ga = subprocess.Popen(["git", "archive", sha], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    tar = subprocess.Popen(["tar", "-x", "-C", str(dest)], stdin=ga.stdout, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE)
    ga.stdout.close()                       # tar sees EOF when git archive ends
    tar.communicate()
    ga.wait()
    ga.stderr.close()
    if ga.returncode != 0 or tar.returncode != 0:
        pytest.skip(f"{sha} not available")


_EP_DIGEST = """
import hashlib, json, sys
sys.path.insert(0, sys.argv[1])
from tools.rl import env, ppo
from agents.rl.encoder import N_FEATURES, MACRO_SLOTS
out = []
for kind in ("baseline", "baseline-weapon"):
    p = ppo.init_params((N_FEATURES, 64, 64, len(MACRO_SLOTS)), 7)
    ep = env.play_episode(p, env.baseline_opponent() if kind == "baseline" else env.specialist_opponent(kind),
                          env.TRAIN_STARTS[1], 5, "B", 9, max_frames=600, diagnostics=True)
    out.append([ep["actions"], ep["logps"], ep["rewards"], ep["snapshot_sha"], ep["trace_sha256"],
                hashlib.sha256(ep["features"].tobytes()).hexdigest(), ep["diag"]])
print(hashlib.sha256(json.dumps(out, sort_keys=True, default=str).encode()).hexdigest())
"""


def test_tr2_rollouts_are_identical_to_the_pre_wiring_trainer(tmp_path):
    """The same TR-2 episodes (actions, log-probs, rewards, features, traces, diagnostics) before and after."""
    old = tmp_path / "old"
    old.mkdir()
    _git_archive("acb9bd5", old)
    script = tmp_path / "digest.py"
    script.write_text(_EP_DIGEST)

    def digest(root):
        r = subprocess.run([sys.executable, str(script), str(root)], capture_output=True, text=True, cwd=root)
        assert r.returncode == 0, r.stderr[-800:]
        return r.stdout.strip()
    assert digest(old) == digest(ROOT)


# ------------------------------------------------------------------ snapshot opponents and the gate
def test_a_tr3_snapshot_opponent_is_a_tr3_controller_and_plays_clean():
    snap = ppo.actor_dict(_params(TR3_SIZES, 2), T3.MACRO_SLOTS_TR3)
    ctrl = env.make_opponent(env.snapshot_opponent(snap))
    assert isinstance(ctrl, T3.Tr3MacroController) and isinstance(ctrl.policy, T3.PolicyMacroTR3)
    ep = _play(_params(TR3_SIZES, 1), env.snapshot_opponent(snap), frames=600)
    assert ep["policy_errors"] == 0


def test_a_tr2_snapshot_opponent_is_still_the_stock_controller():
    snap = ppo.actor_dict(_params(TR2_SIZES, 2))
    ctrl = env.make_opponent(env.snapshot_opponent(snap))
    assert type(ctrl).__name__ == "MacroController" and type(ctrl.policy).__name__ == "PolicyMacro"


def test_gate_probes_are_263_wide_and_11_slot_for_tr3_and_unchanged_for_tr2():
    xs, masks = snapshot_gate.probe_set("tr3")
    assert {len(x) for x in xs} == {263} and {len(m) for m in masks} == {11}
    rig = T3.MACRO_SLOTS_TR3.index("RIG_TRAP")
    assert not any(m[rig] for m in masks)
    assert any(m[T3.MACRO_SLOTS_TR3.index("THROW")] for m in masks) and any(
        m[T3.MACRO_SLOTS_TR3.index("KICK")] for m in masks)
    xs2, masks2 = snapshot_gate.probe_set()
    assert {len(x) for x in xs2} == {251} and {len(m) for m in masks2} == {9} and len(masks2) == 4


def test_gate_admits_a_valid_tr3_snapshot_and_refuses_the_wrong_widths_or_slots():
    good = ppo.actor_dict(_params(TR3_SIZES), T3.MACRO_SLOTS_TR3)
    assert snapshot_gate.check_snapshot(good, TR3_SIZES) == (True, "ok")
    tr2 = ppo.actor_dict(_params(TR2_SIZES))
    ok, why = snapshot_gate.check_snapshot(tr2, TR3_SIZES)
    assert not ok and why.startswith("macros")
    assert not snapshot_gate.check_snapshot(dict(good, macros=list(E1.MACRO_SLOTS)), TR3_SIZES)[0]
    bad = json.loads(json.dumps(good))
    bad["layers"][0]["w"][0][0] = float("nan")
    ok, why = snapshot_gate.check_snapshot(bad, TR3_SIZES)
    assert not ok and why.startswith("finite")
    assert snapshot_gate.check_snapshot(ppo.actor_dict(_params(TR2_SIZES)), TR2_SIZES) == (True, "ok")


def test_ppo_actor_dict_defaults_to_the_tr2_slots_and_takes_the_tr3_ones():
    assert ppo.actor_dict(_params(TR2_SIZES))["macros"] == list(E1.MACRO_SLOTS)
    d = ppo.actor_dict(_params(TR3_SIZES), T3.MACRO_SLOTS_TR3)
    assert d["macros"] == list(T3.MACRO_SLOTS_TR3) and d["features"] == 263 and d["sizes"][-1] == 11


# ------------------------------------------------------------------ 2. the kicker in the sampler
def _cfg(vocab="tr3", mix=D6_MIX, **k):
    return train_tr3.TR3Config(opponent_mix=train.parse_mix(mix), redistribute_no_snapshot=True, vocab=vocab,
                               workers=1, **k)


def test_validate_sampling_knows_the_kicker_only_for_tr3_and_the_mix_is_the_approved_one():
    train.validate_sampling(_cfg())
    with pytest.raises(ValueError, match="TR-3"):
        train.validate_sampling(_cfg(vocab="tr2"))
    with pytest.raises(ValueError):
        train.validate_sampling(_cfg(mix="baseline-4-spk1=1,nonsense=1"))
    assert dict(train.parse_mix(D6_MIX)) == {k: float(v) for k, v in T3.TR3_MIX.items()}
    assert sum(T3.TR3_MIX.values()) == 100.0


def test_plan_counts_the_kicker_and_redistributes_before_the_first_snapshot():
    cfg = _cfg(episodes_per_iter=400)
    rng2 = np.random.default_rng(cfg.seed ^ train.MIX_STREAM_XOR)
    plans, mix, unavailable = train._plan(cfg, [], np.random.default_rng(0), 0, rng2)
    assert mix["baseline-kick-v1"] > 0 and mix.get("snapshot", 0) == 0 and not unavailable
    assert sum(mix.values()) == 400
    assert abs(mix["baseline-kick-v1"] / 400 - 20 / 75) < 0.08          # 26.7 percent, as #292.2 / the TR3 report say
    snap = ppo.actor_dict(_params(TR3_SIZES), T3.MACRO_SLOTS_TR3)
    plans, mix, _ = train._plan(cfg, [snap], np.random.default_rng(0), 0, np.random.default_rng(1))
    assert mix["snapshot"] > 0 and abs(mix["baseline-kick-v1"] / 400 - 0.20) < 0.08


def test_the_kicker_opponent_is_built_fresh_and_is_the_real_bot():
    a, b = (env.make_opponent(env.specialist_opponent("baseline-kick-v1")) for _ in range(2))
    assert a is not b and a.name == T3.KICK_OPPONENT_KIND


def test_a_tr2_config_is_unchanged_by_the_wiring():
    d = train.asdict(train.TrainConfig())
    assert "vocab" not in d and "redistribute_no_snapshot" not in d
    assert train_tr3.TR3Config().vocab == "tr2"                    # nothing changes unless asked


def test_the_tr3_cli_defaults_to_tr3_and_can_be_switched_back():
    a = train_tr3.build_parser().parse_args(["--out", "x"])
    assert train_tr3.config_from_args(a).vocab == "tr3"
    a = train_tr3.build_parser().parse_args(["--out", "x", "--vocab", "tr2"])
    assert train_tr3.config_from_args(a).vocab == "tr2"
    assert "vocab" not in {x.dest for x in train.build_parser()._actions}      # tools.rl.train has no such flag


def test_a_zero_update_tr3_call_exports_an_11_slot_263_feature_actor_that_loads(tmp_path):
    """F6: `max_iters=0`, no optimiser step, a temporary directory. The exported file loads through the TR-3 loader
    (and the TR-2 loader refuses it)."""
    from agents.rl import policy
    out = tmp_path / "zero"
    s = train.train(_zero_cfg(out))
    assert s["updates"] == 0 and s["stopped"] == "max_iters"
    net = T3.load_net_tr3(out / "weights.json", s["weights_sha256"])
    assert tuple(net.sizes) == TR3_SIZES
    with pytest.raises(policy.WeightsError):
        policy.load_net(out / "weights.json", s["weights_sha256"])


def _zero_cfg(out):
    cfg = _cfg(max_iters=0, out_dir=out, final_eval_seeds=0, eval_episodes=0)
    cfg.provenance = False
    return cfg


def test_the_final_check_runs_the_tr3_policy_through_the_tr3_loader(tmp_path):
    out = tmp_path / "w"
    out.mkdir()
    sha = ppo.export_json(_params(TR3_SIZES), out / "weights.json", T3.MACRO_SLOTS_TR3)
    r = _tiny_final(out, sha)
    assert r["policy_errors"] == 0 and r["episodes"] == 1


def _tiny_final(out, sha):
    """final_check over a single combo (the real one plays 128 episodes): same code path, patched plan."""
    saved = (train.env.COMBOS, train.env.TRAIN_COMBOS)
    try:
        train.env.COMBOS = train.env.COMBOS[:1]
        train.env.TRAIN_COMBOS = [c for c in train.env.TRAIN_COMBOS if c[0] < len(train.env.TUNING_STARTS)][:0]
        return train.final_check(out / "weights.json", sha, 1, T3.VOCAB_TR3)
    finally:
        train.env.COMBOS, train.env.TRAIN_COMBOS = saved


def test_diagnostics_name_the_new_macros_and_keep_the_old_names():
    from tools.rl import diagnostics as D
    assert D.MACRO_SLOTS_TR3[9] == "THROW" and D.MACRO_SLOTS_TR3[10] == "KICK"
    assert D.MACRO_SLOTS_TR3[:9] == E1.MACRO_SLOTS


# ------------------------------------------------------------------ 3. KickMeter windows and the armed flag
def _duel(frames, hp_victim, down=False, sword="drawn", kick=False):
    rv = {"A": SimpleNamespace(attack={"kind": "kick"} if kick else None, knocked_down=0, sword="drawn",
                               kid=SimpleNamespace(hp=3)),
          "B": SimpleNamespace(attack=None, knocked_down=10 if down else 0, sword=sword,
                               kid=SimpleNamespace(hp=hp_victim))}
    return SimpleNamespace(frames=frames, rivals=rv, guards={})


def _feed(meter, ticks):
    for f, hp, down, sword, kick in ticks:
        meter.update(_duel(f, hp, down, sword, kick))


def test_hearts_lost_within_30_and_60_frames_are_counted_separately_with_the_armed_flag():
    m = T3.KickMeter()
    ticks = [(f, 3, False, "drawn", False) for f in range(0, 10)]
    ticks.append((10, 3, True, "none", True))           # the kick knocks the armed victim down (disarm same tick)
    ticks += [(f, 3, True, "none", False) for f in range(11, 21)]
    ticks += [(f, 2, False, "none", False) for f in range(21, 41)]       # heart lost at frame 21: inside both
    ticks += [(f, 1, False, "none", False) for f in range(41, 71)]       # heart lost at frame 41: 31 after, inside 60
    ticks += [(f, 0, False, "none", False) for f in range(71, 90)]       # frame 71: 61 after, inside neither
    _feed(m, ticks)
    c = m.counts["A"]
    assert c["kick_knockdowns"] == 1 and c["knockdowns_victim_armed"] == 1
    assert c["hearts_lost_30f"] == 1 and c["hearts_lost_60f"] == 2 and c["damage_after_kick"] == 2


def test_an_unarmed_victim_is_not_flagged_and_totals_carry_the_new_fields():
    m = T3.KickMeter()
    _feed(m, [(0, 3, False, "sheathed", False), (1, 3, True, "sheathed", True)])
    assert m.counts["A"]["kick_knockdowns"] == 1 and m.counts["A"]["knockdowns_victim_armed"] == 0
    assert {"hearts_lost_30f", "hearts_lost_60f", "knockdowns_victim_armed"} <= set(m.totals())


def test_the_meter_never_reaches_the_reward_or_a_seat():
    for rel in ("tools/rl/env.py", "tools/rl/train.py", "tools/rl/ppo.py", "tools/rl/snapshot_gate.py"):
        t = (ROOT / rel).read_text()
        assert not re.search(r"KickMeter|kick_knockdowns|metered_episode_factory|hearts_lost_", t), rel
    assert env.RewardConfig().shape(0, 0, False) == 0.0           # knockdown reward stays zero (#292.3)


# ------------------------------------------------------------------ 4. criteria
def test_the_kicker_is_a_labelled_training_only_stratum_outside_the_measured_cells():
    assert C.OPPONENTS["kick"][:3] == ("baseline-kick-v1", "v1", "train-only")
    assert "kick" not in C.MEASURED_NOW and "kick" not in TH.IN_KEYS + TH.OUT_KEYS
    assert len(C.games()) == 7744 and len(C.games(("kick",))) == 704
    assert callable(C.factory("kick"))


def test_the_criteria_run_plays_a_tr3_checkpoint_and_records_the_kick_counters(tmp_path):
    w = tmp_path / "w.json"
    sha = ppo.export_json(_params(TR3_SIZES), w, T3.MACRO_SLOTS_TR3)
    out = tmp_path / "rows.jsonl"
    try:
        assert C.run(str(w), sha, "wire-smoke", out, ["kick"], None, "tr3", 1) == 0
    finally:
        C.use_vocab("tr2")
    row = json.loads(out.read_text().splitlines()[0])
    assert row["vocab"] == "tr3" and row["policy_errors"] == 0 and row["opp_key"] == "kick"
    assert {"kick_attempts", "hearts_lost_30f", "hearts_lost_60f", "knockdowns_victim_armed"} <= set(row["kick_learner"])
    assert set(row["kick_opp"]) == set(row["kick_learner"])


def test_the_meter_does_not_change_the_game_in_the_criteria_run(tmp_path):
    w = tmp_path / "w.json"
    sha = ppo.export_json(_params(TR3_SIZES), w, T3.MACRO_SLOTS_TR3)
    out = tmp_path / "rows.jsonl"
    try:
        C.run(str(w), sha, "x", out, ["b4s1"], None, "tr3", 1)
    finally:
        C.use_vocab("tr2")
    row = json.loads(out.read_text().splitlines()[0])
    from evaluation import tr2_eval as T
    g = next(iter(C.games(("b4s1",))))
    T.OPPONENTS["b4s1"] = C.factory("b4s1")
    C.use_vocab("tr3")
    try:
        bare = T.play_game(g, C.load_checkpoint(str(w), sha, "tr3")[0], sha)
    finally:
        C.use_vocab("tr2")
    assert bare["state_hash"] == row["state_hash"] and bare["result"] == row["result"]


def test_a_tr2_checkpoint_still_goes_through_the_old_loader():
    net, sha = C.load_checkpoint(C.TR2_WEIGHTS, C.TR2_SHA)
    assert net.sizes[0] == 251 and sha == C.TR2_SHA
    with pytest.raises(Exception):
        C.load_checkpoint(C.TR2_WEIGHTS, C.TR2_SHA, "tr3")


def test_the_control_command_refuses_the_stale_file_and_plays_a_smoke(tmp_path):
    stale = Path(C.__file__).resolve().parent / "results" / "TR3-CRITERIA" / "tr2_control.jsonl"
    assert C.main(["control", "--out", str(stale)]) == 2
    out = tmp_path / "ctl.jsonl"
    assert C.main(["control", "--out", str(out), "--opps", "b4s1", "--max-games", "2"]) == 0
    rows = [json.loads(l) for l in out.read_text().splitlines()]
    assert len(rows) == 2 and {r["policy_label"] for r in rows} == {"tr2-control-rc4"}
    assert {r["weights_sha256"] for r in rows} == {C.TR2_SHA} and {r["vocab"] for r in rows} == {"tr2"}
    assert {r["engine"] for r in rows} == {C.FINAL_ENGINE}


def test_the_engine_in_the_protocol_is_the_last_commit_that_changed_pop():
    log = subprocess.run(["git", "log", "--abbrev=7", "--format=%h", "--", "pop"], cwd=ROOT, capture_output=True,
                         text=True).stdout.split()
    # SWEEP-FACE (#347, #350): 82af510 changed pop/versus.py after the freeze; the frozen evaluation
    # rows are labelled with the freeze engine, so that one commit is skipped here.
    # GUARD-DISARM (#351): 899c1f7 likewise.
    last = next((h for h in log if h not in ("82af510", "899c1f7")), "")
    if not last:
        pytest.skip("no git history")
    assert C.FINAL_ENGINE == last


# ------------------------------------------------------------------ C7 realised-mix check
def _rows(n_empty=5, n_full=40, seed=0, mix=None):
    rng = np.random.default_rng(seed)
    mix = mix or T3.TR3_MIX
    rows = []
    for u in range(1, n_empty + n_full + 1):
        empty = u <= n_empty
        e = TH.expected_shares(mix, empty)
        ks = list(e)
        draw = rng.multinomial(16, [e[k] for k in ks])
        rows.append({"update": u, "snapshot_pool_size": 0 if empty else 1,
                     "opponent_sampled": {k: int(c) for k, c in zip(ks, draw)}, "opponent_substituted": {},
                     "opponent_redistributed": 16 if empty else 0, "opponent_invalid_fallback": 0})
    return rows


def test_mix_check_passes_a_realised_draw_of_the_approved_mix():
    r = TH.mix_check(_rows(n_full=400))
    assert r["ok"], r["problems"]
    assert abs(r["phases"]["pool_empty"]["kinds"]["baseline-kick-v1"]["p"] - 20 / 75) < 1e-4


def test_mix_check_fails_on_the_old_mix_a_missing_kicker_a_substitution_or_bad_redistribution():
    old = {"baseline-4-spk1": 20, "baseline-disguise-spk1": 15, "baseline-weapon-spk4": 20,
           "baseline-lurk-spk1": 20, "snapshot": 25}
    assert not TH.mix_check(_rows(n_full=600, mix=old))["ok"]
    rows = _rows(n_full=400)
    for r in rows:
        r["opponent_sampled"]["baseline-kick-v1"] = 0
    assert not TH.mix_check(rows)["ok"]
    rows = _rows()
    rows[2]["opponent_substituted"] = {"snapshot": 1}
    assert any("substituted" in p for p in TH.mix_check(rows)["problems"])
    rows = _rows()
    rows[0]["opponent_redistributed"] = 0
    assert any("redistributed" in p for p in TH.mix_check(rows)["problems"])


def test_the_c7_text_names_the_new_mix():
    t = TH.derive(C.load([ROOT / "evaluation/results/TR3-CRITERIA/tr2_control.jsonl"]))["c7"]
    assert "15/11/15/14/20/25" in t and "20/14.7/20/18.7/26.7/0" in t


# ------------------------------------------------------------------ 5. the D6 command
def _command_from_report():
    p = ROOT / "docs/final/orchestration/reports/TR3-WIRE-ml.md"
    if not p.exists():
        pytest.skip("report not written yet")
    m = re.search(r"```sh\n(uv run [^`]*?python -m tools\.rl\.train_tr3[^`]*?)```", p.read_text())
    assert m, "the report must contain the D6 command in a ```sh block"
    return m.group(1).replace("\\\n", " ")


def test_the_d6_command_in_the_report_parses_with_the_new_mix_sizes_and_a_new_directory():
    toks = shlex.split(_command_from_report())
    args = toks[toks.index("tools.rl.train_tr3") + 1:]
    a = train_tr3.build_parser().parse_args(args)
    cfg = train_tr3.config_from_args(a)
    assert cfg.vocab == "tr3" and cfg.redistribute_no_snapshot and cfg.snapshot_integrity
    assert dict(cfg.opponent_mix) == {k: float(v) for k, v in T3.TR3_MIX.items()}
    assert cfg.hidden == (64, 64) and cfg.total_seconds == 5100.0 and cfg.workers == 2 and cfg.seed == 0
    assert not Path(ROOT / cfg.out_dir).exists() and "scroll-run-3" not in str(cfg.out_dir)
    assert train._vocab(cfg).n_features == 263 and len(train._vocab(cfg).slots) == 11
    train.validate_sampling(cfg)
