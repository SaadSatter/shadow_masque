// G4-RC item 3 and 4 (web label): browser smoke of one locally served build.
//   node browser_smoke.cjs <base-url> <label> <imgdir> <expected-rival: tr3|tr2> <inject: 0|1>
// Headless Chromium via playwright-core (outside the repo). The page is served by python -m http.server (no deployment).
"use strict";
const { chromium } = require(process.env.PW_DIR);
const [base, label, imgdir, expect, inject] = process.argv.slice(2);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const say = (s) => console.log(s);
const KEYS = ["KeyD", "KeyD", "KeyA", "KeyW", "KeyS", "KeyF", "KeyE", "Space"];
const HASH = { tr3: "ppo-tr3-7723bcee", tr2: "ppo-254690a8" };
let bad = 0;
const warns = [];
const check = (name, ok, d) => { if (!ok) bad++; say((ok ? "PASS " : "FAIL ") + `[${label}] ` + name + (d ? "  " + d : "")); };

async function openMode(browser, id, errors) {
  const page = await browser.newPage();
  page.on("console", async (m) => {
    if (m.type() === "error") errors.push(`${id} console: ` + m.text());
    if (m.type() === "warning" && m.text().startsWith("AI seat fallback")) {
      try { warns.push(await m.args()[1].jsonValue()); } catch (e) { warns.push({ unreadable: m.text() }); }
    }
  });
  page.on("pageerror", (e) => errors.push(`${id} page: ` + e.message));
  await page.addInitScript(() => {
    window.addEventListener("load", () => {}, true);
    document.addEventListener("load", (e) => {
      if (e.target && e.target.tagName === "SCRIPT" && typeof window.loadPyodide === "function" && !window.loadPyodide.__w) {
        const real = window.loadPyodide;
        const w = async (...a) => { const p = await real(...a); window.__py = p; return p; };
        w.__w = true; window.loadPyodide = w;
      }
    }, true);
  });
  await page.goto(base + "?play=" + id);
  await page.waitForSelector('#status[data-state="ready"], #status[data-state="error"]', { timeout: 180000 });
  const st = await page.getAttribute("#status", "data-state");
  if (st !== "ready") throw new Error("not ready: " + (await page.textContent("#status")));
  return page;
}

async function playToEnd(page, id) {
  await page.click("#game");
  const t0 = Date.now(); let shot = 0, held = null;
  await page.screenshot({ path: `${imgdir}/${label}-${id}-start.png` });
  while (Date.now() - t0 < 420000) {
    const text = (await page.textContent("#outcome")).trim();
    if (text) { await page.screenshot({ path: `${imgdir}/${label}-${id}-end.png` }); return { ended: true, text, secs: (Date.now() - t0) / 1000, frames: await page.textContent("#frames") }; }
    if (held) await page.keyboard.up(held);
    held = KEYS[Math.floor(Math.random() * KEYS.length)];
    await page.keyboard.down(held);
    await sleep(400);
    if (!shot && Date.now() - t0 > 20000) { shot = 1; await page.screenshot({ path: `${imgdir}/${label}-${id}-mid.png` }); }
  }
  return { ended: false, text: "", secs: (Date.now() - t0) / 1000, frames: await page.textContent("#frames") };
}

async function main() {
  const browser = await chromium.launch({ executablePath: process.env.CHROME_EXE });
  const errors = [];
  let page = await browser.newPage();
  await page.goto(base);
  await page.waitForSelector("#modes a.mode", { timeout: 60000 });
  const modes = await page.$$eval("#modes a.mode", (as) => as.map((a) => ({ href: a.getAttribute("href"), text: a.textContent })));
  const man = await page.evaluate(async () => (await fetch("manifest.json")).json());
  await page.screenshot({ path: `${imgdir}/${label}-chooser.png` });
  say(`[${label}] build ${man.build}  weights_sha256 ${man.weights_sha256}`);
  say(`[${label}] chooser: ${JSON.stringify(modes)}`);
  check("chooser lists the three modes (ai, baseline, human)", modes.length === 3 && ["?play=ai", "?play=baseline", "?play=human"].every((h) => modes.some((m) => m.href === h)));
  await page.close();
  for (const id of ["ai", "baseline"]) {
    const p = await openMode(browser, id, errors);
    const info = JSON.parse(await p.evaluate((mid) => window.__py.runPython(
      "import json, sys\nfrom agents import modes\nfrom agents.rl import policy\n" +
      "c = modes.make_controller('" + mid + "')\n" +
      "json.dumps({'controller': c.name, 'kind': c.kind, 'pin': policy.RIVAL_SHA256, 'sm_playtest': 'sm_playtest' in sys.modules})"), id));
    say(`[${label}] ?play=${id}: ${JSON.stringify(info)}  #rival="${await p.textContent("#rival")}"`);
    if (id === "ai") check(`default ai mode loads ${HASH[expect]}`, info.controller === HASH[expect] && info.pin.startsWith(expect === "tr3" ? "7723bcee" : "254690a8"));
    else check("baseline mode is the scripted baseline", info.kind === "scripted", info.controller);
    if (id === "ai" && inject === "1") {
      // one injected inference error in the page's own Pyodide process (third decision from now)
      await p.evaluate(() => window.__py.runPython(
        "from agents.rl import tr3\nreal = tr3.EncoderTR3.features\nn = [0]\n" +
        "def f(self, *a, **k):\n    n[0] += 1\n    if n[0] == 3:\n        raise RuntimeError('G4-RC injected')\n    return real(self, *a, **k)\n" +
        "tr3.EncoderTR3.features = f"));
      await p.click("#game");
      await sleep(15000);
      const lab = (await p.textContent("#rival")).trim();
      const uniq = new Set(warns.map((w) => `${w.seat}|${w.call ?? w.frame}`)).size;
      say(`[${label}] visible label after one injected failure: "${lab}" (honest names, decision #88: no count is shown on the page)`);
      say(`[${label}] browser console warnings "AI seat fallback (source: fallback)": ${warns.length} raw entries; entries: ${JSON.stringify(warns)}; unique failed decisions (seat+call): ${uniq}`);
      check("exactly one failed decision in the page's fallback log (console warnings, unique by seat+call)", uniq === 1, `raw console warnings ${warns.length}`);
    }
    const r = await playToEnd(p, id);
    say(`[${label}] ?play=${id} full game: ${JSON.stringify(r)}`);
    check(`?play=${id} plays from start to an ending`, r.ended, r.text);
    await p.close();
  }
  check("no console or page errors", errors.length === 0, errors.join(" | "));
  await browser.close();
  process.exit(bad ? 1 : 0);
}
main().catch((e) => { console.error(e); process.exit(1); });
