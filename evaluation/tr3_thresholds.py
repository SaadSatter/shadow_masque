"""TR3-CRITERIA: derive the nine frozen thresholds from the TR-2 control, judge a candidate against them, check
replay determinism and build the protocol manifest. Pure functions over the rows written by
`evaluation.tr3_criteria`; no games are played here except by `replay`. Development starts only; no V7, no
heldout, no designated test opponent.

    python -m evaluation.tr3_thresholds derive CONTROL.jsonl
    python -m evaluation.tr3_thresholds manifest CONTROL.jsonl OUT.json     (writes OUT.json and OUT.json.sha256)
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
      share (updates 1-5: 26.7/20/26.7/26.7/0; update 6 on: 20/15/20/20/25); `opponent_substituted` empty;
      `opponent_redistributed` == 16 for updates 1-5 and 0 after. Not control-derived.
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
              "realised mix within 4 binomial SD of 26.7/20/26.7/26.7/0 (updates 1-5) and 20/15/20/20/25 (update 6 on); "
              "opponent_substituted empty; opponent_redistributed 16 then 0",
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


# ------------------------------------------------------------------ manifest
def file_sha(p) -> str:
    return hashlib.sha256(Path(ROOT / p).read_bytes()).hexdigest()


def _tree(pattern_dirs):
    out = {}
    for d in pattern_dirs:
        for p in sorted((ROOT / d).glob("*.py")):
            out[str(p.relative_to(ROOT))] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def manifest(ctl_path) -> dict:
    ctl = C.load([ctl_path])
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
    return {
        "schema": "tr3-protocol-manifest-1", "task": "TR3-CRITERIA", "status": "FINAL (all eleven cells, none pending)",
        "engine_commit": C.FINAL_ENGINE, "protocol": C.PROTOCOL, "protocol_sha256": C.protocol_sha(),
        "start_manifest": {"count": len(starts), "v7_excluded": True, "heldout_excluded": True, "conditions": starts},
        "opponents": cell, "seeds": {"greedy": C.GREEDY_SEED, "sampled": [C.SAMPLED_SEEDS[0], C.SAMPLED_SEEDS[-1]],
                                     "temperature": 1.0},
        "game_counts": {"per_cell": 704, "cells": len(C.MEASURED_NOW), "total_per_policy": 704 * len(C.MEASURED_NOW)},
        "control": {"policy": "ppo-scroll-run-3 (TR-2)", "weights_sha256": C.TR2_SHA,
                    "results_file": "evaluation/results/TR3-CRITERIA/tr2_control.jsonl",
                    "results_sha256": hashlib.sha256(Path(ctl_path).read_bytes()).hexdigest(), "rows": len(ctl)},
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
        text = json.dumps(manifest(a[1]), indent=1, sort_keys=True) + "\n"
        Path(a[2]).write_text(text)
        h = hashlib.sha256(text.encode()).hexdigest()
        Path(a[2] + ".sha256").write_text(f"{h}  {Path(a[2]).name}\n")
        print(h)
    elif cmd == "judge":
        print(json.dumps(judge(C.load([a[1]]), C.load([a[2]])), indent=1))
        print(json.dumps(sweep_report(C.load([a[2]])), indent=1))
    elif cmd == "sweeps":
        print(json.dumps(sweep_report(C.load([a[1]])), indent=1))
    elif cmd == "replay":
        return replay(C.load([a[1]]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
