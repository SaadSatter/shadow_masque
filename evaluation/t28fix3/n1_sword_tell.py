"""QA-N1: B throws at a disguised A vs at a guard post at the same column; does B's `swords` differ?
Run from a project root (this tree, or a `git archive 43784bb` tree): PYTHONPATH=. python n1_sword_tell.py"""
from pop import arena
from pop.versus import VersusEpisode


def make(a, b, posts):
    ep = VersusEpisode(arena.situation("A"), dict(arena.STARTS, A=a, B=b), 0, guard_posts=posts)
    for g in ep._duel.guards.values():
        g.pause = 10_000
    return ep


def run(gap):
    disg = make((1, 1, gap, -1), (1, 1, 0, +1), {})
    r = disg._duel.rivals["A"]
    r.disguised, r.sword, r.stance = True, "sheathed", None
    real = make((1, 2, 8, +1), (1, 1, 0, +1), {"fake": (1, 1, (gap, gap), -1)})
    for ep in (disg, real):
        ep.step("B", "DRAW")
    for _ in range(40):
        disg.tick()
        real.tick()
    for ep in (disg, real):
        ep.step("B", "THROW")
    diff = []
    for t in range(40):
        disg.tick()
        real.tick()
        a, b = disg.observe("B")["swords"], real.observe("B")["swords"]
        if a != b:
            diff.append((t, a, b))
    return diff


for gap in range(2, 9):
    d = run(gap)
    print(gap, "frames where B's swords differ:", len(d), d[:1], d[-1:])
