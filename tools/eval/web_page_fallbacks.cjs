// WEB-PARITY Gate 2: the real page, real time (12 Hz), one pick at a time. Counts the page's own labelled
// fallback warnings (console.warn "AI seat fallback (source: fallback)") by reason, the frames advanced and
// whether the page text mentions a fallback. Also checks an unknown ?choice=. Usage:
//   node web_page_fallbacks.cjs <built site dir> <playwright parent dir> [throttle] [seconds]
const path = require("path"), http = require("http"), fs = require("fs");
const site = path.resolve(process.argv[2]);
const { chromium } = require(path.resolve(process.argv[3], "node_modules/playwright"));
const throttle = Number(process.argv[4] || 1), secs = Number(process.argv[5] || 40);
const exe = process.env.HOME + "/Library/Caches/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-mac-arm64/chrome-headless-shell";
const types = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json" };
const srv = http.createServer((q, r) => {
  const f = path.join(site, decodeURIComponent(q.url.split("?")[0]) || "/");
  fs.readFile(f.endsWith("/") ? f + "index.html" : f, (e, d) => { if (e) { r.statusCode = 404; r.end(); } else { r.setHeader("content-type", types[path.extname(f.endsWith("/") ? "i.html" : f)] || "application/octet-stream"); r.end(d); } });
}).listen(8032, async () => {
  const b = await chromium.launch({ executablePath: exe });
  const links = ["?play=ai&choice=ai-aggressive", "?play=ai&choice=ai-average", "?play=ai&choice=ai-easy",
    "?play=baseline&choice=baseline-hunter", "?play=baseline&choice=baseline-skirmisher", "?play=baseline&choice=baseline-disarmer",
    "?play=ai&choice=ai-bogus", "?play=baseline&choice=nope"];
  for (const l of links) {
    const p = await b.newPage(); const warns = [], errs = [];
    p.on("console", (m) => { if (m.type() === "warning" && /fallback/.test(m.text())) warns.push(m.text()); });
    p.on("pageerror", (e) => errs.push(e.message));
    if (throttle > 1) { const c = await p.context().newCDPSession(p); await c.send("Emulation.setCPUThrottlingRate", { rate: throttle }); }
    await p.goto("http://localhost:8032/" + l);
    await p.waitForSelector('#status[data-state="ready"], #status[data-state="error"]', { timeout: 180000 });
    await p.click("#game").catch(() => {});
    const f0 = Number(await p.textContent("#frames"));
    await p.keyboard.down("KeyD");
    await p.waitForTimeout(secs * 1000);
    await p.keyboard.up("KeyD");
    const f1 = Number(await p.textContent("#frames"));
    const body = await p.textContent("body");
    const label = await p.evaluate(() => { const e = document.querySelector("#rival, #rival-label, .rival"); return e ? e.textContent : null; });
    console.log(JSON.stringify({ link: l, throttle, secs, frames: f1 - f0, fps: +((f1 - f0) / secs).toFixed(1), state: await p.getAttribute("#status", "data-state"),
      fallback_warnings: warns.length, reasons: [...new Set(warns.map((w) => (w.match(/reason[^,}]*/) || [""])[0]))], text_mentions_fallback: /fallback|slow_answer/.test(body), label, errs }));
    await p.close();
  }
  await b.close(); srv.close();
});
