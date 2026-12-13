---
task: G4-GOLD-qa
role: qa
to: orchestrator
reviewed_commit: eb997e601fb676e5cc77caccb87e4e5129586c1c
consumed: none (the brief names no handoff; brief at bdd9eec)
verdict: ACCEPT
---

# G4-GOLD-qa: identity and hosted launch on Gold source commit G

G = `eb997e601fb676e5cc77caccb87e4e5129586c1c`. Full suite not run (brief). Nothing changed except this report.

| # | Criterion | Result | Evidence |
| --- | --- | --- | --- |
| 1 | Scope | Met | `git diff --name-only 02b58ac G -- . ':!docs' ':!README.md'` prints exactly `CNAME` and `tests/test_tr3_default.py`. The test diff is the one-line `--lan` added to `sm.main([...])`. |
| 2 | Identity | Met | Clean checkout of G (`git status --porcelain` empty before and after), `SM_RIVAL` unset, `EXPECT_COMMIT`=G. Lines below. Hosted `game.zip` SHA-256 equals the local one. |
| 3 | Hosted launch | Met | Below. |

## Exact identity output

```
build 140aa513 game.zip c5e1631847139efb1be53c1410120dede76adc9368cc2a993ae29fd78538ba67 weights 7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab
hosted build 140aa513 7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab
tr3
local weights 7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab
ALIGNED
```

Hosted `game.zip` (`curl .../shadow_masque/game.zip | shasum -a 256`): `c5e1631847139efb1be53c1410120dede76adc9368cc2a993ae29fd78538ba67`. Equal to the local build.
The hosted manifest `weights_sha256` is `7723bcee...f7ab` (TR-3).

## Hosted launch

Browser: Google Chrome for Testing 159.0.8154.6 (Playwright 1.66.0 driver, headless, cached Chromium 1255 build), run against `https://saadsatter.github.io/shadow_masque/`.
Chooser listed: AI Model (trained), Baseline (scripted), Human vs Human. Clicking "AI Model (trained)" went to `?play=ai`; status reached `ready`; frame counter 7 -> 44 after holding D for 3 s; console errors and page errors: none (`[]`).
Screenshot (outside the repo): `../shadow_masque_evidence_images/G4-GOLD-qa/hosted-ai.png`, SHA-256 `2ad674e0beb89f9f91535e06825f9927c417442b186c2b7bce8444e43902829b`, 1280x2700, hosted build `140aa513`, shows the page after the AI Model start.
I used a scratch script (outside the repo) because the repo's `tools/web/smoke.cjs` only picks the baseline mode.

## Findings

None. Notes: I did not add an `evidence-artifacts.tsv` line, since the brief says to change nothing except this report. The check did not look at whether the AI seat played well, only that the page launched.
