"""QA ML-SD1-3: independent recount (own wrapper and own episode splitter; harness play()/plan() from sd1_replay.py).
Greedy, seed 10,000, checkpoint read-only (SHA checked). Usage (repo root):
  uv run --frozen --extra play --extra train python docs/final/orchestration/reports/sd13-qa/qa_recount.py OUT.json
"""
import json, sys, subprocess, warnings
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sd13"))
import sd1_replay as R
from agents import macros as M
from agents.rl.policy import file_sha256, load_net

warnings.simplefilter("ignore")
ROWS = []
CLOCK = {"f": 0}
_orig = M.MacroExecutor.step


def step(self, obs, legal):
    mac, st = self.macro, self.state
    out = _orig(self, obs, legal)
    if st == "running":
        m = obs["me"].get("motion"); lr = obs.get("last_result")
        ROWS.append(dict(ex=id(self), f=CLOCK["f"], mac=mac, n=self.n, st_out=self.state, reason=self.reason,
                         phase=getattr(self, "_phase", None), out=out, eff=m and m.get("effect"), mf=m and m.get("frame"),
                         lr=lr.get("effect") if isinstance(lr, dict) else None,
                         face=obs["me"]["facing"], pos=(obs["me"]["row"], obs["me"]["col"])))
    return out


M.MacroExecutor.step = step
_ri = R.RecPolicy.__init__


def ri(s, net, clock):
    global CLOCK
    CLOCK = clock
    _ri(s, net, clock)


R.RecPolicy.__init__ = ri


def episodes(rows):
    eps, cur, prev = [], None, None
    for r in rows:
        if r["mac"] != "BLEND":
            cur = None; prev = r; continue
        if cur is None or r["n"] <= prev["n"] or prev["st_out"] != "running":
            cur = []; eps.append(cur)
        cur.append(r); prev = r
    return eps


def main():
    outp = sys.argv[1]
    assert file_sha256(R.RUN2) == R.RUN2_SHA
    base = load_net(R.RUN2, R.RUN2_SHA)
    conds, sc = R.plan()
    sd1 = {g["id"]: g for g in json.loads(subprocess.check_output(
        ["git", "show", "ef65746:docs/final/orchestration/reports/sd1/sd1_games.json"]))["games"]}
    games, ident = [], 0
    for c in conds:
        ROWS.clear()
        res, pols, ctrls, samples = R.play(c, sc, base)
        sh, th = res["final_snapshot_sha256"], R.trace_hash(res)
        ident += int(sd1[c["id"]]["state_hash"] == sh and sd1[c["id"]]["trace_hash"] == th)
        g = {"id": c["id"], "opp": c["opp"], "set": c["set"], "seat": c["seat"], "pair": c.get("pair"),
             "start": c.get("start_label"), "result": R.result_of(res["outcome"]["reason"], c["seat"]),
             "frames": res["frames"], "seats": {}}
        for s_ in ("A", "B"):
            exid = id(ctrls[s_].executor)
            role = "learner" if (s_ == c["seat"] or c["opp"] == "self") else "scripted"
            g["seats"][s_] = {"role": role, "eps": []}
            for ep in episodes([r for r in ROWS if r["ex"] == exid]):
                last = ep[-1]
                end = "done" if last["st_out"] == "done" else (last["reason"] if last["st_out"] == "failed" else "replaced")
                turn = [r for r in ep if r["phase"] == "turn"]
                issue = turn[0] if turn else None
                g["seats"][s_]["eps"].append({
                    "f0": ep[0]["f"], "n": len(ep), "end": end, "turn_n": len(turn),
                    "issue_mf": None if issue is None else issue["mf"], "issue_eff": None if issue is None else issue["eff"],
                    "turned_seen": any(r["eff"] == "turned" for r in turn),
                    "lr_turned": sum(r["lr"] == "turned" for r in turn),
                    "flips": sum(a["face"] != b["face"] for a, b in zip(turn, turn[1:])),
                    "post_n": len(ep) - ep.index(issue) - 1 if issue else 0,
                    "post_lr_turned": sum(r["lr"] == "turned" for r in ep[ep.index(issue) + 1:]) if issue else 0,
                    "post_flips": sum(a["face"] != b["face"] for a, b in zip(ep[ep.index(issue) + 1:], ep[ep.index(issue) + 2:])) if issue else 0,
                    "post_pairs": max(0, len(ep) - ep.index(issue) - 2) if issue else 0,
                    "steps": sum(r["out"] in ("STEP_LEFT", "STEP_RIGHT") for r in ep)})
        games.append(g)
    json.dump({"identical_to_sd1": ident, "games": games}, open(outp, "w"))
    print("hash identical to SD-1:", ident, "of", len(conds))


if __name__ == "__main__":
    main()
