"""TR3-CRITERIA: derive the nine frozen thresholds from the TR-2 control, judge a candidate against them, check
replay determinism and build the protocol manifest. Pure functions over the rows written by
`evaluation.tr3_criteria`; no games are played here except by `replay`. Development starts only; no V7, no
heldout, no designated test opponent.

    python -m evaluation.tr3_thresholds derive CONTROL.jsonl
    python -m evaluation.tr3_thresholds manifest CONTROL.jsonl OUT.json [KICK.jsonl]  (writes OUT.json and OUT.json.sha256)
    python -m evaluation.tr3_thresholds kick KICK_CELL.jsonl                 (reported, ungated twelfth cell)
    python -m evaluation.tr3_thresholds judge CONTROL.jsonl CANDIDATE.jsonl  (mechanical C1..C6, C9 verdicts)
    python -m evaluation.tr3_thresholds replay CONTROL.jsonl                 (C8: same-seed replay, 5 games per opponent)

Rules (all comparisons TR-3 versus TR-2 on the SAME games; Wilson 95% intervals from `evaluation.stats`):
  C1  in-sample strength (greedy; in = b4-spk1, disguise-spk1, weapon-spk4, lurk-spk1; 256 games):
      Wilson LOWER bound of TR-3's win rate > Wilson UPPER bound of the control's  => `c1_min_wins`.
  C2  out-of-sample non-regression (greedy; out = weapon spk3/spk2/spk1 and the four historical bots; 448 games):
      TR-3 win rate >= control win rate - 0.05                                     => `c2_min_wins`.
      Weapon spk2/spk1 alone are reported, not gated.
  C3  spike deaths (greedy, all 704 games): TR-3 <= floor(control / 2)             => `c3_max_spike_deaths`.
  C4  weapon class (greedy, n = 64 each): wins vs spk4 and vs spk2 each >= ceil(Wilson LOWER bound of the
      control's rate x 64)                                                        => `c4_min_wins_spk4/spk2`.
  C5  stalemates (greedy, all 704): time-up draws <= control + floor(0.05 x 704)   => `c5_max_time_up`.
      Aborted games are counted separately and must be 0.
  C6  loss accounting (greedy, the `tuning` starts p00..p07, all 11 opponents, 352 games):
      losses <= control losses                                                     => `c6_max_losses`.
  C7  training integrity: `policy_errors` 0, no `weights.failed.json`, `checkpoint_chosen_by_score` false,
      completion verdict recorded; realised mix per phase within 4 binomial standard deviations of the expected
      share (updates 1-5: 20/14.7/20/18.7/26.7/0; update 6 on: 15/11/15/14/20/25; mix #292.2, kicker last before snapshot); `opponent_substituted` empty;
      `opponent_redistributed` == the episodes of that update while the snapshot pool is empty (updates 1-5) and 0 after
      (what `mix_check` compares; at 16 episodes per update that is 16 then 0). Not control-derived.
  C8  hidden information and determinism: 0 mismatches in same-seed replay (state hash equal) on 5 games per
      opponent cell; 76 key paths / 21-action vocabulary unchanged; source scan of the opponent kinds. 0 allowed.
  C9  guard-sweep loops (#283; a loop game has one guard knocked down >= 20 times WITH THE LEARNER's attack
      active on the onset frame or the frame before; any-cause and opponent-attributed counts are reported): TR-3's count of loop games
      <= the control's, greedy (704 games) and sampled (7,040 games) SEPARATELY             => `c9_max_loops_*`.
      Reported with it, never gated: rates with Wilson intervals, severity (max and median of affected games),
      time-up draws containing a loop, per-cell counts. A higher count is a C9 fail, reported to Saad; it does
      not by itself reject TR-3 on C1..C8.
Sampled-arm results for C1..C6 are reported, not gated (experimental arm, #202 D5).
"""

from __future__ import annotations

import hashlib
import json
import math
import statistics
import sys
from collections import Counter
from pathlib import Path

from evaluation import tr3_criteria as C
from evaluation.stats import wilson

ROOT = Path(__file__).resolve().parent.parent
IN_KEYS = ("b4s1", "diss1", "wpns4", "lurks1")
OUT_KEYS = ("wpns3", "wpns2", "wpns1", "b4", "dis", "wpn", "lurk")
C2_MARGIN = 0.05
C5_SLACK_RATE = 0.05


