// QA T38: local web page. node local.cjs <base-url> <outdir>
// Hooks JSON.parse to read the page's own payload (what the page draws from).
"use strict";
const { launch, sleep } = require("./common.cjs");
const fs = require("fs");
const base = process.argv[2], out = process.argv[3];
const results = [];
const check = (name, ok, detail) => { results.push({ name, ok: !!ok, detail }); console.log((ok ? "PASS " : "FAIL ") + name + " " + (detail || "")); };

async function open(browser, query, errors) {
  const page = await browser.newPage();
  page.on("console", (m) => { if (m.type() === "error") errors.push("console: " + m.text()); });
  page.on("pageerror", (e) => errors.push("page: " + e.message));
  await page.addInitScript(() => {
    const orig = JSON.parse; window.__qa = null;
    JSON.parse = function (s, r) { const v = orig.call(JSON, s, r);
      if (v && typeof v === "object" && (v.seat_view || v.seats)) { window.__qa = v; } return v; };
  });
  await page.goto(base + query);
  await page.waitForSelector('#status[data-state="ready"], #status[data-state="error"]', { timeout: 180000 });
  const st = await page.getAttribute("#status", "data-state");
  if (st !== "ready") throw new Error("status " + st + " " + await page.textContent("#status"));
  await page.click("#game");
  return page;
}
const view = (page, seat) => page.evaluate((s) => { const p = window.__qa; const v = p.seats ? p.seats[s].seat_view : p.seat_view;
  return { traps: v.my_traps, left: v.me.traps_left, pos: [v.me.row, v.me.col], facing: v.me.facing, stance: v.me.stance }; }, seat);
async function tap(page, code, ms) { await page.keyboard.down(code); await sleep(ms); await page.keyboard.up(code); }

async function main() {
  const browser = await launch();
  const errors = [];
  // 1. local two-player: E rigs for seat A only, ; for seat B only
  let page = await open(browser, "?play=human", errors);
  let a0 = await view(page, "A"), b0 = await view(page, "B");
  console.log("start A", JSON.stringify(a0), "B", JSON.stringify(b0));
  await tap(page, "KeyE", 150); await sleep(1500);
  let a1 = await view(page, "A"), b1 = await view(page, "B");
  check("local2p: E rigs seat A (left -1, 1 rigged cell)", a1.left === a0.left - 1 && a1.traps.length === 1, JSON.stringify(a1));
  check("local2p: E leaves seat B untouched", b1.left === b0.left && b1.traps.length === 0, JSON.stringify(b1));
  await tap(page, "Semicolon", 150); await sleep(1500);
  let a2 = await view(page, "A"), b2 = await view(page, "B");
  check("local2p: ; rigs seat B only", b2.left === b0.left - 1 && b2.traps.length === 1 && a2.left === a1.left, JSON.stringify({ a2, b2 }));
  await page.screenshot({ path: out + "/local-2p.png" });
  await page.close();

  // 2. human vs baseline AI: either key rigs the player's own seat (A); limit of 4
  for (const [code, label] of [["KeyE", "E"], ["Semicolon", ";"]]) {
    page = await open(browser, "?play=baseline", errors);
    const s0 = await view(page, "A");
    await tap(page, code, 150); await sleep(1500);
    const s1 = await view(page, "A");
    check(`vs-AI: ${label} rigs own seat A`, s1.left === s0.left - 1 && s1.traps.length === 1, JSON.stringify({ s0, s1 }));
    await page.keyboard.down(code); await sleep(1500); await page.keyboard.up(code); await sleep(500);
    const s2 = await view(page, "A");
    check(`vs-AI: holding ${label} on the same cell does not rig it twice`, s2.traps.length <= 2 && s2.left >= s1.left - 1, JSON.stringify(s2));
    if (code === "KeyE") {
      for (let i = 0; i < 8; i++) {
        await page.keyboard.down("KeyA"); await sleep(250); await page.keyboard.up("KeyA"); await sleep(400);
        await tap(page, code, 150); await sleep(1400);
      }
      const s3 = await view(page, "A");
      check("vs-AI: never more than 4 spent (rigged + left <= 4, left >= 0; a sprung trap leaves the list)", s3.left >= 0 && s3.traps.length + s3.left <= 4, JSON.stringify(s3));
      await page.screenshot({ path: out + "/local-vsai-limit.png" });
    }
    await page.close();
  }
  // 3. hints text
  page = await open(browser, "?play=human", errors);
  const hints = await page.evaluate(() => document.body.innerText);
  check("page text mentions E and ; rig hints", /E rig a trap/.test(hints) && /; rig a trap/.test(hints), hints.slice(-500));
  await page.close();
  check("no console/page errors", errors.length === 0, errors.join(" | "));
  await browser.close();
  fs.writeFileSync(out + "/local-results.json", JSON.stringify(results, null, 1));
  process.exit(results.every((r) => r.ok) ? 0 : 1);
}
main().catch((e) => { console.error("ERROR", e); process.exit(2); });
