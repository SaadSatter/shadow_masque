// Pure helpers for the Shadow Masque page (T14): no DOM, no Phaser, no game rules.
// Loaded by index.html as window.SMKeys and by Node (web/keys.test.js) as a module.
(function (root, factory) {
  if (typeof module === "object" && module.exports) {
    module.exports = factory();
  } else {
    root.SMKeys = factory();
  }
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  // KeyboardEvent.code (a physical key) -> the key name play.py --versus uses
  // (web/bridge.py KEY_MAP maps names to each seat's controls).
  const CODE_TO_KEY = Object.freeze({
    KeyA: "a", KeyD: "d", KeyW: "w", KeyS: "s", KeyF: "f", KeyG: "g", KeyT: "t",
    ShiftLeft: "lshift",
    ArrowLeft: "left", ArrowRight: "right", ArrowUp: "up", ArrowDown: "down",
    Period: ".", Slash: "/", Quote: "'", ShiftRight: "rshift",
    KeyR: "r",
  });

  // T38 (decision #170): the trap key of each seat (E, seat A; ;, seat B), apart from the
  // sixteen keys above (web/bridge.py RIG_KEYS).
  const RIG_CODE_TO_KEY = Object.freeze({ KeyE: "e", Semicolon: ";" });

  function keyName(code) {
    if (Object.prototype.hasOwnProperty.call(RIG_CODE_TO_KEY, code)) { return RIG_CODE_TO_KEY[code]; }
    return Object.prototype.hasOwnProperty.call(CODE_TO_KEY, code) ? CODE_TO_KEY[code] : null;
  }

  // Keys whose browser default (scrolling, quick find) must not fire while playing.
  function shouldPrevent(code) {
    return keyName(code) !== null;
  }

  // Decision #55: every game key of both sets, sorted, that is held (the online page
  // sends this; the server steers the sender's own seat with either set).
  function gameKeys(held) {
    return Object.keys(held).filter(function (k) {
      return held[k] && (Object.values(CODE_TO_KEY).indexOf(k) >= 0 || Object.values(RIG_CODE_TO_KEY).indexOf(k) >= 0) && k !== "r";
    }).sort();
  }

  // A new held-key object after one keydown/keyup; unknown keys change nothing.
  function applyKey(held, code, down) {
    const name = keyName(code);
    const out = Object.assign({}, held);
    if (name === null || name === "r") {
      return out;
    }
    if (down) {
      out[name] = true;
    } else {
      delete out[name];
    }
    return out;
  }

  // Fixed-step clock: how many game ticks are due after dtMs, never more than
  // maxSteps at once (a background tab does not fast-forward the duel).
  function stepClock(accMs, dtMs, ticksPerSecond, maxSteps) {
    const step = 1000 / ticksPerSecond;
    let acc = accMs + Math.max(0, dtMs);
    let steps = Math.floor(acc / step);
    acc -= steps * step;
    if (steps > maxSteps) {
      steps = maxSteps;
      acc = 0;
    }
    return { steps: steps, acc: acc };
  }

  // Page options from the query string:
  //   ?mode=local|ai&seat=A|B&seed=N&rival=baseline|idle|random&label=neutral
  // rival defaults to the scripted baseline; label=neutral shows the rival as
  // just "Rival" (blind playtest sessions). T22: play=ai|baseline|human picks one of the three
  // modes of the shared list (in manifest.json): ai = the trained rival,
  // human = the local two-player page. The names shown are honest (decision #88).
  function parseOptions(search) {
    const q = new URLSearchParams(search || "");
    const play = q.get("play");
    const mode = (q.get("mode") === "local" || play === "human") ? "local_two_players" : "human_vs_ai";
    const seat = q.get("seat") === "B" ? "B" : "A";
    const n = parseInt(q.get("seed") || "0", 10);
    const seed = Number.isFinite(n) && n >= 0 ? n : 0;
    const r = q.get("rival");
    const SPECIALISTS = ["baseline-disguise", "baseline-weapon"];     // T43, T44: scripted specialists, by name
    const named = play === "ai" || SPECIALISTS.includes(play) ? play
      : (SPECIALISTS.includes(r) ? r : null);
    const rival = named || (r === "random" || r === "idle" ? r : "baseline");
    return { mode: mode, seat: seat, seed: seed, rival: rival, neutral: q.get("label") === "neutral" };
  }

  // Decision #92: the page opens on the mode chooser unless the address already names a game
  // (play=, mode=, rival=). Seed and seat alone do not choose a mode.
  function needsChooser(search) {
    const q = new URLSearchParams(search || "");
    return !(q.has("play") || q.has("mode") || q.has("rival"));
  }

  // Which of the three modes (ids of manifest.modes) the page is playing, or null for a
  // test placeholder rival. Used only to mark the current mode button.
  function currentPlay(opts) {
    if (opts.mode === "local_two_players") { return "human"; }
    return opts.rival === "ai" || opts.rival === "baseline" || opts.rival === "baseline-disguise"
        || opts.rival === "baseline-weapon"
      ? opts.rival : null;
  }

  // The key hints for the seat actually played (text only; the keys themselves
  // are mapped by KEY_MAP in web/bridge.py). Outside local two-player both sets work.
  const EITHER_A = " The ←↑↓→ keys, . / ' and right Shift work too (the WASD set is shown above). The ; key rigs a trap too.";
  const EITHER_B = " WASD, F, G, T and left Shift work too (the arrow set is shown above). The E key rigs a trap too.";
  const HINT_A = "A/D run (Shift: careful step), W up / jump, S down, F attack " +
    "(with W: throw, with S: sweep). During a flip, press F to dive kick. G draw or sheathe, T take a uniform, E rig a trap (the floor ahead).";
  const HINT_B = "Arrow keys move (right Shift: careful step; up: jump), . attack " +
    "(with up: throw, with down: sweep). During a flip, press . to dive kick. / draw or sheathe, ' take a uniform, ; rig a trap (the floor ahead).";

  // Decision #98: with a drawn sword the stance key (down) does not kneel, so the hint says
  // to sheathe first (G or /), or press T to take the uniform.
  const KNEEL_TEXT = "kneel: sword or uniform (sheathe first if your sword is drawn).";
  const KNEEL_A = " S " + KNEEL_TEXT;
  const KNEEL_B = " Down " + KNEEL_TEXT;

  function keyHints(mode, seat) {
    if (mode === "local_two_players") {
      return "Seat A: " + HINT_A + KNEEL_A + " Seat B: " + HINT_B + KNEEL_B +
        " R or Enter: rematch when the duel ends.";
    }
    return "You are seat " + seat + ". " +
      (seat === "B" ? HINT_B + KNEEL_B + EITHER_B : HINT_A + KNEEL_A + EITHER_A) +
      " R or Enter: rematch when the duel ends.";
  }

  // Decision #95: what the online lobby shows for a chosen mode (an id of manifest.modes, or
  // null before a choice). AI Model and Baseline start a private match at once, with no Create
  // or Join step and no room code on the page; Create / Join and the code belong to Human vs
  // Human only.
  function lobbyView(modeId) {
    const human = modeId === "human";
    // TUT-1: the tutorial is a private solo room too: it starts at once and has no code.
    return { startsAtOnce: modeId === "ai" || modeId === "baseline" || modeId === "tutorial",
             showCreateJoin: human, showCode: human };
  }

  // BL3 (Saad, 2026-12-15): clicking Baseline opens a choice of three scripted rivals. The ids are
  // the fixed allow-list the server accepts as a room's mode (agents/modes.py BASELINE_CHOICES,
  // server/modes.py); tests/test_bl3_baselines.py checks the two lists agree.
  const BASELINE_CHOICES = Object.freeze([
    Object.freeze({ id: "baseline-hunter", label: "Hunter (scripted)",
      blurb: "Seeks you out across the rooms and presses the fight" }),
    Object.freeze({ id: "baseline-skirmisher", label: "Skirmisher (scripted)",
      blurb: "Avoids melee: throws its sword, then runs round to fetch it" }),
    Object.freeze({ id: "baseline-disarmer", label: "Disarmer (scripted)",
      blurb: "Goes for your sword first, then attacks" }),
  ]);

  // True when a click on this mode id opens the choice instead of starting a match.
  function opensBaselineChoice(modeId) { return modeId === "baseline"; }

  // The id to send for a clicked choice, or null if it is not one of the three.
  function baselineChoiceId(id) {
    return BASELINE_CHOICES.some(function (c) { return c.id === id; }) ? id : null;
  }

  // AI3 (Saad, 2026-12-16): clicking AI opens a choice of three trained rivals. The ids are the fixed
  // allow-list the server accepts as a room's mode (server/ai_trio.py, server/modes.py);
  // tests/test_ai3_difficulty.py checks the two lists agree. lobbyView("ai") is unchanged: the page
  // opens the choice before it asks lobbyView whether to start.
  const AI_CHOICES = Object.freeze([
    Object.freeze({ id: "ai-aggressive", label: "Aggressive",
      blurb: "Presses the fight and closes the gap" }),
    Object.freeze({ id: "ai-average", label: "Average",
      blurb: "Fights and throws its sword with judgement" }),
    Object.freeze({ id: "ai-easy", label: "Easy",
      blurb: "The earlier, gentler rival" }),
  ]);

  // True when a click on this mode id opens the AI choice instead of starting a match.
  function opensAiChoice(modeId) { return modeId === "ai"; }

  // The id to send for a clicked AI choice, or null if it is not one of the three.
  function aiChoiceId(id) {
    return AI_CHOICES.some(function (c) { return c.id === id; }) ? id : null;
  }

  // WEB-PARITY: the browser-only page's own pickers. The same fixed id lists as the online lobby
  // (AI_CHOICES, BASELINE_CHOICES above), as links: a pick reloads the page with ?play=<mode>&choice=<id>,
  // so Python and the heavy weights load only after a pick. Baseline also lists the default.
  const PICKER_AI = Object.freeze(AI_CHOICES.map(function (c) {
    return Object.freeze({ id: c.id, label: c.label, blurb: c.blurb, href: "?play=ai&choice=" + c.id });
  }));
  const PICKER_BASELINES = Object.freeze([
    Object.freeze({ id: "baseline", label: "Default (scripted)",
      blurb: "The scripted rival that finds its way, fights and avoids spikes", href: "?play=baseline" }),
  ].concat(BASELINE_CHOICES.map(function (c) {
    return Object.freeze({ id: c.id, label: c.label, blurb: c.blurb, href: "?play=baseline&choice=" + c.id });
  })));

  // The pick named by the address, or null. Only ids on the fixed lists count; the tutorial has none.
  function parsePick(search) {
    const q = new URLSearchParams(search || "");
    const play = q.get("play");
    const choice = q.get("choice");
    if (play === "tutorial") { return { kind: "tutorial", choice: null }; }
    if (play === "ai" && aiChoiceId(choice) !== null) { return { kind: "ai", choice: choice }; }
    if (play === "baseline" && baselineChoiceId(choice) !== null) { return { kind: "baseline", choice: choice }; }
    return null;
  }

  // PT-9 (#258): the instructions panel. Data only; every key is looked up from SCHEMES, and
  // tests/test_pt9_help_panel.py checks SCHEMES against web/bridge.py (KEY_MAP, RIG_KEYS) and
  // play.VERSUS_KEYS, and every control row against web/bridge.py seat_input (`held` are
  // logical keys, `action` is what seat_input returns for them).
  const SCHEMES = Object.freeze({
    A: Object.freeze({ left: "a", right: "d", up: "w", down: "s", attack: "f", draw: "g",
      take: "t", shift: "lshift", rig: "e" }),
    B: Object.freeze({ left: "left", right: "right", up: "up", down: "down", attack: ".",
      draw: "/", take: "'", shift: "rshift", rig: ";" }),
  });
  const KEY_LABELS = Object.freeze({
    a: "A", d: "D", w: "W", s: "S", f: "F", g: "G", t: "T", e: "E", lshift: "Left Shift",
    left: "←", right: "→", up: "↑", down: "↓", ".": ".", "/": "/", "'": "'",
    ";": ";", rshift: "Right Shift",
  });

  // mirror: the row also works with left and right swapped (action names swap LEFT/RIGHT).
  const CONTROLS = Object.freeze([
    { group: "Movement", name: "Run", held: ["left"], action: "LEFT", mirror: true },
    { group: "Movement", name: "Careful step", held: ["left"], shift: true, action: "STEP_LEFT",
      mirror: true, note: "Precise movement; never walks off a ledge. It does not make spikes safe." },
    { group: "Movement", name: "Hop (straight up)", held: ["up"], action: "UP",
      note: "Also climbs a ledge when one is above." },
    { group: "Movement", name: "Flip (standing jump)", held: ["left", "up"], action: "JUMP_LEFT",
      mirror: true },
    { group: "Movement", name: "Running flip", held: ["left", "up"], shift: true,
      action: "RUN_JUMP_LEFT", mirror: true,
      note: "Hold the careful-step key with a direction and up, or press up while running that way." },
    { group: "Movement", name: "Kneel / crouch", held: ["down"], action: "DOWN",
      note: "Unarmed only; with a drawn sword this key changes stance." },
    { group: "Combat", name: "Lunge", held: ["attack"], action: "LUNGE",
      note: "Needs a drawn sword." },
    { group: "Combat", name: "Block: raise stance (sword drawn)", held: ["up"], armed: true,
      action: "STANCE_UP", note: "A lunge is blocked when your stance matches the attacker's." },
    { group: "Combat", name: "Block: lower stance (sword drawn)", held: ["down"], armed: true,
      action: "STANCE_DOWN" },
    { group: "Combat", name: "Throw sword", held: ["attack", "up"], action: "THROW",
      note: "You are unarmed afterwards." },
    { group: "Combat", name: "Sweep", held: ["attack", "down"], action: "SWEEP" },
    { group: "Combat", name: "Dive kick", held: ["attack"], action: "LUNGE", diveKick: true },
    { group: "Sword", name: "Draw sword", held: ["draw"], action: "DRAW" },
    { group: "Sword", name: "Sheathe sword", held: ["draw"], armed: true, action: "SHEATHE" },
    { group: "Sword", name: "Pick up a dropped sword", held: ["down"], action: "DOWN",
      note: "Kneel on the sword's cell." },
    { group: "Disguise and traps", name: "Take a uniform", held: ["take"], action: "TAKE",
      note: "Beside or over a downed guard. Kneeling over it works too." },
    { group: "Disguise and traps", name: "Rig a trap", held: ["rig"], action: "RIG",
      note: "Rigs the floor ahead of you." },
  ]);

  // Rules, as the engine plays them today (pop/versus.py, pop/engine.py, pop/guards.py;
  // docs/RULE_SOURCE_MAP.md rows R-V01 to R-V21, R-V49 to R-V61). DOCS-PT9 (#248 to #284)
  // synced the text to PT-4 to PT-7. PT-6 and PT-7 are approved and
  // merged (#274, #279, #284), so no section is marked pending.
  const RULES = Object.freeze([
    { id: "hearts", title: "Hearts", pending: false,
      text: "Each rival has 3 hearts. A sword hit, a thrown sword, a guard's stab, a sprung trap " +
        "or a damaging fall costs 1. A hit pushes the defender back a cell and gives 12 frames " +
        "of protection. At 0 hearts you lose. The duel lasts 5 minutes; if time runs out it is a draw. " +
        "A thrown sword keeps flying into the next room until it hits a rival or a guard, a wall " +
        "or a closed gate." },
    { id: "knockdowns", title: "Knockdowns", pending: false,
      text: "A sweep or a dive kick knocks the rival down for 10 frames without costing a heart. " +
        "A knocked-down rival cannot act, and cannot be hurt by a sword: a lunge or a thrown sword " +
        "does nothing to a body on the floor, and it cannot be pushed. It also cannot disarm its " +
        "attacker while down. A sweep misses a rival in a low stance or in the air. A dive kick is " +
        "blocked by a high stance. A kick or sweep that lands on a rival holding a drawn sword " +
        "knocks the sword away one time in four. Spikes, falls and traps still hurt a body on the floor." },
    { id: "spikes", title: "Spikes", pending: false,
      text: "Any rival standing on a spike cell dies, whether the spikes are out or not, and however " +
        "it got there: running, walking, a careful step, a climb, landing from a jump or a fall, or " +
        "a push from a hit or a block. A careful step is not safe. Only passing over spikes in the " +
        "air (a flip) is safe. Spikes spring when a rival or a guard is within a cell and retract " +
        "15 frames after they leave. Guards are never hurt by spikes." },
    { id: "gates", title: "Gates", pending: false,
      text: "A run, careful step, flip or climb that would cross a gate while it is barred stops at " +
        "the last open cell before the gate, with no damage, even if the gate rises again a moment later." },
    { id: "guards", title: "Guards", pending: false,
      text: "Guards patrol a fixed route and attack any undisguised rival in front of them within " +
        "4 cells. A guard has 2 hearts you cannot see. A sword hit or a thrown sword costs one: the " +
        "guard turns to face you, is pushed back a cell, and is stunned and unhurtable for 12 frames, " +
        "then walks back to its post. The second hit, or a trap, downs it for the rest of the duel. " +
        "A sweep or dive kick knocks a guard down for 10 frames (it is then protected) without costing " +
        "a heart. A guard cannot be disarmed. Guards spring spikes but are immune to them, so a figure " +
        "standing on spikes is a real guard: a disguised rival there would die." },
    { id: "disguise", title: "Disguise", pending: false,
      text: "Kneel beside or over a downed guard (or press the take key) for 12 frames to wear its " +
        "uniform. Guards then ignore you, and the other rival sees you as a guard. Running, " +
        "jumping and climbing near a guard raise its suspicion, and walking lowers it. The " +
        "disguise breaks when you draw, pick up a dropped sword, attack, change stance, lose a heart, " +
        "or a guard's suspicion fills. Each downed guard gives one uniform." },
  ]);

  function esc(t) {
    return String(t).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }
  function keyLabel(name) {
    return Object.prototype.hasOwnProperty.call(KEY_LABELS, name) ? KEY_LABELS[name] : name;
  }
  function comboText(row, seat, swap) {
    const flip = { left: "right", right: "left" };
    const s = SCHEMES[seat];
    const parts = row.held.map(function (k) { return keyLabel(s[swap ? (flip[k] || k) : k]); });
    if (row.shift) { parts.unshift(keyLabel(s.shift)); }
    return parts.join(" + ");
  }
  function rowKeys(row, seat) {
    return row.mirror ? comboText(row, seat, false) + " / " + comboText(row, seat, true)
      : comboText(row, seat, false);
  }
  function diveKickText(seat) {
    return "During a flip, press " + keyLabel(SCHEMES[seat].attack) + " to dive kick.";
  }

  // The panel's HTML (static text from the data above; nothing from the game or the network).
  function helpHtml(controlsOnly) {
    const out = ["<h2>How to play</h2>",
      "<p>The game keys work with either hand: the WASD set or the arrow set. In the local " +
      "two-player page, seat A uses WASD and seat B the arrows.</p>"];
    let group = null;
    out.push('<table class="help-keys"><thead><tr><th>Action</th><th>WASD set</th>' +
      "<th>Arrow set</th></tr></thead><tbody>");
    const groups = { Movement: "Movement and navigation", Jumping: "Jumping and flipping",
      Combat: "Sword combat", Sword: "Sword combat", "Disguise and traps": "Disguising and environmental interactions" };
    const rows = controlsOnly ? CONTROLS.map(function (row) {
      let category = groups[row.group] || row.group;
      if (/jump|flip|hop/i.test(row.name)) category = "Jumping and flipping";
      if (row.action === "THROW") category = "Sword throwing";
      if (row.action === "SWEEP" || row.diveKick) category = "Kicks, sweeps and dive kicks";
      if (row.action === "DOWN" || row.action === "TAKE" || row.action === "RIG") category = "Disguising and environmental interactions";
      const notes = {
        UP: "Sword sheathed: hop straight up, or climb a ledge above. With sword drawn: raise stance.",
        THROW: "On the ground, with a drawn sword. Throws at your current stance height; leaves you unarmed. During a flip: dive kick.",
        SWEEP: "On the ground: low attack that knocks down. During a flip: dive kick instead.",
        DOWN: "Sword sheathed: kneel, pick up a sword or uniform, or hang at a ledge; down again drops. With sword drawn: lower stance."
      };
      return Object.assign({}, row, { group: category, note: notes[row.action] || row.note });
    }).sort(function (a, b) {
      const order = ["Movement and navigation", "Jumping and flipping", "Sword combat", "Sword throwing",
        "Kicks, sweeps and dive kicks", "Disguising and environmental interactions"];
      return order.indexOf(a.group) - order.indexOf(b.group);
    }) : CONTROLS;
    rows.forEach(function (row) {
      if (row.group !== group) {
        group = row.group;
        out.push('<tr class="help-group"><th colspan="3">' + esc(group) + "</th></tr>");
      }
      const note = row.diveKick
        ? diveKickText("A") + " " + diveKickText("B") + (controlsOnly ? " Up or Down may remain held. Release attack before attacking again." : "") + " Vertical hops do not support dive kicks."
        : (row.note || "");
      out.push("<tr><td>" + esc(row.name) + (note ? '<div class="help-note">' + esc(note) + "</div>" : "") +
        "</td><td>" + esc(rowKeys(row, "A")) + "</td><td>" + esc(rowKeys(row, "B")) + "</td></tr>");
    });
    out.push("</tbody></table>");
    out.push("<p>Rematch: R or Enter when the duel ends.</p>");
    if (controlsOnly) return out.join("\n");
    out.push("<h3>Rules</h3>");
    RULES.forEach(function (r) {
      out.push('<section class="help-rule' + (r.pending ? " help-pending" : "") + '" id="help-' + r.id +
        '"><h4>' + esc(r.title) + "</h4><p>" + esc(r.text) + "</p>" +
        "</section>");
    });
    return out.join("\n");
  }

  // TUT-1: one lesson's prompt, looked up from CONTROLS by the row's name (the server names the
  // row; it never sends keys or key text). Both control sets are shown. Null for an unknown name.
  function lessonPrompt(name) {
    const row = CONTROLS.find(function (r) { return r.name === name; });
    if (!row) { return null; }
    const note = row.diveKick ? diveKickText("A") + " " + diveKickText("B") : (row.note || "");
    return { name: row.name, group: row.group, wasd: rowKeys(row, "A"), arrows: rowKeys(row, "B"),
      note: note };
  }

  // TUT-1-c1: which lesson buttons are usable. Back is off on lesson 1; Skip is off on the recap
  // (there is nothing after it). The server clamps the step either way; this only greys the button.
  function lessonButtons(t) {
    return { backDisabled: t.phase !== "recap" && t.index <= 1, skipDisabled: t.phase === "recap" };
  }

  // TUT-1: the short rules recap that closes the tutorial. It reuses the Rules text above (the
  // same words as the help panel) and adds only the way to win, which Hearts already states.
  function recapHtml() {
    const pick = ["hearts", "disguise"];
    const out = ["<h3>Recap</h3>",
      "<p>To win, bring the other rival's hearts to 0 before time runs out.</p>"];
    RULES.forEach(function (r) {
      if (pick.indexOf(r.id) >= 0) {
        out.push('<section class="help-rule"><h4>' + esc(r.title) + "</h4><p>" + esc(r.text) + "</p></section>");
      }
    });
    return out.join("\n");
  }

  const HELP = Object.freeze({ schemes: SCHEMES, labels: KEY_LABELS, controls: CONTROLS, rules: RULES });

  return Object.freeze({
    HELP: HELP,
    helpHtml: helpHtml,
    lessonPrompt: lessonPrompt,
    lessonButtons: lessonButtons,
    recapHtml: recapHtml,
    lobbyView: lobbyView,
    BASELINE_CHOICES: BASELINE_CHOICES,
    opensBaselineChoice: opensBaselineChoice,
    baselineChoiceId: baselineChoiceId,
    AI_CHOICES: AI_CHOICES,
    opensAiChoice: opensAiChoice,
    aiChoiceId: aiChoiceId,
    PICKER_AI: PICKER_AI,
    PICKER_BASELINES: PICKER_BASELINES,
    parsePick: parsePick,
    keyHints: keyHints,
    currentPlay: currentPlay,
    needsChooser: needsChooser,
    CODE_TO_KEY: CODE_TO_KEY,
    RIG_CODE_TO_KEY: RIG_CODE_TO_KEY,
    gameKeys: gameKeys,
    keyName: keyName,
    shouldPrevent: shouldPrevent,
    applyKey: applyKey,
    stepClock: stepClock,
    parseOptions: parseOptions,
  });
});
