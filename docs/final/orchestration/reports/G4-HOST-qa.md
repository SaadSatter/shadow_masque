---
handoff_id: HO-G4-HOST-qa
task_id: G4-HOST-qa
date: 2026-12-13
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/G4-URL-tech-lead.md@f55c78a (source_commit dd0ed3d)
reviewed_commit: 57876c5 (hosting, identity); f55c78a (docs)
verdict: ACCEPT WITH NOTES
scope: hosting correction, hosted launch, identity, G4-URL docs; no tests added
next_action: orchestrator Gate 3
student_decision_required: no
---

# G4-HOST-qa: QA report

Verdict: **ACCEPT WITH NOTES**. No blocker or major finding. Full suite not run (per brief).

## Acceptance criteria
| # | Criterion | Met | Evidence |
| --- | --- | --- | --- |
| 1 | Scope 58b2561..57876c5 | Met | `git diff --name-status` outside `docs/final/orchestration/` shows only `D CNAME`. No code, policy, weights, tests or eval results. `grep -in cname .github/workflows/pages.yml tools/web/build.py` prints nothing. `gh api repos/SaadSatter/shadow_masque/pages`: `cname: None`, `html_url https://saadsatter.github.io/shadow_masque/`, `status built`, `build_type workflow`, `https_enforced True`. |
| 2 | Public URL | Met | `curl -sI`: `200`, no redirect (empty redirect_url, effective URL unchanged). Playwright also saw status 200 and final URL unchanged. |
| 3 | Hosted browser launch | Met | Chromium headless shell 159.0.8154.6 (cached `chromium_headless_shell-1255`, driven by Playwright 1.62.1 with `executablePath`; `tools/web/smoke.cjs` was not used as is because it starts Baseline mode and the pinned 1.49.1 browser is not cached). Own script: loads the live URL, mode chooser lists `AI Model (trained)`, `Baseline (scripted)`, `Human vs Human`; clicked AI Model, status `ready`, frames 3 -> 26 after holding D 2 s, seat position readout present (`room-8c0174/1/4`), HUD `hearts 3/3 · 4 min left · sword not drawn · rival hearts 3/3`, page label `AI Model (trained)`, `errors []` (no console error, no pageerror). Hosted `manifest.json` `weights_sha256` = `7723bcee...f7ab` (TR-3). The page exposes no loaded-weights readout, so "the rival the page loads" is established by manifest plus identical `game.zip` hash (row 4), not observed directly in the page. Screenshot (outside git): `/private/tmp/claude-501/s/308183572737/scratchpad/g4host-live-ai.png`, SHA-256 `8e26a9671c69967dc24eec591caaf9a2f7148af6d51008a3b5e6bff9ea79c6d6`, 1280x2700, live AI Model game, build 140aa513. No latency claim. |
| 4 | Identity check | Met | Run from a clean detached worktree of 57876c5 (`git status --porcelain` empty), `SM_RIVAL` unset, `PAGES_URL=https://saadsatter.github.io/shadow_masque`. Output below. Also hosted `game.zip` SHA-256 = `c5e1631847139efb1be53c1410120dede76adc9368cc2a993ae29fd78538ba67`, and hosted `manifest.json` SHA-256 = local = `8b66ca0867be8b6300bd0637654b4a0c9948e235526680ae127a202405265fe7`. |
| 5 | G4-URL docs | Met, with notes | See below. |

Identity output (exact):
```
build 140aa513 game.zip c5e1631847139efb1be53c1410120dede76adc9368cc2a993ae29fd78538ba67 weights 7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab
hosted build 140aa513
install tr3
local weights 7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab
ALIGNED
```
(HEAD was `57876c56f2454798d976c03734e0a326186e5410`.)

## G4-URL docs (f55c78a)
- Diff 96512eb..f55c78a changes only `docs/final/RELEASE_ALIGNMENT.md` and the tech-lead report (the brief files on main appear as deletions only because docs/G4-URL branched earlier; not a change by the branch).
- URL `https://saadsatter.github.io/shadow_masque` is correct and matches the Pages API.
- The note is factual: `dig shadowmasque.com @8.8.8.8` gives `status: NXDOMAIN` today; `96512eb` deletes `CNAME` (verified by `git show --stat`). I did not independently re-run whois.
- Tech-lead's "nothing to update" claim confirmed: `git grep` for `github.io` in README, G4_RECORDING_SCRIPT, G4_DISCUSSION_POST, ONLINE_PLAY, GAME_MODES, WEB_BUILD, `.github`, `web`, `tools` returns nothing. `git grep -i shadowmasque` outside orchestration, audits, reviews finds only `PROJECT_PLAN.md:111`, `SCOPE_LOCK.md:31` and `:69` (history/status rows) and `RELEASE_ALIGNMENT.md:103` (fixed by f55c78a).
- Answer: no instruction a player or the grader follows points at `shadowmasque.com`. Also, no player-facing document gives the hosted URL at all.

## Findings
1. minor (reproduced): `docs/final/RELEASE_ALIGNMENT.md` (on docs/G4-URL, near the "Open facts" list): the dated "Note, 2026-12-13" paragraph is inserted between the first and second bullets, so the list is split and the remaining bullets (cloudflare, latency, schedule) now follow the note. Reads oddly; repair is cosmetic placement.
2. minor: until docs/G4-URL is merged, main's `RELEASE_ALIGNMENT.md:103` and its identity block still say `shadowmasque.com`/`$PAGES_URL` undefined. `PROJECT_PLAN.md:111` and `SCOPE_LOCK.md:31` still describe the domain as awaiting DNS (history rows, tech-lead left them deliberately); the orchestrator may want a current-state line.
3. note: no player-facing doc (README) gives the hosted URL; adding one needs a new brief (tech-lead already flagged).
4. note: the screenshot was left in the scratchpad, not `../shadow_masque_evidence_images/`, and no `evidence-artifacts.tsv` line was added, because the brief allows changing only this report and the path sits outside the worktree. The orchestrator can file it if wanted.
5. note: `tools/web/smoke.cjs` was not run unchanged (Baseline mode, browser version pin not cached). The own script mirrors its error, frame and key checks for AI Model mode.

## Not verified
Latency, two-machine online play, the browser loading the weights (no page readout), whois (only DNS), the Pages run 49092520579 log.
