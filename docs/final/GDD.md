# Shadow Masque — Game Design Document

**Version:** Initial (G1), 2026-11-15; "Changes since the last gate" added 2026-11-24, refreshed 2026-11-26 (task T10b) and 2026-12-12 (G2/G3 to G4, task G4-DOCS)
**Working title:** *Shadow Masque*
**Owner:** Saad Satter, as Design Lead; approved as Creative Director
**Gate approver:** instructor
**Published by:** Saad Satter

## Update 2026-12-17 (G5-REL): what the delivered game now includes

Dated note; the design values in the sections below did not change. The delivered build (development
`851241a`, see [`RELEASE_NOTES_G5.md`](RELEASE_NOTES_G5.md)) adds, after `gold`: a **Tutorial** (a solo guided
practice room, with Skip and Back), a **Baseline picker** (Default, Hunter, Skirmisher, Disarmer: scripted rivals with
different styles), an **AI picker** (Aggressive = TR-4 Pressure, Average = TR-4 Tactics, Easy = TR-3), a fix that stops
the scripted Default dying on spikes beside a guard, and the same lobby on the browser-only page. The default AI rival
is still TR-3. The TR-4 styles are additional opponents; the project makes no claim that they are stronger than TR-3
and they were not evaluated on the held-out set. Saad stated on 2026-12-17 that he approved these changes "to improve
onboarding, provide greater opponent variety, and address gameplay issues" (decision #347).

## Update 2026-12-14: comparative playtest P04 (trained rival vs the spike-aware scripted baseline)

**What TR-3 gave the player that a spike-aware scripted baseline did not, in one comparative session.** P04's scripted opponent was `baseline-4-spk1`, which uses a scripted planner rule to avoid known spikes. It is in Gold and in the TR3-EVAL suite, but it is not Gold's default playable baseline (`versus-baseline`). Even so, the player beat it in 2 of 2 matches by throwing the sword or running until it fell into a trap. Against TR-3 the player won 1 of 3 and said the rival "avoids all traps, and must be chased and fought to win". TR-3 was "harder to predict because it sometimes run towards you and other times run away". Asked which to play again, the player chose TR-3 "because it was more challenging and interesting". Saad's reading: the trained policy changes how the player approaches the duel, not just how hard it is. The difference the player described is not spike avoidance, which both opponents have, but combat behaviour consistent with TR-3's learned policy (P04 alone does not show it was learned): alternating approach and retreat, keeping up in fights, and having to be chased. **Limitation:** disguises mostly helped the player recover weapons rather than deceive, so the intended deception experience is only partly realised; Saad accepts this for G4. This is one participant in five participant-reported matches, with the baseline always played first, no telemetry, and launch configuration and seeds not recorded (session 2026-12-14, about 01:00 ET, on Gold plus a local change selecting `baseline-4-spk1`, per Saad). It is qualitative evidence, not a controlled experiment or proof of general superiority. TR-3 is not immune to every trap, and the session does not claim behaviour that no scripted system could produce. Record: [`orchestration/PLAYTEST-P04-COMPARATIVE.md`](orchestration/PLAYTEST-P04-COMPARATIVE.md); [`playtest/LOG.md`](playtest/LOG.md) section 13.

## Update 2026-12-14: successor Gold candidate and P03

