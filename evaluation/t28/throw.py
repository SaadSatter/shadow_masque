import sys
sys.path.insert(0, "tests")
from test_t28_qa_probes import ep_at, figs

# B at room 1 col 3 row 1 facing right; A (observer) 5..8 columns away to the right, unseen.
for gap in (5, 6, 7, 8):
    ep = ep_at((1, 1, gap), (1, 1, 0), a_dir=-1, b_dir=+1)
    # A throws at B: A must be armed
    res = [ep.step("A", "DRAW")]
    for _ in range(40):
        ep.tick()
    seen = []
    ep.step("A", "THROW")
    for t in range(30):
        ep.tick()
        o = ep.observe("B")
        sw = o["swords"]
        if sw or figs(ep, "B"):
            seen.append((t, sw, len(figs(ep, "B"))))
    print("gap", gap, "legalA", [a for a in ep.legal_actions("A") if a == "THROW"], "events", seen[:6])
