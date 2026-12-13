// QA T39: local web page, frame by frame. node local.cjs <base-url> <outdir>
// Hooks JSON.parse and records one slim record per displayed payload (what the page draws from).
"use strict";
const { launch, sleep } = require("./common.cjs");
const { slim, dO, dY } = require("./analyse.cjs");
const fs = require("fs");
const base = process.argv[2], out = process.argv[3];
const results = [];
const check = (name, ok, detail) => { results.push({ name, ok: !!ok, detail }); console.log((ok ? "PASS " : "FAIL ") + name + " " + (detail || "")); };

async function open(browser, query, errors) {
  const page = await browser.newPage();
  page.on("console", (m) => { if (m.type() === "error") errors.push("console: " + m.text()); });
  page.on("pageerror", (e) => errors.push("page: " + e.message));
  await page.addInitScript(() => {
    const orig = JSON.parse; window.__raw = [];
    JSON.parse = function (s, r) { const v = orig.call(JSON, s, r);
      if (v && typeof v === "object" && (v.seat_view || v.seats)) { window.__raw.push(v); if (window.__raw.length > 4000) window.__raw.shift(); } return v; };
  });
  await page.goto(base + query);
  await page.waitForSelector('#status[data-state="ready"], #status[data-state="error"]', { timeout: 180000 });
  if ((await page.getAttribute("#status", "data-state")) !== "ready") throw new Error("not ready");
  await page.click("#game");
  return page;
}
// pull the recorded payloads out of the page, reduced in the page's own JS context? reduce here (node).
async function drain(page) { return page.evaluate(() => { const r = window.__raw; window.__raw = []; return r; }); }
const panels = (raw) => raw.map((p) => (p.seats ? [p.seats.A, p.seats.B] : [p]));

function judge(label, recs, opts) {
  // recs: slim records, consecutive displayed payloads of ONE panel
  const dels = []; for (let i = 1; i < recs.length; i++) dels.push(dO(recs[i - 1], recs[i]));
  const maxAbs = Math.max(0, ...dels.map(Math.abs));
  const lefts = [...new Set(recs.map((r) => r.left))];
  const seam = lefts.length > 1;
  const stoppedJumps = dels.filter((d, i) => recs[i + 1].col === recs[i].col && recs[i + 1].posture === recs[i].posture && recs[i + 1].motion === null && recs[i].motion === null && d !== 0 && recs[i + 1].meX === recs[i].meX && recs[i + 1].left !== recs[i].left).length;
  const oob = recs.reduce((s, r) => s + r.oob, 0);
  return { label, n: recs.length, maxAbs, lefts, seam, dels, oob, stoppedJumps };
}