def _sel(rows, arm=None, keys=None, start=None):
    return [r for r in rows if (arm is None or r["arm"] == arm) and (keys is None or r["opp_key"] in keys)
            and (start is None or r["start_label"] == start)]


def _loop(r) -> bool:
    """A sweep-loop game for C9: one guard knocked down >= 20 times with the LEARNER's attack active (#283)."""
    return r["kd_guard_max_learner"] >= C.SWEEP_LOOP_MIN


def _wins(rows):
    return sum(r["result"] == "win" for r in rows)


def _min_wins_for_lower_above(n, bound):
    for k in range(n + 1):
        if wilson(k, n)[0] > bound:
            return k
    return None          # unattainable at this n


def derive(ctl) -> dict:
    gin, gout, gall = _sel(ctl, "G", IN_KEYS), _sel(ctl, "G", OUT_KEYS), _sel(ctl, "G")
    hi_in = wilson(_wins(gin), len(gin))[1]
    c4 = {}
    for name, key in (("spk4", "wpns4"), ("spk2", "wpns2")):
        rs = _sel(ctl, "G", (key,))
        c4[name] = math.ceil(wilson(_wins(rs), len(rs))[0] * len(rs) - 1e-9)
    sw = {m: sum(_loop(r) for r in _sel(ctl, a)) for m, a in (("greedy", "G"), ("sampled", "S1"))}
    return {
        "c1_min_wins": _min_wins_for_lower_above(len(gin), hi_in), "c1_n": len(gin),
        "c1_control_wins": _wins(gin), "c1_control_wilson_upper": round(hi_in, 4),
        "c2_min_wins": math.ceil((_wins(gout) / len(gout) - C2_MARGIN) * len(gout) - 1e-9), "c2_n": len(gout),
        "c2_control_wins": _wins(gout),
        "c3_max_spike_deaths": sum(r["learner_cause"] == "died:spikes" for r in gall) // 2, "c3_n": len(gall),
        "c3_control_spike_deaths": sum(r["learner_cause"] == "died:spikes" for r in gall),
        "c4_min_wins_spk4": c4["spk4"], "c4_min_wins_spk2": c4["spk2"], "c4_n_each": 64,
        "c5_max_time_up": sum(r["reason"] == "draw:time_up" for r in gall) + math.floor(C5_SLACK_RATE * len(gall)),
        "c5_control_time_up": sum(r["reason"] == "draw:time_up" for r in gall), "c5_max_aborted": 0,
        "c6_max_losses": sum(r["result"] == "loss" for r in _sel(ctl, "G", None, "tuning")),
        "c6_n": len(_sel(ctl, "G", None, "tuning")),
        "c7": "policy_errors 0; no weights.failed.json; checkpoint_chosen_by_score false; completion verdict recorded; "
              "realised mix within 4 binomial SD of 20/14.7/20/18.7/26.7/0 (pool empty) and 15/11/15/14/20/25 (pool non-empty), "
              "in the order b4-spk1/disguise-spk1/weapon-spk4/lurk-spk1/kick-v1/snapshot (#292.2); "
              "opponent_substituted empty; opponent_redistributed equals the episodes of the update while the snapshot pool is "
              "empty (updates 1-5) and 0 once it is not",
        "c8": "0 replay mismatches on 5 games per opponent cell; key paths/legal digests unchanged; source scan clean",
        "c9_max_loops_greedy": sw["greedy"], "c9_max_loops_sampled": sw["sampled"],
        "c9_n_greedy": len(_sel(ctl, "G")), "c9_n_sampled": len(_sel(ctl, "S1")),
    }


