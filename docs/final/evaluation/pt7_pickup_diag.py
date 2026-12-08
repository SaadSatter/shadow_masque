"""PT-7-pickup Gate 2 diagnostic (Evaluation Specialist). Development starts only (tuning,
tuning_ledge, validation_b); never held-out or H7. Run from the repo root at the commit under test:

    python3 docs/final/evaluation/pt7_pickup_diag.py OUT.json
    python3 docs/final/evaluation/pt7_pickup_diag.py --diff BASE.json NEW.json

Per game (start x seat x opponent x bot) records a hash of both seats' input traces plus the
outcome, and how many times a Rival entered _pickup while disguised (counted on entry, so it means the
same thing before and after the #277 change)."""
import hashlib
import json
import sys

sys.path.insert(0, ".")
from agents import modes  # noqa: E402
from evaluation.spec import episode_factory, load_scenario_file  # noqa: E402
from pop import versus  # noqa: E402
from pop.versus_runner import VersusLimits, VersusRunner  # noqa: E402
from tests.test_t44c1_qa import _all_starts, _opp  # noqa: E402

BOTS = ("ai", "baseline", "baseline-disguise", "baseline-weapon", "baseline-weapon-spk1",
        "baseline-weapon-spk2", "baseline-weapon-spk3")
HITS = []
_orig = versus.Rival._pickup


def _wrapped(self):
    HITS.append(bool(self.disguised))
    return _orig(self)


versus.Rival._pickup = _wrapped


def main():
    if sys.argv[1] == "--diff":
        a, b = (json.load(open(p)) for p in sys.argv[2:4])
        by = {}
        for k in a:
            r = by.setdefault(k.split("|")[-1], [0, 0, 0, 0, 0])
            r[0] += 1
            r[1] += a[k]["hash"] != b[k]["hash"]
            r[2] += a[k]["pickups"] > 0
            r[3] += a[k]["pickups_disg"] > 0
            r[4] += a[k]["pickups_disg"]
        print("bot games differing games_with_pickup games_with_disguised_pickup disguised_pickups(base)")
        for bot, r in by.items():
            print(bot, *r)
        return
    out = {}
    for fn, scn, sid in _all_starts():
        sc = load_scenario_file(f"evaluation/scenarios/{fn}.json")[scn]
        st = next(s for s in sc.starts if s.id == sid)
        for seat in "AB":
            other = "B" if seat == "A" else "A"
            for kind in ("standin", "b4"):
                for bot in BOTS:
                    HITS.clear()
                    r = VersusRunner(episode_factory(sc, sid),
                                     {seat: modes.make_controller(bot), other: _opp(st, kind)},
                                     limits=VersusLimits(), threaded=False).run(0)
                    tr = {s: [(x["frame"], str(x["input"])) for x in r["traces"][s] if "input" in x] for s in "AB"}
                    h = hashlib.sha256(json.dumps([tr, r.get("outcome"), r.get("status")],
                                                  sort_keys=True, default=str).encode()).hexdigest()[:16]
                    out[f"{fn}|{sid}|{seat}|{kind}|{bot}"] = {
                        "hash": h, "pickups": len(HITS), "pickups_disg": sum(HITS), "status": r.get("status")}
    json.dump(out, open(sys.argv[1], "w"), indent=0)


if __name__ == "__main__":
    main()
