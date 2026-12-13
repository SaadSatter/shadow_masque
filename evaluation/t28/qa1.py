import sys
sys.path.insert(0, "tests")
from test_qa_t02_r_v23 import episode, run, where, P

posts = {f"g{c}": (2, 0, (c, c), +1) for c in (1, 2, 4, 5, 6, 7, 8, 9)}
ep = episode((1, 0, 9, +1), (3, 0, 0, -1), posts)
ep.step("A", "JUMP_RIGHT")
ep.step("B", "JUMP_LEFT")
orig = ep._duel._nearest_free


def nf(seat, came):
    r = orig(seat, came)
    print("nearest_free", seat, "from", ep._duel.rivals[seat].kid.cell, "came", came, "->", r)
    return r


ep._duel._nearest_free = nf
run(ep, P.JUMP + 2)
print(where(ep, "A"), where(ep, "B"))
print("--- trace")
ep = episode((1, 0, 9, +1), (3, 0, 0, -1), posts)
ep.step("A", "JUMP_RIGHT")
ep.step("B", "JUMP_LEFT")
last = None
for i in range(P.JUMP + 4):
    ep.tick() if hasattr(ep, "tick") else None
    cur = (where(ep, "A"), where(ep, "B"), ep.last_result["A"].get("effect") if hasattr(ep, "last_result") else None)
    if cur != last:
        print(i, cur)
        last = cur
