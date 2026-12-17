// G5-QA-UI (new check, 2026-12-17): browser check of the Controls panel (#87) and end screen (#99).
// Not run by pytest. Needs Playwright 1.49.1 (web/versions.json) and Chromium.
//   python3 tools/web/build.py
//   python3 -m http.server 8000 --directory web/dist &
//   python3 -m server --lan --port 8876 --rival none &
//   NODE_PATH=<dir with playwright> node tests/g5_qa_ui_browser.cjs http://127.0.0.1:8000/ http://127.0.0.1:8876/ [hosted|online|both]
"use strict";
const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const HOSTED = process.argv[2], ONLINE = process.argv[3], WHICH = process.argv[4] || "both";
const log = (...a) => console.log(new Date().toISOString().slice(11, 19), ...a);

async function controlsCheck(p, label) {
  const names = await p.evaluate(() => SMKeys.HELP.controls.map(r => r.name));
  assert(names.length >= 10, label + ": CONTROLS has rows");
  await p.click("#controls-button");
  assert(await p.locator("#controls-panel").isVisible(), label + ": opens");
  const text = await p.locator("#controls-content").innerText();
  const missing = names.filter(n => !text.includes(n));
  assert.deepEqual(missing, [], label + ": every CONTROLS row is shown");
  log(label, "controls panel lists all", names.length, "rows");
  await p.click("#controls-close");
  assert(!(await p.locator("#controls-panel").isVisible()), label + ": Close closes");
  await p.click("#controls-button");
  await p.keyboard.press("Escape");
  assert(!(await p.locator("#controls-panel").isVisible()), label + ": Escape closes");
  log(label, "opens, Close and Escape both close");
}
async function overlay(p, timeout) {
  await p.waitForSelector(".sm-rematch.sm-on", { timeout });
  return (await p.locator(".sm-end-title").textContent()).trim();
}

(async () => {
  const browser = await chromium.launch({ headless: true, ...(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {}) });
  const errors = [];
  const mk = async (vp) => { const p = await browser.newPage({ viewport: vp || { width: 1280, height: 800 } });
    p.on("pageerror", e => errors.push(e.message)); return p; };

  // In-page synthetic check of the title for each outcome, through the shipped SMUi (new check).
  const s = await mk(); await s.goto(HOSTED);
  const titles = await s.evaluate(() => ["won", "lost", "draw"].map(r => SMUi.rematchView({ status: "terminal", result: r, reason: "x" }, "none", {}).title)
    .concat([SMUi.rematchView({ status: "terminal", result: "draw", reason: "x" }, "none", { local: true }).title]));
  log("SMUi titles won/lost/draw/local-two-player:", JSON.stringify(titles));
  assert.deepEqual(titles.slice(0, 3), ["You Won", "You Lost", "Draw"]);
  await s.close();

  const jobs = [];
  if (WHICH !== "online") jobs.push((async () => {
    const p = await mk();
    await p.goto(HOSTED);
    await p.waitForSelector("#modes a.mode", { timeout: 60000 });
    await controlsCheck(p, "hosted-chooser");
    await Promise.all([p.waitForURL(/play=baseline/), (async () => { await p.click('#modes a.mode[href="?play=baseline"]');
      await p.click('#baseline-pick a[href="?play=baseline"]'); })()]);
    await p.waitForSelector('#status[data-state="ready"]', { timeout: 120000 });
    await controlsCheck(p, "hosted-in-game");
    log("hosted: waiting for the duel to end (idle human vs baseline, up to 330 s)");
    const t = await overlay(p, 330000);
    log("hosted: end screen title =", t, "| outcome line =", (await p.locator("#outcome").innerText()).trim());
    assert(["You Won", "You Lost", "Draw", "Game Over"].includes(t));
    const frames0 = await p.evaluate(() => window.__smLast ? JSON.stringify(window.__smLast).length : 0);
    await p.click(".sm-end-row .sm-rematch-btn:not(.sm-menu-btn)");
    await p.waitForSelector(".sm-rematch:not(.sm-on)", { state: "attached", timeout: 10000 });
    assert(!(await p.locator(".sm-rematch.sm-on").count()), "overlay hidden after Rematch");
    log("hosted: Rematch hides the end screen and a new duel runs");
    const t2 = await overlay(p, 330000);
    log("hosted: second duel also ends, title =", t2);
    await p.click(".sm-menu-btn");
    await p.waitForSelector("#modes a.mode", { state: "visible", timeout: 60000 });
    log("hosted: Main menu returns to the mode chooser");
  })());
  if (WHICH !== "hosted") jobs.push((async () => {
    const a = await mk(), b = await mk({ width: 1100, height: 760 });
    for (const p of [a, b]) { await p.goto(ONLINE); await p.locator("#status:not([data-state=\"loading\"])").waitFor(); }
    await controlsCheck(a, "online-lobby"); await controlsCheck(b, "online-lobby-b");
    for (const p of [a, b]) await p.locator('[data-mode="human"]').click();
    await a.click("#create-room");
    await a.waitForFunction(() => document.querySelector("#room-code").textContent.length === 4);
    await b.fill("#code-input", await a.textContent("#room-code")); await b.click("#join-room");
    for (const p of [a, b]) await p.locator('#status[data-state="playing"]').waitFor();
    await controlsCheck(a, "online-in-game");
    log("online: two humans idle; waiting for the duel limit (up to 330 s)");
    const [ta, tb] = await Promise.all([overlay(a, 330000), overlay(b, 330000)]);
    log("online: end titles A/B =", ta, "/", tb, "| outcome A =", (await a.locator("#outcome").innerText()).trim());
    assert.equal(ta, tb); assert(["Draw", "You Won", "You Lost"].includes(ta));
    await a.click(".sm-end-row .sm-rematch-btn:not(.sm-menu-btn)");
    await a.waitForFunction(() => /waiting/i.test(document.querySelector(".sm-end-row .sm-rematch-btn").textContent));
    log("online: A pressed Rematch -> waiting for rival; B note =", (await b.locator(".sm-rematch-note").innerText()).trim());
    await b.click(".sm-end-row .sm-rematch-btn:not(.sm-menu-btn)");
    for (const p of [a, b]) await p.waitForSelector(".sm-rematch:not(.sm-on)", { state: "attached", timeout: 15000 });
    assert.equal(await a.getAttribute("#status", "data-state"), "playing");
    log("online: both pressed Rematch -> end screen gone, status playing");
    const t3 = await Promise.all([overlay(a, 330000), overlay(b, 330000)]);
    await b.click(".sm-menu-btn");
    await b.waitForFunction(() => !location.search && document.querySelector('[data-mode="human"]'));
    log("online: second duel ended", t3.join("/"), "; Main menu on B returns to the lobby");
  })());
  await Promise.all(jobs);
  assert.deepEqual(errors, []);
  log("PASS (page errors: none)");
  await browser.close();
})().catch(e => { console.error("FAIL", e); process.exit(1); });
