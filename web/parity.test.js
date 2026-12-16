// Node unit tests for the browser-only page's picker options (WEB-PARITY).
// Run: node web/parity.test.js (tests/test_web_parity.py runs it).
"use strict";
const assert = require("node:assert/strict");
const K = require("./keys.js");

const cases = [
  ["?play=tutorial", { kind: "tutorial", choice: null }],
  ["?play=ai&choice=ai-aggressive", { kind: "ai", choice: "ai-aggressive" }],
  ["?play=ai&choice=ai-average", { kind: "ai", choice: "ai-average" }],
  ["?play=ai&choice=ai-easy", { kind: "ai", choice: "ai-easy" }],
  ["?play=baseline&choice=baseline-hunter", { kind: "baseline", choice: "baseline-hunter" }],
  ["?play=baseline&choice=baseline-skirmisher", { kind: "baseline", choice: "baseline-skirmisher" }],
  ["?play=baseline&choice=baseline-disarmer", { kind: "baseline", choice: "baseline-disarmer" }],
];
cases.forEach(function (c) {
  assert.deepEqual(K.parsePick(c[0]), c[1], c[0]);
});

// Anything not on the fixed lists is no pick: the page falls back to the plain mode.
["", "?play=ai", "?play=baseline", "?play=human", "?play=ai&choice=baseline-hunter",
  "?play=baseline&choice=ai-easy", "?play=ai&choice=nope", "?play=ai&choice=__proto__",
  "?mode=ai&rival=idle", "?mode=ai&rival=random"].forEach(function (s) {
  assert.equal(K.parsePick(s), null, s);
});

// The Baseline picker lists Default first, then the three scripted styles of the online lobby.
const ids = K.PICKER_BASELINES.map(function (c) { return c.id; });
assert.deepEqual(ids, ["baseline", "baseline-hunter", "baseline-skirmisher", "baseline-disarmer"]);
assert.equal(K.PICKER_BASELINES[0].href, "?play=baseline");
assert.equal(K.PICKER_BASELINES[1].href, "?play=baseline&choice=baseline-hunter");
assert.deepEqual(K.PICKER_AI.map(function (c) { return c.label; }), ["Aggressive", "Average", "Easy"]);
assert.equal(K.PICKER_AI[0].href, "?play=ai&choice=ai-aggressive");

// The test links stay what they were.
assert.equal(K.needsChooser("?mode=ai&rival=idle"), false);
assert.equal(K.needsChooser("?play=tutorial"), false);
assert.equal(K.needsChooser(""), true);
console.log("ok");
