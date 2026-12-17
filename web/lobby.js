// Shadow Masque browser-only page (WEB-PARITY): the lobby of the online page, on the hosted build.
// The mode buttons, the AI and Baseline pickers, the Tutorial button, the CONTROLS dialog and the
// tutorial's lesson panel. No game logic: a pick is an address (?play=ai&choice=ai-easy), the lesson
// view is the fixed text the room hands the page, and the page can only ask the room to skip or go
// back one lesson. Loaded by index.html as window.SMLobby; web/main.js uses it only when it exists.
/* global SMKeys */
"use strict";

(function (root) {
  const byId = function (id) { return document.getElementById(id); };
  let cfg = null;

  function esc(t) {
    return String(t).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  // The choice buttons are plain links with the stone look, built from the fixed lists in keys.js.
  function fillPick(boxId, list, current) {
    const box = byId(boxId);
    box.innerHTML = list.map(function (c) {
      return '<a class="sm-rematch-btn' + (c.href === current ? " current" : "") + '" href="' + esc(c.href) +
        '" data-choice="' + esc(c.id) + '">' + esc(c.label) +
        '<span class="blurb">' + esc(c.blurb) + "</span></a>";
    }).join("");
  }

  function open(which) {
    const ai = byId("ai-pick");
    const base = byId("baseline-pick");
    ai.style.display = which === "ai" ? "block" : "none";
    base.style.display = which === "baseline" ? "block" : "none";
    Array.prototype.forEach.call(document.querySelectorAll("#modes a.mode"), function (a) {
      a.setAttribute("aria-pressed", String(a.getAttribute("href") === "?play=" + which));
    });
  }

  function wireModes(hasPicker) {
    if (!hasPicker) { return; }                       // an old build: the mode buttons start a game
    byId("modes").addEventListener("click", function (e) {
      const a = e.target.closest("a.mode");
      if (!a) { return; }
      const href = a.getAttribute("href");
      if (href === "?play=ai" || href === "?play=baseline") {
        e.preventDefault();                           // open the choice; a pick starts the game
        open(href.slice("?play=".length));
      }
    });
  }

  function wireControls() {
    const panel = byId("controls-panel");
    byId("controls-content").innerHTML = SMKeys.helpHtml(true);
    byId("controls-button").addEventListener("click", function () {
      if (cfg.releaseKeys) { cfg.releaseKeys(); }
      if (typeof panel.showModal === "function") { panel.showModal(); }
      byId("controls-close").focus();
    });
    byId("controls-close").addEventListener("click", function () { panel.close(); });
    panel.addEventListener("close", function () {
      if (cfg.releaseKeys) { cfg.releaseKeys(); }
      byId("controls-button").focus();
    });
  }

  function wireTutorial() {
    byId("tut-back").addEventListener("click", function () { if (cfg.tutorialOp) { cfg.tutorialOp("back"); } });
    byId("tut-skip").addEventListener("click", function () { if (cfg.tutorialOp) { cfg.tutorialOp("skip"); } });
    byId("tut-exit").addEventListener("click", function () {
      window.location.href = window.location.pathname;   // the main menu
    });
  }

  // init({ manifest, pick, playing, tutorialOp(op), releaseKeys() }): called once by main.js.
  function init(c) {
    cfg = c;
    const hasPicker = !!(c.manifest && c.manifest.picker && Object.keys(c.manifest.picker).length > 0);
    const current = window.location.search;          // a pick's own address marks its button
    if (hasPicker) {
      fillPick("ai-pick", SMKeys.PICKER_AI, current);
      fillPick("baseline-pick", SMKeys.PICKER_BASELINES, current);
    }
    byId("tutorial-button").style.display = hasPicker ? "" : "none";
    byId("controls-tutorial-row").style.display = hasPicker && !(c.pick && c.pick.kind === "tutorial") ? "" : "none";
    wireModes(hasPicker);
    wireControls();
    wireTutorial();
    if (c.playing) {
      byId("lobby").style.display = "none";           // as online: the menu goes while a match runs
      byId("menu-link").style.display = "inline-block";
    }
  }

  // The lesson view is fixed text: a step number, a CONTROLS row name, a tip and a done flag. The
  // keys shown come from CONTROLS in keys.js (SMKeys.lessonPrompt), not from the room.
  function renderTutorial(t) {
    byId("tutorial-panel").hidden = false;
    const recap = t.phase === "recap";
    const prompt = recap ? null : SMKeys.lessonPrompt(t.row);
    byId("tut-progress").textContent = recap ? "Recap" : "Lesson " + t.index + " of " + t.total;
    byId("tut-title").textContent = recap ? "You have tried every control" : (prompt ? prompt.name : String(t.row));
    byId("tut-keys").textContent = prompt ? "WASD set: " + prompt.wasd + "    Arrow set: " + prompt.arrows : "";
    byId("tut-note").textContent = prompt ? prompt.note : "";
    byId("tut-tip").textContent = t.tip;
    byId("tut-done").textContent = t.done ? "Done! Next lesson in a moment." : "";
    byId("tut-recap").innerHTML = recap ? SMKeys.recapHtml() : "";
    const b = SMKeys.lessonButtons(t);
    byId("tut-back").disabled = b.backDisabled;
    byId("tut-skip").disabled = b.skipDisabled;
    byId("tut-exit").textContent = recap ? "Finish" : "Exit tutorial";
  }

  function controlsOpen() {
    const p = byId("controls-panel");
    return !!(p && p.open);
  }

  root.SMLobby = Object.freeze({ init: init, renderTutorial: renderTutorial, controlsOpen: controlsOpen });
})(window);
