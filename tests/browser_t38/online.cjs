// QA T38: two-seat online (server, human room). node online.cjs <base-url> <outdir>
// Reads each browser's received WebSocket "state" frames (what that seat is sent).
"use strict";
const { launch, sleep } = require("./common.cjs");
const fs = require("fs");
const base = process.argv[2], out = process.argv[3];
const results = [];
const check = (name, ok, detail) => { results.push({ name, ok: !!ok, detail }); console.log((ok ? "PASS " : "FAIL ") + name + " " + (detail || "")); };

async function mk(browser, errors, tag) {
  const page = await browser.newPage();
  const rec = { last: null, frames: [] };
  page.on("console", (m) => { if (m.type() === "error") errors.push(tag + " console: " + m.text()); });
  page.on("pageerror", (e) => errors.push(tag + " page: " + e.message));
  page.on("websocket", (ws) => ws.on("framereceived", (f) => {
    const s = f.payload.toString();
    if (s.startsWith('{"type":"state"')) { rec.last = JSON.parse(s); rec.frames.push(s); }
  }));
  await page.goto(base);
  return { page, rec };
}
const v = (rec) => { const m = rec.last; const sv = m.seat_view; return { traps: sv.my_traps, left: sv.me.traps_left, pos: [sv.me.row, sv.me.col], keys: Object.keys(m).sort() }; };
async function tap(page, code, ms) { await page.keyboard.down(code); await sleep(ms); await page.keyboard.up(code); }

async function main() {
  const browser = await launch();
  const errors = [];
  const A = await mk(browser, errors, "A"), B = await mk(browser, errors, "B");
  await A.page.waitForSelector('#mode-pick button[data-mode="human"]', { timeout: 60000 });
  await A.page.click('#mode-pick button[data-mode="human"]');
  await A.page.click("#create-room");
  await A.page.waitForFunction(() => document.getElementById("room-code").textContent.trim().length === 4, null, { timeout: 30000 });
  const code = (await A.page.textContent("#room-code")).trim();
  await B.page.waitForSelector('#mode-pick button[data-mode="human"]', { timeout: 60000 });
  await B.page.click('#mode-pick button[data-mode="human"]');
  await B.page.waitForSelector("#code-input", { timeout: 60000 });
  await B.page.fill("#code-input", code);
  await B.page.click("#join-room");
  await sleep(5000);
  check("both seats got state frames", A.rec.last && B.rec.last, `A=${!!A.rec.last} B=${!!B.rec.last}`);
  console.log("seats", A.rec.last.seat, B.rec.last.seat, "A", JSON.stringify(v(A.rec)), "B", JSON.stringify(v(B.rec)));
  const a0 = v(A.rec), b0 = v(B.rec);
  const bFramesBefore = B.rec.frames.length;
  await A.page.click("#game");
  await tap(A.page, "KeyE", 150); await sleep(2000);
  const a1 = v(A.rec), b1 = v(B.rec);
  check("online: E (seat A) places a trap for A (left -1, 1 rigged)", a1.left === a0.left - 1 && a1.traps.length === 1, JSON.stringify(a1));
  check("online: seat B payload shows no trap, traps_left unchanged", b1.traps.length === 0 && b1.left === b0.left, JSON.stringify(b1));
  check("online: B's state message has the same key set as before", JSON.stringify(b1.keys) === JSON.stringify(b0.keys));
  // No coordinate of A's trap in B's frames as 'my_traps'; the raw B frames never contain A's trap cell as a trap
  const aCell = JSON.stringify(a1.traps);
  const leak = B.rec.frames.slice(bFramesBefore).filter((s) => JSON.parse(s).seat_view.my_traps.length > 0).length;
  check("online: no B frame after the rig carries a my_traps entry", leak === 0, `leaking frames ${leak}; A trap ${aCell}`);
  const bad = B.rec.frames.slice(bFramesBefore).filter((s) => /rig|owner|seed/i.test(Object.keys(JSON.parse(s)).join(" ")));
  check("online: no rig/owner/seed top-level field in B frames", bad.length === 0);
  await A.page.screenshot({ path: out + "/online-A.png" });

  // seat B with its own key
  await B.page.click("#game");
  await tap(B.page, "Semicolon", 150); await sleep(2000);
  const a2 = v(A.rec), b2 = v(B.rec);
  check("online: ; (seat B) places a trap for B", b2.left === b0.left - 1 && b2.traps.length === 1, JSON.stringify(b2));
  check("online: seat A unchanged by B's rig", a2.traps.length === 1 && a2.left === a1.left, JSON.stringify(a2));

  // cross set: seat A pressing ';' rigs A's own seat (decision #55); walk first so the cell differs
  await A.page.keyboard.down("KeyA"); await sleep(300); await A.page.keyboard.up("KeyA"); await sleep(500);
  await tap(A.page, "Semicolon", 150); await sleep(2000);
  const a3 = v(A.rec), b3 = v(B.rec);
  check("online: seat A pressing ; rigs A's own seat (a second trap)", a3.traps.length === 2 && a3.left === a1.left - 1, JSON.stringify(a3));
  check("online: seat B still unchanged", b3.traps.length === 1 && b3.left === b2.left, JSON.stringify(b3));

  // limit: keep walking and rigging
  for (let i = 0; i < 8; i++) {
    await A.page.keyboard.down("KeyA"); await sleep(250); await A.page.keyboard.up("KeyA"); await sleep(400);
    await tap(A.page, "KeyE", 150); await sleep(1400);
  }
  const a4 = v(A.rec);
  check("online: never more than 4 spent (rigged + left <= 4, left >= 0; a sprung trap leaves the list)", a4.left >= 0 && a4.traps.length + a4.left <= 4, JSON.stringify(a4));
  await A.page.screenshot({ path: out + "/online-A-limit.png" });
  await B.page.screenshot({ path: out + "/online-B.png" });
  check("no console/page errors", errors.length === 0, errors.join(" | "));
  await browser.close();
  fs.writeFileSync(out + "/online-results.json", JSON.stringify(results, null, 1));
  process.exit(results.every((r) => r.ok) ? 0 : 1);
}
main().catch((e) => { console.error("ERROR", e); process.exit(2); });
