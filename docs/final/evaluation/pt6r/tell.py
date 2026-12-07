"""PT-6R-eval: disguise tell check. Guards patrol rooms 4 and 5 (spike cells (4,2,6), (5,2,3)); rivals idle far away."""
import os, sys
sys.path.insert(0, os.getcwd()); sys.path.insert(0, "/private/tmp/claude-501/s/244113509349/scratchpad/pt6r")
import model as M
from pop import arena
from pop import tiles as T
from pop.versus import VersusEpisode

for mode in ("none", "r1g"):
    M.install(mode)
    ep = VersusEpisode(arena.situation("A"), {"A": (1, 2, 1, 1), "B": (3, 2, 6, -1)}, 0, 3600, arena.GUARD_POSTS)
    d = ep._duel
    sprung_frames = {4: 0, 5: 0}
    on_spike = {4: 0, 5: 0}
    near_but_unsprung = 0
    walked = {4: set(), 5: set()}
    for i in range(3000):
        d.tick()
        if d.terminal:
            break
        for cell, t in d.mech.spikes.items():
            if t > 0 and cell[0] in sprung_frames:
                sprung_frames[cell[0]] += 1
        for g in d.guards.values():
            if g.room in on_spike:
                walked[g.room].add(g.col)
                if d.geom.tile((g.room, g.row, g.col)) == T.SPIKES and not getattr(g, "downed", False):
                    on_spike[g.room] += 1
    print(mode, "ticks", i + 1, "sprung spike-frames by room", sprung_frames, "guard-frames standing on a spike cell", on_spike,
          "guard cols visited", {k: sorted(v) for k, v in walked.items()}, "terminal", d.terminal)
