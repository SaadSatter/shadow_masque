"""arrive.py FILE COND : median first frame each seat is in room 5, and first frame on row 2 of room 5 / first frame at (5,2,2)"""
import json, sys, statistics
rows = [r for r in json.load(open(sys.argv[1])) if r["cond"] == sys.argv[2]]
res = {"subj": [], "opp": [], "subj_row2": [], "opp_row2": [], "subj_22": [], "opp_22": []}
for r in rows:
    si = 1 if r["seat"] == "A" else 2
    oi = 3 - si
    for who, i in (("subj", si), ("opp", oi)):
        f5 = next((t[0] for t in r["traj"] if t[i][0] == 5), None)
        f52 = next((t[0] for t in r["traj"] if t[i][0] == 5 and t[i][1] == 2), None)
        f22 = next((t[0] for t in r["traj"] if tuple(t[i][:3]) == (5, 2, 2)), None)
        for k, v in ((who, f5), (who + "_row2", f52), (who + "_22", f22)):
            if v is not None:
                res[k].append(v)
print(sys.argv[1], sys.argv[2], len(rows), "games; median first frame (n reaching):")
for k, v in res.items():
    if v:
        print("   %-10s median %5.0f  min %4d max %4d  n=%d" % (k, statistics.median(v), min(v), max(v), len(v)))
