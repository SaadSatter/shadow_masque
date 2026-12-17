"""WEB-PARITY Gate 2 probe: one game per (choice, seed) driven by a scripted human; prints one JSON line
per game with the sha256 of every tick's payload and the rival's fallback log.

    python3 -I tools/eval/web_parity_probe.py web    <extracted game.zip dir> <repo weights dir> ...
    python3 -I tools/eval/web_parity_probe.py server <repo root>

`web` runs the browser path (web.browser_play.make_pick_game, from the extracted archive, budget made
huge so timing cannot change a decision); `server` runs server/match.py's own construction
(make_game + ai_trio/baseline_trio.make_seat_rival + TimeLimitedRival). Same seed, same keys.
"""
import hashlib, json, os, random, shutil, sys

mode, root = sys.argv[1], sys.argv[2]
TICKS = int(os.environ.get("TICKS", "300"))
SEEDS = [int(s) for s in os.environ.get("SEEDS", "0,1,2").split(",")]
CHOICES = os.environ.get("CHOICES", "ai-aggressive,ai-average,ai-easy,baseline-default,baseline-hunter,"
                         "baseline-skirmisher,baseline-disarmer").split(",")
sys.path.insert(0, root)
os.chdir(root)
KEYS = ["a", "d", "w", "s", "f", "g", "t", "e", "lshift"]


def script(seed):
    r = random.Random(1000 + seed)
    held, out = set(), []
    for i in range(TICKS):
        if i % 6 == 0:
            held = {k for k in KEYS if r.random() < 0.3}
            if r.random() < 0.5:
                held.add("d")
        out.append(sorted(held))
    return out


def make(choice, seed):
    if mode == "web":
        from web.browser_play import make_pick_game, MeasuredRival
        kind = "ai" if choice.startswith("ai-") else "baseline"
        if choice == "baseline-default":
            from web.bridge import make_game
            g = make_game("human_vs_ai", "A", seed, "baseline")
            return g
        g = make_pick_game(kind, choice, seed)
        g.rival.budget_s = 1e9
        return g
    from web.bridge import make_game
    from server import ai_trio, baseline_trio
    from server.rival import TimeLimitedRival
    g = make_game("human_vs_ai", "A", seed, "baseline")
    if choice == "baseline-default":
        return g
    trio = ai_trio if choice.startswith("ai-") else baseline_trio
    g.rival = trio.make_seat_rival(choice)
    g.rival_label = g.rival.mode_label
    g.rival = TimeLimitedRival(g.rival, 5.0)
    return g


for choice in CHOICES:
    for seed in SEEDS:
        g = make(choice, seed)
        hs, pos, keysets = [], [], script(seed)
        for ks in keysets:
            g.press({k: True for k in ks})
            p = g.tick_json()
            hs.append(hashlib.sha256(json.dumps(json.loads(p), sort_keys=True).encode()).hexdigest()[:12])
            v = json.loads(p)["seat_view"]
            pos.append([v["room"], v["me"]["row"], v["me"]["col"]])
        fb = list(getattr(g.rival, "fallback_log", []) or [])
        pk = sorted(json.loads(p).keys())
        print(json.dumps({"choice": choice, "seed": seed, "n": len(hs), "digest": hashlib.sha256("".join(hs).encode()).hexdigest()[:16],
                          "pos_digest": hashlib.sha256(json.dumps(pos).encode()).hexdigest()[:16], "fallbacks": len(fb), "payload_keys": pk, "label": json.loads(p).get("rival")}), flush=True)
        if hasattr(g.rival, "close"):
            g.rival.close()
