import json,collections
O="/private/tmp/claude-501/s/244113509349/scratchpad/pt6r/out/"; E="/private/tmp/claude-501/s/244113509349/scratchpad/ev6/"
def tally(rows):
    c=collections.Counter(r["result"] for r in rows)
    rt=collections.Counter((d["role"],d["route"]) for r in rows for d in r["deaths"])
    return dict(c), round(sum(r["frames"] for r in rows)/len(rows)), sum(1 for r in rows if r["deaths"]), dict(rt)
for mode,subj,blk,fn in [("none","tr2","greedy-b4","none_tr2_greedy-b4"),("r1g","tr2","greedy-b4","r1g_tr2_greedy-b4"),("none","tr1","greedy-b4","none_tr1_greedy-b4"),("r1g","tr1","greedy-b4","r1g_tr1_greedy-b4"),("r1g","tr2","greedy-lurk","r1g_tr2_greedy-lurk")]:
    new=json.load(open(E+fn+".json")); old=[r for r in json.load(open(O+f"{mode}_{subj}.json")) if r["block"]==blk]
    print(mode,subj,blk,"identical rows:",new==old,len(new),len(old)); print("  ",tally(new))
new=json.load(open(E+"r1g_base_b4_wait.json")); old=[r for r in json.load(open(O+"r1g_base.json")) if r["block"] in("b4","wait")]
print("base identical:",new==old,len(new),len(old))
for b in("b4","wait"): print(b,tally([r for r in new if r["block"]==b]))
