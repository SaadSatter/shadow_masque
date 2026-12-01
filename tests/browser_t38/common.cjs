// QA T38 helpers (automated, headless Chromium via playwright-core). Not collected by pytest.
"use strict";
const PW = process.env.PW_DIR || "playwright-core";
const { chromium } = require(PW);
const EXE = process.env.CHROME_EXE ||
  process.env.HOME + "/Library/Caches/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-mac-arm64/chrome-headless-shell";
async function launch() { return chromium.launch({ executablePath: EXE }); }
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
module.exports = { launch, sleep };
