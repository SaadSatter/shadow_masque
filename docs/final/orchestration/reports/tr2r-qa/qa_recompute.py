"""QA independent recomputation of the TR-2 criteria from raw rows. No evaluation/ or tr2r/ imports."""
import json, glob, math, random, collections, sys
R = sys.argv[1]  # .../TR2-cmp
def load(arm):
    rows = {}
    for f in sorted(glob.glob(f"{R}/{arm}/*.jsonl")):
        for l in open(f):
            r = json.loads(l); rows[(r["block"], r["gid"])] = r
    return rows
T1, T2 = load("tr1"), load("tr2")
print("rows", len(T1), len(T2))
def wilson(k, n, z=1.96):
    if n == 0: return (0, 0)
    p = k/n; d = 1+z*z/n; c = p+z*z/(2*n); h = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))
    return (round((c-h)/d,4), round((c+h)/d,4))
def blk(D, b): return [r for (bb, g), r in D.items() if bb == b]
def wdl(rs):
    c = collections.Counter(r["result"] for r in rs); return c["win"], c["draw"], c["loss"]
for b in ["greedy-b4","greedy-wait","greedy-spec","greedy-lurk","sampled-problem","sampled-collateral","sampled-lurk"]:
    print(b, len(blk(T1,b)), len(blk(T2,b)), wdl(blk(T1,b)), wdl(blk(T2,b)))
# D1
def sights(D):
    s = collections.defaultdict(int)
    for r in blk(D, "greedy-wait"):
        s[r["start"]] += bool(r["sighted"])
    return s
s1, s2 = sights(T1), sights(T2)
starts = sorted(s1)
unaided = set(r["start"] for r in blk(T1, "greedy-wait") if r["result"] == "win" and not r["sighted"])
test = [s for s in starts if s not in unaided]
imp = [s for s in test if s2[s] > s1[s]]; wors = [s for s in test if s2[s] < s1[s]]
isv7 = lambda s: s.upper().startswith("V7")
print("D1 starts", len(starts), "unaided", sorted(unaided), "testable", len(test), "improved", len(imp), "worse", len(wors),
      "V7 improved", sum(isv7(s) for s in imp), "of", sum(isv7(s) for s in test), "train improved", sum(not isv7(s) for s in imp))
w1, w2 = blk(T1,"greedy-wait"), blk(T2,"greedy-wait")
print("sighted", sum(r["sighted"] for r in w1), sum(r["sighted"] for r in w2), "of", len(w1), len(w2))
print("seat-sight dist", collections.Counter(s1[s] for s in starts), collections.Counter(s2[s] for s in starts))
print("T2 wins w/ sight", sum(r["result"]=="win" and r["sighted"] for r in w2), "unaided", sum(r["result"]=="win" and not r["sighted"] for r in w2))
print("T1 wins w/ sight", sum(r["result"]=="win" and r["sighted"] for r in w1), "unaided", sum(r["result"]=="win" and not r["sighted"] for r in w1))
print("wilson abs", wilson(2,80), wilson(63,80), "improved-start wilson", wilson(len(imp), len(test)))
print("V7 sighted T1/T2", sum(r["sighted"] for r in w1 if isv7(r["start"])), sum(r["sighted"] for r in w2 if isv7(r["start"])))
# D2
def sampled_b4(D):
    return [r for r in blk(D,"sampled-problem")+blk(D,"sampled-collateral") if r["opp"]=="b4"]
for name, D in (("TR1",T1),("TR2",T2)):
    rs = sampled_b4(D); sg = [r for r in rs if r["sighted"]]
    c = collections.Counter(r["init"] for r in rs)
    L = c["learner"]
    print(name, "n", len(rs), "sighted", len(sg), dict(c), "cond", L, len(sg), round(L/len(sg),4), wilson(L,len(sg)), "all", round(L/len(rs),4), wilson(L,len(rs)))
    gs=[r for r in blk(D,"greedy-b4") if r["sighted"]]
    print("  greedy b4 cond", sum(r["init"]=="learner" for r in gs), len(gs))
rnd = random.Random(1)
def share_by_start(D, cond=True):
    d = collections.defaultdict(lambda: [0,0])
    for r in sampled_b4(D):
        if cond and not r["sighted"]: continue
        d[r["start"]][1]+=1; d[r["start"]][0]+= r["init"]=="learner"
    return d
for cond in (True, False):
    a, b = share_by_start(T1,cond), share_by_start(T2,cond)
    ss = sorted(set(a)|set(b))
    for D in (a,b):
        for s in ss: D[s]  # ensure keys
    diffs=[]; s1s=[]; s2s=[]
    for _ in range(10000):
        pick = [rnd.choice(ss) for _ in ss]
        p1 = sum(a[s][0] for s in pick)/max(1,sum(a[s][1] for s in pick))
        p2 = sum(b[s][0] for s in pick)/max(1,sum(b[s][1] for s in pick))
        diffs.append(p2-p1); s1s.append(p1); s2s.append(p2)
    q = lambda x: (round(sorted(x)[250]*100,1), round(sorted(x)[9749]*100,1))
    print("cluster cond" if cond else "cluster all", "diff", q(diffs), "T1", q(s1s), "T2", q(s2s))
# sighted fraction clustered
fr1=collections.defaultdict(lambda:[0,0]); fr2=collections.defaultdict(lambda:[0,0])
for D,F in ((T1,fr1),(T2,fr2)):
    for r in sampled_b4(D): F[r["start"]][1]+=1; F[r["start"]][0]+=bool(r["sighted"])
