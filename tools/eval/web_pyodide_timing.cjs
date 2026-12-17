// WEB-PARITY Gate 2: per-decision time of each in-browser controller inside Pyodide (headless Chromium),
// against the 0.04 s budget. Usage: node web_pyodide_timing.cjs <built site dir> <playwright module dir> [throttle]
// Serves the built page, loads Pyodide from the CDN as the page does, unpacks game.zip, fetches the lazy
// weights, makes each pick, drives scripted keys for TICKS ticks and records every rival call's duration.
const path = require("path"), http = require("http"), fs = require("fs");
const site = path.resolve(process.argv[2]);
const { chromium } = require(path.resolve(process.argv[3], "node_modules/playwright"));
const throttle = Number(process.argv[4] || 1);
const TICKS = Number(process.env.TICKS || 900);
const exe = process.env.HOME + "/Library/Caches/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-mac-arm64/chrome-headless-shell";
const srv = http.createServer((q, r) => {
  const f = path.join(site, decodeURIComponent(q.url.split("?")[0]));
  fs.readFile(f, (e, d) => { if (e) { r.statusCode = 404; r.end(); } else { r.end(d); } });
}).listen(8031, async () => {
  const b = await chromium.launch({ executablePath: exe });
  const p = await b.newPage();
  p.on("pageerror", (e) => console.error("pageerror", e.message));
  await p.goto("http://localhost:8031/main.js");
  if (throttle > 1) {
    const c = await p.context().newCDPSession(p);
    await c.send("Emulation.setCPUThrottlingRate", { rate: throttle });
  }
  await p.addScriptTag({ url: "https://cdn.jsdelivr.net/pyodide/v0.27.7/full/pyodide.js" });
  const out = await p.evaluate(async (TICKS) => {
    const py = await loadPyodide({ indexURL: "https://cdn.jsdelivr.net/pyodide/v0.27.7/full/" });
    py.unpackArchive(await (await fetch("game.zip")).arrayBuffer(), "zip", { extractDir: "/home/pyodide/game" });
    py.runPython("import sys,os\nsys.path.insert(0,'/home/pyodide/game')\nos.makedirs('/home/pyodide/game/rival_weights',exist_ok=True)");
    const man = await (await fetch("manifest.json")).json();
    for (const n of man.lazy_files) {
      py.FS.writeFile("/home/pyodide/game/" + n, new Uint8Array(await (await fetch(n)).arrayBuffer()));
    }
    py.runPython(`
import json, time, random
from web.browser_play import make_pick_game, MeasuredRival
_orig = MeasuredRival.__call__
TIMES = []
def _timed(self, o, l):
    t = time.perf_counter(); r = _orig(self, o, l); TIMES.append(time.perf_counter() - t); return r
MeasuredRival.__call__ = _timed
KEYS = ["a", "d", "w", "s", "f", "g", "t", "e", "lshift"]
def run(kind, choice, seed, ticks):
    TIMES.clear()
    g = make_pick_game(kind, choice, seed)
    g.rival.budget_s = 1e9
    r = random.Random(1000 + seed); held = {}
    t0 = time.perf_counter(); tick_t = []
    for i in range(ticks):
        if i % 6 == 0:
            held = {k: True for k in KEYS if r.random() < 0.3}; held["d"] = True
        g.press(held); a = time.perf_counter(); g.tick_json(); tick_t.append(time.perf_counter() - a)
    ts = sorted(TIMES); n = len(ts)
    q = lambda f: ts[min(n - 1, int(f * n))] if n else None
    return {"choice": choice, "seed": seed, "ticks": ticks, "rival_calls": n,
            "over_0.04": sum(1 for x in ts if x > 0.04), "frac_over": (sum(1 for x in ts if x > 0.04) / n) if n else None,
            "p50_ms": q(.5) * 1e3, "p95_ms": q(.95) * 1e3, "p99_ms": q(.99) * 1e3, "max_ms": ts[-1] * 1e3,
            "ticks_over_83ms": sum(1 for x in tick_t if x > 1 / 12), "tick_max_ms": max(tick_t) * 1e3}
`);
    const run = py.globals.get("run");
    const res = [];
    for (const [k, c] of [["ai", "ai-aggressive"], ["ai", "ai-average"], ["ai", "ai-easy"], ["baseline", "baseline-hunter"], ["baseline", "baseline-skirmisher"], ["baseline", "baseline-disarmer"]]) {
      for (const seed of [0, 1]) {
        const r = run(k, c, seed, TICKS); res.push(r.toJs ? Object.fromEntries(r.toJs()) : r);
      }
    }
    return res;
  }, TICKS);
  console.log(JSON.stringify({ throttle, ticks: TICKS, results: out }));
  await b.close(); srv.close();
});
