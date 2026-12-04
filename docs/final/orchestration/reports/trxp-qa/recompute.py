"""Independent QA recompute for TR-XP. Read-only on OUT; stdlib only.
Usage: python3 recompute.py OUT_DIR"""
import json, sys, collections
from fractions import Fraction

out = sys.argv[1]
rd = lambda f: [json.loads(l) for l in open(f"{out}/{f}") if l.strip()]
T, V = rd("rows-tuning.jsonl"), rd("rows-validation.jsonl")
full = json.load(open(f"{out}/replay-full.json"))
ok = True
SHA = "a6fac3c8596ffc8031bcb8a313953685cbcd9d5bba3fe4b438e8f2ee4b89eb45"


def chk(name, cond, detail=""):
    global ok
    ok &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name, detail)


for name, rows, nc in (("tuning", T, 32), ("validation", V, 16)):
    c = collections.Counter((r["arm"], r["kind"]) for r in rows)
    chk(f"{name} counts", c == {("G", "main"): nc, ("G", "repeat"): nc,
                                ("S1", "main"): 16 * nc, ("S05", "main"): 16 * nc}, dict(c))
    chk(f"{name} unique game_ids", len({r["game_id"] for r in rows}) == len(rows))
    chk(f"{name} opponent/weights", {r["opponent"] for r in rows} == {"baseline-4"}
        and {r["weights_sha256"] for r in rows} == {SHA})
    chk(f"{name} seeds", {r["seed"] for r in rows if r["arm"] != "G"} == set(range(30000, 30016))
        and {r["seed"] for r in rows if r["kind"] == "main" and r["arm"] == "G"} == {30000}
        and {r["seed"] for r in rows if r["kind"] == "repeat"} == {30015})
    chk(f"{name} temperatures", {(r["arm"], r["temperature"]) for r in rows}
        == {("G", None), ("S1", 1.0), ("S05", 0.5)})
    chk(f"{name} table field", {r["table"] for r in rows} == {name})
    chk(f"{name} starts", len({r["start"] for r in rows}) == 8)
    g = {}
    for r in rows:
        if r["arm"] == "G":
            g.setdefault((r["start"], r["subject_seat"], r["start_order"]), {})[r["kind"]] = r
    chk(f"{name} greedy repeat == main (result,state_hash,trace_sha)",
        all(d["main"]["result"] == d["repeat"]["result"] and d["main"]["state_hash"] == d["repeat"]["state_hash"]
            and d["main"]["trace_sha"] == d["repeat"]["trace_sha"] for d in g.values()), len(g))
    chk(f"{name} no aborted/fallback/policy_error rows",
        all(r["result"] != "aborted" and not sum(r["fallbacks"].values()) and not r["sampler_fallbacks"]
            and not r["policy_errors"] for r in rows))
    print("   result/reason:", dict(collections.Counter((r["result"], r["reason"]) for r in rows)))


def replay_set(rows):
    return {r["game_id"] for r in rows if r["arm"] == "G" or r["seed"] in (30000, 30001)
            or r["result"] in ("loss", "aborted") or r["reason"].startswith("draw")
            or sum(r["fallbacks"].values()) or r["sampler_fallbacks"] or r["policy_errors"]}


need = replay_set(T + V)
have = set(full["verified_game_ids"])
chk("replay-full passed", full["passed"] and not full["failed"] and not full["skipped"])
chk("replay set covered", need <= have, f"need {len(need)} have {len(have)} n_replayed {full['n_replayed']}")
chk("replay ids exist in rows", have <= {r["game_id"] for r in T + V})
print("replay items:", {k: v.get("passed") for k, v in full["items"].items()})


def cond(r):
    return (r["start"], r["subject_seat"], r["start_order"])


def classify(gd, sd, gl, sl):
    if gd == 0:
        return "No stalemate to remove"
    if sd < gd:
        return "Trade of draws for losses" if sl > gl else "Fewer draws without more losses"
    return "No reduction of stalemates observed"


for name, rows in (("tuning", T), ("validation", V)):
    print(f"\n== {name} ==")
    cl = {}
    for arm in ("G", "S1", "S05"):
        rs = [r for r in rows if r["arm"] == arm and r["kind"] == "main"]
        c = collections.Counter(r["result"] for r in rs)
        cl[arm] = dict(n=len(rs), W=c["win"], D=c["draw"], L=c["loss"],
                       dtu=sum(r["reason"] == "draw:time_up" for r in rs))
        print(arm, cl[arm])
    g = cl["G"]
    gmain = {cond(r): r for r in rows if r["arm"] == "G" and r["kind"] == "main"}
    for a in ("S1", "S05"):
        s = cl[a]
        sr = [r for r in rows if r["arm"] == a]
        gd, sd = Fraction(g["dtu"], g["n"]), Fraction(s["dtu"], s["n"])
        gl, sl = Fraction(g["L"], g["n"]), Fraction(s["L"], s["n"])
        cond_loss = sum(1 for k, gr in gmain.items() if gr["result"] != "loss"
                        and any(r["result"] == "loss" for r in sr if cond(r) == k))
        gdc = [k for k, gr in gmain.items() if gr["reason"] == "draw:time_up"]
        nd = sum(1 for k in gdc if any(r["reason"] != "draw:time_up" for r in sr if cond(r) == k))
        print(f"{a}: draw share G {float(gd):.4f} S {float(sd):.4f}; loss share G {float(gl):.4f} "
              f"S {float(sl):.4f}; conds sampled-loss&greedy-not-loss={cond_loss}; "
              f"greedy-draw conds with sampled non-draw={nd}/{len(gdc)} -> {classify(gd, sd, gl, sl)}")
    for what, f in (("draw:time_up", lambda r: r["reason"] == "draw:time_up"), ("loss", lambda r: r["result"] == "loss")):
        print("per-start", what, "(count/games):")
        for a in ("G", "S1", "S05"):
            st = collections.defaultdict(lambda: [0, 0])
            for r in rows:
                if r["arm"] == a and r["kind"] == "main":
                    st[r["start"]][1] += 1
                    st[r["start"]][0] += f(r)
            print("  ", a, {k: f"{d}/{n}" for k, (d, n) in sorted(st.items())})

print("\nALL CHECKS PASS" if ok else "\nSOME CHECKS FAILED")
sys.exit(0 if ok else 1)