def judge(ctl, cand) -> dict:
    t = derive(ctl)
    g = lambda keys=None, start=None: _sel(cand, "G", keys, start)          # noqa: E731
    ok = {}
    ok["C1"] = (_wins(g(IN_KEYS)) >= t["c1_min_wins"]) if t["c1_min_wins"] is not None else False
    ok["C2"] = _wins(g(OUT_KEYS)) >= t["c2_min_wins"]
    ok["C3"] = sum(r["learner_cause"] == "died:spikes" for r in g()) <= t["c3_max_spike_deaths"]
    ok["C4"] = (_wins(g(("wpns4",))) >= t["c4_min_wins_spk4"] and _wins(g(("wpns2",))) >= t["c4_min_wins_spk2"])
    ok["C5"] = (sum(r["reason"] == "draw:time_up" for r in g()) <= t["c5_max_time_up"]
                and sum(r["result"] == "aborted" for r in g()) == 0)
    ok["C6"] = sum(r["result"] == "loss" for r in g(None, "tuning")) <= t["c6_max_losses"]
    ok["C9_greedy"] = sum(_loop(r) for r in g()) <= t["c9_max_loops_greedy"]
    ok["C9_sampled"] = sum(_loop(r) for r in _sel(cand, "S1")) <= t["c9_max_loops_sampled"]
    return {"thresholds": t, "verdicts": ok, "C7": "from the trainer log (not here)", "C8": "run `replay`"}


def sweep_report(rows) -> dict:
    out = {}
    for arm in ("G", "S1"):
        rs = _sel(rows, arm)
        d = C.sweep_stats([r["kd_guard_max_learner"] for r in rs])
        d["time_up_with_loop"] = sum(_loop(r) and r["reason"] == "draw:time_up" for r in rs)
        d["by_cell"] = dict(sorted(Counter(r["bot_name"] for r in rs if _loop(r)).items()))
        d["any_cause"] = C.sweep_stats([r["kd_guard_max"] for r in rs])
        d["opponent_attributed"] = C.sweep_stats([r["kd_guard_max_opp"] for r in rs])
        out[arm] = d
    return out


# ------------------------------------------------------------------ C7 realised-mix check (TR3-WIRE)
def expected_shares(mix: dict, pool_empty: bool) -> dict:
    """Expected opponent shares (fractions): the full mix, or, while the snapshot pool is empty, the non-snapshot
    weights rescaled to sum to 1 (the #284 redistribution, unchanged by #292.2)."""
    w = {k: float(v) for k, v in mix.items() if not (pool_empty and k == "snapshot")}
    t = sum(w.values())
    return {k: v / t for k, v in w.items()}


def mix_check(rows, mix: dict | None = None, sds: float = 4.0) -> dict:
    """C7 realised-mix check over `log.jsonl` rows of a `train_tr3` run. Per phase (snapshot pool empty or not at the
    time the update was planned, from `snapshot_pool_size`) the played counts (`opponent_sampled`) must be within
    `sds` binomial standard deviations of the expected share for every kind, `opponent_substituted` must be empty,
    and `opponent_redistributed` must equal the episodes of every pool-empty update (and 0 otherwise) unless the
    invalid-snapshot fallback key says those episodes were drawn that way. Returns {"ok", "phases", "problems"}."""
    from agents.rl.tr3 import TR3_MIX
    mix = dict(TR3_MIX if mix is None else mix)
    problems, phases = [], {}
    for empty, name in ((True, "pool_empty"), (False, "pool_nonempty")):
        rs = [r for r in rows if "opponent_sampled" in r and (r["snapshot_pool_size"] == 0) == empty]
        n = sum(sum(r["opponent_sampled"].values()) for r in rs)
        if not n:
            continue
        exp, cnt = expected_shares(mix, empty), Counter()
        for r in rs:
            cnt.update(r["opponent_sampled"])
        stray = sorted(k for k in cnt if cnt[k] and k not in exp)
        if stray:
            problems.append(f"{name}: kinds played that the mix does not allow here: {stray}")
        ph = {}
        for k, p in exp.items():
            sd = math.sqrt(n * p * (1 - p))
            ph[k] = {"expected": round(n * p, 2), "got": cnt.get(k, 0), "sd": round(sd, 2), "p": round(p, 4)}
            if abs(cnt.get(k, 0) - n * p) > sds * sd + 1e-9:
                problems.append(f"{name}: {k} got {cnt.get(k, 0)}, expected {n * p:.1f} +- {sds}*{sd:.2f}")
        phases[name] = {"episodes": n, "updates": len(rs), "kinds": ph}
    for r in rows:
        if r.get("opponent_substituted"):
            problems.append(f"update {r['update']}: opponent_substituted not empty: {r['opponent_substituted']}")
        if "opponent_redistributed" in r:
            eps = sum(r["opponent_sampled"].values())
            want = eps if (r["snapshot_pool_size"] == 0 and not r.get("opponent_invalid_fallback")) else 0
            if r["opponent_redistributed"] != want:
                problems.append(f"update {r['update']}: opponent_redistributed {r['opponent_redistributed']} != {want}")
    return {"ok": not problems, "phases": phases, "problems": problems}


