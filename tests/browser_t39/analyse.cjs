// QA T39 helpers: reduce a payload to what the camera checks need. Not collected by pytest.
"use strict";
const COL_W = 32, ROOM_W = 320, ROOM_H = 192;
const LAYER = { back: 0, walls: 1, props: 2, gates: 3, floor: 4, details: 5, swords: 6, figures: 7, me: 8, meters: 9, hud: 10 };
const norm = (v, m) => ((v % m) + m) % m;
function mode(a) { const c = new Map(); let best = null, n = 0; for (const v of a) { const k = (c.get(v) || 0) + 1; c.set(v, k); if (k > n) { n = k; best = v; } } return best; }
function bbox(d) {
  if (d.rect) return [d.rect[0], d.rect[1], d.rect[0] + d.rect[2], d.rect[1] + d.rect[3]];
  if (d.line) return [Math.min(d.line[0], d.line[2]), Math.min(d.line[1], d.line[3]), Math.max(d.line[0], d.line[2]) + 1, Math.max(d.line[1], d.line[3]) + 1];
  return [d.x, d.y, d.x + d.w, d.y + d.h];
}
// One panel payload -> slim record. The camera shift mod 32 is read back from the page's own
// unclipped 32x32 tile draws (they sit at x = c*32 + shift), the way the browser draws them.
function slim(p) {
  const sv = p.seat_view, me = sv.me, draws = p.draw;
  const tiles = draws.filter((d) => d.img === "tiles" && d.w === COL_W && d.h === COL_W && d.layer === 0);
  let sx = mode(tiles.map((d) => norm(d.x, COL_W)));
  if (sx === null) sx = 0;
  if (sx > COL_W / 2) sx -= COL_W;
  let sy = mode(tiles.map((d) => norm(d.y, 63)));
  if (sy === null) sy = 0;
  const md = draws.filter((d) => d.layer === LAYER.me && d.img)[0] || null;
  let oob = 0;
  for (const d of draws) {
    if (d.layer === LAYER.back || d.layer === LAYER.hud) continue;
    const b = bbox(d);
    if (b[0] < 0 || b[1] < 0 || b[2] > ROOM_W || b[3] > ROOM_H) oob++;
  }
  return { left: sv.view.left, top: sv.view.top, edges: sv.edges, row: me.row, col: me.col, posture: me.posture, motion: me.motion,
    facing: me.facing, nfig: sv.figures.length, nsw: sv.swords.length,
    figDraws: draws.filter((d) => d.layer === LAYER.figures).length, swDraws: draws.filter((d) => d.layer === LAYER.swords).length,
    sxMod: sx, syMod: sy, top: sv.view.top, motionEffect: me.motion ? me.motion.effect : null, meX: md ? md.x + md.w / 2 : null, meYb: md ? md.y + md.h : null, oob, nDraw: draws.length,
    hudDraws: draws.filter((d) => d.layer === LAYER.hud).length };
}
// camera-origin delta between two records, mod 32 into (-16, 16]: O = left*32 - shift
function dO(a, b) {
  let d = (b.left * COL_W - b.sxMod) - (a.left * COL_W - a.sxMod);
  d = norm(d + 16, COL_W) - 16;
  if (d === -16) d = 16;
  return d;
}
function dY(a, b) {
  let d = (b.top * 63 - b.syMod) - (a.top * 63 - a.syMod);
  d = norm(d + 31, 63) - 31;
  return d;
}
module.exports = { slim, dO, dY, LAYER, COL_W, ROOM_W, ROOM_H };
