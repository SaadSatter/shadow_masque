# Shadow Masque G5 release notes (`g5-final` published; corrective successor `g5-final-v2` published)

> **Status update 2026-12-18 (G5-DOCS-SYNC; documentation only).** Both releases are published on the course repository:
> `g5-final` (tag commit `62dd7ea5ffca636a536951bb2c6286975568f03f`, superseded, unchanged) and `g5-final-v2` (tag commit
> `0f3fc381fd29caadc348ec92ac10554589729fe4`, **current**). Their assets match the hashes in section 0 and section 6
> (GitHub release digests, checked 2026-12-18). Wherever the text below says "proposed", "not tagged", "not published" or
> "nothing is tagged", it is the 2026-12-17 wording and is superseded by this note. The Retrospective is in the course
> repository at `game/docs/retrospective/README.md`. No tag, release asset or runtime file was changed by this update.

Prepared 2026-12-17 by the Tech Lead worker for task G5-REL. **Nothing here is tagged or published.** The
tag name `g5-final` is a proposal (decision #348: no tag and no publication until Saad approves the
completed package). These notes describe; they do not approve. Decisions cited are in
[`orchestration/DECISIONS-2026-12-17.md`](orchestration/DECISIONS-2026-12-17.md) (Saad's words win over
any paraphrase here).

## 0. Successor release `g5-final-v2` (G5-V2, Saad 2026-12-17)

Saad revised the release scope to include development PR #108 so the archived game and the hosted page agree
(`orchestration/DECISIONS-2026-12-17.md`, "Release-scope revision"). `g5-final` (official `62dd7ea`) stays published
and unchanged; `g5-final-v2` is a **proposed** corrective successor. Nothing in v2 is tagged or published yet.

