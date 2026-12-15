// The Rematch button (T13, decision #41), shared by the hosted page, the local
// page and the online page. No game rules here: it shows a button when the
// payload says the duel is over, and tells the page when it is pressed.
// Drawn from the generated dungeon art (art/tiles.png, granite) and the page
// palette, with hard pixel edges: no default browser button, no smoothing.
// Loaded by index.html and online.html as window.SMUi and by Node (ui.test.js).
(function (root, factory) {
  if (typeof module === "object" && module.exports) {
    module.exports = factory();
  } else {
    root.SMUi = factory();
  }
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  const HINT = "R or Enter";

  // What the button shows. `outcome` is the payload's outcome; `rematch` is
  // "none", "waiting" (this player pressed) or "rival_wants" (the other did).
  // The end-of-duel banner: "You Won", "You Lost" or "Draw" from this player's seat.
  // `opts.local` (two players at one keyboard) has no "you", so it says "Game Over".
  const TITLES = { won: "You Won", lost: "You Lost", draw: "Draw" };
  function endTitle(outcome, opts) {
    if (opts && opts.local) return "Game Over";
    return TITLES[outcome.result] || "Game Over";
  }

  function rematchView(outcome, rematch, opts) {
    if (!outcome || outcome.status !== "terminal") {
      return { visible: false, label: "", hint: "", disabled: false, note: "", title: "" };
    }
    const title = endTitle(outcome, opts);
    if (rematch === "waiting") {
      return { visible: true, label: "Waiting for rival…", hint: "", disabled: true, note: "", title: title };
    }
    return {
      title: title,
      visible: true,
      label: "Rematch",
      hint: HINT,
      disabled: false,
      note: rematch === "rival_wants" ? "Rival wants a rematch" : "",
    };
  }

  // Hard-edged and stepped, so nothing looks like a stock widget.
  const CSS = [
    ".sm-rematch { display: none; }",
    ".sm-rematch.sm-on { display: flex; position: fixed; inset: 0; z-index: 1000;",
    "  align-items: center; justify-content: center; background: rgba(0, 0, 0, 0.72); }",
    ".sm-end-panel { text-align: center; padding: 28px 36px; background: #1a1d28;",
    "  box-shadow: 4px 0 0 #0d0e12, -4px 0 0 #0d0e12, 0 4px 0 #0d0e12, 0 -4px 0 #0d0e12,",
    "    inset 4px 4px 0 #3a4256, inset -4px -4px 0 #0d0e12; }",
    ".sm-end-row { display: flex; gap: 16px; justify-content: center; align-items: stretch; }",
    ".sm-end-row .sm-rematch-btn { width: 260px; min-width: 260px; }",
    ".sm-rematch-note { color: #f0c040; font: bold 14px monospace; margin-bottom: 8px;",
    "  text-shadow: 2px 2px 0 #000; -webkit-font-smoothing: none; font-smooth: never; }",
    ".sm-rematch-btn { -webkit-appearance: none; appearance: none; cursor: pointer;",
    "  min-width: 224px; padding: 14px 24px 12px; border: 0; border-radius: 0;",
    "  background-color: #3a4256; background-image: url(art/tiles.png);",
    "  background-size: 256px 256px; background-position: -40px -120px;",
    "  image-rendering: pixelated; color: #f0c040; font: bold 20px monospace;",
    "  letter-spacing: 2px; text-transform: uppercase; text-shadow: 2px 2px 0 #000;",
    "  -webkit-font-smoothing: none; font-smooth: never;",
    "  box-shadow: 4px 0 0 #0d0e12, -4px 0 0 #0d0e12, 0 4px 0 #0d0e12, 0 -4px 0 #0d0e12,",
    "    inset 4px 4px 0 #8a93a8, inset -4px -4px 0 #1a1d28; }",
    ".sm-rematch-btn:hover:not(:disabled), .sm-rematch-btn:focus-visible {",
    "  color: #fff; outline: 4px solid #f0c040; outline-offset: 4px; }",
    ".sm-rematch-btn:active:not(:disabled) { transform: translate(2px, 2px); }",
    ".sm-rematch-btn:disabled { cursor: default; color: #9a968c; }",
    ".sm-end-title { color: #f0c040; font: bold 44px monospace; letter-spacing: 4px;",
    "  text-transform: uppercase; text-shadow: 4px 4px 0 #000; margin: 8px 0 16px;",
    "  -webkit-font-smoothing: none; font-smooth: never; }",
    ".sm-end-title.sm-lost { color: #e05050; }",
    ".sm-rematch-hint { display: block; font-size: 11px; color: #d8d4c8; letter-spacing: 1px;",
    "  margin-top: 4px; text-shadow: 1px 1px 0 #000; }",
  ].join("\n");

  // Create the button inside `parent`. Returns { update(view), press() }.
  // `onMenu` (optional) adds a "Main menu" button next to Rematch.
  function createRematch(doc, parent, onPress, onMenu) {
    const style = doc.createElement("style");
    style.textContent = CSS;
    doc.head.appendChild(style);
    const box = doc.createElement("div");
    box.className = "sm-rematch";
    const note = doc.createElement("div");
    note.className = "sm-rematch-note";
    const btn = doc.createElement("button");
    btn.type = "button";
    btn.className = "sm-rematch-btn";
    btn.addEventListener("click", function () { onPress(); });
    const panel = doc.createElement("div");
    panel.className = "sm-end-panel";
    const title = doc.createElement("div");
    title.className = "sm-end-title";
    const row = doc.createElement("div");
    row.className = "sm-end-row";
    panel.appendChild(title);
    panel.appendChild(note);
    panel.appendChild(row);
    row.appendChild(btn);
    box.appendChild(panel);
    if (typeof onMenu === "function") {
      const menu = doc.createElement("button");
      menu.type = "button";
      menu.className = "sm-rematch-btn sm-menu-btn";
      menu.textContent = "Main menu";
      menu.addEventListener("click", function () { onMenu(); });
      row.appendChild(menu);
    }
    parent.appendChild(box);
    let current = rematchView(null, "none");
    function update(view) {
      current = view;
      box.className = "sm-rematch" + (view.visible ? " sm-on" : "");
      title.textContent = view.title || "";
      title.className = "sm-end-title" + (view.title === "You Lost" ? " sm-lost" : "");
      note.textContent = view.note;
      btn.disabled = view.disabled;
      btn.textContent = view.label;
      if (view.hint) {
        const h = doc.createElement("span");
        h.className = "sm-rematch-hint";
        h.textContent = "(" + view.hint + ")";
        btn.appendChild(h);
      }
    }
    return {
      update: update,
      // Keyboard route (R or Enter) when the button is showing and enabled.
      press: function () {
        if (current.visible && !current.disabled) { onPress(); return true; }
        return false;
      },
    };
  }

  return Object.freeze({ rematchView: rematchView, createRematch: createRematch, CSS: CSS });
});
