import json, collections
O="pt6r/out/"; E="ev6/"
def tally(rows):
    n=len(rows); c=collections.Counter(r["result"] for r in rows)
    rt=collections.Counter((d["role"],d["route"]) for r in rows for d in r["deaths"])
    lrn=sum(v for (ro,_),v in rt.items() if ro in("learner","ctl")); opp=sum(v for (ro,_),v in rt.items() if ro=="opp")
    return f'{c["win"]}W/{c["draw"]}D/{c["loss"]}L n={n} frames={sum(r["frames"] for r in rows)/n:.0f} learnerSpikeDeaths={lrn} oppSpikeDeaths={opp} step(opp)={rt[("opp","step")]} step(learner)={rt[("learner","step")]+rt[("ctl","step")]}'
for subj in ("tr2","tr1"):
    old=json.load(open(O+f"r1g_{subj}.json")); new=json.load(open(E+f"bf_r1g_{subj}.json"))
    for b in ["greedy-b4","greedy-spec","greedy-lurk","sampled-problem","sampled-collateral"]:
        print(subj,b); print("   r1g, baseline unchanged :",tally([r for r in old if r["block"]==b])); print("   r1g, baseline step-aware:",tally([r for r in new if r["block"]==b]))
    if subj=="tr2":
        nn=json.load(open(E+"bf_none_tr2.json"))
        print("  tr2 none (old engine, step-aware baseline):", tally([r for r in nn if r["block"]=="sampled-problem"]))
old=json.load(open(O+"r1g_base.json")); new=json.load(open(E+"bf_r1g_base.json"))
for b in ["b4","dis","wpn","lurk","wait"]:
    print("base",b); print("   unchanged  :",tally([r for r in old if r["block"]==b])); print("   step-aware :",tally([r for r in new if r["block"]==b]))
