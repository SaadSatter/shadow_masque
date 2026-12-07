"""analyze.py FILE... : per-file W/D/L, by opponent, fatal-event classification, approach path"""
import json, sys, collections

SPIKES = {(2, 2, 2), (2, 2, 7), (4, 2, 6), (5, 2, 3)}


def fatal(r):
    """the death-by-spike event of the subject (or None): classify cause"""
    seat = r["seat"]
    other = "B" if seat == "A" else "A"
    out = []
    for e in r["ev"]:
        if e["dead"]:
            out.append(e)
    return out


def classify(r, e):
    who = "subj" if e["victim"] == r["seat"] else "opp"
    if e["kind"] == "recoil":
        cause = "recoil(own blocked attack)"
    else:
        cause = "guard stab" if e.get("reason") == "died:guard" else "rival hit"
    return who, cause


def path(r):
    """subject's room sequence with the first frame in each room"""
    seat = r["seat"]
    i = 1 if seat == "A" else 2
    seq, last = [], None
    for t in r["traj"]:
        room = t[i][0]
        if room != last:
            seq.append((room, t[0]))
            last = room
    return seq


def summarize(fn):
    rows = json.load(open(fn))
    print("=" * 90)
    print(fn, len(rows), "games")
    c = collections.Counter(r["result"] for r in rows)
    print("  W/D/L", dict(c))
    by = collections.defaultdict(collections.Counter)
    for r in rows:
        by[r["opp"]][r["result"]] += 1
    print("  by opp", {k: dict(v) for k, v in by.items()})
    fr = collections.Counter()
    for r in rows:
        if not r["deaths"]:
            continue
        for d in r["deaths"]:
            fr[(r["result"], d["role"], d["route"], tuple(d["cell"]))] += 1
    print("  spike deaths (result, role, route, cell):", dict(fr))
    cls = collections.Counter()
    detail = []
    for r in rows:
        for e in fatal(r):
            who, cause = classify(r, e)
            sdeath = [d for d in r["deaths"] if d["role"] == who]
            if sdeath:
                cls[(r["result"], who, cause, tuple(e["cell"]), e["dir"])] += 1
    print("  fatal events (result, victim, cause, victim cell, push dir):")
    for k, v in sorted(cls.items(), key=lambda x: -x[1]):
        print("    ", v, k)
    # subject loss frame and mean frames
    L = [r for r in rows if r["result"] == "loss"]
    if L:
        print("  loss frames: mean %.0f min %d max %d" % (sum(r["frames"] for r in L) / len(L), min(r["frames"] for r in L), max(r["frames"] for r in L)))
    W = [r for r in rows if r["result"] == "win"]
    if W:
        print("  win frames: mean %.0f" % (sum(r["frames"] for r in W) / len(W)))
    # route to room of fatal
    pc = collections.Counter()
    for r in L:
        pc[tuple(x[0] for x in path(r))] += 1
    print("  subject room sequence in losses:", dict(pc.most_common(5)))
    pw = collections.Counter()
    for r in W:
        pw[tuple(x[0] for x in path(r))] += 1
    print("  subject room sequence in wins:", dict(pw.most_common(5)))


for f in sys.argv[1:]:
    summarize(f)
