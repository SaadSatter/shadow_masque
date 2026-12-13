const { chromium } = require("playwright");
(async () => {
  const b = await chromium.launch({ channel: "chrome" });
  const out = [];
  for (const q of ["?play=baseline", "?play=human"]) {
    for (const w of [1920, 1440, 1280, 900, 480]) {
      const p = await b.newPage({ viewport: { width: w, height: 1000 } });
      const errs = [];
      p.on("pageerror", e => errs.push(e.message));
      await p.goto("http://localhost:8217/index.html" + q);
      await p.waitForSelector('#status[data-state="ready"], #status[data-state="error"]', { timeout: 180000 });
      const st = await p.getAttribute("#status", "data-state");
      const r = await p.evaluate(() => {
        const cv = document.querySelector("#game canvas");
        const c = cv.getBoundingClientRect();
        const h = document.querySelector("#help").getBoundingClientRect();
        return { cw: c.width, ch: c.height, attrW: cv.width, attrH: cv.height, cl: c.left, cr: c.right, ct: c.top, cb: c.bottom,
          hl: h.left, hr: h.right, ht: h.top, hb: h.bottom, sw: document.documentElement.scrollWidth, iw: innerWidth,
          rows: document.querySelectorAll("#help tbody tr").length };
      });
      const overlap = !(r.cr <= r.hl || r.hr <= r.cl || r.cb <= r.ht || r.hb <= r.ct);
      out.push({ q, w, st, errs: errs.length, ...Object.fromEntries(Object.entries(r).map(([k, v]) => [k, Math.round(v)])), overlap, side: r.hl >= r.cr });
      await p.screenshot({ path: `shot_${q.slice(6)}_${w}.png`, fullPage: true });
      await p.close();
    }
  }
  console.table(out);
  await b.close();
})();