ss=sorted(fr1); d=[]
for _ in range(10000):
    pk=[rnd.choice(ss) for _ in ss]
    d.append(sum(fr2[s][0] for s in pk)/sum(fr2[s][1] for s in pk)-sum(fr1[s][0] for s in pk)/sum(fr1[s][1] for s in pk))
d.sort(); print("sighted-frac diff clustered", round(d[250]*100,1), round(d[9749]*100,1))
# WAIT-only clustered
d=[]
for _ in range(10000):
    pk=[rnd.choice(starts) for _ in starts]
    d.append(sum(s2[s]-s1[s] for s in pk)/len(pk))
d.sort(); print("wait sighted seats per start diff clustered", round(d[250],2), round(d[9749],2))
# D3
for st in ["p04f","p11l","V7-1","V7-5"]:
    for opp in ["b4","disguise","weapon"]:
        out=[]
        for D in (T1,T2):
            rs=[r for r in blk(D,"sampled-problem") if r["start"]==st and r["opp"]==opp]
            out.append((wdl(rs), round(sum(r["result"]=="draw" for r in rs)/len(rs),4) if rs else None))
        print("D3",st,opp,out)
for D,n in ((T1,"T1"),(T2,"T2")):
    g=blk(D,"greedy-b4")
    print(n,"greedy loss train",sum(r["result"]=="loss" and r["set"]=="train" for r in g),"nontrain",sum(r["result"]=="loss" and r["set"]!="train" for r in g), collections.Counter(r["set"] for r in g))
    print(n,"greedy b4 losses", [r["gid"] for r in g if r["result"]=="loss"])
    print(n,"greedy b4 draws", [r["gid"] for r in g if r["result"]=="draw"])
    gs=blk(D,"greedy-spec"); print(n,"spec draws",len([r for r in gs if r["result"]=="draw"]))
# D5
gb1 = collections.defaultdict(list)
for r in blk(T1,"greedy-b4"): gb1[r["start"]].append(r["result"])
prev=[s for s,v in gb1.items() if all(x=="win" for x in v)]
def dl(D,s):
    rs=[r for r in blk(D,"sampled-collateral") if r["start"]==s]
    return sum(r["result"]!="win" for r in rs)/len(rs), len(rs), sum(r["result"]!="win" for r in rs)
fails=[]
for s in prev:
    a,n1,k1=dl(T1,s); b,n2,k2=dl(T2,s)
    if b-a>=0.10-1e-9: fails.append((s,k1,k2,n1,n2))
print("prev successful", len(prev), "failing", fails)
print("largest rises", sorted(((round(dl(T2,s)[0]-dl(T1,s)[0],3),s) for s in prev))[-4:])
# D6
for label,blocks in (("sampled",{"sampled-problem","sampled-collateral"}),("greedy",{"greedy-b4"})):
    ks=[k for k,r in T1.items() if k[0] in blocks and r["opp"]=="b4" and r["result"]=="win" and T2[k]["result"]=="win"]
    def summ(D):
        h=[D[k]["hearts_lost"] for k in ks]; f=[D[k]["frames"] for k in ks]
        return sum(h)/len(h), sum(x>=2 for x in h)/len(h), sum(f)/len(f)
    a,b=summ(T1),summ(T2)
    print("D6",label,"n",len(ks),[round(x,4) for x in a],[round(x,4) for x in b],"dh",round(b[0]-a[0],4),"dshare pts",round((b[1]-a[1])*100,2),"len ratio",round(b[2]/a[2],3))
    bys=collections.defaultdict(list)
    for k in ks: bys[T1[k]["start"]].append(k)
    ss=sorted(bys); dh=[];dsh=[]
    for _ in range(10000):
        pk=[k for s in [rnd.choice(ss) for _ in ss] for k in bys[s]]
        h1=sum(T1[k]["hearts_lost"] for k in pk)/len(pk); h2=sum(T2[k]["hearts_lost"] for k in pk)/len(pk)
        s1_=sum(T1[k]["hearts_lost"]>=2 for k in pk)/len(pk); s2_=sum(T2[k]["hearts_lost"]>=2 for k in pk)/len(pk)
        dh.append(h2-h1); dsh.append((s2_-s1_)*100)
    dh.sort(); dsh.sort(); print("  clustered dh",round(dh[250],3),round(dh[9749],3),"dshare",round(dsh[250],2),round(dsh[9749],2))
print("never sighted sampled b4", sum(not r["sighted"] for r in sampled_b4(T1)), sum(not r["sighted"] for r in sampled_b4(T2)))
print("sampled b4 wdl", wdl(sampled_b4(T1)), wdl(sampled_b4(T2)))
print("sampled b4 draws never sighted", sum(r["result"]=="draw" and not r["sighted"] for r in sampled_b4(T1)), sum(r["result"]=="draw" and not r["sighted"] for r in sampled_b4(T2)))
for a,b in (("tr1","tr1-repro"),("tr2","tr2-det")):
    A={r["gid"]:r["state_hash"] for r in blk(load(a),"greedy-b4")}
    B={r["gid"]:r["state_hash"] for r in blk(load(b),"greedy-b4")}
    print("det",a,b,len(A),len(B),sum(A[g]!=B.get(g) for g in A))
print("fallbacks+policy errors", sum(sum(r["fallbacks"].values())+r["policy_errors"] for r in list(T1.values())+list(T2.values())))
print("tool verdicts", json.load(open(f"{R}/report.json"))["verdicts"])