**Graded build (current, 2026-12-14).** Saad chose `gold-end-screen` as the G4 Gold candidate: commit `2841d2a` (PR #99), web build `37566ffd`, served at https://saadsatter.github.io/shadow_masque/. It is `gold-controls-panel` plus an end-of-duel popup (You Won, You Lost or Draw) with equal-size Rematch and Main menu buttons, on the online and hosted pages (PR #99); gameplay, AI, TR-3 weights, `game.zip` and evaluation configuration are unchanged.

**Previous graded build.** Saad chose the Controls-panel build as the successor G4 Gold candidate: tag `gold-controls-panel`, commit `c19f500` (PR #87), web build `1023d542`, served at https://saadsatter.github.io/shadow_masque/. It adds an in-game **Controls panel** that a player can open before or during an online match (Close or Escape returns to the match; the match keeps running). Gameplay mechanics, combat rules, AI behavior, TR-3 weights and evaluation configuration are unchanged. The original `gold` tag (`eb997e6`, build `140aa513`) is kept unchanged as history. Identity record: [`RELEASE_ALIGNMENT.md`](RELEASE_ALIGNMENT.md), "Successor Gold candidate".

**External playtest evidence.** Three external players across G2 to G4: P01 (2026-11-27), P02 (2026-12-11) and P03 (2026-12-13). P02's onboarding and dive-kick timing feedback led to the Controls panel; P03, a new player, played the Controls-panel build and Saad's record reports that the player used the panel, had no dive-kick difficulty and beat TR-3 in the first match. Saad's record states that P02 and P03 are different players, so the improvement is not attributed to the panel alone. Records: [`orchestration/PLAYTEST-P03-2026-12-13.md`](orchestration/PLAYTEST-P03-2026-12-13.md); [`playtest/LOG.md`](playtest/LOG.md) sections 7, 8 and 12.

## Changes since the last gate (G2/G3 → G4) — 2026-12-12

Dated 2026-12-12 (task G4-DOCS; decisions #305, #306, #308). It covers Saad's decisions #119 to #308 as far as they change this document, and **supersedes the entries below wherever they differ**; the 2026-11-26 and 2026-11-24 entries are kept as history and are not rewritten. Sources: [`orchestration/DECISIONS-2026-11-28.md`](orchestration/DECISIONS-2026-11-28.md) (decisions after #118, to #308), the audit `orchestration/reports/G4-AUDIT-2-auditor.md` (on `audit/G4-AUDIT-2` @ 9a3bbaf; not on this branch, so not linked), and Saad's own P02 record, `orchestration/PLAYTEST-P02-2026-12-11.md` (on `main` @ 619b256; quoted by reference below, not interpreted).

**Where the graded build lives.** The G4 release candidate is the branch `release/G4-RC` (built on `origin/experiment/scroll` 967f9d9; its head commit is recorded in `orchestration/reports/G4-RC-tech-lead.md`). It carries scroll, TR3-DEFAULT (TR-3 is the default rival, #306), the FB-COUNT-c1 fallback-count fix, the Cloudflare online default (#304) and the G4 documents. **Post-Gold correction, 2026-12-13: released.** It shipped as dev PR #83 (merged 58b2561, #332) and PR #84 (merged eb997e6, #334), dev tag and release `gold` (eb997e6, #335), and official PR #7 (merged f5c2cc0, #337) with official tag `gold`; both tags are frozen (#338). See [`RELEASE_ALIGNMENT.md`](RELEASE_ALIGNMENT.md) "Outcome 2026-12-13". *The original 2026-12-12 sentence, kept as history:* it is not on dev `main` and not in the official repository; the route is "merge into `main` by PR, then one approved official push" (#306), both steps Saad's, and until they happen the hosted page and the official `game/` still show the G2/G3 build.

**Markers used below.** The two dependency markers (on TR3-DEFAULT and on cloudflare-default) are resolved on `release/G4-RC`: both branches are integrated and each statement cites the integrated code. `PENDING (external playtest evidence)` marks text that only a further external playtest can fill. The dive-kick art marker is retired: the art was delivered (PR #82, #313; see the Dive-kick art row). Nothing else in this block is pending.

| Area | Change | Source | Where it lives |
|---|---|---|---|
| Camera and view | The arena scrolls: the world is the six-room 3 x 2 loop as one 30 x 6 cell map, scrolled on both axes, and the camera follows the seat's own rival. **Humans see the whole camera viewport**, 11 columns x 3 rows (5 columns either side of the own rival, clamped at the world edges), built by a display-only step after `observe()` (`pop/display_view.py`). **The AI rival keeps its own, smaller sight**: a 3 x 10 tile window and figures within 4 columns and 1 row (R-V43). The engine, `observe()` and the AI path are unchanged. This is a deliberate asymmetry: **humans see more than the AI**, and a human playing the AI is told so in the results (#241). Camera clamping at the world edge makes some cell pairs one-way visible (916 of 5,196 enumerated non-wall cell pairs, 17.6 percent, a count of cell pairs, not of observed play, #245, #246) | #240 to #247; R-V48 | scroll; [`RULE_SOURCE_MAP.md`](../RULE_SOURCE_MAP.md) R-V43, R-V48 |
| Opponent hearts HUD | Each seat's page shows the other rival's hearts, bottom right, display only (`hud.opponent_hp`, `hud.opponent_max_hp`). It sits outside the observation and the encoder, so the AI cannot see it. A deliberate, disclosed information edge for humans | #226, #227; R-V47 | scroll |
| Duel rules, PT-4 to PT-9 | A thrown sword flies on into the linked room (PT-4, R-V49). A move across a gate that bars on any frame stops at the last open cell, no damage (PT-5, R-V50). **Spikes are lethal to a grounded rival by any route**, including a careful step, a push or a landing; careful stepping no longer gives immunity (PT-6, R-V51); guards are immune to spikes and spring them (R-V52, R-V53). A knocked-down rival or guard is protected: no sword damage, no push, no re-knockdown (PT-7 part 1). A kick or sweep knockdown of a rival with a drawn sword drops it on a 25 percent roll, and the guaranteed dive-kick disarm is gone (R-V55). Picking up a dropped sword breaks a disguise (#277). **A guard has 2 hearts, hidden from both seats** (PT-7 part 2, R-V59, R-V60). The in-game help panel (PT-9) carries the same text. These restate the 2026-12-08 entry below; no number changed here | #248 to #284, #258 to #262, #264 | scroll; [`VERSUS_SPEC.md`](VERSUS_SPEC.md), R-V49 to R-V61 |
| Dive kick and throw (RC4) | The dive kick starts from the cell the flip's drawn body has reached; reach 4 standing, 5 running; it hits only the cell beyond the landing, and a landing on spikes stays fatal (R-V10, #288 to #290). In the air, any attack key becomes `KICK` when `KICK` is legal; the hint reads "During a flip, press F to dive kick"; a vertical hop has no dive kick (#253, #255). The throw releases the blade on frame 4 with 4 recovery frames, drawn at the strip index equal to the engine frame; victory follows the death (R-V-RC4-THROW, #289, #290) | #252 to #257, #288 to #290 | scroll; R-V10, R-V-RC4-THROW |
| Dive-kick art | The approved spec asks for 4 frames at 48 x 48 (a diagonal dive, not a roundhouse). **Delivered (correction 2026-12-13).** Four frames at 48 x 48, PixelLab animation `dive-kick-diag-4b`, PR #82 merged as 967f9d9 (#313), in the Gold build; source in [`ART_PROVENANCE.md`](ART_PROVENANCE.md); spec [`RC4_DK_ART_SPEC.md`](RC4_DK_ART_SPEC.md) | #290, #304, #313 | in the Gold build (tag `gold`) |
| AI rival: TR-3 | **TR-3 is the AI trained rival** (#302). Weights `rival_weights/tr3-run-1.json`, SHA-256 `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab`, 446,687 bytes, format `sm-ppo-mlp-1`, MLP 263-64-64-11, greedy. Its vocabulary is the TR-2 nine macro slots plus `THROW` and `KICK` (CQ-1, #291): 11 slots, with `RIG_TRAP` still masked, so the rival does not set traps. One training run, seed 0, 5,100 s cap, 2 workers: 1,722 updates, 27,552 episodes, 2,486,210 steps, 0 policy errors (#296; [`TR3-EVAL` report](orchestration/reports/TR3-EVAL.md)). **It did not pass its frozen evaluation.** `TR3-EVAL` ([report](orchestration/reports/TR3-EVAL.md), results in `evaluation/results/TR3-EVAL/`, from `gate/TR3-EVAL` f511ea5; 8,448 games, 0 aborted, 0 policy errors, 0 fallbacks) found 7 of the 9 numbered criteria C1 to C9 met (C9 is judged on a greedy and a sampled threshold, so `judge.json` lists ten booleans) and a verdict of REJECT: **C1 failed** (146 wins against a threshold of 148) and **C5 failed** (186 time-up draws against a cap of 71, 36 for TR-2). A fine-tune, TR-3-FT, gave no meaningful improvement (#299, #300). Saad chose TR-3 anyway as a **documented, student-directed exception** (#300): all nine thresholds are unchanged, nothing was relaxed after the fact, and **TR-3 is never described as having passed.** He finalized it after his own remote-browser smoke test (#302, #303). All 64 evaluation starts are training starts, so no claim about unseen starts is made | #290 to #303 | `release/G4-RC` (the default, `sm_playtest.py:31`); evaluation report [`TR3-EVAL.md`](orchestration/reports/TR3-EVAL.md) included unchanged in this release candidate (f511ea5); not claimed in the official repository |
| Default rival | **TR-3 is the default "AI Model (trained)" rival in the graded build** (#306): `sm_playtest.py:31` `DEFAULT = "tr3"`, installed by `play.py:611-612`, `server/__main__.py:164-166` and `web/__init__.py:8`. TR-2 (`ppo-scroll-run-3.json`, SHA-256 `254690a8...6ebab`, 8 macros) stays byte-identical and the immutable, selectable alternative policy (TR-2) (#300); the scripted baseline stays a selectable mode. See the fallback taxonomy below | #300, #306 | `release/G4-RC` |
| Online hosting | The online default is a public Cloudflare Tunnel (`python -m server`, needs `cloudflared`); `--lan` keeps LAN play (#304; `server/__main__.py:139-141` `--lan`, `:159-161` the `cloudflared` check, `:96-110` the tunnel). The server still holds the only `GameState` and sends each client its own seat's view | #304 | `release/G4-RC` (from `task/cloudflare-default` 70ed1e2 and `fix/CF-c1` 0d6ef45) |
| Hosted page | GitHub Pages builds `tools/web/build.py` from **`main`** on every push (`.github/workflows/pages.yml`), so the page shows whatever `main` holds. Since the release (2026-12-13, #333) the page is https://saadsatter.github.io/shadow_masque/ and served the original Gold build (manifest build `140aa513`); since 2026-12-14 it serves the successor candidate `gold-controls-panel` (build `1023d542`, update block above); before the release it showed the G2/G3 build. Browser latency is not measured | G4-AUDIT-2 section 5.8 | `main` |
| External playtest P02 | Saad's own record is [`orchestration/PLAYTEST-P02-2026-12-11.md`](orchestration/PLAYTEST-P02-2026-12-11.md) (2026-12-11, external participant P02, "TR-3 playtest build"). Facts from that record: the player died to spikes early, defeated a guard, could not beat TR-3 in the first attempts, adapted with sword throws and repositioning, and eventually defeated TR-3; Saad's record states "No reproducible software defects were identified" and "No new release-blocking defects identified during P02", and he wrote his Student decision: "I recommend retaining the current TR-3 behavior" (#307). His record also states that it is one external player's experience and "should not be generalized". **This document adds no interpretation of P02.** The playtest log [`playtest/LOG.md`](playtest/LOG.md) is Saad's and was not edited by this task; the P02 entry was added afterwards (G4-FINAL-FIX, #339, LOG version v1.1) | #301 to #303, #307 | `main` (record) |
| Production | Two native workers beyond the first set, `ml-agent` and `bug-fix` (decisions #187 to #192, ARCH-2), and a development CI that runs the suite on Python 3.11 and 3.12 | #187 to #192 | `.claude/agents/` on `main` (in the Gold tag) |

**Fallback taxonomy (G4-DOCS, 2026-12-12; one table, the same text in the GDD, Configuration, RL policy, game modes and README).** The word "fallback" names seven different things. Rows 1, 2 and 5 are choices someone makes; row 3 is the only runtime fallback; row 4 is a refusal, not a fallback.

| # | What it is | When and what happens | Label, limit and locator | G4 role |
|---|---|---|---|---|
| 1 | **Trained rival** (mode `ai`, "AI Model (trained)") | The rival a player gets. TR-3 (`rival_weights/tr3-run-1.json`, SHA-256 `7723bcee...7ab`, greedy) is the default (decision #306): `sm_playtest.py:31` `DEFAULT = "tr3"`, installed by `play.py:611-612`, `server/__main__.py:164-166` and `web/__init__.py:8`, and bundled by `tools/web/build.py:141,191`. TR-3 failed its frozen evaluation (REJECT: C1 146 wins against 148, C5 186 time-up draws against a cap of 71) and ships by Saad's documented exception (#300, #302), not as a pass | Loaded by SHA-256 only: `agents/modes.py` `make_controller`, `agents/rl/tr3.py:186` `load_net_tr3`, `sm_playtest.py:52-68` `_tr3_rival` | The graded rival. Not a fallback |
| 2 | **Scripted baseline** as a chosen rival mode (mode `baseline`, "Baseline (scripted)") | A player or operator picks it; it is never substituted by itself. Decision #217 names it the rollback rival | `agents/versus_baseline.py` `make_baseline`, `kind: scripted`, listed in `agents/modes.py` | Selectable mode and manual rollback. Not the demonstration |
| 3 | **Model-unavailable, inference-error or too-slow fallback** | The seat's controller raises, answers illegally or answers late. Evaluation runner: that decision is replaced by `WAIT` with `"source": "fallback"` after 5.0 s, counted per seat; a seat over `max_fallbacks` ends the run as "aborted", never dropped. Game seat (pygame, page): no input for that decision, logged `{"source": "fallback", "reason": ...}`. Online: a 0.04 s answer budget, a late answer is no input, counted in `slow`, kept in the server trace and never sent to a client. Inside the policy an exception returns `WAIT` and counts one `policy_error` | `pop/versus_runner.py:48` `FALLBACK_ACTION = "WAIT"`, `:50` `DEFAULT_TIMEOUT_S = 5.0`, `:70` `max_fallbacks`; `server/rival.py:18` `DEFAULT_BUDGET_S = 0.04`; `agents/modes.py:207-242` `_answer` and `fallback_log`; `agents/rl/policy.py:148-152` and `agents/rl/tr3.py:229-233` | **The G4 "deterministic fallback" demonstration** (command below) |
| 4 | **Weights unavailable or wrong** | A missing file or a wrong SHA-256 raises `WeightsError`: the game, the server (exit 2) and the web build refuse to start. There is no quiet switch to the baseline or to TR-2 | `agents/rl/policy.py:91` `load_net`; `server/__main__.py:119-124`; `tools/web/build.py` | Fail-closed, by design. Not a fallback |
| 5 | **The immutable, selectable alternative policy (TR-2)** (decision #300) | TR-2 (`agents/rl/weights/ppo-scroll-run-3.json`, SHA-256 `254690a8...6ebab`, 8 macros plus the masked `RIG_TRAP`) stays byte-identical and selectable. An operator chooses it (`SM_RIVAL=tr2`, read by `sm_playtest.py:40-49` `active_rival`) or rebuilds the page with `python tools/web/build.py --rival tr2` (`tools/web/build.py:191`); it is not switched on inside a running duel | `agents/rl/policy.py:41-42` `RIVAL_WEIGHTS`, `RIVAL_SHA256`; pinned by `tests/test_int_i_pin.py` | Rollback if TR-3 must be withdrawn. Not the demonstration |
| 6 | **Legacy midterm LLM runner** (`play.py --watch model-history --live`, `evaluate.py --live`) | A timed-out, failed or unparseable model call is replaced by `WAIT` with `"source": "fallback"`. The midterm text said "scripted-baseline action" and "5 s"; the code says `WAIT` and 20 s | `pop/runner.py:37` `DEFAULT_CALL_TIMEOUT_S = 20.0`, `:38` `FALLBACK_ACTION = "WAIT"`; provider client 15.0 s and 0 retries (`agents/providers.py:97,106`) | Not the final rival. No live-model trial exists in G4 |
| 7 | **Release-level rollback** (not game code) | The previous official snapshot (official `main` 939a445, the G2/G3 build) if the G4 push must be withdrawn (#217) | `docs/final/RELEASE_ALIGNMENT.md` | A repository state, not a runtime behaviour |

**Which row satisfies the G4 "deterministic fallback" demonstration:** row 3, the labelled `WAIT` fallback. Forced failure, no network, no key, no paid call, and no tight timing bound (an injected clock for the runner; wide margins elsewhere):

```sh
uv run --frozen --extra online --extra train --extra play pytest -q \
  tests/test_versus_runner.py::test_slow_decision_on_injected_clock_is_a_labelled_timeout_fallback \
  tests/test_t22_server.py::test_the_default_budget_is_forty_milliseconds_and_a_slow_ai_seat_is_a_logged_fallback \
  tests/test_t22_modes.py::test_a_policy_error_is_a_labelled_fallback_too \
  "tests/test_qa_T22_probes.py::test_server_ai_seat_gets_only_seat_b_and_a_slow_policy_is_a_logged_fallback_never_sent" \
  tests/test_tr3_default.py::test_pygame_ai_seat_recovers_from_a_tr3_inference_error \
  tests/test_qa_FB_COUNT_c1.py::test_f1_seat_rival_unique_failed_decisions_is_one \
  tests/test_qa_FB_COUNT_c1.py::test_f1_server_trace_failed_decisions_is_one_and_log_keeps_both
```

The first test forces a 6 s decision against the 5.0 s limit and checks every answer is `WAIT`, `"source": "fallback"`, reason `timeout`. The second forces an online seat that sleeps 0.5 s against a 0.01 s budget and checks the fallbacks are logged and never sent to the client. The third forces a policy error in the game seat. The fourth (`tests/test_qa_T22_probes.py`, the "slow policy" probe) blocks the policy and checks that the tick never waits for it. On this base that probe has no wall-clock bound (T28-fix4 item 3, comment at the test); the timing failure the G4-AUDIT-2 report saw (`worst advance() 0.153 s vs 0.15 s`) was on `main` e6e22d9, which has the older version. The game-seat policy-error test builds the default rival, so it exercises TR-3 (`sm_playtest.py:31`). `tests/test_tr3_default.py` adds forced-failure tests for the TR-3 rival at the pygame seat, the online server seat and the versus runner. One failed decision is one counted fallback in every front end: `trace["fallbacks"]` lists diagnostic entries (about 2 per failed TR-3 decision: `controller_failed_no_input` and `policy_error`), and `trace["failed_decisions"]` is the count of failed decisions (`web/fallback_count.py`, `server/match.py`, `play.py:414-415`). The TR-3 policy error path itself is `agents/rl/tr3.py:229-233`.

**Known limitations (G4).**

- **Time-ups and avoidance.** TR-3 draws by the 3,600-frame limit much more often than TR-2 (186 of 704 greedy games, mostly against a lurking opponent; C5). Saad's P02 triage classes avoidance as "Accept with monitoring" and the P02 record names excessive avoidance as a balance risk to monitor; it is not fixed.
- **Humans see more than the AI.** Human seats see the full 11 x 3 viewport, the AI sees 4 columns and 1 row, and humans also see the opponent's hearts. Results of a human against the AI carry this disclosure.
- **No H7.** No held-out (H7) result exists for TR-2 or TR-3, and none is authorised without Saad's explicit approval (#300). Every evaluation start is a training start.
- **No external LLM evaluation.** The rival's live local evaluation is TR3-EVAL: 8,448 games of actual TR-3 inference ([`evaluation/G4_EVALUATION_SUMMARY.md`](evaluation/G4_EVALUATION_SUMMARY.md)). No `--live` model call has been made since the midterm. The legacy LLM player (Claude Haiku 4.5) is not the rival, and its one recorded live run is from 2026-10-26. The rival makes no paid call, so cost is $0.
- **Browser latency is unmeasured.** Per-decision inference was measured natively (recorded p99 0.37 ms in the P02 Gate 2 report, recorded in G4-AUDIT-2 section 7, not re-run here; native and idle. The `TR3-EVAL` batch mean of 6.5 ms was measured under load, load average about 45, and is an upper bound); it was not measured in Pyodide. Online two-human play through the tunnel has not been exercised on two real machines.
- **Small external sample.** Three external players across G2 to G4 (P01, P02, P03), one session each. The P02 to P03 comparison involves different players (Saad's P03 record, section 7); no claim about fun or balance goes beyond Saad's records.
- *Dive-kick art: removed from this list (correction 2026-12-13). It was delivered by PR #82 (#313).*

---

## Changes since the last gate (G1 → G2/G3, as of 2026-11-26)

**Update 2026-11-28: PR #12 (and PRs #13 to #18) are merged into `main`; labels below that say "reviewed, not yet on `main`" are superseded.**

Dated 2026-11-26 (task T10b). It covers Saad's decisions #31 to #118 and **supersedes the 2026-11-24 entry below wherever they differ**. The 2026-11-24 entry is kept as history; the statements in it that are now false are listed first. Sources: [`orchestration/DECISIONS-2026-11-23.md`](orchestration/DECISIONS-2026-11-23.md) (#1 to #25), [`orchestration/DECISIONS-2026-11-24.md`](orchestration/DECISIONS-2026-11-24.md) (#26 to #102; the file also holds 2026-11-25 and 2026-11-26 entries) and [`orchestration/DECISIONS-2026-11-26.md`](orchestration/DECISIONS-2026-11-26.md) (#103 to #118). Where the work lives: `main` (PR #11, a93d36a) holds the engine, runner, macros, PPO rival and weights, scenario suite, online server, web build and telemetry. The three-mode menu (T22), kneel-takes-uniform (T24) and online polish (T25) are on `orch/reviewed` dfe2d90 (PR #12, open), which is not on `main` until Saad merges it. Task and branch state: [`orchestration/STATUS.md`](orchestration/STATUS.md) and [`TRACKER.md`](TRACKER.md).

**Superseded 2026-12-12: the default is TR-3 (#306); TR-2 is the selectable alternative policy; the fallback is `WAIT`. The 2026-12-05 text is kept as history.** **Update 2026-12-05 (DOCS-TR2, decisions #213 to #217, #225): the current AI Model (trained) rival is TR-2** (`agents/rl/weights/ppo-scroll-run-3.json`, scroll-run-3, SHA-256 `254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab`, greedy, `RIG_TRAP` masked, so it still does not set traps), with the scripted baseline as the fallback rival (#217). The ppo-run-1 rows below ("AI rival, trained", "AI rival, evaluated", the weights hash and the T09 result) are history for the one-room builds; ppo-run-1 is not valid on the scrolling line. No H7 held-out result exists for TR-2 and no human has played it, so this entry makes no strength claim. No rule or balance text changed.

**Update 2026-12-08 (DOCS-PT9, decisions #248 to #284): duel mechanics after PT-4 to PT-7.** Text sync only; the rules below are the engine's (`pop/versus.py`, `pop/guards.py`), approved by Saad, and each has a row in [`docs/RULE_SOURCE_MAP.md`](../RULE_SOURCE_MAP.md) (R-V49 to R-V61) and a section in [`VERSUS_SPEC.md`](VERSUS_SPEC.md) ("Duel rules added by PT-5, PT-6 and PT-7"). In a duel: (1) a thrown sword flies on into a linked room (PT-4); (2) a move that would cross a gate that bars on any frame stops at the last open cell before it, with no damage (PT-5); (3) a **grounded rival on a spike cell dies by any route, including a careful step**, whether or not the spikes are sprung (PT-6); airborne passage survives; (4) **guards are immune to spikes and spring them**, so a figure standing on spikes is a real guard, an intentional and observable disguise clue; (5) a knocked-down rival or guard is protected: no sword damage, no push, no re-knockdown, and a downed rival cannot disarm its attacker by a queued stance change (9 contact frames of the 10-frame knockdown) (PT-7 p1); (6) a kick or sweep that knocks down a rival with a drawn sword drops it with a 25% roll (one in four), and the guaranteed dive-kick disarm is gone; (7) picking up a dropped sword breaks a disguise; (8) **a guard has 2 hearts, hidden from both seats**: a standing hit costs one, turns the guard to the attacker, pushes it one cell back and leaves it invulnerable for 12 frames; the last heart downs it for good; a pushed guard walks back to its post (PT-7 p2). Single-player is unchanged. These replace "one clean hit downs a guard" below and in OQ-5 (the 2026-11-17 decision stands as history). The in-game help panel (`web/keys.js`) carries the same text. No number, balance or design value changed in this sync.

**2026-11-24 statements now superseded:**

| 2026-11-24 statement | Now |
|---|---|
| "Online human vs human is **deferred**"; "still needs a server later" | Superseded by #35 to #38. Online human vs human is **in G2/G3 scope** and built (T13, T18, T25). The G2/G3 server runs on Saad's laptop on the same Wi-Fi (#36) |
| "**No trained weights exist**" | Weights exist: `agents/rl/weights/ppo-run-1.json`, SHA-256 `80e4a110...ba4c` (T07-run1, #51) |
| "Scenario suite on `orch/wip-T08` (unreviewed)"; "T07 review pending" | T07, T08 and T09 are closed at Gate 3. The suite is on `main` |
| "G2/G3 is shown locally (two-panel bench for human vs human)" | The build has a pygame menu, a hosted page and an online server, each offering the same three modes (#87) |
| "Nothing in this project has been playtested" | There is still no **external** playtest: the log is empty and the kit is an unapproved draft. Saad has played builds himself (#93 to #98, #101, #102) and those sessions changed rules; they are not a playtest of the concept |
| Loose floor "on `orch/preview`"; "Gate plate not built" | The loose-floor rig is built and closed (T06b). The gate-plate rig is still not built |

| Area | Change | Source | Where it lives |
|---|---|---|---|
| Online play | Human vs human online is back (reverses #1). One authoritative server holds the only `GameState` and sends each client its own seat's view only. Disconnect: the duel pauses 15 s, then the dropped seat forfeits (OQ-13 closed); a silent drop is noticed in about 6 s (ping every 3 s, 3 s timeout); the rematch starts only when both players press the Rematch button, drawn in the game's own style. Rooms: one player creates a room and gets a 4-letter code and the other types it; a code-less default room still works; 10 failed joins per connection per minute, at most 50 rooms, a room expires 10 min after creation with no second player or 15 s after both seats are gone (kept as built, #62). One room's error never stops the other rooms (#63). Online AI-seat fallbacks are logged and never abort a duel (#49); the live AI answer budget is 0.04 s (#45) | #35 to #38, #41, #45, #46, #48, #49, #52, #56, #57, #62, #63 | `main` (T13, T18); [`ONLINE_PLAY.md`](ONLINE_PLAY.md). Not yet verified on two real machines |
| Online AI and Baseline | Choosing AI Model or Baseline online starts a private match at once: no Create or Join step, no room code. The loading screen is centred, and also covers the game while reconnecting. Handshake noise from unused browser connections is logged quietly | #95, #96, #97, #102 | `orch/reviewed` (T25) |
| Hosting | The server is Saad's laptop on a LAN (OQ-10 closed for G2/G3), reached at `http://<laptop-ip>:<port>`. A static hosted page (Pyodide 0.27.7, Phaser 3.88.2) also exists for human vs AI. Because the engine runs in that page, devtools can read hidden state there. That is accepted for human vs AI and is **not** accepted for online human vs human, which uses the server. The GitHub Pages deploy returned 404 on 2026-11-26 and no live page URL is recorded | #12, #13, #25, #36 | `main` (T14, T13); [`WEB_BUILD.md`](WEB_BUILD.md) |
| Modes | Three modes in pygame, the hosted page and the online server, from one list: **AI Model (trained)**, **Baseline (scripted)** and **Human vs Human**. Honest names on the menu, HUD and end screen. A bare `python play.py` opens the menu; the old single-prince level stays behind a flag | #87, #88, #89, #91, #92 | `orch/reviewed` (T22); [`GAME_MODES.md`](GAME_MODES.md) |
| AI rival, trained (history: ppo-run-1; current rival is TR-2, see the 2026-12-05 update above) | The PPO policy was trained once: 4,800 s cap, 2 workers, seed 0, 1,568 updates, 1,487,955 steps, 0 policy errors. Training stops on the first policy error and withholds failed weights (#47, #50). The shipped file is loaded only after a SHA-256 check. The AI rival never rigs traps (`RIG_TRAP` is masked for it) | #3, #42, #43, #44, #47, #50, #51 | `main` (T07, T07-run1, T16, T17); [`RL_POLICY.md`](RL_POLICY.md) |
| AI rival, evaluated (history: ppo-run-1, one-room line) | Scenario suite D1, B2, I3, F5 (tuning, with mirrored seat-B starts) and H6 (held-out, 8 starts, 16 duels, frozen by SHA-256 before any run). B2 succeeds only if the rival is still disguised and the guard's suspicion stayed below 50 of 100 (#58, #76). D1 succeeds only if the other rival is never in the agent's room (#59). Pre-registered bar: at least 14 of 16 wins and no aborted duel (#77). **The one held-out run: 13 W, 2 D, 1 L, bar not met, "NOT SUPPORTED".** That means the improvement over the scripted baseline was not shown at the bar, not that the rival is worse. The rival's own inference errors were not recorded in those rows (#84). The weights are kept without retraining | #58 to #66, #74 to #80, #84 | `main` (T08, T09); [`evaluation/RESULTS-T09.md`](evaluation/RESULTS-T09.md) |
| Macros | `CLIMB` goes up and also down safely (hang and drop, or a survivable drop); no new macro name. A jump away from the facing turns at once; runs and steps still turn first. The macro cadence (a new macro at most every 4 decisions) is still waiting on Saad | #31, #71; STATUS "Waiting on Saad" | `main` (T05-fix1) |
| Controls and jumps | Every directional jump is a flip in that direction (look and effect only; distances unchanged). A direction and a jump pressed within 2 ticks (about 170 ms) become one directional jump. Online and against an AI, a player's own seat accepts both WASD and the arrow keys; local two-player on one keyboard keeps A = WASD, B = arrows. This settles OQ-7 in effect. The crouch strip is drawn for kneeling actions; no dedicated kneel sprite is planned | #53, #54, #55, #73, #89 | `main` (T19) |
| Disguise and guards | Kneeling (`DOWN`) over a downed uniformed guard takes the uniform (amends R-V17), except at a ledge edge where `DOWN` still starts a hang and `TAKE` takes the uniform (#101). After a sword pickup, sheathe (G or `/`) or press T before taking the uniform | #94, #98, #101 | `orch/reviewed` (T24) |
| Known bug | A direction held in the air and then released can still move a rival a little after landing (reported by Saad). The fix (T23, through T23-fix2) closed at Gate 3 on 2026-11-26 (`orch/reviewed` 41550f9) and reaches `main` with PR #12 | #93, #105, #113, #114, #118 | `orch/reviewed`, not yet on `main` |
| Playtest telemetry | An optional host-side event log (`python -m server --playtest`, and the local `--versus` flag), off by default. Only room code, seat and ticks identify a player. A native `telemetry-analyst` worker counts the logs and reports facts, and Saad interprets them. It is not a formal course production agent; it would count only if Saad later writes an origin note | #67, #68, #69, #81 to #83, #85, #86 | `main` (T20, T21); [`playtest/TELEMETRY.md`](playtest/TELEMETRY.md) |
| Dependencies | Optional extras: `train` (numpy) and `online` (websockets). The base install needs neither, and numpy is not in `dev`. CI on `main` was red on 2026-11-26 because `ci.yml` did not install the `online` extra; T29 is the fix (closed at Gate 3, 2f3e493 on `orch/reviewed`; it reaches `main` with PR #12) | #34, #37, #40, #117 | `pyproject.toml`, `.github/workflows/ci.yml` |
| Side-scroller question | Saad asked whether one left/right tap moves a rival too far, and whether the six rooms could become a side-scroller. Two studies (T26 tap size, T27 feasibility) were run. For T27, option (b), a scrolling window on its own line, was chosen (#108); for T26, only the tap-size option is still open (#112: land T23-fix1 first). No rule changes until then. A scrolling window will be explored on its own line (`experiment/scroll`), isolated from the graded build. **The six-room arena (OQ-4) stays in force for G2/G3.** The scrolling line's own choices (decisions #109 to #112 of the other orchestrator session): scroll both axes over the 3 x 2 loop, a view of 10 columns x 3 rows centred on the seat's rival, no PPO retraining without Saad's approval, and T23-fix1 lands first; it is task T28, queued until after G2/G3 | #106, #107, #108, #109 to #112, #118 | Reports `T26-tech-lead.md` and `T27-tech-lead.md` on `task/T26` and `task/T27` |
| Freeze | G2/G3 gameplay is frozen after T23-fix1. T26, T27 and the scrolling line wait until after Sat 2026-11-28 | #118 | [`SCOPE_LOCK.md`](SCOPE_LOCK.md) (approved 2026-11-27, #127; this row's earlier label "draft, not approved" is superseded) |
| Process | Pushes, issues and PRs need no per-push approval; orchestration records go to `main`; other changes reach `main` only through a PR Saad merges (#27 to #29). The official repository is filled by copying files and keeping its template (#104). The routed handoff with a Student decision is the T18 chain, and Saad writes the decision (#116). PR #6 is not merged as it was; this task refreshes it (#117, amends #103) | #26 to #30, #103, #104, #116, #117 | `main`; [`TRACKER.md`](TRACKER.md) |

**Unchanged and still in force:** the duel limit of 5 minutes = 3,600 frames (#5); hop while disguised +48 suspicion (#18); R-V25 masking (#17); `TAKE` always legal (#15); lingering over 2 s (#19); traps one-shot, 4 per rival, the owner can be hurt, loose floor first (#2, #22); macro vocabulary and runner policy (#23, #24); paid model calls under $1 total, smoke only (#8); web pins (#25).

**Waiting on Saad:** the macro cadence (4 decisions), nearest-figure targeting and reward defaults; whether a sprung trap costs 1 heart in all cases; the 4 to 8 suspicion surcharge on discarded run frames (T19); which T26 tap-size option to take; the telemetry consent wording; approval of the playtest protocol; his Student decision.

**Not evidence yet:** no external player has played, so no claim about balance or fun rests on evidence. The playtest log is empty by design ([`playtest/LOG.md`](playtest/LOG.md)).

### Changes since the last gate (as of 2026-11-24, kept as history; superseded in part by the entry above)

Dated record of what changed after the G1 text below was written. The G1 text is kept; where a statement is superseded it carries an inline marker. Sources: Saad's decisions in [`orchestration/DECISIONS-2026-11-23.md`](orchestration/DECISIONS-2026-11-23.md) (#1 to #25) and [`orchestration/DECISIONS-2026-11-24.md`](orchestration/DECISIONS-2026-11-24.md) (#26 to #30). Branch names say where the work lives: `main` holds the merged G1 engine (PRs #1 to #4); anything marked `orch/preview`, `orch/reviewed` or WIP is **not on `main`**. Branch state: [`orchestration/STATUS.md`](orchestration/STATUS.md).

| Area | Change | Source | Where it lives |
|---|---|---|---|
| Play context | Online human vs human is **deferred**; G2/G3 is shown locally (two-panel bench for human vs human, one panel for human vs AI) | #1 | Planned |
| Platform | A **hosted static build**: the Python engine runs in the browser through Pyodide and a Phaser client draws only the human seat; live by G2/G3 (Sat 28 Nov). Online human vs human (two machines) still needs a server later. This supersedes #1 for hosting only. **Because the engine runs in the browser, the whole game state lives there and a human can read hidden state through the browser devtools.** That is acceptable for human vs AI and local play, but not for online human vs human, which needs the server (`PLAN-2026-11-23-v3-delta.md`, "Known limitation") | #12, #13 | `orch/preview` (T14, T14-fix1; fix1 review pending). No live page URL is recorded yet |
| Web pins | Pyodide 0.27.7 and Phaser 3.88.2 from a CDN; deploy job gets `pages: write` and `id-token: write`; rematch keeps the seed; the end screen states how the duel ended | #25 | `orch/preview` |
| AI rival | The AI seat is a **small PPO policy we train**, acting on macro-actions from its own seat's observation, compared against a scripted pathfinding baseline. The LLM (Claude Haiku 4.5) is no longer the rival; an LLM may be used only on a slow timescale, out of G2/G3 scope | #3 | encoder, policy and trainer on `orch/preview` (T07, review pending). **No trained weights exist** |
| AI cadence | The G1 "one macro about every 4 s" is replaced: the runner asks at 6-frame decisions (0.5 s) and the policy picks a new macro at most every 4 decisions (2 s). The 4-decision value is still waiting on Saad | #24; `STATUS.md` "Waiting on Saad" | `orch/preview` |
| Macro vocabulary | BLEND, DISGUISE, WAIT, FOLLOW, STRIKE, FLEE, CLIMB, SEARCH, plus RIG_TRAP once traps exist. CQ-1 closed. Whether CLIMB also goes down is still waiting on Saad | #23 | `orch/preview` (T05); CLIMB-down is WIP (`orch/wip-T05-fix1`) |
| Runner policy | One controller object in both seats is refused; evaluation runs pass a secret `seed_key`; a run over its fallback limit is "aborted", reported and never dropped; cadence 6 frames, timeout 5 s | #24 | `orch/preview`; the shared-controller refusal is WIP (`orch/wip-T04-fix3`) |
| Duel limit | Arena duel limit is **5 minutes = 3,600 frames** at 12 fps. OQ-3 closed. A time-up is a draw | #5 | `orch/reviewed` |
| Disguise rules | A hop (`UP`) while disguised raises suspicion by +6 on each of the 8 hop frames (+48 per hop; three hops in a guard's sight break the disguise) (R-V24) | #4, #18 | `orch/reviewed` |
| Disguise rules | A disguised rival's moves that no guard makes are observed as a guard standing still (R-V25) | #17 | `orch/reviewed` |
| Disguise rules | `TAKE` is legal over any downed guard; with no uniform left it fails with no state change (R-V26), so an AI seat learns only what a human learns | #15 | `orch/reviewed` |
| Disguise rules | Lingering within 1 cell of a guard for over 2 s raises suspicion even while the rival re-sends `WAIT` | #19 | `orch/reviewed` (T01-fix1) |
| Traps | Rival-rigged traps are a G2 target. Spec: one-shot (no re-arm, closes OQ-6); rig the cell ahead; 12-frame kneel; 4 per rival, shared across types; disguised rigging allowed with +3 suspicion per frame in a guard's sight; the owner can be hurt; a double rig is allowed; loose floor first, gate plate only if there is time; gate slam costs 1 heart; a cancelled rig spends the trap; one `RIG_TRAP` macro | #2, #22 | Loose floor on `orch/preview` (T06b, review pending), with `docs/final/TRAPS_SPEC.md` on that branch. Gate plate not built. "A sprung trap costs 1 heart in all" is still waiting on Saad |
| Evaluation scenarios | D1, B2, I3, F5 (tuning) and H6 (held-out), with Saad's success definitions, frozen before any comparative run. B2's "low suspicion" number and D1's "on screen" are still waiting on Saad | #9 | Scenario suite on `orch/wip-T08` (unreviewed) |
| Spending | Paid model calls are capped under $1 total, smoke test only; the G1 $5 pre-G2 cap is replaced. The PPO rival needs no paid call | #8 | No paid run has been made |
| Production | Work runs through a native orchestrator and named Sonnet workers with file-based handoffs ([`orchestration/README.md`](orchestration/README.md)). Merging stays Saad's | #16, #27 to #29 | `main` |
| Process | The tracker lives in this repository for now; the official-repository move (midterm method) is due Sat 28 Nov, 11:59 p.m. | #6, #10 | Move not started |

Not changed: the pillars, the three hearts, the six-room arena, the art direction, the Nidhogg-style swordplay and the 2026-11-17 disguise and guard rules ([`VERSUS_SPEC.md`](VERSUS_SPEC.md)). **Nothing in this project has been playtested.** No claim about balance or fun rests on evidence yet.

---

Every statement below carries one of three labels, as reader Section 5.2 asks:

- **[Implemented]**: exists in this repository and is covered by tests. From 2026-11-26 the label also covers final-project work; a note says whether it is on `main` or only on `orch/reviewed` (PR #12).
- **[Planned]**: designed for the final project, not yet built.
- **[Open]**: undecided. Each one has an ID (`OQ-n`) and is listed in [Open questions](#open-questions).

Nothing here is **[Verified]** by a player yet. No external playtest of this concept has been run.

### Decisions confirmed by Saad (2026-11-15)

Saad's decisions, 2026-11-15:

| Decision | Confirmed value | Still open |
|---|---|---|
| Working title | *Shadow Masque* | — |
| Trap types | Loose floor and gate plate (Section 5.2) *[Refined 2026-11-23, decisions #2, #22: loose floor first, gate plate if there is time]* | — |
| Trap limit | Each rival can set 4 traps | OQ-6: re-arm time *[Closed 2026-11-23, decision #22: one-shot]* |
| Health rule | Each rival has 3 hearts. Each stab, trap or damaging fall costs 1 heart. 0 hearts is death | — |
| AI decision cadence | One macro-action about every 4 s per AI seat *[Superseded 2026-11-23, decisions #3 and #24: see Changes. The AI is a PPO policy deciding at 6-frame runner decisions]* | OQ-9 / CQ-3: whether it plays well, checked at the first playtest |
| Play context (2026-11-16) | **Online**, each rival on their own screen. Replaces local split screen, because on a shared screen each player can see the other's half *[Superseded 2026-11-23, decisions #1, #12: online human vs human is deferred; G2/G3 is local plus a hosted Pyodide + Phaser build. See Changes]* | OQ-10 hosting, OQ-11 browser client, OQ-12 latency |
| Art (2026-11-16, OQ-8) | Our own **medieval stone dungeon** art, made with PixelLab plus hand-drawn frames; 32 px rivals and guards; pillars in the background; frameless iron portcullis gates. Committed in `assets/generated/` ([`ART_PROVENANCE.md`](ART_PROVENANCE.md)). Saad's reading of PixelLab's terms (30 Oct 2026): outputs may be published in the public repository | Second rival is the first recoloured crimson (same frames, same size) |
| Swordplay (2026-11-17) | *Nidhogg*-style: high/mid/low stances, block by matching height, disarm; lunge, sword throw, dive kick and sweep all in the first playable. **3 hearts kept**: a clean hit costs 1 heart. Rules and proposed numbers: [`VERSUS_SPEC.md`](VERSUS_SPEC.md) | Numbers approved 2026-11-17 |
| Two-seat timing (2026-11-17, CQ-1) | Real-time ticks: one shared game advanced 12 frames per second; both rivals' moves overlap | Observation fields and key map approved 2026-11-17 ([`VERSUS_SPEC.md`](VERSUS_SPEC.md)) |
| Disguise and guards (2026-11-17, OQ-2, OQ-5) | One clean hit or a trap downs a guard for good; DOWN beside it takes the uniform; running, jumping, climbing, a drawn sword or striking near a guard raise its suspicion, walking lowers it; full suspicion breaks the disguise; each meter is shown only to the suspected rival. The suspicion meter stays in scope | Rates approved 2026-11-17 ([`VERSUS_SPEC.md`](VERSUS_SPEC.md)) |
| Arena size (2026-11-16, OQ-4) | **Six rooms** in a 3 x 2 loop, our own layouts ([`pop/arena.py`](../../pop/arena.py)); see Section 5.2 | Guard routes and two-seat starts wait for the two-seat engine (CQ-1) |

*Tech Lead note, 2026-12-08, per decisions #278/#282 (not part of the OQ-5 or OQ-2 decision rows above; Saad's row stands unchanged), see [`VERSUS_SPEC.md`](VERSUS_SPEC.md): a guard now has 2 hearts; a trap or the second standing hit downs it (PT-7 p2, #254, #264.3; was one clean hit).*

---

## 1. The X

> Two rivals sneak through a guarded palace, hide in stolen guard uniforms, rig traps for each other, and race to strike the other down first.

- **Action:** sneak, disguise, trap, duel.
- **Experience:** paranoia ("which guard is my rival?"), then the thrill of the reveal.

## 2. Player, platform and genre

| Item | Decision | Label |
|---|---|---|
| Players | Two rivals. Each seat is a human or an AI agent *[the AI is a PPO policy since decision #3]*. | Implemented (T07, T22, T13) |
| Context | Two players online, each on their own computer and screen *[Deferred 2026-11-23 (#1), restored 2026-11-24 (#35 to #38): online human vs human on a LAN, plus local play and the hosted page. See Changes]* | Implemented (T13, T18, T25); not yet run on two real machines |
| Platform | An authoritative Python game server (`server/`) runs the `pop/` engine; each player opens a browser page (Phaser) and the server sends that seat's view only (#35 to #38). A hosted static page (Pyodide + Phaser, engine in the browser) serves human vs AI (#12, #13). The desktop Pygame frontend stays for development, replays and the three-mode menu | Implemented (Pygame, server, browser client, hosted page; modes menu on `orch/reviewed`) |
| Genre | 2D cinematic platformer with versus stealth and duelling | Implemented (greybox) |
| Session | One duel, 5 minutes = 3,600 frames (OQ-3 closed, decision #5) *[G1 text: "about 5 minutes (OQ-3)"; superseded by decision #5]* | Implemented (`pop/versus_runner.py`) |

### Player motivation (Motivation Atlas groups)

The source is the course's Motivation Atlas, section "The eleven motivators" (`columbia-university-ai-games/motivation-atlas`, `content/player-motivations.md`). Each group is a hypothesis paired with behaviour a playtest could observe.

| Atlas group | Why it fits, from the atlas | Observable behaviour if it works |
|---|---|---|
| **Competition over other people** (primary) | Player-killing and duels (Bartle's *Killer*); rivalry among friends; schadenfreude (Schell 2019, pp. 136, 157) | Gloating after a kill or a sprung trap; a rematch asked for within 30 s |
| **Challenge and mastery** | Opponent play (Hunicke et al. 2004, p. 3); uncertain goals through hidden information (Malone 1980, pp. 66–67); inventing new strategies (Lazzaro 2004b) | After a loss, the player tries a different approach instead of repeating the last one |
| **Sensation, thrill, and destruction** | "Fear minus death equals fun" (Schell 2019, p. 137); threats on an unpredictable schedule | A spoken reaction at a reveal, at least one "that was *you*?!" per round |

## 3. Pillars

1. **Rival versus rival.** A two-player duel: every system points at the other player. A strike on the wrong guard exposes you.
2. **Hide in plain sight.** The disguise is the core verb.
3. **Turn the palace against them.** Rig floors and gates. Traps and guards follow the same fixed rules for both rivals.

Use the pillars to decide between design options: a feature that serves none of them goes to the backlog.

## 4. Core loop (MDA view)

| Step | What happens | Mechanics involved |
|---|---|---|
| **Act** | Move, climb, take a fallen guard's uniform, rig a trap, draw your sword | Movement [Implemented]; take a uniform / disguise [Implemented on `main` (`pop/versus.py`, R-V17 to R-V21, the T01 fixes R-V24 to R-V26); kneeling over a downed guard (#94) is on `orch/reviewed`]; sword [Implemented on `main` (R-V01 to R-V12)]; rig a trap [Implemented on `main`: loose floor, human seats only; gate plate not built] |
| **Respond** | Scripted guards attack anyone undisguised, running or armed. A rigged floor drops whoever steps on it. The rival moves. | Guard rule [Implemented on `main` (`pop/guards.py`); the lingering rule R-V19 and its constant `LINGER_AFTER` are in `pop/versus.py`, with the WAIT-lingering fix], traps [Implemented: loose floor; gate plate not built], loose floors and gates [Implemented as level hazards] |
| **Interpret** | Read the suspicion icon. Which guard broke its patrol? Is that tile rigged? | HUD [Implemented on `main`: hearts in `render/draw.py`, suspicion eye/bar and DISGUISED marker in `play.py`, and the browser HUD] |
| **Next action** | Shadow a suspect, strike to unmask, lure them onto your trap, or slip away | — |

- **Dynamics we expect** (hypotheses): bluffing between rivals; mimicry of the guard patrol; baiting the rival onto a trap; risky unmasking strikes.
- **Aesthetics:** Competition, Challenge, Sensation (Section 2).

## 5. World and mechanics

### 5.1 Inherited from the midterm [Implemented]

The headless, deterministic engine in `pop/` is the base: fixed-step kinematics, gravity, collision, landing damage, gates, pressure plates, loose floors, spikes and potions. Its rules and their evidence are in [`docs/RULE_SOURCE_MAP.md`](../RULE_SOURCE_MAP.md); tests are in `tests/`. Human and agent play call the same `engine.step`.

### 5.2 New for the final project

*Status by row (checked 2026-11-26): **[Implemented on `main`]** arena, second player, sword, disguise, guards, suspicion, loose-floor traps, the online server with disconnect handling, and the seat controllers (`pop/versus.py`, `pop/guards.py`, `pop/arena.py`, `server/`). **[Implemented on `orch/reviewed` only, PR #12]** the three-mode menu and the one-click private AI match. **[Planned]** the gate-plate trap. Nothing is verified by a player.*

| Mechanic | Rule (initial) | Open questions |
|---|---|---|
| **Arena** | Six rooms of our own layouts (no original level data), `pop/arena.py`: West Cells, Gatehouse, East Tower above Barracks, Undercroft, Pit Hall, linked in a loop with a shaft from the Gatehouse to the Undercroft. Rivals start in the West Cells and East Tower (mirror images). Each middle room has an open gate between two drop plates (the gate-plate trap spots); Barracks and Pit Hall each hold a guard post. Every row of every room is reachable from both starts in the real engine (`tools/check_arena.py`) | Decided 2026-11-16 (OQ-4) |
| **Second player** | Two prince-type characters in one `GameState`, stepped in the same frame | — |
| **Sword** | `STRIKE` and `BLOCK`, close range. Each rival has 3 hearts. Each stab, trap or damaging fall costs 1 heart; 0 hearts is death. | — |
| **Disguise** | Interact (DOWN) with a downed guard to take the uniform. While disguised, guards ignore you until their suspicion of you is full. Running, jumping or climbing near a guard raises its suspicion; walking lowers it. Drawing the sword, striking or full suspicion breaks the disguise (decided 2026-11-17) | Rates and the full break list: [`VERSUS_SPEC.md`](VERSUS_SPEC.md) R-V17–R-V21 (approved 2026-11-17) |
| **Guards** | Scripted, not AI. Fixed patrol routes. Attack any undisguised rival in view, or a disguised one who breaks the disguise rules. Hostile to both rivals equally. Two hidden hearts: a hit pushes and turns the guard, 12 invulnerable frames, the last heart downs it (R-V16, R-V59 to R-V61). Immune to spikes, and springs them (R-V52, R-V53) | OQ-5 how guards are downed |
| **Suspicion** | Per-rival meter shown on that rival's HUD; rises when acting oddly near a guard | Cut candidate (yes/no rule) |
| **Traps** *[Refined 2026-11-23, decision #22: see Changes]* | Two types planned; **only the loose floor is built**. **Loose floor** (rig a floor tile so it drops whoever steps on it next); **gate plate** (rig a plate to slam a gate) is not built. Traps hurt everyone, including the rival who set them; a sprung trap costs 1 heart. Each rival can set 4 traps. A rigged tile looks normal to everyone else. | OQ-6 closed by decision #22 (one-shot) |
| **Online play** *[Deferred 2026-11-23 (#1); restored 2026-11-24 (#35 to #38), built in T13, T18, T25]* | One server holds the only `GameState` and steps it. Each browser sends its player's inputs and receives only its own seat's observation. An AI seat runs on the server and gets the same per-seat observation. | OQ-10 (closed for G2/G3, #36), OQ-11 (closed, #12), OQ-12 (open) |
| **Disconnect** | The duel pauses for both players for 15 s; a reconnect resumes it, otherwise the disconnected seat loses (#38, #48) | OQ-13 closed |
| **Modes** | AI Model (trained PPO; TR-3 is the default since #306, TR-2 selectable; TR-2 was the mode since INT-I, history), Baseline (scripted) and Human vs Human, offered by pygame, the hosted page and the online server (#87 to #92); AI vs AI stays a test and watch tool | — |

### 5.3 Win, loss and edge cases

*Status by row (checked 2026-11-26): **[Implemented on `main`]** hearts reaching 0, same-frame death draw, time-out draw at 3,600 frames, trap death, the AI-seat timeout and labelled fallback (versus runner), and disconnect forfeit (online server).*

| Situation | Outcome |
|---|---|
| A rival's health reaches 0 from a strike, guard, trap or fall | The other rival wins |
| Both rivals die in the same frame | Draw |
| Time limit reached (5 minutes, OQ-3 closed by decision #5) | Draw |
| A rival dies on their own trap | The other rival wins |
| An invalid action | Refused, counted, changes no state (as in the midterm runner) |
| An AI seat times out | Labelled `WAIT` fallback, counted per seat; a run over its fallback limit is "aborted" (decision #24; [Configuration Document](CONFIGURATION.md) A5) |
| A human rival disconnects | The duel pauses for 15 s. If the rival does not return, the other rival wins and the end screen says why (OQ-13 closed, #38). A silent drop is noticed in about 6 s (#48) |

No score beyond win, draw or loss is planned.

## 6. Controls and feedback [Implemented]

*[Status 2026-11-26: the online server and one-browser-per-rival design in the text below is built (T13). The hosted static page (Pyodide) is separate: it has no server, so devtools can read hidden state there, which is accepted for human vs AI only (#12). Key map: see the first bullet.]*

- **Controls:** each player uses their own keyboard. Online and against an AI, either WASD (with F, G, T and left Shift) or the arrow keys (with `.`, `/`, `'` and right Shift) drives the player's own seat (#55, #89). Local two-player on one keyboard keeps A = WASD, B = arrows. Inputs map to the same actions an AI seat sends, as in the midterm; the server validates them. A direction and a jump pressed within 2 ticks become one directional jump (#54).
- **Own screen:** each browser shows only its own rival's current room (**on `experiment/scroll`: its own scrolling window, T28; `main` keeps the room**) and HUD. There is no shared screen to look at, so a disguise cannot be seen through by watching the other player's view.
- **HUD:** three hearts, the suspicion icon, a disguised/undisguised marker.
- **Opponent health HUD (student-requested, playtest-driven, Saad 2026-12-05, #226, #227):** three blue-grey hearts fixed to the bottom right of the screen, distinct from the player's red hearts at the bottom left, on desktop, the hosted page and online, for both seats in AI, baseline and human-versus-human modes. They update on the frame the opponent is damaged, show wherever the opponent is, whether disguised or out of sight, and reset on restart and rematch. The only fact shown is the opponent's hearts: the page receives `hud.opponent_hp` and `hud.opponent_max_hp`, never in `seat_view`, never given to the AI encoder (TR-2's observation, action space and combat are unchanged). A seat therefore learns the other rival's health even for damage it did not see (R-V47).
- **Reveal:** a short flash and sound-free animation when a disguise breaks. No sound: excluded, as in the midterm.

## 7. Information boundaries

*[Status 2026-11-26: the text below is built for **online play** (T13): the server holds the only `GameState`. The hosted static page is different (decisions #1, #12): its engine runs in the browser through Pyodide, so the browser holds the `GameState` and devtools can read hidden state. That is accepted for human vs AI and not for human vs human, which uses the server (`PLAN-2026-11-23-v3-delta.md`, "Known limitation").]*

- **World state (engine only):** both rivals' true positions and uniforms, every guard's patrol and suspicion, which tiles are rigged and by whom, all rooms, and the RNG seed.
- **What the server sends a client:** that seat's observation only. The browser never holds the `GameState`, the other seat's observation or the arena layout, so reading the page's network traffic reveals nothing a player could not see on screen.
- **What a player or AI seat sees:** its own room only (**on `experiment/scroll`, T28: a 10 x 3 window centred on its own rival, and figures only within 4 columns and 1 row, #154 to #161; `main` keeps the one-room rule**); figures in view, with a disguised rival drawn as a guard; a rigged tile drawn as normal unless you rigged it; its own health and suspicion; its legal actions. **Human screen (PT-1R, #240 to #242, drawing only, `experiment/scroll` line):** a human sees the whole camera viewport, 11 x 3 cells, 5 columns either side of their rival (clamped at the palace walls), and every figure on screen is drawn, with a rival's jump drawn along its whole arc until it leaves the screen. The AI seat still observes the 10 x 3 window and figures within 4 columns and 1 row, so a human sees one more column than the AI, and near a wall a clamped viewport can show a rival who cannot see you back (accepted, option O1, #242). Between two humans the same clamping at the world's left and right edges makes some sightings one-way: 916 of 5,196 ordered "A sees B" pairs over the 168 non-wall cells (17.6%), an enumeration of cell pairs, not an observed gameplay frequency (#240 to #245; `orchestration/reports/PT-1R-eval.md`). A human sees figures up to 5 columns either side where TR-2 sees up to 4 columns and 1 row (R-V43). Nothing a seat observes changes.

The midterm's hidden-information tests (`observe` and `legal_actions` reveal nothing outside the current room) carry over. New tests must check that disguise identity and trap ownership never leak.

## 8. Content scope

| Included by G2/G3 | Excluded | Cut first, in order |
|---|---|---|
| One arena of 4–6 rooms · sword strike and block · disguises · 2 trap types · scripted guards · online play (one server, one browser per rival; the server may hold several duels in separate rooms, #52) *[Deferred 2026-11-23 (#1) and restored 2026-11-24 (#35 to #38); G2/G3 server is Saad's laptop on a LAN, #36]* · hosted static page for human vs AI · 3 modes (AI Model, Baseline, Human vs Human) · traces and tests | Accounts, matchmaking, a game server on the public internet (#36) · Levels 2–14 · original level data · sound · AI or adaptive guards · more than two players | 1. Rooms 6 → 3 · 2. Suspicion meter → yes/no rule · 3. One trap type · 4. AI vs AI becomes test-only · 5. Public hosting → two computers on one local network, same server. Never cut: the duel or the disguise. |

## 9. Balance (initial, untested)

- Strikes and traps must both be able to win a duel; neither should dominate. We will measure it by counting how each duel ends in playtests and AI-vs-AI runs.
- The disguise should survive careful play but not a sword draw.

All numbers are **[Open]** until the greybox duel (see [Project Plan](PROJECT_PLAN.md)).

## 10. References and attribution

| Source | Specific moment or mechanic | Borrowed / changed | Terms |
|---|---|---|---|
| *Prince of Persia* (1989), Jordan Mechner | Level 1 movement, loose floors, gates and plates; guard sword duels | Rules re-written in our own Python (`pop/`); versus play, disguises and player-set traps are new | `historicalsource/princeofpersia` at `2b4ddb5`: README permits study and modification, grants no rights in Prince of Persia (Ubisoft franchise) |
| Original DOS sprites (207 images) | Prince and tile art | Drawn as-is only on the private course branch; not used by the online build | Basis recorded in [`docs/ASSET_PROVENANCE.md`](../ASSET_PROVENANCE.md); not licensed by the README or SDLPoP's GPL |
| PixelLab (pixellab.ai) | Rival, guard and dungeon art generated from our own text prompts; gate, spikes, hang and climb frames hand-drawn by the agent | Our own designs in the genre's style; no original sprite was uploaded or traced and "Prince of Persia" was never in a prompt | PixelLab terms of 30 Oct 2026; [`ART_PROVENANCE.md`](ART_PROVENANCE.md) |
| *SpyParty* (Chris Hecker) | The spy must act like the party's scripted guests | Idea only; here both rivals hide among scripted guards | No assets or code |
| *Hitman* (IO Interactive) | Taking a downed enemy's uniform | Idea only; guards judge behaviour, not faces | No assets or code |
| Our midterm (this repository) | Engine, runner, baseline, model player, tests | Reused and extended | Our own work |

Guard and disguise art: one PixelLab guard; a disguised rival is drawn with the guard's own sprite, so the picture never reveals who wears the uniform (OQ-8, decided 2026-11-16).

## Open questions

| ID | Question | Who decides | Needed by |
|---|---|---|---|
| OQ-1 | **Decided 2026-11-15:** 3 hearts; 1 heart per stab, trap or damaging fall | Saad (Design Lead) | Greybox duel |
| OQ-2 | **Decided 2026-11-17:** drawing the sword, striking, or full suspicion break the disguise; running, jumping and climbing near a guard raise suspicion. Also a stance change or losing a heart (approved 2026-11-17, [`VERSUS_SPEC.md`](VERSUS_SPEC.md) R-V21) | Saad | Greybox duel |
| OQ-3 | **Decided 2026-11-23 (#5):** 5 minutes = 3,600 frames. (G1 text: Duel time limit, 5 min assumed) | Saad | First playtest |
| OQ-4 | **Decided 2026-11-16:** six rooms (`pop/arena.py`) | Saad | Before G2 |
| OQ-5 | **Decided 2026-11-17:** one clean hit or a trap; the guard stays down (R-V16) | Saad | Combat work |
| OQ-6 | **Decided 2026-11-23 (#22):** one-shot, no re-arm. (G1 text: trap re-arm time; limit of 4 per rival decided) | Saad | Trap work |
| OQ-7 | **Decided 2026-11-24/25 (#55, #89):** WASD or arrows on a player's own machine; local two-player A = WASD, B = arrows | Saad | Browser client work |
| OQ-8 | **Decided 2026-11-16:** our own PixelLab-generated medieval dungeon art (`assets/generated/`, [`ART_PROVENANCE.md`](ART_PROVENANCE.md)) | Saad (IP) | Before the server is reachable by anyone outside the course |
| OQ-9 | Whether the AI rival's cadence is playable in a sword fight. *The 4 s figure is superseded (#3, #24); open: no external player has played against it. T09 did not show the improvement over the baseline at the pre-registered bar* | Playtest evidence | G2 |
| OQ-10 | **Decided for G2/G3 (#36):** the server is Saad's laptop on the same Wi-Fi. *The static page is decided (#12, GitHub Pages), but the Pages deploy failed with 404 on 2026-11-26 and no URL is recorded* | Saad (Producer) | First playable recording |
| OQ-11 | **Decided 2026-11-23 (#12, #25):** Pyodide 0.27.7 + Phaser 3.88.2. (G1 proposal: a plain JavaScript canvas page) | Saad, on the agent's proposal | Sun 22 Nov |
| OQ-12 | How much network delay a sword fight tolerates. *Open; no two-machine playtest has been run* | Playtest evidence | G2 |
| OQ-13 | **Decided 2026-11-24 (#38):** pause 15 s, then forfeit; silent drops noticed in about 6 s (#48) | Saad | Server work |