def replay(ctl, per_cell=5) -> int:
    """C8: replay the first `per_cell` greedy games of each cell with the control policy; compare state hashes."""
    from evaluation import tr2_eval as T
    net, sha = T.load_checkpoint(C.TR2_WEIGHTS, C.TR2_SHA)
    by = {r["gid"]: r for r in ctl}
    bad = n = 0
    for k in C.MEASURED_NOW:
        T.OPPONENTS[k] = C.factory(k)
        for cond in C.conditions()[:per_cell]:
            g = T.Game("tr3c", cond, k, "G", C.GREEDY_SEED)
            r = T.play_game(g, net, sha)
            n += 1
            bad += r["state_hash"] != by[g.gid]["state_hash"] or r["result"] != by[g.gid]["result"]
    print(f"replayed {n} games, mismatches {bad}")
    return 1 if bad else 0



# ------------------------------------------------------------------ TR3-FINAL: control identity, kicker 12th cell
KICK_CONTROL = "evaluation/results/TR3-WIRE-eval/tr2_control_rc4_kick.jsonl"
KICK_FIELDS = ("kick_attempts", "kick_knockdowns", "kick_guard_knockdowns", "disarms_by_kick", "disarms_other",
               "hearts_lost_30f", "hearts_lost_60f", "knockdowns_victim_armed")


def verify_control(ctl, cells, label="tr2-control-rc4") -> dict:
    """The control must be the TR-2 net on the final engine under the frozen protocol: every row carries engine
    FINAL_ENGINE, label, vocab tr2, TR2_SHA, the protocol hash, no policy error and no fallback, and the gids are
    exactly those of the protocol for `cells`. Raises ValueError listing what differs; returns the identity."""
    want = {g.gid for g in C.games(cells)}
    got = [r["gid"] for r in ctl]
    bad = []
    if len(got) != len(set(got)) or set(got) != want:
        bad.append(f"gids: {len(got)} rows, {len(set(got))} unique, {len(want)} expected, symmetric difference "
                   f"{len(set(got) ^ want)}")
    for field, val in (("engine", C.FINAL_ENGINE), ("policy_label", label), ("vocab", "tr2"),
                       ("weights_sha256", C.TR2_SHA), ("protocol_sha256", C.protocol_sha())):
        n = sum(r.get(field) != val for r in ctl)
        if n:
            bad.append(f"{field}: {n} rows differ from {val!r}")
    if any(r["policy_errors"] for r in ctl) or any(r["fallback_total"] for r in ctl):
        bad.append("policy_errors or fallbacks present")
    if bad:
        raise ValueError("control does not match the frozen protocol: " + "; ".join(bad))
    return {"engine_commit": C.FINAL_ENGINE, "policy_label": label, "vocab": "tr2", "weights_sha256": C.TR2_SHA,
            "protocol_sha256": C.protocol_sha(), "rows": len(ctl), "policy_errors": 0, "fallbacks": 0}


def kick_report(rows) -> dict:
    """The reported, UNGATED twelfth cell (#293.1): the kicker `baseline-kick-v1`, the same 64 conditions, seeds and
    temperature as the eleven measured cells. Per arm: games, wins/losses/draws, win rate with its Wilson interval,
    and the KickMeter counts of the kicker seat (`kick_opp`, the opponent) and of the policy seat (`kick_learner`):
    kick attempts, successful kicks (a kick that knocked a rival down = knockdowns), guard knockdowns, disarms by
    kick and from other causes, hearts the victim lost within 30 and 60 frames of a kick knockdown (any cause, not
    proven to be caused by the kick), knockdowns on an armed victim. No threshold is attached to any number."""
    out = {}
    for name, arms in (("greedy", ("G",)), ("sampled", ("S1",)), ("all", ("G", "S1"))):
        rs = [r for r in rows if r["arm"] in arms]
        n, w = len(rs), _wins(rs)
        lo, hi = wilson(w, n) if n else (None, None)
        out[name] = {"games": n, "wins": w, "losses": sum(r["result"] == "loss" for r in rs),
                     "draws": sum(r["result"] == "draw" for r in rs), "win_rate": round(w / n, 4) if n else None,
                     "wilson95": [round(lo, 4), round(hi, 4)] if n else None,
                     "kicker_seat": {k: sum(r["kick_opp"][k] for r in rs) for k in KICK_FIELDS},
                     "policy_seat": {k: sum(r["kick_learner"][k] for r in rs) for k in KICK_FIELDS},
                     "games_with_kicker_knockdown": sum(r["kick_opp"]["kick_knockdowns"] > 0 for r in rs),
                     "games_with_policy_knockdown": sum(r["kick_learner"]["kick_knockdowns"] > 0 for r in rs)}
    return out

