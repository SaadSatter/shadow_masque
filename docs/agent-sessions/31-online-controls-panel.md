# Session 31 — Online Controls panel

| Field | Value |
| --- | --- |
| Tool / role | Codex implementation, `AGENTS.md` |
| Session | `01a2729a-b14c-70f3-914c-54cc9835d99e` |
| Date | 2026-12-14 UTC (2026-12-13 America/New_York) |
| Model | Not independently verified from session metadata |
| Branch / base | `feature/online-controls-panel`, latest fetched development main `25b729093cc99af551517150ffa30a463b122692` |
| Workspace | `/private/tmp/shadow-masque-controls` (isolated Git worktree) |
| Independent review | No; builder verification only |
| Session URL | None. Local session; no shareable URL was created. |

Saad requested: “Implement an accessible Controls button in the online gameplay interface” before P03; “No changes to gameplay mechanics”; “Do not merge, deploy, modify the official course repository, or update the Gold tags without my explicit approval.” (truncated)

- Read mandatory final documents, interface/observation/runner, local session 30 and development session 28, online lobby/HUD/input, existing instructions, authoritative `play.versus_input`, bridge mappings, `air_attack` and `KickLatch`. No blocking OQ/CQ for this UI task.
- Reused `SMKeys.helpHtml` and its input-tested control data. Added a compact variant with six categories and context notes. The original long instructions remain available. No dependencies added.
- Added a visible Controls button before/during play, native accessible modal with named title, Close/Escape, focus restoration, responsive bounded scrolling and sticky Close. Opening releases only this client's held inputs; dialog input does not reach gameplay/rematch. Match/network processing continues.
- Fixed a focus-related input suppression issue caught by the browser smoke. Earlier smoke attempts also exposed test harness issues (browser executable path, text locator and asynchronous WebSocket assertions), corrected before final verification.
- Preserved the original checkout's uncommitted renderer/camera/documentation changes. Managed worktree API could not recognize the repository; created an isolated standard Git worktree instead. No commits, PR, merge, push, deployment, Gold tag/release or official-repository change.
- Applied `session-evidence`: extracted other local sessions to `/private/tmp/controls-session-facts.json` (not committed), recorded this implementation directly from this session's observed commands. This is not an independent rules audit.

## Verified evidence

- Focused final tests: **52 passed, 1 skipped** (`test_online_controls_panel`, existing PT9 help/CSS, web JavaScript, online web and build tests). Node `keys.test.js`: 9 passed; `ui.test.js`: ok. `git diff --check`: clean.
- Two isolated Chrome players on localhost: lobby access, independent panel opening/closing, Close/Escape, held-key release, input/rematch suppression, actual other-seat movement and ongoing updates, restored gameplay key press/release; viewport checks at 1440×900, 1280×720, 768×1024 and 390×844; no page errors. Executable browser smoke: `tools/web/controls-smoke.cjs` using the existing Playwright installation and installed Chrome.
- Existing hosted/local browser smoke passed on a separate static server: frames **2 → 31**, position **room-8c0174/1/2 → room-0e0f0e/1/4**. Its first invocation mistakenly targeted the online server and timed out looking for the local mode chooser; rerun targeted the standalone static build.
- Fresh baseline and feature builds: baseline `140aa513`, feature **`1023d542`**. Exactly `keys.js`, `online.html`, `online.js` differ. Bundled `game.zip` is byte-identical: SHA-256 `c5e1631847139efb1be53c1410120dede76adc9368cc2a993ae29fd78538ba67`. Weights match baseline: `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab`. Engine/AI/evaluation/server sources unchanged.
- Screenshots: `/private/tmp/controls-shots/controls-open.png`, `controls-closed.png`, `controls-1280.png`, `controls-768.png`, `controls-390.png`, corresponding `*-scrolled.png`, `local-smoke.png`.
- Full `uv run pytest -q`: **6 failed, 4645 passed, 126 skipped, 49 xfailed, 13 warnings in 1485.58 s**. Three failures (`test_eval_suite::test_a_real_heldout_run_is_claimed_once_per_frozen_policy` and two `test_qa_T08_probes` ledger tests) explicitly report “a real held-out run needs a clean tree”; this feature worktree is intentionally uncommitted. Three `test_t38_rig_key` pygame tests failed with `ModuleNotFoundError: pygame`. Installed the existing `play` extra and reran those three: **3 passed, 17 deselected in 11.03 s**. The full suite is not claimed green; skipped tests were not rerun wholesale. No evaluation guard or configuration was changed. Initial collection had also lacked optional numpy/websockets packages (57 collection errors, 30 skipped); installed existing extras before the completed full run.
- Final focused tests after stance-height clarification: **52 passed, 1 skipped in 21.57 s**. Refreshed two-player browser smoke including focus cycling/restoration passed again against build `1023d542`.
- Secret scan: **1086 text files, 0 findings**. `git diff --check`: clean. Temporary localhost servers stopped after verification.

## Limits and proposed release

Browser verification used two isolated players on one machine, not two physical machines or an external P03 participant. No screen-reader session or measured network-latency study. The panel releases held intents but does not cancel an action already running on the server. Native dialog requires a modern browser. The match keeps running, so a player reading can still be attacked.

Keep this candidate separate from Gold. Review the dedicated branch and build `1023d542`; after Saad's explicit approval, publish a separately named P03 preview and immutable artifact with its manifest/checksums, retaining the existing Gold URLs, tags and release assets as rollback. Approve any merge/production deployment separately, since development main may deploy automatically. Do not replace either repository's Gold tag or release artifact, and do not copy this candidate to the official course repository without explicit approval.

## Follow-up — commit and review handoff

Saad explicitly requested committing the feature, rerunning the three clean-tree
evaluation tests, opening a review PR and opening a browser to try the build.

- Implementation committed as `7203e02` (`Add accessible online Controls panel`).
- Verified `git status --short` was empty, then reran the three previously
  clean-tree-blocked evaluation tests: **3 passed in 1.17 s**. No evaluation
  safeguard or configuration was changed.
- This follow-up updates the historical uncommitted status above; the earlier
  full-suite result remains the actual result of that run.
- Evidence follow-up committed as `8161ba6`; feature branch pushed without rewriting history.
- Opened review PR [#87](https://github.com/SaadSatter/shadow_masque/pull/87)
  targeting development `main`. No merge or deployment.
- Started a localhost-only preview at `http://127.0.0.1:8880/`, verified build
  `1023d542` in the live Chrome lobby, and kept the browser tab open for Saad.
  Preview server remains running for the tryout; no public tunnel was opened.
