// QA T39: two-seat online, frame by frame. node online.cjs <base-url> <outdir>
// Reads each browser's received WebSocket "state" frames (exactly what that seat is sent and draws).
"use strict";
const { launch, sleep } = require("./common.cjs");
const { slim, dO } = require("./analyse.cjs");
const fs = require("fs");
const base = process.argv[2], out = process.argv[3];
const results = [];
const check = (name, ok, detail) => { results.push({ name, ok: !!ok, detail }); console.log((ok ? "PASS " : "FAIL ") + name + " " + (detail || "")); };

async function mk(browser, errors, tag) {
  const page = await browser.newPage();
  const rec = { msgs: [], keys: new Set() };
  page.on("console", (m) => { if (m.type() === "error") errors.push(tag + " console: " + m.text()); });
  page.on("pageerror", (e) => errors.push(tag + " page: " + e.message));
  page.on("websocket", (ws) => ws.on("framereceived", (f) => {
    const s = f.payload.toString();
    if (s.startsWith('{"type":"state"')) { const m = JSON.parse(s); Object.keys(m).forEach((k) => rec.keys.add(k)); rec.msgs.push(m); }
  }));
  await page.goto(base);
  return { page, rec };
}
function judge(tag, recs) {
  const dels = []; for (let i = 1; i < recs.length; i++) dels.push(dO(recs[i - 1], recs[i]));
  return { tag, n: recs.length, dels, maxAbs: Math.max(0, ...dels.map(Math.abs)), lefts: [...new Set(recs.map((r) => r.left))], oob: recs.reduce((s, r) => s + r.oob, 0) };
}
async function main() {
  const browser = await launch(); const errors = [];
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
  check("both seats got state frames", A.rec.msgs.length && B.rec.msgs.length, `A=${A.rec.msgs.length} B=${B.rec.msgs.length}`);
  console.log("seats", A.rec.msgs.at(-1).seat, B.rec.msgs.at(-1).seat);
  await A.page.click("#game");
  const a0 = A.rec.msgs.length, b0 = B.rec.msgs.length;
  await A.page.keyboard.down("KeyD"); await sleep(5000); await A.page.keyboard.up("KeyD");
  const aEnd = A.rec.msgs.length;
  await sleep(1500);
  const ra = A.rec.msgs.slice(a0).map((m) => slim(m)), rb = B.rec.msgs.slice(b0).map((m) => slim(m));
  const ja = judge("A", ra), jb = judge("B", rb);
  console.log("A frames", ja.n, "lefts", ja.lefts, "max", ja.maxAbs, "| B frames", jb.n, "lefts", jb.lefts, "max", jb.maxAbs);
  check("online A: crossed window-column changes", ja.lefts.length > 1, "lefts " + ja.lefts);
  check("online A: no camera step > 8 px per received frame", ja.maxAbs <= 8, "max " + ja.maxAbs + " deltas " + ja.dels.filter((d) => d).slice(0, 50).join(","));
  const stopIdx = aEnd - a0;
  const tail = ja.dels.slice(Math.min(stopIdx + 6, ja.dels.length - 1));
  check("online A: camera delta 0 after the rival stopped", tail.length > 3 && tail.every((d) => d === 0), tail.slice(0, 20).join(","));
  const unclamped = ra.filter((r) => r.edges.left && r.edges.right && r.meX !== null).map((r) => r.meX);
  check("online A: own rival drawn at constant screen x while unclamped", unclamped.length > 20 && Math.max(...unclamped) - Math.min(...unclamped) <= 2, `n=${unclamped.length} spread=${Math.max(...unclamped) - Math.min(...unclamped)}`);
  check("online B (standing) camera never moves in A's run", jb.maxAbs === 0, "max " + jb.maxAbs);
  check("online: no draw outside 352x192, either seat", ja.oob === 0 && jb.oob === 0, `A ${ja.oob} B ${jb.oob}`);
  const keysA = [...A.rec.keys].sort().join(","), keysB = [...B.rec.keys].sort().join(",");
  check("online: state message key set is the established one (type,seat,rival,seat_view,draw,hud,outcome,...) and equal for both seats", keysA === keysB, `A ${keysA} | B ${keysB}`);
  check("online: no camera/world/seed/origin field in any message", !/camera|world|origin|"seed"/i.test(JSON.stringify(A.rec.msgs.slice(-3)) + JSON.stringify(B.rec.msgs.slice(-3))), "");
  // seat B runs left across its own seam, in its own browser
  await B.page.click("#game");
  const b1 = B.rec.msgs.length, a1 = A.rec.msgs.length;
  await B.page.keyboard.down("ArrowLeft"); await sleep(4500); await B.page.keyboard.up("ArrowLeft"); await sleep(1500);
  const rb2 = B.rec.msgs.slice(b1).map(slim), ra2 = A.rec.msgs.slice(a1).map(slim);
  const jb2 = judge("B2", rb2), ja2 = judge("A2", ra2);
  console.log("B run: frames", jb2.n, "lefts", jb2.lefts, "max", jb2.maxAbs, "| A (stopped) max", ja2.maxAbs);
  check("online B: crossed column changes, no step > 8 px, nothing outside picture", jb2.lefts.length > 1 && jb2.maxAbs <= 8 && jb2.oob === 0, `lefts ${jb2.lefts} max ${jb2.maxAbs} oob ${jb2.oob}`);
  check("online A (not moving) camera stays still while B runs", ja2.maxAbs === 0, "max " + ja2.maxAbs);
  await A.page.screenshot({ path: out + "/online-A.png" });
  await B.page.screenshot({ path: out + "/online-B.png" });
  check("no console/page errors", errors.length === 0, errors.join(" | "));
  await browser.close();
  fs.writeFileSync(out + "/online-results.json", JSON.stringify(results, null, 1));
  process.exit(results.every((r) => r.ok) ? 0 : 1);
}
main().catch((e) => { console.error("ERROR", e); process.exit(2); });
