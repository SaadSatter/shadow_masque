"""R-V15 timer scenario: rival A (drawn, mid) next to an armed mid-stance guard. A presses STANCE_UP (or DOWN),
waits `delay` frames, then LUNGE. The guard's stance copy comes from the real R-V15 timer (guard.update),
nothing is hand-set except the starting arrangement. Prints per delay: did A lose its sword, which frame.
Run from the checkout under test: python r_v15_scenario.py"""
import sys
sys.path.insert(0, ".")
from pop import arena
from tests.test_pt7_p1_protected_body import duel, rival

def trial(change, delay, quiet=False):
    ep = duel(a=(4, 2, 3, +1), b=(3, 2, 7, -1), posts=arena.GUARD_POSTS)
    d = ep._duel
    g = d.guards["barracks"]
    g.col, g.facing, g.sword, g.stance = 4, -1, "drawn", "mid"
    g.action = g.attack = None; g.cooldown = 10**6 if quiet else 0
    a = rival(ep, "A"); a.sword, a.stance = "drawn", "mid"
    ep.step("A", change); ep.tick()
    for _ in range(delay): ep.tick()
    ep.step("A", "LUNGE")
    lost = None; lunge_h = None; landed_in_windup = False
    for f in range(40):
        ep.tick()
        if a.attack and a.attack["phase"] == "windup":
            lunge_h = a.attack["height"]
            if g.stance_landed == d.frames and g.stance == lunge_h: landed_in_windup = True
        if not a.armed and lost is None: lost = f
    return {"quiet": quiet, "change": change, "delay": delay, "guard_landed_in_windup": landed_in_windup, "rival_disarmed": lost is not None, "frame": lost}

for quiet in (True, False):
    for ch in ("STANCE_UP", "STANCE_DOWN"):
        for dl in range(0, 14):
            print(trial(ch, dl, quiet))
