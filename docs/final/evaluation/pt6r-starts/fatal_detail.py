"""fatal_detail.py FILE [WHO=subj|opp]: for each game in which WHO died by a spike push, report how WHO got to the victim cell,
dwell time there before the fatal hit, the attacker (guard or rival) and its cell, and the victim's weapon state."""
import json, sys, collections

fn = sys.argv[1]
who = sys.argv[2] if len(sys.argv) > 2 else "subj"
rows = json.load(open(fn))
if len(sys.argv) > 3:
    rows = [r for r in rows if r["cond"] == sys.argv[3]]
agg = collections.Counter()
dw = []
examples = []
for r in rows:
    seat = r["seat"]
    other = "B" if seat == "A" else "A"
    vseat = seat if who == "subj" else other
    di = 1 if vseat == "A" else 2
    oi = 2 if vseat == "A" else 1
    ev = [e for e in r["ev"] if e["dead"] and e["victim"] == vseat]
    if not ev or not any(d["role"] == who for d in r["deaths"]):
        continue
    e = ev[-1]
    vc = tuple(e["cell"])
    traj = r["traj"]
    # frames at the victim cell before the hit
    idx = [i for i, t in enumerate(traj) if t[0] == e["f"]]
    k = idx[0] if idx else len(traj) - 1
    k = max(0, k - 1)                                  # the tick before the push is applied
    j = k
    while j > 0 and tuple(traj[j][di][:3]) == vc and traj[j][di][4] in ("stan",):
        j -= 1
    dwell = traj[k][0] - traj[j][0]
    gdrop = [tuple(g)[2] for g in traj[j][3] if tuple(g)[0] == vc[0] and tuple(g)[1] == vc[1]]
    agg[('guard col at landing', tuple(gdrop))] += 1
    # how did it arrive: the posture in the frames just before arrival
    arr = "walk"
    for t in traj[max(0, j - 8): j + 1]:
        if t[di][4] == "fall":
            arr = "fall(drop)"
    # attacker
    if e.get("reason") == "died:guard":
        att = "guard"
        gc = [tuple(g) for g in traj[k][3] if tuple(g)[0] == vc[0] and tuple(g)[1] == vc[1]]
        acell = gc
    else:
        att = "rival"
        acell = tuple(traj[k][oi][:3])
    vst = traj[k][di]
    ost = traj[k][oi]
    vw = "armed" if vst[7] else "unarmed"
    opp_arrival = None
    # was the attacker west (-dir)?  victim pushed by e['dir']
    agg[(att, arr, "pushdir %+d" % e["dir"], "victim " + vw, "victim cell " + str(vc))] += 1
    dw.append(dwell)
    if len(examples) < 3:
        examples.append((r["cond"], r["opp"], r["seed"], e["f"], att, acell, "victim", vst[:3], vst[6], "attacker", ost[:3], ost[6], "dwell", dwell))
print(fn, "who =", who, "games", sum(v for k, v in agg.items() if k[0] != "guard col at landing"))
for k, v in agg.most_common():
    print("  ", v, k)
if dw:
    dw.sort()
    print("   dwell frames at the victim cell before the hit: min %d median %d max %d" % (dw[0], dw[len(dw) // 2], dw[-1]))
for x in examples:
    print("   ex:", x)
