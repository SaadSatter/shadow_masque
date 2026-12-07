"""tail.py FILE INDEX_SELECTOR [N] [STEP]: print the last N frames (stride STEP) of the selected game.
selector: integer index, or  loss:K  (K-th loss), or cause:guard|rival:K"""
import json, sys
rows = json.load(open(sys.argv[1]))
sel = sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 40
st = int(sys.argv[4]) if len(sys.argv) > 4 else 2
if sel.isdigit():
    r = rows[int(sel)]
else:
    kind, k = sel.rsplit(":", 1)
    k = int(k)
    if kind == "loss":
        c = [r for r in rows if r["result"] == "loss"]
    elif kind.startswith("cause"):
        want = kind.split("=")[1]
        c = [r for r in rows if r["result"] == "loss" and any(e["dead"] and (e.get("reason") == "died:guard") == (want == "guard") for e in r["ev"])]
    r = c[k]
print({k: v for k, v in r.items() if k not in ("traj",)})
print("fields: frame | subj/A and opp/B: (room,row,col,facing,posture,hp,attack,stance,knocked) | guards")
t = r["traj"]
last = t[-1][0]
for x in t:
    if x[0] > last - n and ((last - x[0]) % st == 0):
        print(x)
