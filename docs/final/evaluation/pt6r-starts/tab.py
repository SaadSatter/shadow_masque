"""tab.py FILE... : W/D/L by condition and opponent; number of distinct (result, frames) outcomes; death-by-spike counts of subject"""
import json, sys, collections
for fn in sys.argv[1:]:
    rows = json.load(open(fn))
    print("==", fn.split("/")[-1])
    g = collections.defaultdict(list)
    for r in rows:
        g[(r["cond"], r["opp"])].append(r)
    for k in sorted(g):
        rs = g[k]
        c = collections.Counter(r["result"] for r in rs)
        sd = sum(1 for r in rs if any(d["role"] == "subj" for d in r["deaths"]))
        od = sum(1 for r in rs if any(d["role"] == "opp" for d in r["deaths"]))
        distinct = len({(r["result"], r["frames"]) for r in rs})
        print("  %-10s vs %-3s  W%2d D%2d L%2d | subj spike-death %2d opp spike-death %2d | distinct outcomes %2d | mean frames %.0f"
              % (k[0], k[1], c["win"], c["draw"], c["loss"], sd, od, distinct, sum(r["frames"] for r in rs) / len(rs)))
    tot = collections.defaultdict(collections.Counter)
    for r in rows:
        tot[r["cond"]][r["result"]] += 1
    print("  totals:", {k: dict(v) for k, v in sorted(tot.items())})
