// Shadow Masque online page (T13, rooms T18): one browser per rival, one authoritative server.
// No game logic and no Python in the browser here. The page asks for a room (Create room, or
// Join room with a 4-letter code), sends which keys are held and rematch requests, and draws
// the payload for its own seat that the server sends (see docs/final/ONLINE_PLAY.md). It
// never sends outcomes or positions.
/* global Phaser, SMKeys, SMDraw, SMUi */
"use strict";

(function () {
  const PANEL_W = 352;
  const PANEL_H = 200;
  const ZOOM = 3;
  const RETRY_MS = 1000;
  const TOKEN_KEY = "sm-seat-token"; // sessionStorage: one seat per tab
  const CODE_KEY = "sm-room-code";   // sessionStorage: the room that seat belongs to
  const TUTORIAL_KEY = "sm-start-tutorial"; // sessionStorage: start the tutorial on the next load
  const MODE_KEY = "sm-room-mode";   // sessionStorage: the mode of that room (a refresh keeps the code hidden in AI rooms)

  // Decision #55: either control set steers the player's own seat; the server accepts
  // the same 18 names (web/bridge.py ALL_KEY_NAMES) and renames them into the seat's set.

  const statusEl = document.getElementById("status");
  const hudEl = document.getElementById("hud");
  const outcomeEl = document.getElementById("outcome");
  const rivalEl = document.getElementById("rival");
  const buildEl = document.getElementById("build");
  const keysEl = document.getElementById("keys");
  const lobbyEl = document.getElementById("lobby");
  const lobbyMsgEl = document.getElementById("lobby-msg");
  const codeInput = document.getElementById("code-input");
  const createBtn = document.getElementById("create-room");
  const joinBtn = document.getElementById("join-room");
  const roomEl = document.getElementById("room");
  const roomCodeEl = document.getElementById("room-code");
  // TUT-1: the guided practice room. The server runs it (a private room, mode "tutorial") and
  // sends each state message a fixed lesson view; the page only draws it and sends key presses
  // and the Skip and Back lesson buttons. It never says a step is done.
  const tutorialBtn = document.getElementById("tutorial-button");
  const tutorialPanel = document.getElementById("tutorial-panel");
  const tutEl = {
    progress: document.getElementById("tut-progress"), title: document.getElementById("tut-title"),
    keys: document.getElementById("tut-keys"), note: document.getElementById("tut-note"),
    tip: document.getElementById("tut-tip"), done: document.getElementById("tut-done"),
    recap: document.getElementById("tut-recap"), exit: document.getElementById("tut-exit"),
    back: document.getElementById("tut-back"), skip: document.getElementById("tut-skip"),
  };

  let ws = null;
  let seat = null;
  let held = {};
  let sentKeys = "";
  let rematchState = "none";
  let drawer = null;
  let latest = null;
  let stopped = false;
  let everJoined = false;
  // The public link can open the human room chooser. It cannot select a rival policy.
  const requestedLobby = new URL(window.location.href).searchParams.get("mode");
  let chosenMode = requestedLobby === "human" ? "human" : null;
  let roomMode = null; // the mode of the room this tab is in (decides whether its code is shown)
  let starting = false; // a one-click AI or Baseline start is on its way: ignore a second click
  const humanLobbyEl = document.getElementById("human-lobby");
  let firstMsg = null; // what to send when a socket opens: create, or join with a typed code

  const rematchButton = SMUi.createRematch(document, document.body, function () {
    send({ type: "rematch" });
  }, function () {
    // Main menu: forget this seat and reload the page without a query, back to mode choice.
    store(TOKEN_KEY, null);
    store(CODE_KEY, null);
    store(MODE_KEY, null);
    window.location.href = window.location.pathname;
  });
  rematchButton.update(SMUi.rematchView(null, "none"));

  function setStatus(text, state) {
    statusEl.textContent = text;
    statusEl.dataset.state = state;
  }

  function store(key, value) {
    try {
      if (value === null) { sessionStorage.removeItem(key); } else { sessionStorage.setItem(key, value); }
    } catch (e) { /* private mode */ }
  }

  function load(key) {
    try { return sessionStorage.getItem(key); } catch (e) { return null; }
  }

  // Decision #95: Create room / Join room (and the code) are for the human mode only; the
  // AI modes start a private match with one click on their button.
  function applyLobbyView() {
    humanLobbyEl.style.display = SMKeys.lobbyView(chosenMode).showCreateJoin ? "block" : "none";
  }

  // The landing state: pick a mode (the AI modes start at once; the human mode then offers
  // Create room, or Join room with a 4-letter code).
  function showLobby(message) {
    starting = false;
    lobbyEl.style.display = "block";
    roomEl.style.display = "none";
    applyLobbyView();
    lobbyMsgEl.textContent = message || "";
    setStatus(message ? "" : "Pick a game mode", "ready");
    outcomeEl.textContent = "";
    hudEl.textContent = "";
    rematchButton.update(SMUi.rematchView(null, "none"));
  }

  function enterRoom(code) {
    lobbyEl.style.display = "none";
    starting = false;
    if (SMKeys.lobbyView(roomMode).showCode) {
      roomEl.style.display = "block";
      roomCodeEl.textContent = code;
    } else {
      roomEl.style.display = "none";           // a private AI match: no code on the page
      roomCodeEl.textContent = "";
    }
  }

  function leaveRoom(message) {
    tutorialPanel.hidden = true;
    store(TOKEN_KEY, null);
    store(CODE_KEY, null);
    store(MODE_KEY, null);
    roomMode = null;
    everJoined = false;
    seat = null;
    latest = null;
    showLobby(message);
  }

  function send(msg) {
    if (ws !== null && ws.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify(msg));
    }
  }

  function sendKeys() {
    const names = SMKeys.gameKeys(held);
    const text = names.join(",");
    if (text !== sentKeys) {
      sentKeys = text;
      send({ type: "keys", keys: names });
    }
  }

  // Start the tutorial from the menu; from a running match, leave it and reload into the tutorial.
  function startTutorial() {
    if (starting || (seat !== null && roomMode === "tutorial")) { return; }
    if (seat !== null) {
      if (!window.confirm("Leave this match and start the tutorial?")) { return; }
      store(TOKEN_KEY, null);
      store(CODE_KEY, null);
      store(MODE_KEY, null);
      store(TUTORIAL_KEY, "1");                 // not a query option: the page passes none (E1)
      window.location.href = window.location.pathname;
      return;
    }
    chosenMode = "tutorial";
    starting = true;
    begin({ type: "join", create: true, mode: "tutorial" });
  }
  tutorialBtn.addEventListener("click", startTutorial);
  // Back and Skip ask the server to move one lesson; the server decides and clamps (it never
  // takes a step number from the page).
  tutEl.back.addEventListener("click", function () { send({ type: "tutorial", op: "back" }); });
  tutEl.skip.addEventListener("click", function () { send({ type: "tutorial", op: "skip" }); });
  tutEl.exit.addEventListener("click", function () {
    store(TOKEN_KEY, null);
    store(CODE_KEY, null);
    store(MODE_KEY, null);
    window.location.href = window.location.pathname;      // the main menu, as the end screen's button
  });

  const controlsPanel = document.getElementById("controls-panel");
  const controlsButton = document.getElementById("controls-button");
  document.getElementById("controls-content").innerHTML = SMKeys.helpHtml(true);
  function releaseControls() {
    held = {};
    sendKeys();
  }
  const controlsTutorial = document.getElementById("controls-tutorial");
  const controlsTutorialRow = document.getElementById("controls-tutorial-row");
  controlsTutorial.addEventListener("click", function () {
    controlsPanel.close();
    startTutorial();
  });
  controlsButton.addEventListener("click", function () {
    controlsTutorialRow.style.display = roomMode === "tutorial" ? "none" : "";   // already in it
    releaseControls();
    controlsPanel.showModal();
    document.getElementById("controls-close").focus();
  });
  document.getElementById("controls-close").addEventListener("click", function () { controlsPanel.close(); });
  controlsPanel.addEventListener("close", function () {
    releaseControls();
    controlsButton.focus();
  });

  window.addEventListener("keydown", function (e) {
    if (controlsPanel.open || e.target.closest("input, dialog") ||
        (e.target.closest("button") && (e.code === "Enter" || e.code === "Space"))) return;
    if (seat === null) {
      return; // on the landing state keys are for the code box, not the game
    }
    if (SMKeys.shouldPrevent(e.code)) {
      e.preventDefault();
    }
    if ((SMKeys.keyName(e.code) === "r" || e.code === "Enter") && !e.repeat) {
      rematchButton.press();
      return;
    }
    held = SMKeys.applyKey(held, e.code, true);
    sendKeys();
  });
  window.addEventListener("keyup", function (e) {
    if (controlsPanel.open) return;
    if (seat === null) {
      return;
    }
    held = SMKeys.applyKey(held, e.code, false);
    sendKeys();
  });
  window.addEventListener("blur", function () {
    held = {};
    sendKeys();
  });

  const END_WORDS = { won: "You win", lost: "You lose", draw: "Draw" };
  const END_REASONS = { rival_disconnected: "Rival disconnected", you_disconnected: "You disconnected" };

  // The lesson view is fixed text from the server: a step number, a CONTROLS row name, a tip and
  // a done flag. The keys shown come from CONTROLS in keys.js (SMKeys.lessonPrompt), not the server.
  function renderTutorial(t) {
    tutorialPanel.hidden = false;
    const recap = t.phase === "recap";
    tutEl.progress.textContent = recap ? "Recap" : "Lesson " + t.index + " of " + t.total;
    const prompt = recap ? null : SMKeys.lessonPrompt(t.row);
    tutEl.title.textContent = recap ? "You have tried every control" : (prompt ? prompt.name : String(t.row));
    tutEl.keys.textContent = prompt ? "WASD set: " + prompt.wasd + "    Arrow set: " + prompt.arrows : "";
    tutEl.note.textContent = prompt ? prompt.note : "";
    tutEl.tip.textContent = t.tip;
    tutEl.done.textContent = t.done ? "Done! Next lesson in a moment." : "";
    tutEl.recap.innerHTML = recap ? SMKeys.recapHtml() : "";
    const b = SMKeys.lessonButtons(t);
    tutEl.back.disabled = b.backDisabled;
    tutEl.skip.disabled = b.skipDisabled;
    tutEl.exit.textContent = recap ? "Finish" : "Exit tutorial";
  }

  function show(p) {
    if (p.tutorial) {
      renderTutorial(p.tutorial);
      hudEl.textContent = p.hud.text;
      rivalEl.textContent = "";
      outcomeEl.textContent = "";
      if (drawer !== null) {
        drawer.frame([p]);
      }
      return;
    }
    tutorialPanel.hidden = true;
    hudEl.textContent = p.hud.text;
    rivalEl.textContent = p.rival || "Rival";
    if (p.outcome.status === "terminal") {
      const why = END_REASONS[p.outcome.reason] || p.outcome.reason;
      const vs = p.rival ? " vs " + p.rival : "";     // the honest mode name (#88)
      outcomeEl.textContent = (END_WORDS[p.outcome.result] || p.outcome.result) + vs + " (" + why + ")";
    } else {
      outcomeEl.textContent = "";
    }
    rematchButton.update(SMUi.rematchView(p.outcome, rematchState));
    if (drawer !== null) {
      drawer.frame([p]);
    }
  }

  const STATUS_WORDS = {
    waiting: "Waiting for rival to join",
    playing: "Playing",
    paused: "Paused",
    ended: "Duel over",
  };

  function onMessage(msg) {
    if (msg.type === "hello") {
      seat = msg.seat;
      everJoined = true;
      store(TOKEN_KEY, msg.token);
      if (msg.code) {
        store(CODE_KEY, msg.code);
        store(MODE_KEY, roomMode);
        enterRoom(msg.code);
      }
      keysEl.textContent = SMKeys.keyHints("human_vs_ai", seat);
      setStatus("Connected as seat " + seat, "ready");
    } else if (msg.type === "error") {
      // "No room with that code", "That room is full", a stale token or a room that expired:
      // back to the landing state with the server's words. The server keeps the socket open
      // for another try, except after "Too many tries" and an expired room.
      leaveRoom(msg.text);
      stopped = msg.code === "rate_limited" || msg.code === "expired";
    } else if (msg.type === "status") {
      rematchState = msg.rematch;
      setStatus(msg.text || STATUS_WORDS[msg.state] || msg.state, msg.state);
      if (latest !== null) {
        show(latest);
      }
    } else if (msg.type === "state") {
      latest = msg;
      show(msg);
    }
  }

  function connect() {
    const proto = window.location.protocol === "https:" ? "wss://" : "ws://";
    ws = new WebSocket(proto + window.location.host + "/ws");
    ws.addEventListener("open", function () {
      sentKeys = "";
      const token = load(TOKEN_KEY);
      const code = load(CODE_KEY);
      if (token && code) {
        send({ type: "join", code: code, token: token }); // refresh or reconnect: the same seat
      } else if (firstMsg !== null) {
        send(firstMsg);
      }
    });
    ws.addEventListener("message", function (e) {
      onMessage(JSON.parse(e.data));
    });
    ws.addEventListener("close", function (e) {
      if (e.code === 1000 && e.reason === "replaced") {
        // The server gave this seat to a newer tab with the same token. Do not fight for it.
        stopped = true;
        setStatus("This seat was opened in another tab", "error");
        return;
      }
      ws = null;
      if (stopped) {
        stopped = false;
        return;
      }
      if (!load(TOKEN_KEY)) {
        // Not in a room: stay on (or return to) the landing state.
        if (lobbyEl.style.display !== "none" && lobbyMsgEl.textContent === "") {
          showLobby("Connection closed. Try again.");
        }
        return;
      }
      setStatus(everJoined ? "Reconnecting" : "Connecting", "loading");
      window.setTimeout(connect, RETRY_MS);
    });
  }

  // Ask for a room. An open socket is reused (the server allows a few tries a minute).
  function begin(msg) {
    firstMsg = msg;
    roomMode = msg.create === true ? chosenMode : "human";   // a typed code is always a human room
    lobbyMsgEl.textContent = "";
    if (ws !== null && ws.readyState === WebSocket.OPEN) {
      send(msg);
    } else {
      setStatus("Connecting", "loading");
      connect();
    }
  }

  // The mode list from manifest.json (the shared mode list). Decision #95: a click on an AI
  // mode starts a private match at once (the server makes a room for this client only); the
  // human mode shows Create room / Join room and waits for a second player.
  function showModePicker(list) {
    const box = document.getElementById("mode-pick");
    function mark() {
      Array.prototype.forEach.call(box.children, function (b) {
        b.setAttribute("aria-pressed", String(b.dataset.mode === chosenMode));
      });
    }
    list.forEach(function (m) {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "sm-rematch-btn";
      b.dataset.mode = m.id;
      b.textContent = m.label;
      b.addEventListener("click", function () {
        if (starting || seat !== null) { return; }
        chosenMode = m.id;
        mark();
        applyLobbyView();
        lobbyMsgEl.textContent = "";
        showBaselineChoice(SMKeys.opensBaselineChoice(chosenMode));
        showAiChoice(SMKeys.opensAiChoice(chosenMode));
        if (SMKeys.opensBaselineChoice(chosenMode) || SMKeys.opensAiChoice(chosenMode)) { return; }     // BL3, AI3: pick one of three first
        if (SMKeys.lobbyView(chosenMode).startsAtOnce) {
          starting = true;
          begin({ type: "join", create: true, mode: chosenMode });
        }
      });
      box.appendChild(b);
    });
    mark();
  }

  // BL3: the three scripted rivals under Baseline. A click sends only the id of one of them,
  // from the fixed list in keys.js; the server builds the controller for seat B.
  function showBaselineChoice(open) {
    const box = document.getElementById("baseline-pick");
    box.style.display = open ? "block" : "none";
    if (!open || box.children.length > 0) { return; }
    SMKeys.BASELINE_CHOICES.forEach(function (c) {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "sm-rematch-btn";
      b.dataset.baseline = c.id;
      b.textContent = c.label;
      const note = document.createElement("span");
      note.className = "blurb";
      note.textContent = c.blurb;
      b.appendChild(note);
      b.addEventListener("click", function () {
        const id = SMKeys.baselineChoiceId(c.id);
        if (starting || seat !== null || id === null) { return; }
        chosenMode = id;
        starting = true;
        begin({ type: "join", create: true, mode: id });
      });
      box.appendChild(b);
    });
  }

  // AI3: the three trained rivals under AI. Same pattern as the Baseline choice: a click sends only
  // the id of one of them, from the fixed list in keys.js; the server builds the policy for seat B.
  function showAiChoice(open) {
    const box = document.getElementById("ai-pick");
    box.style.display = open ? "block" : "none";
    if (!open || box.children.length > 0) { return; }
    SMKeys.AI_CHOICES.forEach(function (c) {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "sm-rematch-btn";
      b.dataset.ai = c.id;
      b.textContent = c.label;
      const note = document.createElement("span");
      note.className = "blurb";
      note.textContent = c.blurb;
      b.appendChild(note);
      b.addEventListener("click", function () {
        const id = SMKeys.aiChoiceId(c.id);
        if (starting || seat !== null || id === null) { return; }
        chosenMode = id;
        starting = true;
        begin({ type: "join", create: true, mode: id });
      });
      box.appendChild(b);
    });
  }

  async function main() {
    const manifest = await (await fetch("manifest.json")).json();
    buildEl.textContent = manifest.build;
    keysEl.textContent = SMKeys.keyHints("human_vs_ai", "A");
    showModePicker(manifest.modes);
    createBtn.addEventListener("click", function () {
      if (chosenMode !== "human") { return; }
      begin({ type: "join", create: true, mode: chosenMode });
    });
    joinBtn.addEventListener("click", function () {
      const code = codeInput.value.trim();
      if (code.length !== 4) {
        lobbyMsgEl.textContent = "Type the 4-letter code";
        return;
      }
      begin({ type: "join", code: code });
    });
    codeInput.addEventListener("keydown", function (e) {
      if (e.key === "Enter") { joinBtn.click(); }
    });
    showLobby("");
    if (load(TUTORIAL_KEY) === "1" && !load(TOKEN_KEY)) {
      store(TUTORIAL_KEY, null);
      startTutorial();                      // the Controls link, from inside a match
    }
    new Phaser.Game({
      type: Phaser.AUTO,
      parent: "game",
      width: PANEL_W,
      height: PANEL_H,
      zoom: ZOOM,
      pixelArt: true,
      backgroundColor: "#000000",
      scene: {
        preload: function () {
          manifest.sheets.forEach(function (s) { this.load.image(s, "art/" + s + ".png"); }, this);
        },
        create: function () {
          drawer = SMDraw.makeDrawer(this, PANEL_W, 0);
          if (latest !== null) {
            show(latest);
          }
          if (load(TOKEN_KEY) && load(CODE_KEY)) {
            roomMode = load(MODE_KEY);
            setStatus("Connecting", "loading");
            connect(); // a refreshed tab rejoins its room and seat
          }
        },
      },
    });
  }

  main().catch(function (err) {
    setStatus("error: " + err, "error");
    console.error(err);
  });
})();
