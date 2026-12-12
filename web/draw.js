// The Phaser drawer shared by the hosted page (main.js) and the online page
// (online.js), moved out of main.js unchanged (T13). It blits a payload's draw
// list: pooled Phaser objects, one per draw entry, depth = list order. No
// game logic. Loaded as window.SMDraw.
/* global Phaser */
(function (root) {
  "use strict";

  const ROOM_W = 320, ROOM_H = 192, STRIDE_Y = 189;
  const VIEW_W = 280, VIEW_H = 168;

  // The same seat-local projection as render/arena_camera.py. Only a room the
  // player has actually entered can acquire a position or a terrain texture.
  function makeCamera() {
    const origins = new Map();
    let room = null, row = 0, col = 0;
    let x = 0, y = 0, tx = 0, ty = 0;
    function has(ox, oy) {
      for (const p of origins.values()) if (p.x === ox && p.y === oy) return true;
      return false;
    }
    const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
    return {
      origins,
      observe(view) {
        const me = view.me;
        if (!origins.has(view.room)) {
          let ox = 0, oy = 0;
          if (room !== null) {
            const old = origins.get(room);
            const horizontal = Math.abs(me.col - col) >= 5;
            ox = old.x + (horizontal ? (me.col < col ? ROOM_W : -ROOM_W) : 0);
            oy = old.y;
            if (!horizontal || Math.abs(me.row - row) === 2) {
              oy += me.row > row ? -STRIDE_Y : STRIDE_Y;
            }
          }
          origins.set(view.room, {x: ox, y: oy});
        }
        const origin = origins.get(view.room);
        const left = origin.x - (has(origin.x - ROOM_W, origin.y) ? ROOM_W : 0);
        const right = origin.x + (has(origin.x + ROOM_W, origin.y) ? ROOM_W : 0);
        tx = clamp(origin.x + (me.col + 0.5) * 32 - VIEW_W / 2, left, right + ROOM_W - VIEW_W);
        const cols = [left, origin.x, right].filter(v => v < tx + VIEW_W && v + ROOM_W > tx);
        const top = origin.y - (cols.every(v => has(v, origin.y - STRIDE_Y)) ? STRIDE_Y : 0);
        const bottom = origin.y + (cols.every(v => has(v, origin.y + STRIDE_Y)) ? STRIDE_Y : 0);
        ty = clamp(origin.y + (me.row + 0.5) * 63 - VIEW_H / 2, top, bottom + ROOM_H - VIEW_H);
        if (room === null) { x = tx; y = ty; }
        room = view.room; row = me.row; col = me.col;
      },
      advance(seconds) {
        const f = 1 - Math.exp(-12 * Math.max(0, seconds));
        x += (tx - x) * f;
        y += (ty - y) * f;
        return [Math.round(x), Math.round(y)];
      },
    };
  }

  function makeDrawer(scene, panelW, gap) {
    const pools = { img: [], rect: [], line: [] };
    const used = { img: 0, rect: 0, line: 0 };

    function take(kind, create) {
      let obj = pools[kind][used[kind]];
      if (obj === undefined) {
        obj = create();
        obj.removeFromDisplayList();
        pools[kind].push(obj);
      }
      used[kind] += 1;
      obj.setVisible(true);
      return obj;
    }

    function frameKey(sheet, src) {
      const key = src.join(",");
      const tex = scene.textures.get(sheet);
      if (!tex.has(key)) {
        tex.add(key, 0, src[0], src[1], src[2], src[3]);
      }
      return key;
    }

    function colour(hex) {
      return parseInt(hex.slice(1), 16);
    }

    function draw(list, dy) {
      const objects = [];
      list.forEach(function (d) {
        if (d.img !== undefined) {
          const im = take("img", function () { return scene.add.image(0, 0, d.img); });
          im.setTexture(d.img, frameKey(d.img, d.src));
          im.setFlipX(d.flip);
          im.setDisplaySize(d.w, d.h);
          im.setOrigin(d.ox / d.w, d.oy / d.h);
          im.setPosition(d.x + d.ox, dy + d.y + d.oy);
          im.setAngle(d.rot);
          if (d.tint) { im.setTint(colour(d.tint)); } else { im.clearTint(); }
          objects.push(im);
        } else if (d.rect !== undefined) {
          const r = take("rect", function () { return scene.add.rectangle(0, 0, 1, 1, 0).setOrigin(0, 0); });
          r.setPosition(d.rect[0], dy + d.rect[1]);
          r.setSize(d.rect[2], d.rect[3]);
          r.setFillStyle(colour(d.color));
          objects.push(r);
        } else if (d.line !== undefined) {
          const l = take("line", function () { return scene.add.line(0, 0, 0, 0, 1, 1, 0).setOrigin(0, 0).setLineWidth(1); });
          l.setPosition(0.5, dy + 0.5);
          l.setTo(d.line[0], d.line[1], d.line[2], d.line[3]);
          l.setStrokeStyle(1, colour(d.color));
          objects.push(l);
        }
      });
      return objects;
    }

    const seats = [];
    function texture(width, height) {
      return scene.make.renderTexture({width, height}, false).setOrigin(0, 0);
    }
    function makePanel(i) {
      const dx = i * (panelW + gap);
      return {
        camera: makeCamera(), terrain: new Map(), room: null,
        live: texture(ROOM_W, ROOM_H),
        viewport: scene.add.renderTexture(dx, 0, VIEW_W, VIEW_H).setOrigin(0, 0)
          .setDisplaySize(panelW, ROOM_H),
        hud: scene.add.renderTexture(dx, ROOM_H, panelW, 8).setOrigin(0, 0),
      };
    }
    return {
      frame(panels) {
        panels.forEach(function (p, i) {
          const seat = seats[i] || (seats[i] = makePanel(i));
          seat.camera.observe(p.seat_view);
          seat.room = p.seat_view.room;
          if (!seat.terrain.has(seat.room)) seat.terrain.set(seat.room, texture(ROOM_W, ROOM_H));
          used.img = 0; used.rect = 0; used.line = 0;
          // Layers through details are terrain. Bodies, flying swords and meters
          // are composited onto a separate surface that lives for one state.
          seat.terrain.get(seat.room).clear().draw(draw(p.draw.filter(d => d.layer <= 5), 0));
          seat.live.clear().draw(draw(p.draw.filter(d => d.layer > 5 && d.layer < 10), 0));
          seat.hud.clear().draw(draw(p.draw.filter(d => d.layer === 10), -ROOM_H));
          seat.dirty = true;
        });
      },
      advance(seconds) {
        for (const seat of seats) {
          const [x, y] = seat.camera.advance(seconds);
          if (!seat.dirty && x === seat.x && y === seat.y) continue;
          seat.x = x; seat.y = y; seat.dirty = false;
          const visible = [];
          for (const [room, stone] of seat.terrain) {
            const origin = seat.camera.origins.get(room);
            const dx = origin.x - x, dy = origin.y - y;
            if (dx < VIEW_W && dy < VIEW_H && dx + ROOM_W > 0 && dy + ROOM_H > 0) {
              visible.push(stone.setPosition(dx, dy));
            }
          }
          const origin = seat.camera.origins.get(seat.room);
          visible.push(seat.live.setPosition(origin.x - x, origin.y - y));
          seat.viewport.clear().draw(visible);
        }
      },
      reset() {
        for (const seat of seats) {
          for (const stone of seat.terrain.values()) stone.destroy();
          seat.live.destroy(); seat.viewport.destroy(); seat.hud.destroy();
        }
        seats.length = 0;
      },
    };
  }

  root.SMDraw = Object.freeze({ makeDrawer, makeCamera });
})(typeof self !== "undefined" ? self : this);
