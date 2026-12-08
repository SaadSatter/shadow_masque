import json, statistics as S
from collections import Counter
rows=json.load(open("/private/tmp/claude-501/s/244113509349/scratchpad/lurk_eval/prof.json"))
for kind in ("all","b4s1","standin"):
    rs=[r for r in rows if kind=="all" or r["kind"]==kind]
    print("==",kind,len(rs))
    for b in ("hist","spk1"):
        x=[r[b] for r in rs]
        c=Counter(v["res"] for v in x)
        fa=[v["first_adj"] for v in x if v["first_adj"] is not None]
        fr=[v["first_armed"] for v in x if v["first_armed"] is not None]
        print(b,dict(c),"med frames",S.median(v["frames"] for v in x),"mean",round(S.mean(v["frames"] for v in x),1),
          "engaged",len(fa),"med first_adj",S.median(fa) if fa else None,"adj frames mean",round(S.mean(v["adj"] for v in x),1),
          "far frames mean",round(S.mean(v["far"] for v in x),1),"armed",len(fr),"med first_armed",S.median(fr) if fr else None,
          "wait share",round(sum(v["wait"] for v in x)/max(1,sum(v["inputs"] for v in x)),3),
          "me_term",dict(Counter(v["me_term"] for v in x)),"opp_term",dict(Counter(v["opp_term"] for v in x)))
d=[r for r in rows if r["hist"]!=r["spk1"]]
print("rows where any stat differs",len(d))
for r in d: print(r["fn"],r["sid"],r["seat"],r["kind"],"hist",r["hist"]["res"],r["hist"]["frames"],r["hist"]["me_term"],"| spk1",r["spk1"]["res"],r["spk1"]["frames"],r["spk1"]["me_term"])