| Identity | Value |
| --- | --- |
| Game-code commit | development `4d6b6ac67340c05587026b95a83ad766a3547ff4` (PR #108 merge). Between `851241a` and `f1f1adab` the only runtime change is #108 (`web/index.html`, `web/main.js`, `web/online.js`, `tools/web/build.py`, `tests/test_web_parity.py`, `.github/workflows/pages.yml`, `web-smoke.yml`); every other changed path is documentation, tracker, QA tests or `tools/release`/`tools/tracker`. `pop/`, `agents/`, `render/`, `server/`, `play.py`, weights, `pyproject.toml` and `uv.lock` are unchanged since `851241a` |
| Release archive source commit | development `f1f1adab3b5b7643a765589ade0e74d7972ee27f` (game code of `4d6b6ac` plus the G5 documentation, tracker and QA tests of PR #111) |
| Official port of #108 | course PR #28, branch `g5/pr108-port` port and documentation-sync head `9c83e928c9d881cb2024c1b37244518effb10aa9` (on `62dd7ea`; official CI run 50227516044 passed on it; any later commit on the PR changes documentation only and is named on the PR; `git diff --binary 851241a 4d6b6ac` applied under `game/`, unchanged; not merged). The release commit is named when Saad merges |
| Web build (archive) | `d97d98f3` (built without an online origin, see below) |
| `shadow-masque-f1f1ada-source.tar.gz` | `29a3d8caece2ee0a65db2d415d9850d6488d9b331a5ffaf656fbefd19e4334c5` |
| `shadow-masque-web-d97d98f3.zip` | `e7671f6e0a88cbde364e8bb703c4a56827a59091ca617393b9a5b2678fa014f8` |

Two runs of `tools/release/build_archive.py --commit f1f1adab` gave byte-identical files. Full suite on the `f1f1adab` tree (`uv run --all-extras pytest -q`, 2026-12-18): `5091 passed, 71 skipped, 55 xfailed, 16 xpassed, 30 warnings in 990.84s (0:16:30)`; the five fallback tests from the unpacked archive: `5 passed`. Content check, re-run 2026-12-18 after the final documentation sync, against official PR #28 head `2c3cd347`
(dev tip `4b859dee`, 2217 archive files, 2208 in `game/`): 0 differ, 0 only in official, 0 tolerated documentation
differences; 9 files only in the archive, all dev-side: the QA tests `tests/g5_qa_ui_browser.cjs`, `test_ai3_qa_gate1.py`,
`test_bl3_qa.py`, `test_g5_qa_ui.py`, `test_qa_SPK_DEATH_probes.py`, `test_tracker_redaction.py`, `test_tut1_qa.py`,
`test_tut1c1_qa.py` and `tools/release/build_archive.py`. The tool therefore prints MISMATCH for those 9 files only. The
hashed source archive is built from `f1f1adab`, which predates the documentation sync; against it the tool shows the
documentation and tracker files as differing (they are newer in official) and no runtime file. No runtime file differs.

**Online play.** Online multiplayer needs a running game server. Users can set up their own Cloudflare Tunnel by
following the README ("Online play: run your own server", which points to [`ONLINE_PLAY.md`](ONLINE_PLAY.md)). The release does
not depend on any personal server or temporary endpoint. The hosted page's lobby link is built from a Pages build setting
(`SHADOW_MASQUE_ONLINE_ORIGIN`, passed as `--online-origin`); the archive's web zip is built without it, so `index.html`
carries an empty `online-room-config`, "Human vs Human" shows "unavailable. No online server is configured." in the zip,
and the zip's local play (Tutorial, Baselines, AI opponents) works on its own. The live page's build `fc7b14e1` differs from
`d97d98f3`. The documented explanation is that the online-lobby setting was present when Pages was deployed; this was not
independently reproduced (no rebuild was run).

The sections below describe the `g5-final` build (`851241a`) and are kept as published, except where marked.

## 1. Three identities (decision #360)

| Identity | What it is | Commit | Status |
| --- | --- | --- | --- |
| **Gold** | The original G4 Gold build. Tag `gold` in the development repository, annotated tag object `579cd8f`; official tag `gold` (tag object `02f224a`) on official commit `f5c2cc0`. Never moved, never touched by G5. | development `eb997e601fb676e5cc77caccb87e4e5129586c1c`; official `f5c2cc064372c4e64ae502b97bb06498396e8bf8` | Preserved. Two later tags are also preserved: `gold-controls-panel` (`c19f500`) and `gold-end-screen` (`2841d2a`) |
| **Delivered game-code commit** | The complete game as currently delivered to players: tutorial, additional baselines, the spike fix, the AI picker, TR-4 variants, the updated website. | development `851241a60ed4f6a1af862d3fec2298d1116ca3f2` (PR #107 merge, 2026-12-16 21:23 -0500); official `main` `game/` at `291978a` is byte-identical to it (2098 files each, checked 2026-12-17 by `tools/release/build_archive.py`) | Frozen. G5 documentation does not change it |
| **Final submission commit** | The commit that merges the G5 documentation (AAR, Final Playtest Log, tracker export, these notes) on top of the delivered code. | **to be named** when Saad merges the package and tags it | Proposed identity `g5-final`; proposed submission URL <https://github.com/columbia-university-ai-games/final-saadsatter/releases/tag/g5-final>. Built from the package that already exists (AAR, log and tracker are committed; section 8) |

The deployed website (<https://saadsatter.github.io/shadow_masque/>) served build `0378fa32` on 2026-12-17
(Pages run `49958823059`, commit `851241a`). A clean build of `851241a` from the release archive gives the
same hash, `0378fa32` (section 6).

**Superseded for `g5-final-v2` (section 0): PR #108 is included there. For `g5-final`, as published: PR #108 is not part of it (Saad, option B, 2026-12-17).** The G5 game build stays `851241a`. After it, PR #108
"Open online rooms from GitHub Pages" (dev `main` `4d6b6ac`, merged 2026-12-18T00:27Z) changed `web/main.js`,
`web/online.js`, `web/index.html`, `tools/web/build.py` and the Pages and web-smoke workflows, and Pages was redeployed.
The live page now reports build `fc7b14e1`, not `0378fa32`. Hash `0378fa32` therefore identifies the tagged
`851241a` build and the archive, not the live page. Issues #109 (SWEEP-FACE) and #110 (GUARD-DISARM) are deferred
and are in neither release.

## 2. Post-Gold changelog (`gold` to `851241a`)

Classification follows [`orchestration/g5/G5-READINESS.md`](orchestration/g5/G5-READINESS.md) section 3 and
the audit [`orchestration/g5/A-release-audit.md`](orchestration/g5/A-release-audit.md) section 3.
Saad stated on 2026-12-17 that he approved all post-Gold changes (#347), "to improve onboarding, provide
greater opponent variety, and address gameplay issues". No instructor approval of Gold or of any
post-Gold change is recorded in the Gate decisions issue (course issue #1 has no comments). Class labels
below are the repository's own: only SPK-DEATH is a corrective fix.

| Change | Class | Dev PR / merge | What the player sees | Gate evidence (stable paths, section 7) |
| --- | --- | --- | --- | --- |
| Controls panel (`gold-controls-panel`) | feature (onboarding) | #87, `c19f500`, 2026-12-13 | In-game Controls panel on the online page | No independent QA or Evaluation report existed when it merged (#87); CI run `49211981243`; P03 playtest. **New independent check, 2026-12-17, not historical QA:** [`G5-QA-UI-qa.md`](orchestration/reports/G5-QA-UI-qa.md) (`fdbbf35`, ACCEPT WITH NOTES, reviewed `851241a`); its notes: no historical QA exists, a live "You Won" was not produced, the popup is a styled `div`, and the browser script is not in CI (about 11 minutes) |
| End-of-duel popup (`gold-end-screen`) | feature | #99, `2841d2a`, 2026-12-14 | You Won / You Lost / Draw popup with Rematch and Main menu | No independent QA or Evaluation report existed when it merged (#99); CI run `49436636849` (the PR run on head `a02058f`). **New independent check, 2026-12-17, not historical QA:** same G5-QA-UI report and notes |
| Tutorial (TUT-1, TUT-1-c1) | feature (onboarding) | #103, `ff4bd4a`, 2026-12-15 | Guided practice room; Skip and Back; no climb lesson | QA and Eval reports for both rounds |
| Additional baselines (BL3, BL3-EVAL-1) | feature (opponent variety) | #104, `6b3f840`, 2026-12-15 | Baseline picker: Hunter, Skirmisher, Disarmer (plus Default) | QA and Eval, two rounds (the Skirmisher repair) |
| Spike-death fix (SPK-DEATH, SPK-DEATH-c1) | **corrective** | #105, `f5b339b`, 2026-12-15 | The scripted Default no longer walks into spikes beside a guard. Controller renamed `default`; the lobby still says "Baseline (scripted)" | QA report; Evaluation waived (section 5) |
| AI picker and TR-4 variants (AI3) | AI opponent addition | #106, `24a0452`, 2026-12-16 | AI picker: Aggressive (TR-4 Pressure), Average (TR-4 Tactics), Easy (TR-3) | QA and Eval reports; development-set evaluation records (section 4) |
| Browser-only page parity (WEB-PARITY) | feature (hosting) | #107, `851241a`, 2026-12-16 | The GitHub Pages page gets the lobby, Controls, both pickers, Human vs Human and the Tutorial, all in the browser | QA and Eval reports |
| G4 documentation, official references, Cold Start Notes | documentation | dev #85, #86, #88 to #98, #100, #101 (not the feature PRs #87 and #99); course PRs #8 to #22 other than the code syncs #10 and #21 | none | n/a |

The development repository's merged pull requests after Gold are #85 to #107; the course repository's
post-Gold pull requests are #8 to #26 (Gold is course #7; code syncs: #10, #21, #23, #24, #25, #26 = `291978a`).

Saad's statements that record approval of the implementations (REVIEW_LOG, 2026-12-17 row "Post-Gold
play-throughs"; original context kept): after playing Hunter, Skirmisher, Disarmer and Default, "Okay the
three baselines are good, and the default"; on the WEB-PARITY page, "it is running normal now"; after
playing all three AI levels, "aggressive isn't necessarily the hardest, but different". These approve the
implementations. They make no claim about comparative AI strength.

## 3. Deployed agent configurations

The "model" is a small PPO policy we trained, run in pure Python inside the game. It makes no paid call
and needs no key. All weights files are loaded only after a SHA-256 check; a wrong or missing file is
refused, never replaced by another policy.

| Where the player gets it | Controller | Files loaded (path : SHA-256) |
| --- | --- | --- |
| **Default AI rival** (plain `ai` mode; menu "AI Model (trained)"; desktop `--mode ai`) | **TR-3** (decision #306; `sm_playtest.py:31` `DEFAULT = "tr3"`) | `rival_weights/tr3-run-1.json` : `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab` |
| AI picker, **Easy** (`ai-easy`) | TR-3 (same as the default) | as above |
| AI picker, **Aggressive** (`ai-aggressive`) | **TR-4 Pressure** | `tr4-run-1.json` (navigation) : `d46adba18ac7cc4669c66afb0555cd6ff54df9e400ee38920215505f82951f10`; `tr4-pressure.json` : `9522cb4ba0eddbab913278efbd7cf187b4b078dc15c8b8177a12e96fd525bd22`; `tr4-throw.json` : `2e4b569c36beaea49741cb602a2676538bb88e977f85d59f1654ac5189c2a3fe` |
| AI picker, **Average** (`ai-average`) | **TR-4 Tactics** | `tr4-run-1.json` : `d46adba1...0f10` (as above); `tr4-melee.json` : `54233901ef08d6abf9954bd75a4b86a516077fd5631a5f54a695a9dec6092bd6`; `tr4-throw.json` : `2e4b569c...3fe` (as above) |
| Selectable earlier policy | TR-2 (`SM_RIVAL=tr2`) | `agents/rl/weights/ppo-scroll-run-3.json` : `254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab` |

All TR-4 files are under `rival_weights/`. Pins are in `sm_playtest.py` and `server/ai_trio.py`.
The hashes above were recomputed from the files on `851241a` on 2026-12-17.

Scripted baselines (all labelled `scripted`, deterministic, same controller interface as the AI seats; the
lobby and HUD name the mode "Baseline (scripted)"):

| Baseline | Id | Style |
| --- | --- | --- |
| **Default** | `default` (playable controller; was `baseline-4-spk1`) | Spike-aware planner with the guard-wary correction of SPK-DEATH |
| Hunter | `baseline-hunter` | Seeks the other rival first |
| Skirmisher | `baseline-skirmisher` | Avoids melee, keeps distance, throws the sword |
| Disarmer | `baseline-disarmer` | Goes for the disarm first |

The evaluation-time baseline factories, `baseline-4-spk1` as the TR-3 training and evaluation opponent,
and the `agents/` and `pop/` code pinned by the TR-3 protocol manifest are unchanged since Gold.

The TR-3 evaluation record is unchanged: TR-3 failed two of nine frozen criteria (C1 and C5) and ships by
Saad's documented exception (decisions #300 and #302), not as a pass (README; `orchestration/reports/TR3-EVAL.md`).

## 4. TR-4 limitations (decision #359, Saad's instruction)

- TR-4 Pressure and TR-4 Tactics are **additional opponent styles**. **TR-3 remains the default rival.**
- **No claim is made that TR-4 outperforms TR-3.**
- **No claim is made that Aggressive is the hardest opponent.** Saad's own words after playing all three:
  "aggressive isn't necessarily the hardest, but different".
- **TR-4 was not evaluated on the held-out test set.** The TR-4 records under
  [`evaluation/tr4/`](evaluation/tr4/README.md) and [`evaluation/ai3/`](evaluation/ai3/RELOCATED.md) are development-set and
  separate-start records; the frozen H6 and H7 course suites were outside them
  ([`evaluation/tr4/README.md`](evaluation/tr4/README.md)). No additional model training or evaluation
  was run for G5.
- The TR-4 development records include a majority of wins against TR-3 (`evaluation/tr4/README.md`). That is not claimed here: it is development and separate-start data on starts the TR-4 work was selected on or near, not held-out data, and decision #359 forbids the claim.
- The AI picker on the online server, and since WEB-PARITY on the hosted page, offers all three; the plain
  `ai` mode stays TR-3.

## 5. Corrective patch: SPK-DEATH (decision #349)

Only SPK-DEATH is a corrective fix. No separate spike-only tag is created (Saad: unnecessary unless the
course requires it); the fix ships in `g5-final`.

| Element | Record |
| --- | --- |
| Defect | Saad, 2026-12-15: "There is an issue or bug with the existing baseline, it dies almost immediately by being pushed into spikes when fighting the guard" (`orchestration/tasks/SPK-DEATH.md`). Reproduced: with an idle seat A the playable baseline died at frame 86 on seeds 0 to 11 |
| Cause | A controller fault, not a rule fault: the spike-aware planner did not know a guard's hit pushes the rival one cell, so it planned a landing beside a guard with spikes behind (`orchestration/reports/SPK-DEATH-bugfix.md`) |
| Patch | `web/spike_backed.py` (`GuardWaryFieldView`), `web/bridge.py`, `tools/web/build.py`; then SPK-DEATH-c1: the playable controller renamed `default` (Saad: "It can just be the called  Default"; lobby text kept: "Keep \"Baseline\""). No change to `agents/`, `pop/`, weights or pins. Dev PR #105 (`f5b339b`); course PR #24 |
| Regression tests | `tests/test_spk_death_guard.py` (10 tests; 7 failed before the fix), `tests/test_runtime_spike_default.py`; QA probes `tests/test_qa_SPK_DEATH_probes.py` |
| QA | `orchestration/reports/SPK-DEATH-qa.md`, gate commit `903c27f`, ACCEPT WITH NOTES on `0a5c152`: with the patch 0 spike deaths in 90 runs (seeds 6 to 35, three seat-A behaviours); without it 90 of 90 died on spikes. Caveat: the bot can still lose to an active opponent's sword (13 of 30 seeds per opponent kind), which is an ordinary duel loss |
| Suite after the patch | 4818 passed, 72 skipped, 49 xfailed on a clean tree (Bug Fix and QA reports) |
| Saad's approval | Decision of 2026-12-15 in PR #105 and `tasks/SPK-DEATH-c1.md`; his 2026-12-17 statement that he approved all post-Gold changes (#347) |
| Evaluation waiver | **Preserved, historical.** The Evaluation Specialist (Gate 2) did not review the guard-wary change and QA did not review the rename. Saad accepted skipping both (REVIEW_LOG 2026-12-17 row "SPK-DEATH (+c1)", documented 2026-12-17, not backdated; decision #349: "Preserve the historical decision to waive Evaluation for this fix") |

The P04 playtest (2026-12-14) ran before this fix; see the dated note in
[`evaluation/G4_EVALUATION_SUMMARY.md`](evaluation/G4_EVALUATION_SUMMARY.md) section 5.

## 6. CI, release archive and fallback evidence

### CI (all read from GitHub on 2026-12-17 by the audit unless marked)

| What | Run | Result |
| --- | --- | --- |
| Development `main` `851241a`, "Deterministic checks (dev)" | `49958823017` | pytest 3.11 and 3.12 success; log shows `4942 passed, 72 skipped, 49 xfailed` on both |
| Same commit, Pages deploy | `49958823059` | success; site build `0378fa32` |
| Official `main` `291978a`, workflow "Final" | `49961055622` | success; fast subset `579 passed, 21 skipped, 1 xfailed` (the full suite runs in development CI only, README) |
| Official PRs | `49959694461` (WEB-PARITY), `49927450990` (AI3) | success |
| Earlier candidates | `49211981243` (push on `c19f500`, `gold-controls-panel`), `49436636849` (PR #99 run on head `a02058f`, an ancestor of the `gold-end-screen` merge `2841d2a`), `49094967543` (`eb997e6`, Gold) | success; 4745 or 4746 passed |
| **CI on the final G5 documentation PR** | recorded after merge (the PR does not exist yet; the run id is added to the release notes once Saad merges it) | |

Development `main` requires `pytest (Python 3.11)`, `pytest (Python 3.12)` and `smoke` to pass before merge.
The suite run for this task (clean tree, `uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider`) is in
[`orchestration/reports/G5-REL-tech-lead.md`](orchestration/reports/G5-REL-tech-lead.md).

### Release archive (`tools/release/build_archive.py`)

Built 2026-12-17 from `851241a`; not tagged, not published, binaries not committed. The build is
reproducible: two runs gave identical hashes.

| File | SHA-256 |
| --- | --- |
| `shadow-masque-851241a-source.tar.gz` (`git archive` of `851241a`) | `ae08401c1a83f7bf52cad7c6d7e95cb4b115e875ab9d66ea73ec850e4af664e4` |
| `shadow-masque-web-0378fa32.zip` (hosted page built from the archive's own contents) | `475e76bfe04767469bc99fc65c856c33dd28e85be996f50613e6ae7d5131e64b` |

Content check against official `main` `291978a` `game/`: 2098 files in the archive, 2098 in `game/`, 0 differ,
0 only on one side. Re-run the check after the G5 documentation lands in official `main`; use
`--allow-doc-drift`, which still fails on any difference outside `docs/` and `README.md`.
Instructions to run it: [`G5_REPLAY_AND_INSTALL.md`](G5_REPLAY_AND_INSTALL.md).

### Deterministic fallback

When a controller fails, answers illegally or answers late, the decision becomes a labelled `WAIT` with
`"source": "fallback"` and play continues. The seven-row taxonomy (row 3 is the runtime fallback) is in the
[README](../../README.md) (fallback taxonomy). Evidence:

- Tests that force the failure: `tests/test_versus_runner.py::test_slow_decision_on_injected_clock_is_a_labelled_timeout_fallback`,
  `tests/test_t22_server.py::test_the_default_budget_is_forty_milliseconds_and_a_slow_ai_seat_is_a_logged_fallback`,
  `tests/test_t22_modes.py::test_a_policy_error_is_a_labelled_fallback_too`, `tests/test_tr3_default.py::test_pygame_ai_seat_recovers_from_a_tr3_inference_error`,
  and, post-Gold, `tests/test_ai3_difficulty.py:188` `test_a_failing_controller_is_a_labelled_fallback_not_a_replacement`
  (every `fallback_log` entry has `source == "fallback"`). These five were run on 2026-12-17 from the unpacked archive: 5 passed.
- Forced-failure run outputs: [`orchestration/evidence/G4-RC/forced_failure/`](orchestration/evidence/G4-RC/forced_failure/) and `orchestration/reports/G4-RC-tech-lead.md` section 4.
- Browser page: `MeasuredRival` turns an answer over 0.04 s into no input plus a `"source": "fallback"`
  entry (console only). The WEB-PARITY evaluation found 0 over-budget decisions at 1x and 4x CPU throttle
  and 5.8% of TR-4 picks over budget at 8x ([`orchestration/reports/WEB-PARITY-eval.md`](orchestration/reports/WEB-PARITY-eval.md);
  data in [`evaluation/web-parity/`](evaluation/web-parity/)).
- Missing or wrong weights are a refusal, not a fallback (`tests/test_ai3_difficulty.py:155`).

## 7. Index of QA and Evaluation reports (paths relative to `docs/final/orchestration/reports/`)

These were produced on gate branches and merged into `g5/closure` (decision #358), so they live on `main`
once the package merges. The submission does not depend on the branches. "Reviewed" is the code commit
the report names.

| Task | QA | Evaluation | Notes |
| --- | --- | --- | --- |
| TUT-1 | `TUT-1-qa.md` (ACCEPT WITH NOTES, reviewed `ece217b`) | `TUT-1-eval.md` (ACCEPT WITH NOTES) | build: `TUT-1-tech-lead.md` |
| TUT-1-c1 (Skip, Back, wording) | `TUT-1-c1-qa.md` (ACCEPT, `010aaa3`) | `TUT-1-c1-eval.md` (ACCEPT) | build: `TUT-1-c1-bugfix.md`, `TUT-1-c1-tech-lead.md` |
| BL3 | `BL3-qa.md` (reviewed `12f5c2b`) | `BL3-eval.md` (ACCEPT WITH NOTES; Skirmisher defect BL3-EVAL-1) | build: `BL3-tech-lead.md` |
| BL3-EVAL-1 | `BL3-EVAL-1-qa.md` (ACCEPT WITH NOTES, `823b131`) | `BL3-eval-r2.md` (ACCEPT WITH NOTES) | repair: `BL3-EVAL-1-bugfix.md` |
| SPK-DEATH (+c1) | `SPK-DEATH-qa.md` (ACCEPT WITH NOTES, `0a5c152`) | none: waived (section 5) | build: `SPK-DEATH-bugfix.md`, `SPK-DEATH-c1-tech-lead.md` |
| AI3 (TR-4 and picker) | `AI3-qa.md` (reviewed `2c31b21`) | `AI3-eval.md` | build: `AI3-ml-agent.md`; audit `../../../audits/AUDIT-2026-12-16-tr4.md`; data `../../evaluation/ai3/` (moved there at c1ea325) |
| WEB-PARITY | `WEB-PARITY-qa.md` (ACCEPT, `4cd783e`) | `WEB-PARITY-eval.md` (ACCEPT WITH NOTES) | build: `WEB-PARITY-tech-lead.md` |
| Controls panel, End screen (#87, #99) | no historical QA exists; **new check 2026-12-17:** `G5-QA-UI-qa.md` (`fdbbf35`, ACCEPT WITH NOTES, reviewed `851241a`; notes in section 2) | none exists | G5-QA-UI is an independent check made after the fact, not QA from the time of the merges |

Gate 3 verdicts and Saad's quotes: [`orchestration/REVIEW_LOG.md`](orchestration/REVIEW_LOG.md) (rows dated 2026-12-15 to 2026-12-17).

## 8. Links to the other G5 deliverables

| Deliverable | Path | State at the time of writing |
| --- | --- | --- |
| After-Action Review | `docs/final/AAR.md` | committed on `g5/closure` (commit-pinned links in the final repin commit); ported with the package |
| Final Playtest Log | `docs/final/playtest/FINAL_PLAYTEST_LOG.md` | committed on `g5/closure` (commit-pinned links in the final repin commit); ported with the package |
| Tracker export | `tracker/` | committed on `g5/closure` (commit-pinned links in the final repin commit); ported with the package |
| Replay and installation instructions | [`G5_REPLAY_AND_INSTALL.md`](G5_REPLAY_AND_INSTALL.md) | this change |
| Gate decisions comment draft (for Saad to post) | [`orchestration/g5/ISSUE1-DRAFT.md`](orchestration/g5/ISSUE1-DRAFT.md) | this change; nothing posted |
| Readiness report and audits | [`orchestration/g5/`](orchestration/g5/G5-READINESS.md) | committed |