async function main() {
  const browser = await launch(); const errors = [];
  // ---- two-player local: seat A runs right (KeyD), seat B stands (checks no spill into the other panel)
  let page = await open(browser, "?play=human", errors);
  await drain(page);
  await page.keyboard.down("KeyD"); await sleep(5500); await page.keyboard.up("KeyD"); await sleep(1200);
  let raw = await drain(page);
  const PA = panels(raw).map((x) => slim(x[0])), PB = panels(raw).map((x) => slim(x[1]));
  const a = judge("2p seat A running right", PA, {}), b = judge("2p seat B standing", PB, {});
  console.log(JSON.stringify({ n: a.n, lefts: a.lefts, maxAbs: a.maxAbs, oob: a.oob }), "B", JSON.stringify({ lefts: b.lefts, maxAbs: b.maxAbs, oob: b.oob }));
  check("2p: frames recorded", a.n > 60, "n=" + a.n);
  check("2p: seat A crossed at least one window-column change (the seam)", a.seam, "left values " + a.lefts);
  check("2p: seat A camera delta never larger than 8 px/frame (no column-sized jump)", a.maxAbs <= 8, "max |dO|=" + a.maxAbs + " deltas " + a.dels.filter((d) => d).slice(0, 60).join(","));
  const moving = PA.filter((r, i) => i && (PA[i - 1].meX === r.meX));
  const meSpread = (() => { const xs = PA.filter((r) => r.edges.left && r.edges.right && r.meX !== null).map((r) => r.meX); return xs.length ? Math.max(...xs) - Math.min(...xs) : null; })();
  check("2p: seat A's rival drawn at a constant screen x while unclamped (spread px)", meSpread !== null && meSpread <= 2, "spread=" + meSpread);
  // stopped at the end: last ~1s of frames
  const tail = a.dels.slice(-6);
  check("2p: camera delta 0 once the rival has stopped (last 6 frames, after release)", tail.every((d) => d === 0), tail.join(","));
  check("2p: seat B (standing) camera never moves", b.dels.every((d) => d === 0), "max " + b.maxAbs);
  check("2p: no draw outside the 352x192 room picture, either panel", a.oob === 0 && b.oob === 0, `A ${a.oob} B ${b.oob}`);
  // left-edge clamp: start; right edge: keep running
  const first = PA[0];
  console.log("A at start: left", first.left, "edges", JSON.stringify(first.edges), "meX", first.meX);
  await page.screenshot({ path: out + "/local-2p-run.png" });
  // keep running right to the right edge
  await drain(page);
  await page.keyboard.down("KeyD"); await sleep(9000); await page.keyboard.up("KeyD"); await sleep(800);
  raw = await drain(page);
  const PA2 = panels(raw).map((x) => slim(x[0]));
  const j2 = judge("2p seat A to the right edge", PA2, {});
  const rEdge = PA2.filter((r) => !r.edges.right);
  console.log("right-edge frames", rEdge.length, "lefts", j2.lefts, "max", j2.maxAbs);
  check("2p: running on, still no jump > 8 px and nothing outside the picture", j2.maxAbs <= 8 && j2.oob === 0, `max ${j2.maxAbs} oob ${j2.oob}`);
  if (rEdge.length > 10) {
    const rdel = []; for (let i = 1; i < PA2.length; i++) if (!PA2[i].edges.right && !PA2[i - 1].edges.right && PA2[i].left === PA2[i - 1].left) rdel.push(dO(PA2[i - 1], PA2[i]));
    check("2p: at the right edge the camera is pinned (no delta once clamped)", rdel.length === 0 || rdel.every((d) => d <= 0 || d === 0), "deltas at right edge " + rdel.slice(0, 20).join(","));
  } else console.log("note: right edge not reached");
  await page.screenshot({ path: out + "/local-2p-run2.png" });
  await page.close();

  // ---- one-player (vs baseline AI): seat A runs right, jumps
  page = await open(browser, "?play=baseline", errors);
  await drain(page);
  await page.keyboard.down("KeyD"); await sleep(4000); await page.keyboard.up("KeyD"); await sleep(600);
  raw = await drain(page);
  const P1 = panels(raw).map((x) => slim(x[0]));
  const o = judge("1p running", P1, {});
  check("1p: crossed a column change", o.seam, "lefts " + o.lefts);
  check("1p: no camera jump > 8 px", o.maxAbs <= 8, "max " + o.maxAbs);
  check("1p: nothing outside the picture", o.oob === 0, "oob " + o.oob);
  // jump arc bob: tap up (KeyW) a few times, record meYb relative to the screen, camera y via tile y mod? use meYb range
  await drain(page);
  await page.keyboard.down("KeyD"); await sleep(700); await page.keyboard.down("KeyW"); await sleep(250); await page.keyboard.up("KeyW"); await sleep(1200); await page.keyboard.up("KeyD"); await sleep(1200);
  raw = await drain(page);
  const PJ = panels(raw).map((x) => slim(x[0]));
  const ys = PJ.map((r) => r.meYb).filter((v) => v !== null);
  console.log("jump: meYb min/max", Math.min(...ys), Math.max(...ys), "postures", [...new Set(PJ.map((r) => r.posture))].join("/"), "motions", [...new Set(PJ.map((r) => r.motionEffect))].join("/"), "rows", [...new Set(PJ.map((r) => r.row))].join("/"), "tops", [...new Set(PJ.map((r) => r.top))].join("/"));
  const dys = []; for (let i = 1; i < PJ.length; i++) dys.push(dY(PJ[i - 1], PJ[i]));
  console.log("jump: per-frame camera dx", PJ.slice(1).map((r, i) => dO(PJ[i], r)).join(","));
  console.log("jump: per-frame camera dy", dys.join(","), "rival meYb per frame", PJ.map((r) => r.meYb).join(","));
  check("1p jump recorded (a non-run motion or posture)", new Set(PJ.map((r) => r.posture + "/" + r.motionEffect)).size > 1, [...new Set(PJ.map((r) => r.posture + "/" + r.motionEffect))].join(" "));
  await page.screenshot({ path: out + "/local-1p.png" });
  await page.close();
  check("no console/page errors", errors.length === 0, errors.join(" | "));
  await browser.close();
  fs.writeFileSync(out + "/local-results.json", JSON.stringify(results, null, 1));
  process.exit(results.every((r) => r.ok) ? 0 : 1);
}
main().catch((e) => { console.error("ERROR", e); process.exit(2); });
