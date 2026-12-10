"""TR3-FT-EVAL: observed values for C1..C6, C9 (greedy arm) from the candidate and the RC4 control, plus strata.

    PYTHONPATH=. python evaluation/results/TR3-FT-EVAL/criteria_values.py CONTROL.jsonl CANDIDATE.jsonl [KICK_CAND.jsonl]
"""
import json
import sys
from collections import Counter

from evaluation import tr3_criteria as C
from evaluation import tr3_thresholds as TH
from evaluation.stats import wilson


def vals(rows):
    g = [r for r in rows if r["arm"] == "G"]
    in_ = [r for r in g if r["opp_key"] in TH.IN_KEYS]
    out = [r for r in g if r["opp_key"] in TH.OUT_KEYS]
    w = lambda rs: sum(r["result"] == "win" for r in rs)
    d = {"games": len(rows), "greedy": len(g),
         "C1_in_wins": w(in_), "C1_n": len(in_), "C1_wilson": wilson(w(in_), len(in_)),
         "C2_out_wins": w(out), "C2_n": len(out), "C2_wilson": wilson(w(out), len(out)),
         "C3_spike_deaths": sum(r["learner_cause"] == "died:spikes" for r in g),
         "C4_spk4": w([r for r in g if r["opp_key"] == "wpns4"]), "C4_spk2": w([r for r in g if r["opp_key"] == "wpns2"]),
         "C5_time_up": sum(r["reason"] == "draw:time_up" for r in g), "C5_aborted": sum(r["result"] == "aborted" for r in rows),
         "C6_losses_tuning": sum(r["result"] == "loss" for r in g if r["start_label"] == "tuning"),
         "C6_n": sum(1 for r in g if r["start_label"] == "tuning"),
         "all_greedy_wins": w(g), "all_greedy_losses": sum(r["result"] == "loss" for r in g),
         "all_greedy_draws": sum(r["result"] == "draw" for r in g),
         "policy_errors": sum(r["policy_errors"] for r in rows), "fallback_total": sum(r["fallback_total"] for r in rows)}
    d["per_opp_greedy"] = {}
    for k in TH.IN_KEYS + TH.OUT_KEYS:
        rs = [r for r in g if r["opp_key"] == k]
        c = Counter(r["result"] for r in rs)
        d["per_opp_greedy"][k] = {"n": len(rs), "W": c["win"], "L": c["loss"], "D": c["draw"],
                                  "time_up": sum(r["reason"] == "draw:time_up" for r in rs),
                                  "spike_deaths": sum(r["learner_cause"] == "died:spikes" for r in rs)}
    return d


ctl, cand = C.load([sys.argv[1]]), C.load([sys.argv[2]])
out = {"control": vals(ctl), "candidate": vals(cand)}
# sampled arm, reported not gated for C1..C6
for name, rows in (("control", ctl), ("candidate", cand)):
    s = [r for r in rows if r["arm"] != "G"]
    ins = [r for r in s if r["opp_key"] in TH.IN_KEYS]
    outs = [r for r in s if r["opp_key"] in TH.OUT_KEYS]
    w = lambda rs: sum(r["result"] == "win" for r in rs)
    out[name]["sampled"] = {"n": len(s), "in_wins": w(ins), "in_n": len(ins), "out_wins": w(outs), "out_n": len(outs),
                            "spike_deaths": sum(r["learner_cause"] == "died:spikes" for r in s),
                            "time_up": sum(r["reason"] == "draw:time_up" for r in s)}
# strata: tuning starts versus other training starts (all start sets are training starts; no unseen-start claim)
for name, rows in (("control", ctl), ("candidate", cand)):
    g = [r for r in rows if r["arm"] == "G"]
    out[name]["by_start_label_greedy"] = {lab: {"n": len([r for r in g if r["start_label"] == lab]),
                                                "wins": sum(r["result"] == "win" for r in g if r["start_label"] == lab),
                                                "losses": sum(r["result"] == "loss" for r in g if r["start_label"] == lab)}
                                          for lab in sorted({r["start_label"] for r in g})}
if len(sys.argv) > 3:
    out["kick_cell"] = TH.kick_report(C.load([sys.argv[3]]))
print(json.dumps(out, indent=1, default=list))
