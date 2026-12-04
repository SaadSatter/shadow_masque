"""Independent recompute of TR-XF results from rows.jsonl (QA, TR-XF-res-qa).

Does not import evaluation/. Skips when the run output (outside git) is absent.
Run `python tests/test_trxf_results_recompute.py` to print the tables used in the report.
"""
import hashlib
import json
import math
import os
import pathlib
from collections import Counter
from fractions import Fraction

import pytest

RUN = pathlib.Path(os.environ.get("TRXF_RUN", "/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-xp-runs/TR-XF-5ad4b04"))
SHA = {"rows.jsonl": "c6763584db63af199c0a813b626efc99d5b1eeea56e3ecf9bcd3d69d9e6e1784",
       "report.json": "69f328e3863e335dab2f157a27ddb54de129eb46757e201af1f7ccbbb21558c4",
       "replay-full.json": "97164b740ccbb7eee2613c002985a39345b5189763c45c2e94479a62b637179d"}
DRAW = ("p04f", "p11l", "V7-1", "V7-5")


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def load():
    return [json.loads(line) for line in open(RUN / "rows.jsonl")]


def se(rows, pred):
    rs = []
    for s in "AB":
        x = [r for r in rows if r["subject_seat"] == s]
        rs.append(Fraction(sum(map(pred, x)), len(x)))
    return sum(rs) / 2


def compute(rows):
    m = [r for r in rows if r["kind"] == "main"]

    def sel(s, a):
        return [r for r in m if r["start"] == s and r["arm"] == a]

    out = {"a": {}}

    def draw(r):
        return r["result"] == "draw"

    def bad(r):
        return r["result"] in ("draw", "loss")

    for s in DRAW:
        out["a"][s] = {"G": se(sel(s, "G"), draw), **{a: se(sel(s, a), draw) for a in ("S1", "S05")}}
    out["pass"] = {a: sum(1 for s in DRAW if out["a"][s]["G"] > 0 and out["a"][s][a] < out["a"][s]["G"] / 2)
                   for a in ("S1", "S05")}
    starts = sorted({r["start"] for r in m} - set(DRAW))
    out["excluded"], out["newly"] = [], {"S1": [], "S05": []}
    for s in starts:
        g = se(sel(s, "G"), bad)
        if g != 0:
            out["excluded"].append((s, float(g)))
            continue
        for a in ("S1", "S05"):
            if se(sel(s, a), bad) >= Fraction(1, 10):
                out["newly"][a].append(s)
    return out


def _need():
    if not RUN.exists():
        pytest.skip("run output absent")


def test_hashes():
    _need()
    for f, h in SHA.items():
        assert hashlib.sha256((RUN / f).read_bytes()).hexdigest() == h


def test_recompute_matches_recorded():
    _need()
    rows = load()
    assert len(rows) == 3000
    assert all(r["result"] != "aborted" for r in rows)
    o = compute(rows)
    assert o["pass"] == {"S1": 2, "S05": 0}
    assert o["newly"] == {"S1": ["p07f", "p08l", "p10l"], "S05": ["V7-3", "p07f"]}
    rep = json.load(open(RUN / "report.json"))
    assert rep["criterion_b"]["S1"]["newly_failing"] == o["newly"]["S1"]
    assert json.load(open(RUN / "replay-full.json"))["passed"] is True


def main():
    rows = load()
    m = [r for r in rows if r["kind"] == "main"]
    o = compute(rows)
    print("pass", o["pass"], "newly", o["newly"])
    print("excluded (greedy bad)", o["excluded"])
    print("aborted", Counter(r["arm"] for r in rows if r["result"] == "aborted"),
          "non-win reasons", Counter(r["reason"] for r in rows if r["result"] != "win").most_common(6))
    for s in DRAW:
        print(s, {a: float(v) for a, v in o["a"][s].items()})
        for seat in "AB":
            for a in ("G", "S1", "S05"):
                rs = [r for r in m if r["start"] == s and r["arm"] == a and r["subject_seat"] == seat]
                c = Counter(r["result"] for r in rs)
                n = len(rs)
                lo, hi = wilson(c["draw"], n)
                ms = [r["metrics"] for r in rs]
                ng = sum(x["nofig_picks"] for x in ms)
                ss = sum(x["search_nofig_picks"] for x in ms) / ng if ng else None
                print(f"  {s} {seat} {a} n={n} W{c['win']}/D{c['draw']}/L{c['loss']} draw {c['draw']/n:.3f} "
                      f"CI[{lo:.3f},{hi:.3f}] search_share={ss} "
                      f"firstsight={sum(x['first_sight_frame'] is not None for x in ms)/n:.3f} "
                      f"waitlock_macro={sum(x['wait_lock_macro'] for x in ms)}/{n} "
                      f"input={sum(x['wait_lock_input'] for x in ms)}/{n}")
    coll = [r for r in m if r["start"] not in DRAW]
    for a in ("G", "S1", "S05"):
        rs = [r for r in coll if r["arm"] == a]
        starts = sorted({r["start"] for r in rs})
        wr = [float(se([r for r in rs if r["start"] == s], lambda r: r["result"] == "win")) for s in starts]
        ms = [r["metrics"] for r in rs]
        ng = sum(x["nofig_picks"] for x in ms)
        print("coll", a, "n", len(rs), "starts", len(starts), "mean seat-equal win", sum(wr) / len(wr),
              "losses", sum(r["result"] == "loss" for r in rs), "draws", sum(r["result"] == "draw" for r in rs),
              "search share", sum(x["search_nofig_picks"] for x in ms) / ng,
              "firstsight", sum(x["first_sight_frame"] is not None for x in ms) / len(ms),
              "waitlock macro/input", sum(x["wait_lock_macro"] for x in ms), sum(x["wait_lock_input"] for x in ms))
    for a in ("S1", "S05"):
        for s in o["newly"][a]:
            g = [r for r in m if r["start"] == s and r["arm"] == a]
            print("newly", a, s, dict(Counter(r["result"] for r in g)),
                  {seat: dict(Counter(r["result"] for r in g if r["subject_seat"] == seat)) for seat in "AB"},
                  "greedy", se([r for r in m if r["start"] == s and r["arm"] == "G"], lambda r: r["result"] != "win"))
    rp = [r for r in rows if r["kind"] == "repeat"]
    print("repeat rows", len(rp), "seeds", sorted({r["seed"] for r in rp}), "results", dict(Counter(r["result"] for r in rp)))


if __name__ == "__main__":
    main()
