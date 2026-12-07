import json, sys
rows = json.load(open(sys.argv[1]))
i = int(sys.argv[2]) if len(sys.argv) > 2 else 0
step = int(sys.argv[3]) if len(sys.argv) > 3 else 6
r = rows[i]
print({k: v for k, v in r.items() if k != "traj"})
t = r["traj"]
print("frame | A(room,row,col,face,post,hp,att,stance,kd) | B | guards")
for x in t[::step]:
    print(x)
print(t[-1])