# ------------------------------------------------------------------ manifest
def file_sha(p) -> str:
    return hashlib.sha256(Path(ROOT / p).read_bytes()).hexdigest()


def _tree(pattern_dirs):
    out = {}
    for d in pattern_dirs:
        for p in sorted((ROOT / d).glob("*.py")):
            out[str(p.relative_to(ROOT))] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def _rel(p) -> str:
    return str(Path(p).resolve().relative_to(ROOT))


def manifest(ctl_path, kick_path=KICK_CONTROL) -> dict:
    """The final protocol manifest (TR3-FINAL, #293.5). `ctl_path` must be the TR-2 control on the final engine for the
    eleven measured cells (checked by `verify_control`, which raises otherwise); `kick_path` is the same TR-2 policy
    against the kicker, the twelfth REPORTED cell, which carries no threshold."""
    ctl = C.load([ctl_path])
    ident = verify_control(ctl, C.MEASURED_NOW)
    kick = C.load([kick_path])
    verify_control(kick, ("kick",))
    t = derive(ctl)
    cell = {}
    for k in C.MEASURED_NOW:
        rs = _sel(ctl, None, (k,))
        cell[k] = {"name": C.OPPONENTS[k][0], "version": C.OPPONENTS[k][1], "stratum": C.OPPONENTS[k][2],
                   "source_module": C.OPPONENTS[k][3][0].replace(".", "/") + ".py",
                   "source_sha256": file_sha(C.OPPONENTS[k][3][0].replace(".", "/") + ".py"),
                   "games": len(rs), "greedy": len([r for r in rs if r["arm"] == "G"]),
                   "sampled": len([r for r in rs if r["arm"] == "S1"]),
                   "control_greedy_wins": _wins([r for r in rs if r["arm"] == "G"]),
                   "control_sampled_wins": _wins([r for r in rs if r["arm"] == "S1"]),
                   "control_loop_games_greedy": sum(_loop(r) for r in rs if r["arm"] == "G"),
                   "control_loop_games_sampled": sum(_loop(r) for r in rs if r["arm"] == "S1"),
                   "status": "final"}
    starts = [{"cid": c.cid, "start": c.start, "seat": c.seat, "label": C.start_label(c), "starts": c.starts}
              for c in C.conditions()]
    code = {"evaluation": _tree(["evaluation"]), "pop": _tree(["pop"]), "agents": _tree(["agents", "agents/rl"]),
            "tools_rl": _tree(["tools/rl"]), "tests": {"tests/test_tr3_criteria.py": file_sha("tests/test_tr3_criteria.py"),
                                                       "tests/test_tr3_thresholds.py": file_sha("tests/test_tr3_thresholds.py")},
            "start_distribution": {"evaluation/t28prepdist/train_distribution.json":
                                   file_sha("evaluation/t28prepdist/train_distribution.json")}}
    kname, kver, kstratum, (kmod, _fn) = C.OPPONENTS["kick"]
    return {
        "schema": "tr3-protocol-manifest-1", "task": "TR3-FINAL",
        "status": "FINAL (eleven gated cells C1-C9 and one reported ungated kicker cell, none pending; #293)",
        "engine_commit": C.FINAL_ENGINE, "protocol": C.PROTOCOL, "protocol_sha256": C.protocol_sha(),
        "start_manifest": {"count": len(starts), "v7_excluded": True, "heldout_excluded": True, "conditions": starts},
        "opponents": cell, "seeds": {"greedy": C.GREEDY_SEED, "sampled": [C.SAMPLED_SEEDS[0], C.SAMPLED_SEEDS[-1]],
                                     "temperature": 1.0},
        "game_counts": {"per_cell": 704, "cells": len(C.MEASURED_NOW), "total_per_policy": 704 * len(C.MEASURED_NOW),
                        "reported_ungated_cells": 1, "reported_games_per_policy": 704},
        "control": {"policy": "ppo-scroll-run-3 (TR-2)", "weights_sha256": ident["weights_sha256"],
                    "policy_label": ident["policy_label"], "vocab": ident["vocab"],
                    "engine_commit": ident["engine_commit"], "protocol_sha256": ident["protocol_sha256"],
                    "evaluation_config": {"conditions": 64, "greedy_seed": C.GREEDY_SEED,
                                          "sampled_seeds": [C.SAMPLED_SEEDS[0], C.SAMPLED_SEEDS[-1]],
                                          "temperature": 1.0, "limit_frames": C.T.LIMIT_FRAMES,
                                          "decision_every": C.T.EVERY, "v7_excluded": True, "heldout_excluded": True},
                    "verified": "every row: engine, label, vocab, weights sha, protocol sha; gids equal the protocol's; "
                                "policy_errors 0; fallbacks 0",
                    "results_file": _rel(ctl_path),
                    "results_sha256": hashlib.sha256(Path(ctl_path).read_bytes()).hexdigest(), "rows": len(ctl)},
        "training_only_opponents": {"kick": {"name": kname, "stratum": kstratum, "source_sha256": file_sha("agents/kick_bot.py"),
                                             "in_measured_cells": False, "never_h7": True,
                                             "training_share": "20 percent (26.67 percent while the snapshot pool is empty)"}},
        "reported_cells": {"kick": {
            "name": kname, "version": kver, "stratum": "train-only (in-sample: a training opponent, no generalisation claim)",
            "gated": False, "threshold": None, "decision": "#293.1",
            "source_module": kmod.replace(".", "/") + ".py", "source_sha256": file_sha(kmod.replace(".", "/") + ".py"),
            "conditions": "the same 64 development conditions, seeds and temperature as the eleven cells",
            "games": 704, "greedy": 64, "sampled": 640,
            "reported_fields": ["win rate (Wilson 95%)", "kick attempts", "successful kicks (kick knockdowns)",
                                "knockdowns", "disarms (by kick and other)", "hearts lost within 30 and 60 frames of a kick "
                                "knockdown (any cause)", "knockdowns on an armed victim"],
            "tr3_command": "python -m evaluation.tr3_criteria run --weights W --sha HEX --label NAME --vocab tr3 "
                           "--opps kick --out FILE   (then: python -m evaluation.tr3_thresholds kick FILE)",
            "tr2_reference": {"results_file": _rel(kick_path),
                              "results_sha256": hashlib.sha256(Path(kick_path).read_bytes()).hexdigest(),
                              "rows": len(kick), "summary": kick_report(kick)}}},
        "thresholds_frozen": t, "code_sha256": code,
    }


