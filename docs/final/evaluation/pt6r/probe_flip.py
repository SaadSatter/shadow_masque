"""PT-6R-eval: per-frame trace of jump/flip over spike cells under the r1g model (grounded vs airborne)."""
import os, sys, json
sys.path.insert(0, os.getcwd()); sys.path.insert(0, "/private/tmp/claude-501/s/244113509349/scratchpad/pt6r")
import reach as R
import model as M
M.install("r1g")
SP = [(2,2,2),(2,2,7),(4,2,6),(5,2,3)]
ACTS = ("JUMP_LEFT","JUMP_RIGHT","RUN_JUMP_LEFT","RUN_JUMP_RIGHT","LEFT","RIGHT","STEP_LEFT","STEP_RIGHT")
rows = []
for sp in SP:
    for dc in (-4,-3,-2,-1,1,2,3,4):
        c = sp[2] + dc
        if not 0 <= c < 10: continue
        face = 1 if dc < 0 else -1
        st = (sp[0], sp[1], c, face, "standing", None)
        for a in ACTS:
            d = R.make(st)
            if a not in d.legal_actions("A"): continue
            d.submit("A", a)
            tr = []
            for i in range(300):
                d.tick()
                k = d.rivals["A"].kid
                tr.append((k.cell, k.posture, d.rivals["A"]._airborne))
                if d.terminal or (i >= 1 and not d.busy("A") and k.posture in ("standing","hanging","dead")): break
            k = d.rivals["A"].kid
            end = k.cell; dead = k.posture == "dead"
            crossed = (end[2]-sp[2])*face > 0 and (sp[2]-c)*face > 0 and end[0] == sp[0]
            mid = any(t[0] == sp and t[1] == "standing" and not t[2] for t in tr[:-1])
            rows.append({"spike": sp, "start": c, "act": a, "end": list(end), "dead": dead, "crossed": crossed,
                         "cells_seen": sorted({t[0][2] for t in tr}), "airborne_frames": sum(1 for t in tr if t[2]), "n": len(tr),
                         "grounded_on_spike_before_end": mid})
print("moves recorded", len(rows))
print("crossings alive:", sum(1 for r in rows if r["crossed"] and not r["dead"]), "crossings dead:", sum(1 for r in rows if r["crossed"] and r["dead"]))
print("grounded on spike cell before the move end:", sum(r["grounded_on_spike_before_end"] for r in rows))
ends = [r for r in rows if r["end"] == list(r["spike"])]
print("moves ending ON the spike cell:", len(ends), "dead:", sum(r["dead"] for r in ends), "by act:", sorted({r["act"] for r in ends}))
for r in rows:
    if r["crossed"]: print(r["spike"], r["start"], r["act"], "->", r["end"], "dead" if r["dead"] else "alive", "airborne frames", r["airborne_frames"], "/", r["n"], "cells seen", r["cells_seen"])
json.dump(rows, open("/private/tmp/claude-501/s/244113509349/scratchpad/ev6/probe_flip.json", "w"))
