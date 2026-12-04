"""SD-1: aggregate the replay data (sd1_games.json, sd1_picks.json) into sd1_summary.json and print tables.

    python docs/final/orchestration/reports/sd1/sd1_analyze.py DIR
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median

d = Path(sys.argv[1])
G = json.load(open(d / "sd1_games.json"))["games"]
P = json.load(open(d / "sd1_picks.json"))
cols = P["cols"]
PK = [dict(zip(cols, r)) for r in P["rows"]]


def grp(key):
    out = defaultdict(list)
    for g in G:
        out[key(g)].append(g)
    return out


def wdl(gs):
    c = Counter(g["result"] for g in gs)
    return {"n": len(gs), "W": c["win"], "D": c["draw"], "L": c["loss"]}


def q(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(p * len(xs)))] if xs else None


S = {}
SETOPP = lambda g: f'{g["set"]}/{g["opp"]}'
S["outcomes"] = {k: wdl(v) for k, v in sorted(grp(SETOPP).items())}
S["mean_frames_by_result"] = {f"{k[0]}/{k[1]}": round(mean(g["frames"] for g in v), 0)
                              for k, v in sorted(grp(lambda g: (SETOPP(g), g["result"])).items())}
# draw patterns
S["draw_patterns"] = {k: dict(Counter(g["pattern"] for g in v if g["result"] == "draw"))
                      for k, v in sorted(grp(SETOPP).items())}
S["draw_pairs"] = {k: sorted(f'{g["id"]}' for g in v if g["result"] == "draw") for k, v in sorted(grp(SETOPP).items())}
S["losses"] = [g["id"] for g in G if g["result"] == "loss"]

# locating the rival
loc = {}
for k, v in sorted(grp(SETOPP).items()):
    fs = [g["me"]["first_sight_frame"] for g in v if g["me"]["first_sight_frame"] is not None]
    loc[k] = {"n": len(v), "never_sighted": sum(g["me"]["never_sighted"] for g in v),
              "first_sight_frame_median": median(fs) if fs else None, "p90": q(fs, 0.9),
              "mean_sight_share": round(mean(g["me"]["sight_share"] for g in v), 3),
              "max_unseen_gap_median": median(g["me"]["max_unseen_gap_frames"] for g in v),
              "max_unseen_gap_p90": q([g["me"]["max_unseen_gap_frames"] for g in v], 0.9)}
S["locating"] = loc
S["locating_by_result"] = {f"{k[0]}|{k[1]}": {"n": len(v), "never_sighted": sum(g["me"]["never_sighted"] for g in v),
                                              "sight_share_mean": round(mean(g["me"]["sight_share"] for g in v), 3),
                                              "sight_share_tail_mean": round(mean(g["me"]["sight_share_tail"] for g in v), 3),
                                              "frames_mean": round(mean(g["frames"] for g in v))}
                           for k, v in sorted(grp(lambda g: (g["opp"], g["result"])).items())}
tot = sum(g["sight_in_range_rows"] for g in G)
vis = sum(g["sight_in_range_visible"] for g in G)
S["sight_flag_consistency"] = {"decisions_with_rival_on_same_row_within_4_columns": tot, "learner_saw_rival": vis}

# loops and stationarity (learner)
loops = {}
for k, v in sorted(grp(lambda g: (g["opp"], g["result"])).items()):
    loops[f"{k[0]}|{k[1]}"] = {
        "n": len(v),
        "cell_period_match_ge_0.9": sum(g["me"]["cell_period_match"] >= 0.9 for g in v),
        "cell_period_match_median": round(median(g["me"]["cell_period_match"] for g in v), 2),
        "max_same_cell_run_median_decisions": median(g["me"]["max_same_cell_run_decisions"] for g in v),
        "max_same_cell_run_p90": q([g["me"]["max_same_cell_run_decisions"] for g in v], 0.9),
        "distinct_cells_tail_median": median(g["me"]["distinct_cells_tail"] for g in v),
        "distinct_cells_tail_le_3": sum(g["me"]["distinct_cells_tail"] <= 3 for g in v),
        "pick_period_match_ge_0.9": sum(g["me"]["pick_period_match"] >= 0.9 for g in v),
        "max_same_pick_run_median": median(g["me"]["max_same_pick_run"] for g in v),
        "wait_share_tail_median": round(median(g["me"]["wait_share_tail"] for g in v), 3),
    }
S["loops_learner"] = loops
S["opp_stationarity_by_result"] = {
    f"{k[0]}|{k[1]}": {"n": len(v), "opp_distinct_cells_tail_median": median(g["other"]["distinct_cells_tail"] for g in v),
                       "opp_wait_share_tail_median": round(median(g["other"]["wait_share_tail"] for g in v), 3),
                       "opp_cell_period_match_ge_0.9": sum(g["other"]["cell_period_match"] >= 0.9 for g in v)}
    for k, v in sorted(grp(lambda g: (g["opp"], g["result"])).items())}

# tail geometry for draws
S["draw_tail_geometry"] = {}
for k, v in sorted(grp(SETOPP).items()):
    ds = [g for g in v if g["result"] == "draw"]
    if ds:
        S["draw_tail_geometry"][k] = {"n": len(ds),
                                      "mean_dist_median": round(median(g["tail_geometry"]["mean_dist"] for g in ds), 1),
                                      "min_dist_median": median(g["tail_geometry"]["min_dist"] for g in ds),
                                      "close_share_median": round(median(g["tail_geometry"]["close_share"] for g in ds), 2),
                                      "hearts_lost_tail_total_me": sum(g["me"]["hearts_lost_tail"] for g in ds),
                                      "hearts_lost_tail_total_other": sum(g["other"]["hearts_lost_tail"] for g in ds)}

# swords
sw = {}
for k, v in sorted(grp(lambda g: g["opp"]).items()):
    sw[k] = {"n": len(v),
             "me_throw_inputs": sum(g["me"]["inputs_thrown"] for g in v), "me_take_inputs": sum(g["me"]["inputs_take"] for g in v),
             "other_throw_inputs": sum(g["other"]["inputs_thrown"] for g in v),
             "other_take_inputs": sum(g["other"]["inputs_take"] for g in v),
             "me_lost_sword_events": sum(g["me"]["sword_events"]["lost"] for g in v),
             "me_recovered_events": sum(g["me"]["sword_events"]["recovered"] for g in v),
             "other_lost": sum(g["other"]["sword_events"]["lost"] for g in v),
             "other_recovered": sum(g["other"]["sword_events"]["recovered"] for g in v),
             "me_ended_unarmed": sum(g["me"]["ended_unarmed"] for g in v),
             "other_ended_unarmed": sum(g["other"]["ended_unarmed"] for g in v),
             "me_unarmed_share_mean": round(mean(g["me"]["unarmed_share"] for g in v), 3),
             "me_drawn_events": sum(g["me"]["sword_events"]["drawn"] for g in v),
             "games_with_swords_seen_on_floor": sum(g["me"]["swords_seen_decisions"] > 0 for g in v)}
S["swords"] = sw
S["swords_by_result"] = {f"{k[0]}|{k[1]}": {"n": len(v), "me_ended_unarmed": sum(g["me"]["ended_unarmed"] for g in v),
                                            "me_unarmed_share_mean": round(mean(g["me"]["unarmed_share"] for g in v), 3),
                                            "other_ended_unarmed": sum(g["other"]["ended_unarmed"] for g in v)}
                         for k, v in sorted(grp(lambda g: (g["opp"], g["result"])).items())}

# disguise
ds = {}
for k, v in sorted(grp(lambda g: g["opp"]).items()):
    ds[k] = {"n": len(v), "me_disguise_picks": sum(g["me"]["disguise_picked"] for g in v),
             "me_disguise_available_picks": sum(g["me"]["disguise_mask_available_picks"] for g in v),
             "me_disguise_gained": sum(g["me"]["disguise"]["gained"] for g in v),
             "me_disguise_lost": sum(g["me"]["disguise"]["lost"] for g in v),
             "me_disguised_share_mean": round(mean(g["me"]["disguise"]["share"] for g in v), 3),
             "other_disguise_gained": sum(g["other"]["disguise"]["gained"] for g in v),
             "other_disguised_share_mean": round(mean(g["other"]["disguise"]["share"] for g in v), 3),
             "games_me_ever_disguised": sum(g["me"]["disguise"]["gained"] > 0 for g in v),
             "games_other_ever_disguised": sum(g["other"]["disguise"]["gained"] > 0 for g in v)}
S["disguise"] = ds
S["disguise_by_result"] = {f"{k[0]}|{k[1]}": {"n": len(v), "games_other_disguised": sum(g["other"]["disguise"]["gained"] > 0 for g in v),
                                              "me_disguised_share": round(mean(g["me"]["disguise"]["share"] for g in v), 3)}
                           for k, v in sorted(grp(lambda g: (g["opp"], g["result"])).items()) if k[0] in ("dis", "b4")}

# legal availability and macro mask
av = {}
for k, v in sorted(grp(lambda g: g["opp"]).items()):
    picks = sum(g["me"]["picks"] for g in v)
    av[k] = {"games": len(v), "picks": picks,
             "nolive_decision_share_mean": round(mean(g["me"]["nolive_share"] for g in v), 3),
             "only_basic_macros_pick_share": round(sum(g["me"]["only_basic_macros_share"] * g["me"]["picks"] for g in v) / picks, 3),
             "zero_legal_decision_share_mean": round(mean(g["me"]["legal_zero_share"] for g in v), 4),
             "policy_errors": sum(g["policy_errors"] for g in v), "fallbacks": sum(g["fallbacks"] for g in v)}
S["availability"] = av
mf = Counter()
mfg = Counter()
for g in G:
    for kk, n in g["me"]["macro_failures"].items():
        mf[kk] += n
        mfg[kk] += 1
S["macro_failure_decisions"] = dict(mf.most_common())
S["macro_failure_games"] = dict(mfg.most_common())
mc = defaultdict(Counter)
for g in G:
    for m, n in g["me"]["macro_counts"].items():
        mc[f'{g["opp"]}|{g["result"]}'][m] += n
S["macro_picks_by_opp_result"] = {k: dict(sorted(v.items(), key=lambda kv: -kv[1])) for k, v in sorted(mc.items())}
mt = defaultdict(Counter)
for g in G:
    if g["result"] == "draw":
        for m, n in g["me"]["macro_counts_tail"].items():
            mt[g["opp"]][m] += n
S["macro_picks_tail_in_draws"] = {k: dict(sorted(v.items(), key=lambda kv: -kv[1])) for k, v in sorted(mt.items())}

# logit distribution
def stats(rows, f):
    xs = [r[f] for r in rows]
    return {"n": len(xs), "median": round(median(xs), 4) if xs else None, "p10": q(xs, 0.1), "p90": q(xs, 0.9),
            "share_ptop_ge_0.99": round(sum(r["ptop"] >= 0.99 for r in rows) / max(1, len(rows)), 3) if f == "ptop" else None}


lg = {}
for name, rows in {
    "all": PK,
    "win games": [r for r in PK if r["result"] == "win"],
    "draw games, whole": [r for r in PK if r["result"] == "draw"],
    "draw games, last 600 frames": [r for r in PK if r["result"] == "draw" and r["in_tail"]],
    "win games, last 600 frames": [r for r in PK if r["result"] == "win" and r["in_tail"]],
    "no live figure in view": [r for r in PK if r["live_figures"] == 0],
    "live figure in view": [r for r in PK if r["live_figures"] > 0],
    "rival visible": [r for r in PK if r["rival_visible"]],
    "self-play proxy": [r for r in PK if r["opp"] == "self"],
}.items():
    lg[name] = {"ptop": stats(rows, "ptop"), "entropy": stats(rows, "entropy"), "margin": stats(rows, "margin"),
                "share_ptop_lt_0.9": round(sum(r["ptop"] < 0.9 for r in rows) / max(1, len(rows)), 3)}
S["logits"] = lg
S["macro_when_no_live_figure"] = dict(Counter(r["macro"] for r in PK if r["live_figures"] == 0).most_common())
S["macro_when_live_figure"] = dict(Counter(r["macro"] for r in PK if r["live_figures"] > 0).most_common())
# brittleness proxy: draw games where the final 600 frames contain picks with ptop<0.9
br = defaultdict(list)
for g in G:
    if g["result"] == "draw" and g["me"]["tail_picks"]:
        br[g["opp"]].append(g["me"]["tail_ptop_lt_0_9_share"])
S["draw_tail_ptop_lt_0.9_share"] = {k: {"n": len(v), "median": round(median(v), 3), "max": round(max(v), 3)} for k, v in br.items()}

S["game_ids_draw"] = [(g["id"], g["pattern"], g["frames"], g["trace_hash"][:12]) for g in G if g["result"] == "draw"]
S["sample_losses"] = [(g["id"], g["frames"]) for g in G if g["result"] == "loss"]

(d / "sd1_summary.json").write_text(json.dumps(S, indent=1))
print(json.dumps(S, indent=1))

# ---- additions (SD-1): first sight, rooms, opponent macro state, SEARCH probability. Appended to sd1_analyze.py at run time.
A = {}
fsw = [g for g in G if g["result"] == "win" and g["first_sight"]["first_sight_frame"] is not None and g["opp"] != "self"]
fs = lambda g, k: g["first_sight"][k]
A["first_sight_in_wins"] = {
    "n": len(fsw),
    "learner_cell_changes_before_median": median(fs(g, "my_cell_changes_before") for g in fsw),
    "opponent_cell_changes_before_median": median(fs(g, "their_cell_changes_before") for g in fsw),
    "opponent_moved_more_than_learner": sum(fs(g, "their_cell_changes_before") > fs(g, "my_cell_changes_before") for g in fsw),
    "learner_moved_more_than_opponent": sum(fs(g, "their_cell_changes_before") < fs(g, "my_cell_changes_before") for g in fsw),
    "equal": sum(fs(g, "their_cell_changes_before") == fs(g, "my_cell_changes_before") for g in fsw),
    "dist_at_sight_cols_median": median(g["first_sight"].get("dist_at_sight_cols", 0) for g in fsw),
    "learner_rooms_visited_median": median(fs(g, "my_rooms_visited") for g in fsw),
}
for opp in ("b4", "dis", "wpn"):
    sub = [g for g in fsw if g["opp"] == opp]
    A["first_sight_in_wins"][f"opp_moved_more_{opp}"] = (
        f'{sum(fs(g, "their_cell_changes_before") > fs(g, "my_cell_changes_before") for g in sub)}/{len(sub)}')
A["draws_rooms_and_path"] = {}
for opp in ("b4", "dis", "wpn", "self"):
    v = [g for g in G if g["opp"] == opp and g["result"] == "draw"]
    if v:
        A["draws_rooms_and_path"][opp] = {
            "n": len(v), "my_rooms_visited": sorted(fs(g, "my_rooms_visited") for g in v),
            "their_rooms_visited": sorted(fs(g, "their_rooms_visited") for g in v),
            "my_cell_changes": sorted(fs(g, "my_cell_changes_before") for g in v),
            "their_cell_changes": sorted(fs(g, "their_cell_changes_before") for g in v)}
A["opp_macro_tail100_in_draws"] = {g["id"]: g["first_sight"]["opp_macro_tail100"] for g in G
                                   if g["result"] == "draw" and "opp_macro_tail100" in g["first_sight"] and g["opp"] == "b4"}
A["sight_flag_consistency"] = {"rows_rival_same_row_within_4_cols": sum(g["sight_in_range_rows"] for g in G),
                               "learner_saw_rival": sum(g["sight_in_range_visible"] for g in G)}
nl = [r for r in PK if r["live_figures"] == 0]
ps = [r["p_search"] for r in nl]
A["p_search_when_no_live_figure"] = {
    "n": len(nl), "median": round(median(ps), 4), "p90": round(q(ps, 0.9), 4), "p99": round(q(ps, 0.99), 4),
    "max": round(max(ps), 4), "mean": round(mean(ps), 4), "argmax_is_search": sum(r["macro"] == "SEARCH" for r in nl),
    "p_blend_median": round(median(r["p_blend"] for r in nl), 3), "p_wait_median": round(median(r["p_wait"] for r in nl), 3)}
for opp in ("b4", "dis", "wpn", "self"):
    sub = [r["p_search"] for r in nl if r["opp"] == opp]
    A["p_search_when_no_live_figure"][opp] = {"n": len(sub), "mean": round(mean(sub), 4),
                                              "expected_search_picks": round(sum(sub), 1)}
tails = [r for r in nl if r["result"] == "draw" and r["in_tail"]]
A["p_search_in_draw_tails"] = {"n": len(tails), "mean": round(mean(r["p_search"] for r in tails), 4),
                               "max": round(max(r["p_search"] for r in tails), 4),
                               "mean_p_wait": round(mean(r["p_wait"] for r in tails), 3),
                               "mean_p_blend": round(mean(r["p_blend"] for r in tails), 3)}
S["additions"] = A
(d / "sd1_summary.json").write_text(json.dumps(S, indent=1))
SLOTS = P["macro_slots"]


def macro_profile(rows):
    n = len(rows)
    if not n:
        return None
    return {"n": n,
            "mean_prob": {m: round(sum(r["p_all"][i] for r in rows) / n, 3) for i, m in enumerate(SLOTS)},
            "argmax_count": dict(Counter(r["macro"] for r in rows))}


S["macro_profile"] = {
    "no live figure in view": macro_profile([r for r in PK if r["live_figures"] == 0]),
    "live figure in view": macro_profile([r for r in PK if r["live_figures"] > 0]),
    "live figure and my hp == 1": macro_profile([r for r in PK if r["live_figures"] > 0 and r["my_hp"] == 1]),
    "rival visible": macro_profile([r for r in PK if r["rival_visible"]]),
}
(d / "sd1_summary.json").write_text(json.dumps(S, indent=1))
print("ADDITIONS")
print(json.dumps(A, indent=1))
print("MACRO_PROFILE")
print(json.dumps(S["macro_profile"], indent=1))