def main(argv=None) -> int:
    a = list(sys.argv[1:] if argv is None else argv)
    if not a:
        print(__doc__)
        return 2
    cmd = a[0]
    if cmd == "derive":
        print(json.dumps(derive(C.load([a[1]])), indent=1))
    elif cmd == "manifest":
        text = json.dumps(manifest(a[1], *(a[3:4])), indent=1, sort_keys=True) + "\n"   # optional 4th: kicker control
        Path(a[2]).write_text(text)
        h = hashlib.sha256(text.encode()).hexdigest()
        Path(a[2] + ".sha256").write_text(f"{h}  {Path(a[2]).name}\n")
        print(h)
    elif cmd == "judge":
        print(json.dumps(judge(C.load([a[1]]), C.load([a[2]])), indent=1))
        print(json.dumps(sweep_report(C.load([a[2]])), indent=1))
    elif cmd == "kick":                     # python -m evaluation.tr3_thresholds kick FILE  (the reported, ungated cell)
        print(json.dumps(kick_report(C.load([a[1]])), indent=1))
    elif cmd == "sweeps":
        print(json.dumps(sweep_report(C.load([a[1]])), indent=1))
    elif cmd == "mix":                      # python -m evaluation.tr3_thresholds mix RUN/log.jsonl
        rows = [json.loads(l) for l in Path(a[1]).read_text().splitlines() if l.strip()]
        out = mix_check(rows)
        print(json.dumps(out, indent=1))
        return 0 if out["ok"] else 1
    elif cmd == "replay":
        return replay(C.load([a[1]]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
