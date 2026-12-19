# Orchestration status: 2026-12-18 (G5-DOCS-SYNC and G5-DOCS-SYNC-2 closed)

- **G5-DOCS-SYNC-2 (Saad):** course README caveats removed and a "How to start playing" block added (GitHub Pages, or your own Cloudflare server). Course PR #31 head 72a2fb58 merged as 1d56635b after CI run 50424409176 passed; QA 57f6f062. Tags unchanged.

- **Saad approved** merging course PR #30 and dev PR #114 once their automated checks passed, and softening two sentences in both repos ("This is the final documentation correction").
- **Merged:** course PR #30 head `cebcfeea` → `dd176460`; dev PR #114 head `a681d3f7` → `3f8dbd40`. Both merges were pinned to the approved heads.
- **CI on the merged heads:**
  - course "Agent team and your tests" run 50418856810 passed;
  - dev pytest 3.11 and 3.12 (run 50418850045) passed;
  - dev smoke (run 50418849894) passed.
- **Verified after merge:**
  - The course root README opens with "Latest milestone: G5 Final Game (current)" and links the Retrospective (4 mentions).
  - `RELEASE_NOTES_G5.md` and `G5_REPLAY_AND_INSTALL.md` are byte-identical across both mains (SHA-256 94ef112b…f378, e9b71437…969d).
  - All five course tags are unchanged: gold f5c2cc06, gold-controls-panel d6cb1ec5, gold-end-screen d6772d02, g5-final 62dd7ea5, g5-final-v2 0f3fc381.
  - The dev gold tags are unchanged: eb997e60, c19f5004, 2841d2a9.
  - Both G5 releases are non-draft, and their asset digests are unchanged.
- **Gates:** Tech Lead 10e5c880; QA bfe05ff2 (F1, F2); Bug Fix c1 2c93b097; QA r2 d33b09b5; c2 fc749f59 (build-hash wording, Saad's condition); QA r3 4a688686; c3 59e6ecbd; QA r4 53797076 ACCEPT. Gate 3 passed. Eval not required (docs only).
- **Remaining limitations:**
  - The cause of the live build fc7b14e1 versus zip d97d98f3 is documented but was not independently reproduced.
  - There is no G5 recording link or instructor approval on record.
  - Some "current" phrases remain in bannered historical G4 text.
  - The full local pytest run was not completed; the changes are Markdown only and the CI above passed.
- **Not done (as Saad instructed):** no tag, release, archive, deployment or runtime change; the Retrospective and historical records were not modified.

---

# Orchestration status: 2026-12-18 (G5-V2, corrective successor `g5-final-v2`)

- **Saad revised scope (2026-12-17): include PR #108.** `g5-final` (official `62dd7ea`) stays published and unchanged; `g5-final-v2` is proposed, not tagged. Brief `tasks/G5-V2.md` (orch/g5-release-records `791e3e7b`).
- **Candidate (Tech Lead, G5-V2):** game-code commit dev `4d6b6ac`; archive source commit dev `f1f1adab`; official port PR #28 (`g5/pr108-port`, port and docs-sync head `9c83e928`, CI run 50227516044 passed, not merged). Web build `d97d98f3` (no online origin). Source `29a3d8ca...334c5`, web `e7671f6e...a014f8` (full hashes in `RELEASE_NOTES_G5.md` section 0); two runs identical.
- **Only runtime change since `851241a` is #108.** #109 and #110 remain deferred. AAR, Final Playtest Log and tracker prose untouched; tracker CSVs regenerated (PR and review-log rows only).
- **Online play:** needs a running game server; users follow the README to run their own Cloudflare Tunnel (README section added 2026-12-18, Saad approved). The release does not depend on a personal server or temporary endpoint; the archive's web zip has no origin. No merge, tag or publication is done; QA (Gate 1) and the independent rubric reassessment follow.

---

# Orchestration status: 2026-12-17 (G5 closure)

- **G5 due Fri 18 Dec 2026, 7:00 p.m.** (#215, Saad 2026-12-17). Five rubric criteria, 10 points each (#361).
- **Delivered game code:** `g5-final`: dev 851241a = official 291978a `game/`; `g5-final-v2`: dev f1f1adab (851241a + #108). Pages run 49958823059. Default rival TR-3; AI picker (Aggressive = TR-4 Pressure, Average = TR-4 Tactics, Easy = TR-3); baselines Default, Hunter, Skirmisher, Disarmer; Tutorial.
- **Post-Gold closed tasks:** TUT-1 (#103), BL3 (#104), SPK-DEATH (#105, Eval waived), AI3 + TR-4 (#106), WEB-PARITY (#107); course PRs #23 to #26 merged.
- **Superseded (was option B, 2026-12-17):** `g5-final` used game build `851241a` without PR #108. Saad then included #108 in the successor release `g5-final-v2` (game code `f1f1adab`). #109 and #110 deferred.
- **G5 branch:** `g5/closure` holds the records and the gate evidence. AAR (`1ee22a3`, `66b03301`, `e64945dc`), Final Playtest Log v1.0 (`2cc62afd`, approved by Saad) and tracker (`5259e670`, `9412962b`) are committed; G5-FINAL-AUDIT is recorded. G5-FINAL-FIX (docs, minor audit items) is in progress; then QA. Proposed submission URL: <https://github.com/columbia-university-ai-games/final-saadsatter/releases/tag/g5-final>.
- **Not authorised without Saad:** merging final PRs, the `g5-final` tag, publishing releases, posting issue comments (#362). No training, no new evaluation (#359).

---

# Orchestration status: 2026-12-15 (TUT-1 tutorial)

- **TUT-1 and TUT-1-c1 closed at Gate 3** on `task/TUT-1` (web tutorial, a guided practice room, with Skip and Back). PR #103 is open; Saad merges later.
- **Saad, 2026-12-15:** all course development stays on `task/TUT-1` until he merges. `main` is branch-protected, so orchestration records go on this branch. PR #102 (the brief alone) is superseded.
- **Saad played the tutorial in a browser: "Tutorial looks good!"** **Waiting on Saad:** local `main` has 2 unpushed commits (94083ec, e1c2de7) and is 23 behind origin; the G5 date (PROJECT_PLAN says 14 Dec).
- No worker running. No training.

---

# Orchestration status: 2026-12-03 (restart after A2; read RESTART-CHECKPOINT-2026-12-03.md)

- **A2 closed**, merged c52ad01: orchestrator can now dispatch `ml-agent`, `bug-fix` **after a session restart**.
- **Next eligible:** `bug-fix` on T43-c1 (defect `reports/T43-qa-defects.md`@91aaa92) and `ml-agent` on M1 (brief fb9a410), concurrently.
- **Waiting on Saad:** registration path + origin-note text (PR #25, #28; target 12-05); course-tool G4 date discrepancy flagged (#195).
- No worker running. **No training.** aa2c0dd, H7 preserved. Servers 8000/8765 untouched. Cloudflare changes untouched.

---

# Orchestration status: 2026-12-02 (ARCH-2 migration under way)

- **ARCH-2 approved** (#187–#192). New native agents `ml-agent`, `bug-fix` written on `orch/ARCH-2` 9d50736 (under QA review A1-QA, issue #20); **not spawnable until merged to `main` and the orchestrator session is restarted**.
- **G4 = Fri 2026-12-11** (confirmed). Alpha/Beta/Gold: **pending clarification**. 12-10–12-11 reserved for submission.
- **Running:** T43 disguise baseline (tech-lead, #21), AUD-ROLES (auditor, #23), A1-QA (qa, #20). Queued: M1 PPO audit (#22, needs `ml-agent`), T44, T45 (optional), M2, M3, E1.
- **Training:** none authorised. `experiment/scroll` = aa2c0dd (sealed fallback; H7 63c61cd6…). H7 reserved for one final frozen candidate.
- Playtest servers 8000/8765 running from `.claude/worktrees/play-scroll`. Obsolete 8791 server stopped. Uncommitted Cloudflare changes in the main checkout left untouched (#192).

---

# Orchestration status: 2026-11-28 (G2/G3 submitted; official main frozen)

**Read this block first; older sections below are history and partly stale.**

- **G2/G3 submitted.** Official `columbia-university-ai-games/final-saadsatter` `main` = **1e24720** (2026-11-29 02:05:08Z, 21:05 ET Sat; #150, #151 LOG.md §1), Final run 46214127397 success (earlier: e0f7379 run 46213664659; 089285c run 46212980254). **Frozen for 2026-11-28** (#148, #149): no official push without Saad.
- **Development `main`** (SaadSatter/shadow_masque) = a181bd8 plus orchestration records. Gameplay merged through PR #12 (T22–T25, T23, T29); docs PRs #13–#16, #18 and T37 merged.
- **Open PR:** #17 (G2/G3 presentation deck, T33; Saad's to merge).
- **Queued, not dispatched:** T36 (flaky `test_expired_baseline_rooms_stop_their_worker_threads`, pre-Alpha; needs Saad's go).
- **T28 (scrolling) on `experiment/scroll` = 31522d7** (T28 to fix4, Gate 3 closed, #152–#163). Not in `main`. **Awaiting Saad:** his own playtest of the scrolling build, and decisions on the retrain proposal (`task/T28-fix4-prop` 0e63b4a, review 263ed10). No training authorised.
- **Milestones (approved, #140; owners #144; A3 #145; B3 budget #146):** Alpha Wed 2026-12-02, Beta Fri 2026-12-04, Gold Sat 2026-12-05. P5 (G4 date) open.
- **Not authorised without Saad:** G4 implementation, retraining, more evaluation, gameplay changes (#149).
- **Saad-only open items:** Drive links shared with graders; LOG.md §1 test question and freeze date; a second external player by G4; third formal production agent with an origin note for G4.
- Decisions this round: `DECISIONS-2026-11-26.md` (#103–#138) and `DECISIONS-2026-11-28.md` (#139–#149).

---

# Orchestration status: 2026-11-24 (native agent hierarchy)

The first file a new orchestrator session reads. Branches are the facts; if
this file and `git branch -a -vv` disagree, fix this file.

**Gameplay on `main`: unchanged** since 721b3e6 (Saad's merges of PRs #1 to
#4, then the orchestration workflow). All newer gameplay work is on the
`orch/*` branches. Merging is Saad's call.

**What `main` already contains** (G1 engine, PRs #1 to #4; checked 2026-11-24
after T10a-fix1 QA finding N1): two rivals in one `GameState`
(`pop/versus.py`); sword strike and block (R-V01 to R-V12,
`tests/test_swordplay.py`, 23 tests); hearts; disguise with `TAKE` and
disguise-breaking actions (R-V17 to R-V21, `tests/test_disguise.py`, 18);
suspicion, with the lingering rule `LINGER_AFTER` (R-V19); scripted guards
(`pop/guards.py`, `tests/test_guards.py`, 15); the six-room arena
(`pop/arena.py`); the flip (R-V22, R-V23); and a pygame HUD with hearts, the
suspicion eye and bar, and a DISGUISED marker (`render/draw.py`, `play.py`).
**Not on `main`:** the T01 fixes (R-V24 hop, R-V25 masking, R-V26, 5-minute
duel, WAIT lingering), the seat controllers and versus runner, macros and
baseline, traps, PPO, and the web build.

## Orchestration architecture (from 2026-11-24)

The main session is the Production Orchestrator (`claude-opus-5-5`, set by
`.claude/settings.json`). It spawns named workers (`claude-sonnet-5-5`):
`tech-lead`, `qa`, `evaluation-specialist`, `requirements-auditor`,
`rules-reviewer`. Work passes as committed report files
(`HANDOFF_PROTOCOL.md`). Smoke test SMOKE-01 ran the full chain on 2026-11-24
(brief 58ea6e7 → tech-lead fc16525 → qa 3bb36f5 → Gate 3 closed). The worker
models were verified from transcripts as `claude-sonnet-5-5`. See `REVIEW_LOG.md`.

Earlier work (2026-11-23/24 02:00 ET) was orchestrated from a claude.ai
sandbox with generic subagents. Those briefs name `/home/claude/sm/...`
paths and are historical.

## Branches

| Branch | Head | Class | Content |
| --- | --- | --- | --- |
| `main` | see `git log` | Saad's merged work + orchestration records | gameplay as of 721b3e6; orchestration docs |
| `orch/reviewed` | f08c1a8 | reviewed integration candidate | everything on the preview line, all gates passed: T01, T02, T04 (incl. fix3), T05 + fix1, T06b, T07 + fix1 + T16 + T17, T11 + fix1, T13 + fix1, T14 + fix1, T15 |
| `orch/preview` | f08c1a8 | = `orch/reviewed` (fast-forwarded 2026-11-24) | |
| `int/preview-T05-fix1` | b52d145 | parked integration | `orch/preview` + `orch/reviewed` 2180fea. One T07 test fails (fixture relied on the mirror deadlock). Becomes `orch/preview` after T07-fix1 |
| `int/T13-base` | ae90c8c | preview line (supersedes `int/preview-T05-fix1`) | `orch/preview` + `orch/reviewed` 704521d. 1 known failure (T07 fixture). Base for T13 and GATE-wave3; becomes `orch/preview` after T07-fix1 |
| `task/T05-fix1`, `gate/T05-fix1-qa`, `gate/T05-fix1-eval` | 161a841, 12c11bd, 1b303ff | worker branches (closed task) | merged into `orch/reviewed` |
| `orch/wip-T05-fix1` | ab78522 | unreviewed WIP snapshot | interrupted ~02:00 ET 2026-11-24. **Untested; never merge** |
| `orch/wip-T08` | 25e4587 | unreviewed WIP snapshot | same |
| `orch/wip-T04-fix3` | 76de25c | unreviewed WIP snapshot | same |
| `task/SMOKE-01` | fc16525 | worker branch (closed task) | tech-lead report only; worktree `.claude/worktrees/agent-a9e1b3e19488bb69c` kept |
| `gate/SMOKE-01-qa` | 3bb36f5 | gate branch (closed task) | QA report only; worktree `.claude/worktrees/agent-a3224446806667f0e` kept |

No `rc/*` (approved release candidate) branch exists.

## Tasks by state

| State | Task | What | Gates | Branch / commits | GitHub |
| --- | --- | --- | --- | --- | --- |
| closed | T01 + fix1 + fix2 | F1 disguise leak, R-V24 hop, 5-min duel, R-V25 masking, R-V26 TAKE always legal, lingering | G1 accept w/ notes, G2 accept, G3 closed | `orch/reviewed` cd5c4aa | none |
| closed | T02 + T02-close | QA re-review of 13c7488 = Saad's G2/G3 QA→Tech handoff (decision #7) | closed | `orch/reviewed`; draft `handoff-drafts/2026-11-24-qa-to-tech.md` (**Student decision empty, for Saad**) | none |
| closed (except fix3) | T04 + fix1 + fix2 | seat-controller protocol, versus runner | G1, G2 accept w/ notes; G3 closed | `orch/reviewed` | none |
| under review | T11 + fix1 | playtest kit | G1 accept w/ notes; fix1 fact-check pending | `orch/reviewed` | none |
| closed (Gate 3, 2026-11-24) | T06a / T06b | traps spec + rival-rigged loose floor | G1 e50a846, G2 f02314b ACCEPT w/ notes; G3 closed | `orch/reviewed` 0b32647 | — |
| closed (Gate 3, 2026-11-24) | T07 + T07-fix1 + T16 | PPO encoder, trainer, stdlib policy; fail-fast (#47); 8 tuning starts (#44); no AI traps (#43). **Full training not started** | final G1 37cf95c, G2 805df2b ACCEPT w/ notes; G3 closed | `orch/reviewed` 2835928 | — |
| closed (Gate 3, 2026-11-24) | T14 + T14-fix1 | hosted web build (Pyodide + Phaser); not yet run in a browser | G1 e50a846, G2 f02314b ACCEPT w/ notes; G3 closed | `orch/reviewed` 83a90ea | — |
| closed (Gate 3, 2026-11-24) | T05 + T05-fix1 | macros + baseline; CLIMB both ways (#31), descent, lone-guard rule 5, mirror no longer deadlocked | G1 ACCEPT w/ notes (12c11bd), G2 ACCEPT w/ notes (1b303ff), G3 closed | `orch/reviewed` 2180fea; preview merge parked on `int/preview-T05-fix1` b52d145 (breaks one T07 test, see REVIEW_LOG) | issue #7 |
| closed (Gate 3, 2026-11-24) | T04-fix3 (+ #33 flip) | refuse shared controller, keyed seed, in-flight race | G1 ab7fcba, G2 0eef8e4 ACCEPT w/ notes; G3 closed | `orch/reviewed` 704521d | issue #8 |
| closed (Gate 3, 2026-11-24) | T15 | numpy as optional `train` extra (#34) | G1 ACCEPT (f2ac18b); G2 n/a; G3 closed | `orch/reviewed` 199f858 | issue #9 |
| closed (Gate 3, 2026-11-24) | T13 + T13-fix1 | online play: LAN server (#36), websockets extra (#37), pause 15 s then forfeit (#38), 6 s drop detection (#48), log-only fallbacks (#49), both-press rematch (#41, #46) | fix1 G1 38b0f45, G2 68864ac ACCEPT w/ notes; G3 closed | `orch/reviewed` 4697989 | issue #10 |
| unreviewed WIP | T08 | scenario suite D1/B2/I3/F5 + held-out H6, CLI, analysis | — | `orch/wip-T08` 25e4587 | none |
| **finished** 22:00:26 ET, exit 0; all 8 after-run checks pass | T07 full training run (#51) | 4,800 s cap, 2 workers, seed 0, from f08c1a8: `time_cap`, 1568 updates, 1,487,955 steps, 0 policy errors; weights SHA-256 80e4a110…ba4c; final check (tuning, 128 duels) 120 W / 8 D / 0 L | results committed by T07-run1 (tech-lead → QA → Eval → G3) | worktree `.claude/worktrees/train`, output `tools/rl/logs/run-1/` (**do not delete**) | — |
| closed (Gate 3, 2026-11-24) | T07-run1 | run-1 weights `agents/rl/weights/ppo-run-1.json` (SHA-256 80e4a110…ba4c) and evidence `tools/rl/runs/run-1/`; rerun of the final check matches (120/8/0, tuning, not held-out) | G1 ACCEPT b3d1361; G2 ACCEPT w/ notes 65a3d2c; G3 closed | `orch/reviewed` = `orch/preview` eba8bb1 | — |
| closed (Gate 3, 2026-11-25) | T08 + T08-fix1 | scenario suite D1/B2/I3/F5 with seat-B mirrors; H6 frozen at 8 starts (SHA-256 d013152a…5266), never run with a policy; run-once ledger (weights, commit); pre-registered T09 bar 14/16 | T08 G1 cf43ba1, G2 059aea5; fix1 G1 72e3467, G2 83d4b54 (all ACCEPT w/ notes); G3 closed | `orch/reviewed` = `orch/preview` 0ea8d73 | — |
> **Decision numbers:** two orchestrator sessions append to `DECISIONS-2026-11-24.md`. Fetch and read the last number right before adding one (PPO line #74–#77 were first committed as #67–#70 by mistake).
| closed (Gate 3, 2026-11-25) | T09 + T09-fix1 | the one held-out run: **NOT SUPPORTED** at the pre-registered bar (13 W / 2 D / 1 L of 16; bar 14, 0 aborted); `docs/final/evaluation/RESULTS-T09.md` | QA 25df2ca, 7ed2a43; rules-reviewer; G3 closed | `orch/reviewed` = `orch/preview` 5518f54 | — |
| closed (Gate 3, 2026-11-25) | T08-fix2 + fix1 | PPO `policy_errors` in every evaluation row (#84); unrecorded counts print "not recorded", never 0 | QA 114c3f6, 28a2442; Eval 71a6ed0, 4c45913; G3 closed | `orch/reviewed` = `orch/preview` 74975e1 | — |
| closed (Gate 3, 2026-11-25) | T22 + fix1 + fix2 | trained rival in the game; modes AI Model / Baseline / Human vs Human in pygame, web and online (#87–#92), merged with T20/T21 telemetry | G1/G2 ×3; G3 closed | `orch/reviewed` = `orch/preview` 083546e | — |
| closed (Gate 3, 2026-11-26) | T24 + fix1 | kneeling over a downed guard takes the uniform (#94); hang wins at a ledge (#101); sheathe first after a sword pickup (#98) | G1/G2 ×2; G3 closed | `orch/reviewed` = `orch/preview` 6efecbe | — |
| closed (Gate 3, 2026-11-26) | T25 | online polish: one-click private AI/Baseline match (#95), centred loading screen (#96, #102), quiet handshake logs (#97), kneel hint (#98) | G1 efd8049, G2 3925348; G3 closed | `orch/reviewed` = `orch/preview` dfe2d90 | — |
| closed (Gate 3, 2026-11-24) | T17 | withhold failed weights (#50) | G1 3943732, G2 55873a6 ACCEPT w/ notes; G3 closed | `orch/reviewed` f08c1a8 | — |
| closed | SMOKE-01 | orchestration smoke test: every path in README Files + CLAUDE.md Roles tables, and agent procedure pointers, exist on `main` | G1 ACCEPT WITH NOTES (1 minor), G2 n/a, G3 closed | `task/SMOKE-01` fc16525, `gate/SMOKE-01-qa` 3bb36f5 (not merged) | none |
| closed (Gate 3, 2026-11-24) | T18 | online room codes (#52), code-less default room HOME (#56), limits (#57) | G1 7f3525e, G2 f4dc475 ACCEPT w/ notes; G3 closed | `orch/reviewed` 6a4b8b5, then fc02687 (with T07-run1) | — |
| closed (Gate 3, 2026-11-25; `orch/reviewed` b2203c3) | T18-fix1 | one room's error never stops the server (EVAL-T18-1) | — | brief `tasks/T18-fix1.md`; base fc02687 | — |
| closed (Gate 3, 2026-11-25; `orch/reviewed` bdc3c76) | T19 | either control scheme (#55), 2-tick input grace (#54), kneel pickups, flip by default (#53, amends R-V22) | G1, G2, G3 to come | base = `orch/reviewed` tip after T18; brief `tasks/T19.md`@53e7ece | — |
| closed (Gate 3, 2026-11-25; `orch/reviewed` 72066f1) | T20 + fix1 + fix2 | playtest telemetry (#67, #68) | G1, G2, G3 | brief `tasks/T20.md` | — |
| closed (Gate 3, 2026-11-25; `orch/reviewed` 1a515ca) | T21 | telemetry-analyst agent (#69) | G1, G3 | brief `tasks/T21.md` | — |
| closed (Gate 3, 2026-11-26; `orch/reviewed` 41550f9) (#113, #114; base dfe2d90 + 0c7d73a; first pass 0c7d73a on `task/T23`) | T23 | released direction still runs after landing (#93) | G1, G2, G3 | brief `tasks/T23.md` | — |
| closed (Gate 3, 2026-11-26; report a31d336); T23-fix1 first (#112) | T26 | how far one left/right tap moves a rival: measure and propose options | G3 | brief `tasks/T26.md` | — |
| closed (Gate 3, 2026-11-26; report 7bca2b0); option (b) chosen (#108) | T27 | side-scroller feasibility in place of six rooms (OQ-4) | G3 | brief `tasks/T27.md` | — |
| **held until after Sat 2026-11-28** (#118; base will be `orch/reviewed` 41550f9 or later) (#108–#112) | T28 | scrolling view window over the joined arena, line `experiment/scroll` | G1, G2, G3 | brief `tasks/T28.md` | — |
| not started | T03 | official-repository move (decision #6), `python -m team init` | — | — | — |
| closed (Gate 3); **PR #6 awaiting Saad's merge** | T10a (+fix1, fix2) | docs in line with decisions #1–#30: Changes since G1 in GDD and Configuration, PPO rival, orchestration, checklist, plan, README | G1 accept w/ notes ×3; G2 n/a; G3 closed | `orch/T10a` a1b9738 | issue #5, PR #6 |
| not started | T10b | T10a follow-ups: GDD §2 and §6 labels, `LINGER_AFTER` location (GDD:105), `EVIDENCE_INDEX.md` pass (after Saad commits his edits), tracker `docs/final/TRACKER.md`, scope lock | — | — | — |

> **Worktree note (2026-11-24, Saad's instruction):** the main project folder is back on `main`; the experiment branch `experiment/gcp-ppo-cpu` was only an experiment and is left as is (not deleted). To free `main`, `.claude/worktrees/orch-main` was detached at the same commit (Saad: "Detach that worktree (Recommended)"); no files changed. Sessions working in a worktree commit detached and push with `git push origin HEAD:main`, after `git fetch` and a fast-forward to `origin/main`.

## Next eligible task

**Now (2026-11-24, night):** T18 closed at Gate 3 (`orch/reviewed` fc02687). T19 (controls, grace window, kneel, flip; brief `tasks/T19.md`) is with the tech-lead from base fc02687; then QA, Eval, Gate 3. Saad's request and decisions #52–#55 are in `DECISIONS-2026-11-24.md`. Another Claude session works on PPO (`agents/rl/`, `tools/rl/`); T18 and T19 do not write there. After T19 the PPO rival is re-checked against the new jump rule.

Earlier note: **Running (decision #39):** T13 tech-lead (brief `tasks/T13.md`) and GATE-wave3 QA (then Eval), in parallel. Both were interrupted by the usage limit (about 17:00 ET 2026-11-24) and resumed in place after the reset. Their worktrees hold their work: `.claude/worktrees/agent-a4b0b80a203cad97e` (T13) and `.claude/worktrees/agent-a73f794fc81291219` (wave3 QA). Do not delete them. T04-fix3 and T15 closed. Next after GATE-wave3: T07-fix1 (fixture plus T07 findings), then T08 (scenario suite; must carry the T04-fix3 Eval note "one controller per worker and seat; busy = harness error; strong `seed_key`" and the T05-fix1 note on per-seat reporting). **Then (decision #39):** T13 online play (tech-lead) at the same time as **GATE-wave3** (T06b, T07, T14-fix1 on `orch/preview`), folding in **T07-fix1**: the T07 test fixture collects 200 observations from one mirror duel, and that breaks after the T05-fix1 merge. Decision #32: one chain at a time.

T05-fix1 follow-ups (minor, docs and tests; not blocking):
- F-E3: MACROS.md must state that the planner assumes a floor below a bottom-row pit.
- F-E4: relabel `LOWER_HELD_OUT_STARTS` as "frozen before implementation, not unseen".
- QA-F1: one loss to WAIT, kept as a strict xfail.
- Condition for T08: every comparison that uses the baseline reports results **per seat**, and a mirror match counts as one trial.
- Session record `docs/agent-sessions/15-T05-fix1-macros-baseline.md` shares the number 15 with Saad's uncommitted `15-native-orchestration.md`. Renumber at the next evidence pass (T10b).

Deadline pressure: G2/G3 recording and the official-repository move are due **Sat 2026-11-28, 11:59 p.m.** (T03, `COURSE_ROLE_MAP.md`).

## Waiting on Saad

- **T21 (telemetry analyst):** restart the session (`claude --agent orchestrator`, from a checkout that has T21's `.claude/agents/telemetry-analyst.md`, so `orch/reviewed` or after the PR) to make it spawnable. Minor QA notes: N3 (add a scope check to the orchestrator's analyst step; the orchestrator does it anyway), N1/N2/N5 (dry-run citations).

- **T20:** approve the draft sentence in `docs/final/playtest/CONSENT.md` ("What is recorded") before the first playtest with `--playtest`.

- **EVAL-T18-2 (minor):** a room that fails mid-tick ends without telling its two players (their screens freeze), and a persistent error logs every tick. Fix it in a small follow-up? (Recommended by Gate 2.)
- **T19:** (a) the 4–8 suspicion surcharge on discarded run frames: accept it and state it in R-V35, or stop charging them; (b) keep `ppo-run-1.json` without retraining (Gate 2 recommends keeping it; T09 is not held); (c) the planner still prices a turn before an against-facing jump (no behaviour effect today; fixing it changes the rival, so it would be its own task).

- ~~T18 follow-ups~~ decided (#62 keep as built, #63 crash fix = T18-fix1). Previously: EVAL-T18-1, where one room's trace-write error stops every room (fix: guard `pump`/`_record`); QA-T18-1, where the ligature "ﬀ" is read as "FF"; the room cap of 50 against a measured safe level of about 40 on the M4; creates are not rate-limited; "full" versus "No room" tells a guesser that a code exists.
- **Note:** the main checkout is on `experiment/gcp-ppo-cpu` (the other session), which was cut from fc02687 and so includes T18. The orchestrator writes `main` records from `.claude/worktrees/orch-main`.

- ~~Draft PR #11~~ **merged 2026-11-25 (a93d36a)**. Previously: **Draft PR #11** (`orch/pr-main` accf8a5 → `main`, refreshed 2026-11-25): all reviewed work through T19, T07-run1 (trained weights), T08 + fixes, T09 (not supported, 13 of 16). Suite on the merge: `1821 passed, 11 skipped, 5 xfailed`. Merging is Saad's.
- **Two-machine playtest of T13** (online play), and a first browser run of the hosted page. Neither has been verified yet.

- ~~numpy~~ decided #34, done in T15 (closed). Not in `dev` (#40). Previously: **numpy is not a declared dependency.** T07 (PPO trainer and tests) and one T04-fix1 QA probe import it, so a clean `uv` environment fails to collect `tests/test_rl_policy.py` and `tests/test_rl_train.py` on `orch/preview`. Adding it (an optional `train` extra in `pyproject.toml` + `uv.lock`) needs Saad's approval.

- ~~SMOKE-01 minor finding~~ resolved 2026-11-24 in the orchestration refactor (Saad authorized `CLAUDE.md` edits for it): the AI-rival row in `CLAUDE.md` now says the paths are on `orch/preview`, not yet on `main`.
- **SMOKE-01 branches:** `task/SMOKE-01` and `gate/SMOKE-01-qa` hold only the two reports. Merge them, keep them, or delete them (deleting needs you). The two worker worktrees are still registered.
- **Student decision** on `handoff-drafts/2026-11-24-qa-to-tech.md` (G2/G3 handoff).
- B2 "low suspicion" threshold (proposed below 50/100); D1 "on screen" = same room (proposed).
- T06b: confirm "a sprung trap costs 1 heart in all".
- T07: macro cadence (4 decisions), nearest-figure targeting, reward-shaping defaults.
- ~~CLIMB down as well as up~~ decided 2026-11-24 14:19 ET (#31): "CLIMB both ways".
- ~~Pushing~~ decided 2026-11-24 (#27, #28): pushes, issues and PRs need no per-push approval; merging stays Saad's.
- **Course registration:** spawn the native `tech-lead`/`qa`, or the course-rendered `team-tech`/`team-qa`, once `agent-team/` exists (`COURSE_ROLE_MAP.md`).
- ~~FINAL_REQUIREMENTS copy~~ published with `main` on 2026-11-24 (#26).
- **PR #6 (T10a docs):** review and merge. Confirm CQ-7 closed by `agent-config.json` (commit 2d40972).
- Cloud sessions: the `agent` setting is not yet verified in Claude Code on the web.
- Official-repository move (decision #6) before Sat Nov 28, 11:59 p.m.

## Uncommitted work on Saad's checkout (not touched by agents)

`docs/agent-sessions/README.md`, `docs/final/EVIDENCE_INDEX.md` (modified),
`docs/agent-sessions/13-flip-audit-review-fixes.md` (untracked), as of 2026-11-24.

## 2026-12-02 resume (session cb3e2471, claude-opus-5-5)
- ml-agent and bug-fix listed as dispatchable types; first dispatches below are the #193 verification (model to be confirmed with verify_models.py at return).
- T43-c1: IN_REPAIR(c1), bug-fix on fix/T43-c1 from 91aaa92, brief b9734d5.
- M1: IN_PROGRESS, ml-agent on ml/M1 from aa2c0dd, brief fb9a410. Read-only, no training.
- Writers: 2 of 3; one full suite max (bug-fix only).
- #193 verified from metadata (verify_models.py): ml-agent and bug-fix both claude-sonnet-5-5.
- M1: SUBMITTED ml/M1 ca868ef (reports/M1-ml-agent.md, backlog/ML_BACKLOG.md) -> IN_EVAL, evaluation-specialist on gate/M1-eval. Report lists 5 items for Saad (sec. 10).
- M1: CLOSED (Gate 3 ACCEPT WITH NOTES; gate/M1-eval 95cdc57). BLOCKED_ON_SAAD for training go, worker count, mix/reward/draw/eval-set changes, CQ-1 sword/target, M3 Gate 2.
- #196–198 recorded. M3 BRIEFED (ml/M3, owns tools/rl/train.py). M4 BRIEFED (read-only stalemate investigation). M2 queued behind M3 (shared train.py write set). T44 waits for T43-c1 acceptance. Writers: bug-fix, M3, M4 = 3.
- T43-c1: SUBMITTED fix/T43-c1 a518c71 (reports/T43-c1-bug-fix.md; QA-F1 fixed in tools/web/build.py). Bug-fix full run: 4 failed (heldout CLI exit 2 x3, rl smoke time bound), cause unconfirmed. IN_QA: qa on gate/T43-c1-qa, triaging those 4 at 91aaa92 vs a518c71, targeted only.
- M4: SUBMITTED ml/M4 55dd346 (PR #31; report, proposal, backlog ML-D11). IN_EVAL: evaluation-specialist on gate/M4-eval.
- T43-c1: Gate 1 ACCEPT WITH NOTES (gate/T43-c1-qa ec1267c). Browser/Pyodide smoke of ?play=baseline-disguise NOT run (no Playwright, CDN 403): open item. 3 heldout/ledger failures not reproduced; rl smoke 60 s bound fails at both 91aaa92 and a518c71 under load ~320 (pre-existing flake; re-run on idle machine before Gate 3). IN_EVAL: evaluation-specialist on gate/T43-eval (diversity, #194).
- M4: CLOSED (Gate 3 ACCEPT WITH NOTES; gate/M4-eval 8e1e447). Proposal options A-G BLOCKED_ON_SAAD.
- T43: Gate 2 ACCEPT WITH NOTES (07a141e). GATE3 pending full suite after M3 frees slot.
- M3: SUBMITTED ml/M3 7dac1b0 (code 11831e9, PR #32). Worker full suite: 1 failed (rl smoke 60 s bound, also fails at aa2c0dd), 2794 passed, 33 skipped, 6 xfailed. Overhead ~+8% CPU. IN_QA: qa on gate/M3-qa, targeted only.
- T43 Gate 3: orchestrator full suite running at 07a141e (holds the single slot).
- M3: Gate 1 ACCEPT WITH NOTES (fb05385). IN_EVAL: evaluation-specialist on gate/M3-eval.
- M3: Gate 2 ACCEPT WITH NOTES (4dc8609). GATE3 queued behind T43 suite.
- T43: CLOSED at Gate 3 (07a141e), PR #24 ready for Saad. T44 unblocked.
- M3: Gate 3 full suite running at 4dc8609.
- T44: IN_PROGRESS, tech-lead on task/T44 from 07a141e (brief edb0bde, issue #33). PR #24 head fast-forwarded to reviewed 07a141e and marked ready.
- T44: SUBMITTED task/T44 cbc6c9d (PR #34). Targeted 208 passed, 5 skipped. Scope expansion agents/modes.py (registration) approved by orchestrator (#188). FOLLOW fetch-parameter flag sent to QA for a CQ-1 ruling. IN_QA on gate/T44-qa.
- M3: CLOSED (Gate 3, 4dc8609; PR #32 ready). M2 BRIEFED (base 4dc8609).
- T44: Gate 1 ACCEPT WITH NOTES (d984ab2). IN_EVAL gate/T44-eval (diversity + arena seed-independence).
- T43-browser: qa loading ?play=baseline-disguise in headless Chromium at 07a141e (gate/T43-browser).
- Writers: M2, T44-eval, T43-browser = 3.
- T43-browser: PASS (gate/T43-browser 3286e3e, docs only). Last T43 open item closed; PR #24 head fast-forwarded to 3286e3e.
- M2: SUBMITTED ml/M2 a9ece55 (PR #36). Targeted 19 + 60 passed. One pre-existing M3 unit test takes a single optimiser step on a toy net (not training). IN_QA on gate/M2-qa.
- M2: Gate 1 ACCEPT WITH NOTES (c1cb653). IN_EVAL gate/M2-eval.
- M2: Gate 2 ACCEPT WITH NOTES (df61fc8). Gate 3 suite running.
- T44: Gate 2 ACCEPT WITH NOTES (c4d56d6). Gate 3 BLOCKED_ON_SAAD: M1 sword-loss loop, Bug Fix or known limit.
- M2: CLOSED (Gate 3, df61fc8; PR #36 ready).
- #199: T44-c1 BRIEFED (bug-fix). #200: E1-P BRIEFED (evaluation-specialist proposal).
- E1-P: SUBMITTED (f05a7ab, #37). BLOCKED_ON_SAAD: E1-D1..D7; H7 text-read flag.
- T44-c1: SUBMITTED fix/T44-c1 3c2d7c2. 5/5 stuck runs recover or no longer throw; regression 5 failed on c4d56d6, 5 passed after. D1-c/D1-c-B unchanged (needs a design call on throw rule). IN_QA gate/T44-c1-qa; Gate 2 diversity re-count to follow.
- T44-c1: Gate 1 ACCEPT WITH NOTES (89b43cb). IN_EVAL gate/T44-c1-eval (re-count). Gate 3 full suite running at 89b43cb.
- T44-c1: Gate 2 ACCEPT WITH NOTES (f04df58). Gate 3 pending full suite.
- T44: Gate 3 REJECT (screenshot PNG). T43 PR #24 head also affected; PR #24 back to draft. IN_REPAIR T43-c2/T44-c2 (#201).
- T44: CLOSED (Gate 3; PR #34 ready at 7032d8f). T43: PR #24 ready at 8077c4a. Running: none.

## 2026-12-03 directive #202 (session cb3e2471)
- Integration: PRs #24, #32, #36, #34 merged to experiment/scroll (852d1d7), order T43, M3, M2, T44; heads verified (--match-head-commit); trial merge clean; T44 7032d8f = 3190d1d + QA report only. Combined full suite running at 852d1d7.
- #37 labelled `eval`. Briefs: H7-INC (requirements-auditor), E1-I (tech-lead), M3-F (ml-agent) dispatching; M4-T, D1-cP queued (writer limit); M5 after M3-F.
- EVIDENCE_STORAGE.md + evidence-artifacts.tsv: screenshots allowed, stored outside git with SHA-256.
- H7-INC: SUBMITTED audit/H7-INC fb8675a. Verdict CONFINED (provisional): no H7 data returned to E1-P (one call errored, one glob found no files at base a20e9b0); no run_h7/decide executed; heldout blobs identical aa2c0dd vs 852d1d7. Containment count (item 3) NOT done: permission classifier refused loading H7; not worked around. BLOCKED_ON_SAAD for that check. M4-T dispatching (slot freed).
- M4-T: SUBMITTED ml/M4-T 2ab4081 (PR #38, docs only). IN_EVAL gate/M4-T-eval.
- M3-F: SUBMITTED ml/M3-F 0ab6f2c (PR #39). Edited 3 existing test assertions for the 25/1 default (needs Saad). IN_QA gate/M3-F-qa.
- E1-I: SUBMITTED task/E1-I 9245e33 (PR #40). One existing test fails by design under D6 (needs Saad: edit or waiver); new freeze needed before any H7 run. IN_QA gate/E1-I-qa.
- M4-T: CLOSED (Gate 3, 608d4cd; PR #38 ready). A–G and sampler brief BLOCKED_ON_SAAD. D1-cP dispatching.
- M3-F: Gate 1 ACCEPT WITH NOTES (a7eb1b1; overhead +3-5% re-measured). IN_EVAL gate/M3-F-eval.
- E1-I: Gate 1 ACCEPT WITH NOTES (eb09cb4). IN_EVAL gate/E1-I-eval.
- Integration suite at 852d1d7: 2982 passed, 33 skipped, 6 xfailed. INTEG-check (browser + opponent sampling, qa) queued for next slot.
- M3-F: Gate 2 ACCEPT WITH NOTES (37ea1fb; "start slot" naming, broad pass = repeated fixed set, cost ~3-10% of updates). Gate 3 suite running; closure BLOCKED_ON_SAAD for 3 existing-test edits vs opt-in. INTEG-check dispatching.
- E1-I: Gate 2 ACCEPT WITH NOTES (64dd109) with defect F1 + N1, N4 → IN_REPAIR E1-I-c1 (bug-fix). M1 token semantics BLOCKED_ON_SAAD.
- INTEG-check: ACCEPT (3713793). Integration complete.
- E1-I-c1: SUBMITTED fix/E1-I-c1 0adcb50 (F1, N1, N4). IN_QA gate/E1-I-c1-qa.
- E1-I-c1: Gate 1 ACCEPT WITH NOTES (856dc76). QA-F1/F2 guard bypasses → IN_REPAIR E1-I-c2.
- E1-I-c2: SUBMITTED fix/E1-I-c2 0223355 (QA-F1/F2). Existing test_t41_fix5::test_explicit_frozen_commit_file_is_used now fails by design (needs Saad). IN_QA gate/E1-I-c2-qa.
- E1-I-c2: Gate 1 ACCEPT WITH NOTES (8ac4e43; no bypass found). E1-I Gate 3 BLOCKED_ON_SAAD: 2 existing tests superseded by D6 (test_t41_fix2_run_h7::test_a_different_policy_may_still_run; test_t41_fix5::test_explicit_frozen_commit_file_is_used, QA recommends retarget to non-sealed stand-in); M1 token; new freeze.
- M3-F: Gate 3 full suite at 37ea1fb: 3003 passed, 33 skipped, 6 xfailed (722.87s). Closure still BLOCKED_ON_SAAD (3 existing-test edits vs opt-in). M5 waits on M3-F closure.
- D1-cP: CLOSED (Gate 3, d4018bc; PR #41). R-W1 vs keep vs armed-only BLOCKED_ON_SAAD. Running: none.
- Session evidence S23 on branch evidence/session-cb3e2471 4f84e29 (not merged; touches docs/agent-sessions/README.md and docs/final/EVIDENCE_INDEX.md, which carry Saad's uncommitted Cloudflare edits; append-only rows, Saad to merge after committing his). Running: none.

## 2026-12-03 directive #203
- Briefs: H7-INC2 (auditor, authorised), E1-I-T2 (tech-lead), M3-F-c (ml-agent) dispatching. M5 and M4-FA wait for M3-F-c merge.
- D1-c: candidate only; weapon specialist unchanged for the first training iteration; no T44 evidence regeneration.
- Evidence branch evidence/session-cb3e2471 4f84e29: pushed, NOT merged; depends on Saad committing his overlapping Cloudflare edits (docs/agent-sessions/README.md, docs/final/EVIDENCE_INDEX.md).
- M3-F-c: SUBMITTED ml/M3-F-c 471300f (93 targeted passed). IN_QA gate/M3-F-c-qa.
- E1-I-T2: SUBMITTED task/E1-I-T2 7285178 (two #203 test edits; strict single-use token). Orchestrator ruling: tests created inside the unmerged E1-I line are not protected existing tests; legacy weak token path to be deleted (sent back to tech-lead); the Evaluation Specialist updates its own 2 Gate 2 tests at Gate 2.
- E1-I-T2: resubmitted 95aed19 (legacy path removed). IN_QA gate/E1-I-T2-qa.
- H7-INC2: CLOSED (Gate 3, 876cf61). CONFINED; H7 retained; INCIDENT-H7-2026-12-03.md.
- E1-I-T2: Gate 1 ACCEPT WITH NOTES (4afa9ec). IN_EVAL gate/E1-I-T2-eval (updates its 2 Gate 2 tests + stale token docs).
- E1-I-T2: Gate 2 ACCEPT WITH NOTES (7d062d6; 197 targeted passed). Gate 3 suite queued behind M3-F-c suite.
- M3-F: CLOSED and integrated (experiment/scroll 0fef4a5). M5 and M4-FA dispatching from 0fef4a5. E1: PR #40 head ff to 7d062d6; Gate 3 suite running on trial merge scroll+E1.
- M4-FA: SUBMITTED ml/M4-FA 1ff9277 (PR #42). F gaps G1 filled, G2 (train.py hook) handed to M5, G3 (trainer logging of sampler stats) open. IN_QA gate/M4-FA-qa.
- M4-FA: Gate 1 ACCEPT WITH NOTES (242ad54) with reproduced minor QA-M4FA-1 (non-finite logits) → IN_REPAIR M4-FA-c1.
- M4-FA-c1: SUBMITTED ac53813. IN_QA gate/M4-FA-c1-qa.
- M5: SUBMITTED ml/M5 d8fd778 (PR #43). Edited 4 existing M2 tests (needs Saad). No-snapshot rule: substitute baseline-4, logged. IN_QA gate/M5-qa.
- M4-FA-c1: Gate 1 ACCEPT (d559ca6). IN_EVAL gate/M4-FA-eval.
- E1-I: CLOSED and integrated (experiment/scroll dfdfa23).
- M4-FA-c1: Gate 1 ACCEPT (d559ca6); IN_EVAL.
- M4-FA: Gate 2 ACCEPT WITH NOTES (41c21fc) with EVAL-M4FA-1 (tiny-temperature overflow) → IN_REPAIR M4-FA-c2 (orchestrator: fix now, cheap).
- M5: Gate 1 ACCEPT WITH NOTES (282859b; frequencies re-measured exactly; 4 M2 test edits judged minimal). IN_EVAL gate/M5-eval. M4-FA G2 hook not wired (deferred; needs sampled-on-fixed-combos design choice).
- M4-FA-c2: SUBMITTED ccee76a (chat handback empty; report file is the handoff). IN_QA gate/M4-FA-c2-qa.
- M4-FA-c2: Gate 1 ACCEPT (e09a88b). Gate 3 suite running on scroll dfdfa23 + e09a88b trial merge. Merge of PR #42 not yet authorised (#203 named integration for E1 and M3 only).
- M5: Gate 2 ACCEPT WITH NOTES (53f83f6; divergence fully reproduced; recommends 25/15/10/50 + substitution). Gate 3 suite queued behind M4-FA suite; closure BLOCKED_ON_SAAD: 4 M2 test edits, no-snapshot rule, distribution; merge authorisation for #42/#43.
- #204 recorded: distribution 25/15/10/50 + substitution approved; 4 M2 test edits approved; #42/#43 merge authorised after Gate 3.
- TR-X: SUBMITTED eval/TR-X 869f913 (protocol). IN_REVIEW gate/TR-X-review.
- TR-1: SUBMITTED ml/TR-1 6f48269 (spec; command, ~1.0 s/update lower bound excl. optimiser, 5,100 s cap). IN_EVAL gate/TR-1-eval.
- TR-X: review ACCEPT WITH NOTES (d7061a5): N1 decision rule not exhaustive, N2 replay-seed wording, N3 comparison unit, N4 runtime/approval, N5 V7 already read. Author revising (TR-X r1). Specialist tables: reviewer recommends cutting (Saad).
- M4-FA: CLOSED and integrated (5942015). M5: PR #43 head ff to 53f83f6; Gate 3 suite running on 5942015 + M5.
- TR-X: CLOSED (Gate 3, eval/TR-X 769e06c). Scope option BLOCKED_ON_SAAD.
- TR-1: Gate 2 ACCEPT WITH NOTES (7fda35f). Author revising (r1): seed label [A], learning-signal confound, final-check comparability, cap margin. Reporter script and optimiser-timing run: Saad.
- TR-1: CLOSED (Gate 3, ml/TR-1 f970bfe). Open for Saad: folder name, reporter script, optimiser-timing run, keep --seconds 5100.
- #205: TR-X scope Option 1 (baseline-4, 1,584 games). TR-XR (runner) dispatching to tech-lead. Reporter script / optimiser-timing run not started (optional, #205).
- M5: CLOSED and integrated. FINAL integrated commit experiment/scroll 03ead03. Readiness package in preparation.
- READINESS-TR-1.md written (C = 03ead03; clean run worktree ../sm-run-03ead03). BLOCKED_ON_SAAD: training approval. Running: TR-XR (tech-lead).
- TR-XR: SUBMITTED task/TR-XR 578cf41 (PR #44; 49 tests; smoke 0.24 s/game; full run projected ~7–22 min → needs Saad approval later). IN_QA gate/TR-XR-qa.
- TR-XR: Gate 1 ACCEPT WITH NOTES (890aeea) with F2 major (full replay set never replayed), F1, N2 → IN_REPAIR TR-XR-c1.
- #206: TR-1 run AUTHORISED; preflight passed (RUN-scroll-run-2-preflight.md); RUNNING in ../sm-run-03ead03.
- scroll-run-2: started 2026-12-03T23:01:38Z in ../sm-run-03ead03 (cap 5,100 s; course limit 5,400 s → 00:31:38Z). Monitoring.
- TR-XR-c1: bug-fix worker stopped by API rate limit (work saved in its worktree); HELD until training ends to keep compute free for the run.
- scroll-run-2: COMPLETED exit 0 (time_cap, 324 updates, 342,733 steps, 0 policy errors); completion successful, floor met. Record RUN-scroll-run-2-record.md. TR-1A analysis dispatching. TR-XR-c1 resumes.
- TR-XR-c1: SUBMITTED b03534c (F2 verify sub-command, F1, N2). IN_QA gate/TR-XR-c1-qa.
- TR-1A: SUBMITTED ml/TR-1A d007e7c (training report). IN_QA gate/TR-1A-qa (artifact integrity + completion checks).
- TR-XR-c1: Gate 1 ACCEPT WITH NOTES (6179260; F3 verify ignores result, F4 no completeness check). IN_EVAL gate/TR-XR-eval.
- TR-1A: Gate 1 ACCEPT WITH NOTES (c156280; all hashes and numbers reproduce). IN_EVAL gate/TR-1A-eval.
- TR-XR: Gate 2 ACCEPT WITH NOTES (1ee4769) conditional on F4 (incomplete tables read as definitive) → IN_REPAIR TR-XR-c2 (F4 + F3).
- TR-1A: CLOSED (Gate 3). Results and next-experiment recommendation BLOCKED_ON_SAAD. Running: TR-XR-c2.
- TR-XR-c2: SUBMITTED 0301796 (F4 completeness, F3 recorded outcomes). IN_QA gate/TR-XR-c2-qa.
- TR-XR-c2: Gate 1 ACCEPT (13527f3). IN_EVAL re-check gate/TR-XR-c2-eval.
- #207: TR-XR merge authorised after Gate 3; SD-1 stalemate diagnosis dispatching (ml-agent); sampled inference approved for Option 1 — execution package (command, checkpoint SHA, projected runtime) to Saad before any run.
- TR-XR: CLOSED (Gate 3), PR #44 merged → experiment/scroll d0c6b86 (#207). TR-XP execution package dispatching (gate + projection only). SD-1 running.
- TR-XP: execution package ready (eval/TR-XP 2088faf). Gate PASSED (24 games, 91 s, fresh processes). Projection run+verify: central 35.0 min, conservative 56.4 min (machine heavily loaded) → exceeds 10 min; BLOCKED_ON_SAAD for explicit approval. F3 disclosure text matches TR-XR-c2-eval.md. SD-1 running.
- SD-1: SUBMITTED ml/SD-1 1105c84 (diagnosis + backlog ML-SD1-1..9). IN_QA gate/SD-1-qa (includes 3 ledger-test failures seen in worker suite).
- SD-1: Gate 1 ACCEPT WITH NOTES (ac00797; all reproduced; ledger-test failures environmental: dirty tracked tree during suite). IN_EVAL gate/SD-1-eval.
- SD-1: CLOSED (Gate 3). SD-1-r1 docs revision dispatching. Waiting on Saad: Option 1 runtime approval + cap.
- SD-1-r1: docs revision ef65746 on ml/SD-1 (fast-forward, docs-only, checked by orchestrator). Note: proposed ML-SD1-1 threshold (≥20 sampled games per draw start per arm) exceeds Option 1 scope (16 seeds per condition) — thresholds are proposals pending Saad; Option 1 settings unchanged.
- #208 recorded. TR-XP: load 3.4 (10 CPUs), SD-1 work finished; starting Option 1 with 3,600 s combined cap. ML-SD1-6 dispatching (targeted tests only while TR-XP runs). ML-SD1-3 diagnosis queued until TR-XP ends. Consolidated TR-1 report: orchestrator assembling.
- TR-XP tuning table complete: rows-tuning.jsonl SHA-256 559ce41713a353b43f953049a4e391b8cc4f4f737f1a87ef66d29b12dfb491e4 (committed before the V7 run, #208).
- TR-XP Option 1: COMPLETED 368 s (cap 3,600). Record RUN-TR-XP-record.md. IN_QA gate/TR-XP-qa. ML-SD1-3 read-only diagnosis now dispatchable.
- ML-SD1-3: read-only BLEND diagnosis dispatching (TR-XP execution finished).
- TR-XP run: Gate 1 ACCEPT WITH NOTES (99d86ec; all counts, hashes, verify reproduced; classification correct; N1 robustness). IN_EVAL gate/TR-XP-eval.
- TR-XP run: CLOSED (Gate 3). BLOCKED_ON_SAAD: 5 criterion questions + follow-up proposal. Running: ML-SD1-6, ML-SD1-3.
- ML-SD1-6: SUBMITTED a3a9dc0 (PR #45; 10/10 replay on non-learning harness; worker full suite 3384 passed). IN_QA gate/ML-SD1-6-qa.
- ML-SD1-6: Gate 1 ACCEPT WITH NOTES (9c3451b; equivalence, 24/24 replay, tamper probes; QA-1 seed not tamper-evident; N-1 default-on unrecorded; N-2 storage uncapped). IN_EVAL.
- ML-SD1-3: SUBMITTED 21322d3 (BLEND loop = macro-executor turn-phase/cadence interaction; options 0/A/B/C/D proposed, none implemented). IN_QA gate/ML-SD1-3-qa.
- ML-SD1-3: Gate 1 ACCEPT WITH NOTES (dea51e2; mechanism, separator, size reproduced; script-only probe: loop gone, draws remain). IN_EVAL.
- ML-SD1-3: CLOSED (Gate 3). Saad decisions: BLEND Option 0 vs A-later; executor-version policy.
- ML-SD1-6: CLOSED (Gate 3, suite passed). PR #45 merge awaits Saad.
- #209 (2026-12-04): PR #45 MERGED into experiment/scroll as 8e35b97 (parents d0c6b86, 2c3a682; tree == 2c3a682, verified). QA-1 (engine `seed` not tamper-evident; strict xfail) recorded as KNOWN LIMITATION, not resolved: arena play is insensitive to the engine seed, replay is driven by the policy `rng_seed`, snapshot SHA-256s, seat order and trace hash, all tamper-detected; if play ever becomes seed-sensitive the strict xfail turns into a suite failure. N-2 storage rule ADOPTED. BLEND Option 0 ADOPTED (disclose; Option A future). Executor-versioning policy ADOPTED (no implementation). TR-2-P (ML Agent read-only next-iteration proposal) briefed.
- TR-2-P: submitted (ml/TR-2-P 9dfa68c; lurker opponent recommended). IN_QA.
- TR-2-P: Gate 1 ACCEPT WITH NOTES (1a99099; reruns exact; N1 directive text, N2 eval cost 17–22 min, N3 lurker wording). IN_EVAL.
- TR-2-P: Gate 2 ACCEPT WITH NOTES (137868c); Gate 3 ACCEPT WITH NOTES as recommendation; revision r1 for E1–E7 dispatched.
- TR-2-P-r1: submitted (c4c2a34). IN_QA.
- TR-2-P-r1: Gate 1 ACCEPT WITH NOTES (79fa872; F1 control-eval count 4,248). IN_EVAL.
- TR-2-P-r1: CLOSED (Gate 3) as decision paper; awaits Saad.
- TR-XF: plan + harness submitted (eval/TR-XF 5ad4b04; 3,000 games; projected 413 s, range 335–540 s). IN_QA.
- TR-XF: Gate 1 ACCEPT WITH NOTES (0373d23; suite 3419 passed, 33 skipped, 7 xfailed). IN_EVAL.
- TR-XF: CLOSED at Gate 3; EXECUTING under #210 (600 s cap).
- TR-XF: EXECUTED 432 s, replay passed; criterion (a) NOT MET (S1 2 of 4, S05 0 of 4). Record RUN-TR-XF-record.md.
- #211 recorded. TR-XF-res-qa and TR-2-I dispatched.
- TR-XF results: Gate 1 ACCEPT WITH NOTES (d757a3d; all figures reproduce; collateral losses 30/19; V7-6 excluded). IN_EVAL.
- TR-XF results: CLOSED (Gate 3). Sampled inference closed for ML-SD1-1 (#211). Greedy default.
- TR-2-I: submitted (ml/TR-2-I d046f33, code 88e9978, PR #46 draft; suite 3448 passed agent's report; 4 existing-test one-line edits need Saad ruling). IN_QA.
- TR-2-I: Gate 1 ACCEPT WITH NOTES (5db3d28; suite 3448 passed, 33 skipped, 7 xfailed; 232 control games reproduce exactly). IN_EVAL.
- TR-2-I: CLOSED at Gate 3; decision package to Saad.
- TR-2: trained (3,018 updates, weights 254690a8…, completion successful; storage overrun 1.3 GB escalated). Comparison run 288 s, C3 passed, tool verdicts 6/6 pass (provisional). TR-2-R report dispatched.
- TR-2-R: submitted (ml/TR-2-R 4b7b441; ML verdict PASS 6/6). IN_QA.
- TR-2-R: Gate 1 ACCEPT WITH NOTES (e2019b7; all six criteria and extras recomputed independently; 31/31 replays). IN_EVAL.
- TR-2: CLOSED at Gate 3, verdict PASS (provisional claims scope per Gate 2). Awaiting Saad: next action, storage, PR #46.
- #213 recorded. TR-2 snapshot compression running. TR-2-R-r1 (wording) and INT-P (integration proposal) dispatched.
- #214: TR-2 storage CLOSED (lesson recorded). G4-AUDIT dispatched; INT-P priorities extended.
- G4-AUDIT: received (779cc27); gaps to Saad. Official course main reportedly at 939a445 (auditor's report; STATUS 'frozen at 1e24720' superseded pending confirmation).
- INT-P: submitted (task/INT-P cea49cb). IN_QA. Gate 2 kept (H7 readiness, AI seat).
- #215: deadlines G4 Dec 14 / G5 Dec 18; official main 939a445 (prof PR #6 merged, CI success; no local clone). PLAN-2026-12-05-G4.md. CI-T dispatched; G4 audit update requested.
- INT-P: Gate 1 ACCEPT WITH NOTES (795147c). IN_EVAL.
- INT-P: CLOSED at Gate 3 (decision paper). Combined integration + G4 package to Saad; CI-T pending.
- CI-T: partial (25fdf51, PR #47): timeout fixed, 6 M3 digest tests fail on Linux only. IN_QA (with defect investigation).
- CI-T: Gate 1 ACCEPT WITH NOTES (658699f). 6 Linux-only digest tests = test defect; Bug Fix awaits Saad approval of existing-test edits.
- #216 (2026-12-05): three workstreams. Internal target Dec 11; official G4 Dec 14 23:59. Running (briefs @47fe817): INT-I (tech-lead, task/INT-I from d046f33; only full-suite runner), TR-2-V (ml-agent, ml/TR-2-V from ad47780), G4-PKG (requirements-auditor, audit/G4-PKG). Queued: CI-T Bug Fix (waits on Saad's test-edit approval); test-count discrepancy QA (3441/34 vs 3448/33; after a writer slot frees). Waiting on Saad: CI-T test edits, INT-P decisions 1, 3, 5, 6, 7.
- G4-PKG: CLOSED as decision paper (0a90df2). PR #46: experiment/scroll fast-forwarded to d046f33 (#217). CI-T-c1 (bug-fix, fix/CI-T-c1) dispatched @8e499d3. Running: INT-I, TR-2-V, CI-T-c1.
- Submitted: INT-I (task/INT-I 84842a8; work b980773 + labelled existing-test commit awaiting Saad; modes.py empty-legal-list hunk needs Saad), TR-2-V (ml/TR-2-V 330bc43; 6/6 criteria pass on pooled estimates; no training recommended; 5 local-only evidence items flagged), CI-T-c1 (fix/CI-T-c1 927c02a; 24 passed macOS + linux 3.11/3.12). All IN_QA @e7cc72d (INT-I QA also resolves the test-count discrepancy; only full-suite runner).
- #218 recorded. Queued after a writer slot frees: G4-PKG-r1 (auditor: represent Bug Fix distinctly without release mislabel, production-agent inventory, companion table validate check); R-C QA image-rule revision (needs .claude/agents edit; approved in #218).
- TR-2-V: Gate 1 ACCEPT WITH NOTES (gate/TR-2-V-qa ba691a4). IN_EVAL @c114547.
- CI-T-c1: Gate 1 ACCEPT WITH NOTES (gate/CI-T-c1-qa d1eb4a8). Draft PR #48 (fix/CI-T-c1 → task/CI-T); hosted CI running; Gate 3 after CI result.
- #219 recorded. Evidence backup: evidence/TR-2 f3dac16 pushed (7.4 MB; TR2-cmp rows, driver log, snapshot manifest, compress log, TR-1 run files, TR-2 weights; SHA256SUMS; hashes match inventory). Snapshots stay local.
- Running: INT-I QA (full suite + count discrepancy), TR-2-V Gate 2, G4-PKG-r1 (auditor).
- TR-2-V: CLOSED at Gate 3. G4-PKG-r1: received (6976c71); decisions to Saad. Running: INT-I QA. PR #48 CI running.
- #220/#221 recorded. Running: INSTR-1 (tech-lead, task/INSTR-1, identity policy), TOOL-X (tech-lead, 60-min timebox, patch only; never pushed to the official repo), INT-I QA. Pending Saad: Bug Fix representation (G4-PKG-r1) and H7 timing (clarification requested).
- INSTR-1: CLOSED at Gate 3; draft PR to main awaits Saad's merge. Running: TOOL-X, INT-I QA.
- CI-T: CLOSED at Gate 3 (PR #48 CI green). Merge #48 → task/CI-T, then #47, awaits Saad.
- #222 recorded. TOOL-X-c1 submitted (fix/TOOL-X-c1 340549a; 173 tests OK, original 113 OK). IN_QA (2nd check; REJECT escalates). RV-TL (auditor) running. PR package prepared: #48→task/CI-T then #47→scroll (merge-tree clean), #49→main (clean). INT-I QA still running.
- RV-TL: received (469a457): no Tech Lead revision; brief-practice fix proposed to Saad. Running: TOOL-X-c1 QA, INT-I QA.
- TOOL-X: chain TL 0aed5df → QA 6b3b56b REJECT → BF 340549a → QA 8c534ac ACCEPT WITH NOTES → auditor d7ee450. Gate 3 HELD for Saad (QX-8, ML covers, staff message).
- TOOL-X: CLOSED at Gate 3 (038e51a); complete per #224. Staff message + patch to Saad for review. Running: INT-I Gate 2.
- INT-I: Gate 2 ACCEPT WITH NOTES (gate/INT-I-eval c604be6; 8/8 parity, no leak). Gate 3 full suite running on c604be6 (worktree g3-INT-I). PINNED_T22 tests: retire/re-scope proposal to Saad (existing tests).
- INT-I: CLOSED at Gate 3 (c604be6; 3476 passed). Draft PR to experiment/scroll awaits Saad. H7 package to Saad.
- #225: PR #50 MERGED (experiment/scroll ff d046f33→c604be6, head = reviewed). Weights at c604be6 byte-identical to run weights (254690a8…). verify_shipped OK; web manifest weights_sha256 254690a8…; server --rival ai HTTP 200 on 8434 (stopped). PR #48 MERGED into task/CI-T (3442743). PR #49 MERGED into main (a99b5a9). PR #47: CI re-running on combined head; merge after green. Running: E1-AMD, DOCS-TR2 (tech-lead), H7-PKG (ml-agent). Queued: T22 test analysis (purpose/relevance/replacement), P02/P03 protocol finalisation. H7 frozen_commit exemption needs Saad confirmation.
- DOCS-TR2: CLOSED at Gate 3; draft PR to scroll awaits Saad. Running: E1-AMD Gate 2, H7-PKG QA; PR #47 CI.
- H7-PKG: Gate 1 accepted (32e7c8e). E1-AMD: Gate 2 accepted (cdac55a); Gate 3 held for Saad (-U0 isolation choice; frozen_commit exemption). Running: T22-REVIEW. PR #47 CI pending.
- T22-REVIEW: received (065ba7d). Five tests (15 cases) guard game-rival == evaluated-rival; fail only from legacy SHIPPED_* fixture; skip reason stale. Options to Saad: re-scope 4 to RIVAL_* (one-line edits), retire/re-scope the WAIT root-cause test; or leave untouched and add new tests/test_t22_tr2_parity.py.
- PR #47 MERGED into experiment/scroll (0c705c0) after CI green (3.11, 3.12, smoke) on head 3442743. Note: PR #51 (docs) and E1-AMD now base on c604be6; scroll moved.
- #226: PT-1 (#52), PT-2 (#53), PT-3 (#54) dispatched @c053b39 (tech-lead ×3; PT-3 only full-suite runner). H7 freeze blocked until PT-1/PT-2 resolved or accepted. Findings file PLAYTEST-FINDINGS-2026-12-05.md.
- PT-3: BLOCKED_ON_SAAD (task/PT-3 72da85b). Opponent hp absent from every seat/client message (pop/versus.py observe; server/match.py STATE_FIELDS). Proposal: display-only hud.opponent_hp/opponent_max_hp attached in web/bridge.py after observe(); not in seat_view or encoder; 6 pinned boundary tests updated; may need a pop/ accessor. Information-boundary decision to Saad.
- PT-1/PT-2 QA accepted (5e7be78, c8dddc7). #228/#229 recorded. Running: PT-3 (impl), PT-1-fix, PT-2-fix (tech-lead ×3). Next for PT-2: QA → ML Agent impact → Gate 2 → Gate 3.
- PT-3 impl 4804f20 (full suite 3487 passed/34 skipped/7 xfailed per TL). Deviations: no pop/ accessor (t44 byte pins); boundary-test edits in b030b8a are six different tests than #227 named — to Saad after QA. PT-3-qa dispatched.
- PT-1-fix Gate 1 ACCEPT WITH NOTES (dd26a68; 157 passed/1 skipped/2 xfailed targeted). Minor N1 (flip from clamped edge never drawn), N2. Three presentation choices to Saad before Gate 2.
- PT-2-ml done (9b8e6c7): contract unchanged; 19/408 games had TR-2 lunge at a flier (all hits→misses), W/D/L identical 391/10/7; disclosure proposed. PT-1 choices #231. Gate 2 dispatched for PT-1-fix and PT-2.
- PT-1 Gate 3 PASS at 909645e; PR to scroll awaiting Saad's merge.
- PT-3 Gate 1 ACCEPT WITH NOTES (a4d441e; 218 passed targeted; live server wire checked). Gate 2 dispatched.
- PT-3 Gate 2 ACCEPT (330feb3). Gate 3 held: needs Saad approval of b030b8a edits to six existing tests (not the six #227 named) and the no-accessor deviation.
- PT-2 Gate 3 FAIL (6 full-suite failures). (A) measurement script location → corrective; (B) T44 frozen pins/evidence replay vs R-V22a → Saad decision.
- PT-3-c1 (6b60d3a): guard + shape tests; found agents/modes.py:152 lazy import of web.bridge.SeatControllerRival (contradicts Gate 2 claim), allowlisted. QA dispatched to trace it.
- PT-3-c1 QA ACCEPT WITH NOTES (87b4df5; 10 passed 2 xfailed targeted). Allowlisted edge traced: AI seat reaches only observe()/legal_actions(); recommends accepting allowlist. Awaiting Saad (allowlist vs relocate); then full suite + Gate 3.
- #233 allowlist accepted. PT-3 full suite + Gate 3 queued after PT-2-c1 suite finishes; then PT-1 full suite.
- PT-2 Gate 3 PASS after c1; PR to scroll awaiting Saad. Next full suite: PT-3.
- PT-3 Gate 3 PASS; PR #57 merged to scroll. #235 recorded; E1-AMD-r2, T22-TR2, PT-2-DOC-qa running. Next: PT-1 full suite, #55 merge, consolidated suite.
- #236: PR #58 merged; PR #51 trial-merged clean onto scroll, 145 passed/4 skipped doc-related tests, merged. T22-TR2 Gate 3 pass. E1-AMD-r2-c1 to QA. PT-1 full suite running.
- PT-1 Gate 3 FAIL (1 full-suite failure: online page draw.js source pin). PT-1-c1 to Bug Fix.
- #238: PRs #60 and #59 merged into experiment/scroll (heads verified = reviewed e60a286, 4237df5). PT-1-INT running.
- PR #61 merged; experiment/scroll b3f84ac = second playable candidate (TR-2 sha 254690a8…, consolidated suite 3739/35/11). RC2-SMOKE dispatched (#239).
- RC2-SMOKE (238f891): headless Chromium: hearts, 0.45 shading, jump-over all observed together; exit-jump drawn ~1 frame before vanishing (consequence of #231 cut-off; Saad to judge). Second playtest worktree ../sm-play-tr2-pt at b3f84ac; original ../sm-play-tr2 untouched.
- PT-1R-ML done (ml/PT-1R-ML 33ee183): engine-side per-seat sight option required (render-only impossible); AI default R-V43 keeps TR-2 byte-identical; asymmetry 3-20 extra cells; H7 unaffected if default unchanged; disclosure needed. Awaiting PT-1R-A.
- PT-1R-W proposal (db4f878): display-only 11-col viewport; clamping asymmetry 916/5196 pairs one-way (vs 1038/4710 today); options O1-O5; split screen 2124 px at scale 3. To Saad.
- PT-1R tech-lead hit the weekly usage limit before committing anything (task/PT-1R clean at b3f84ac); resumed 2026-12-06 after reset.
- PT-1R submitted (f97ef3b; full suite 3758 passed/35 skipped/11 xfailed at 2fe19fb). Variant A not built; one extra test edit. PT-1R-qa dispatched.
- #244: PT-1R gates continue (QA running); black-strip variant A = nonblocking backlog item PT-1R-A2; RC3 worktree after Gate 3.
- PT-1R Gate 3 PASS; RC3 worktree ../sm-play-rc3 at cb15ff2; PR open unmerged (#245/#246). Backlog: PT-1R-A2 edge strip (nonblocking).
- #247: PR #62 merged (PT-1R, gameplay-accepted). experiment/scroll 4568dbf. RC3 reference = cb15ff2.
- PT-RR (rules-reviewer) committed verbatim as reports/PT-RR-rules-reviewer.md. Orchestrator check: pop/versus.py differs main→4568dbf (+145/−55), so its versus.py line numbers are main's; engine.py and mechanics.py identical. QA reports will carry scroll locators.
- PT-5 QA (6938f37): engine defect reproduced — moves validated only at planning; flips/runs cross a gate that slams after planning (F1/F2 major, F3 minor); rendering faithful; PT-2 unaffected. Bug Fix held pending Saad's gate-crossing rule. PT-7-TL dispatched.
- PT-4 QA (5e40037) ACCEPT WITH NOTES: no engine defect; sword stops at room edge (R-V08) which looks wrong on the continuous viewport (F1); flight visible only ~2 ticks (F2). TR-2 never throws. Saad: keep / cross linked rooms / render-only.
- PT-6 QA (0294fd1) ACCEPT WITH NOTES: careful step legitimate (R-C13); push-back onto sprung spikes not impaled (rule gap; 432 alive-on-spikes frames in 6 baseline seeds); no render defect; PT-2 unaffected. Decisions PT-4/5/6 to Saad.
- PT-7-TL (b5eb8e2) proposal: reports/PT-7-TL-tech-lead.md; P1–P10; stunlock exists today; 1 extra rng draw only when a lunge meets an armed downed rival; existing test test_swordplay::test_knocked_down_cannot_act_and_a_lunge_always_hits must change (needs approval). Q1–Q7 to Saad; ML/Eval impact after his answers.
- #250 recorded; PT-7 waits on two clarifications (kick disarm vs 25%; R-V16 replacement) before ML/Eval impact brief.
- PT-456-ML (89056f8): TR-2 exploits PT-5 gate crossing (71/2,208 games, all V7-1/B); PT-6 impale has largest effect (sampled-problem non-wins 19→182/480, scratch approximation); PT-4 affects weapon baseline only. Schema/encoder/actions unchanged. H7: C must descend from fixes; disclosure 7 extension; re-measure TR-2-V question. Next: Evaluation Specialist (Gate 2 assessment), then implementation approval request.
- PT-7-RR committed verbatim: TL lunge-attempt design superseded by #250; guard 3-heart model undefined in several places (open design items: guard trap/fall damage, push direction/post range, reaction to hits); counter-disarm gap; 9-frame window. Open items go to Saad with PT-DK.
- PT-DK QA (6727d01) REJECT: kick works only with jump keys released; attack+Up maps to THROW (DK-1, DK-1b major) on desktop/web/online; vertical hop not kickable (DK-2, owner call); no AI controller can KICK (DK-3). Proposed input fix awaits Saad. Recording scratchpad/rec/dive_kick.gif d1f1ad3e…
- PT-456-eval (dc649e4) ACCEPT WITH NOTES: ML numbers reproduce (2,368 games); effects concentrated (PT-6 at p11l/A,B, V7-5/B; PT-5 at V7-1/B); TR-1 found (a6fac3c8…) and barely affected; TR-2-V comparison unstable across fix; no leak in PT-4. Saad decisions pending: re-measure both arms on fixed engine; TR-2 stays H7 candidate or retrain; draw-criterion gap. #253; PT-DK-fix dispatched (bug-fix); PT-7-ML dispatched.
- PT-DK-fix (1956174): shared air_attack helper at 3 input sites; 11 new tests; QA re-verification dispatched.
- PT-DK-qa2 (654cd99) REJECT, corrective cycle 1 of 2: DK-1/1b fixed on all 3 frontends; DK-4/4b held attack after a kick queues THROW/LUNGE. QA full suite 3 failed/3845 passed — orchestrator re-ran the 3 (heldout ledger CLI) at 4568dbf and 226c499 in isolation: pass both (15 passed, 1 xfailed); environment/ordering, to recheck at Gate 3. PT-DK-fix3 dispatched (cycle 2).
- PT-DK-fix3 (4ec8484): KickLatch suppresses held attack after kick; QA3 dispatched.
- PT-7-ML (6be53c1): TR-2 relies heavily on striking downed rivals (69% of hearts dealt); full PT-7 design (scratch) TR-2 532/10/10 → 331/43/178 (3-heart guards) or 325/39/188 (2-heart); TR-1 393/156/3 → 277/144/131 / 255/171/126; no controller emits KICK; uniform acquisition falls sharply at 3 hearts. PT-7-eval dispatched.
- PT-DK-qa3 (b274ca2) REJECT — second failed corrective cycle; line STOPPED, escalated to Saad. #255 behaviour fixed (57 passed/1 xfailed in DK files); new regressions DK-5 (major: server refusal log skips latch-suppressed attacks; 4 params of test_t20_qa_refused_mirror fail at 4ec8484, pass at 226c499) and DK-6 (minor: test_pt_dk_fix greps play.py for air_attack(). Heldout-ledger failures explained (dirty worktree), pass at 4568dbf.
- #256 PT-DK cycle 3 authorised; PT-DK-fix4 dispatched. PT-7-eval (b658edf) ACCEPT WITH NOTES: 720 games reproduce; effect broad (20/40 greedy starts non-win at 3 hearts); 3 vs 2 hearts not separable by win rate; counter-disarm fix not modelled; Guard.snapshot vars(self) trap; stuck-guard rule unspecified; baseline references and determinism replay to recompute. Consolidated proposal next.
- Consolidated proposal committed: PROPOSAL-PT-4-7.md (awaiting Saad).
- PT-DK-fix4 (c2fa34a): DK-5 fixed; DK-6 satisfied by a comment, not a call (flagged to QA4); Bug Fix full suite 3862 passed/34 skipped/12 xfailed. QA4 dispatched.
- PT-DK-qa4 (91ce497) ACCEPT WITH NOTES: DK-5 met; DK-6 minor — comment satisfies substring test, no executable air_attack call in play.py (new strict xfail); full suite 3863 passed/34 skipped/13 xfailed. Gate 3 waits on Saad's DK-6 choice.
- #258: PT-6 revised (all spike entries lethal to rivals; guards immune); PT-6R-RR dispatched; ML/Eval after. PT-9 issue + brief; tech-lead dispatched (rules sections synced later).
- PT-6R-RR committed verbatim. Open for Saad: R-V-new-3 (guards spring spikes, closes a disguise tell), protected hits cause no push, retracted spikes give no safety. PT-6R-ML dispatched.
- #259 recorded. PT-DK-fix5 (fa82dcf on fix/PT-DK-c5) → QA5 dispatched. PT-9 (b37ee26/89a85c3) → QA dispatched (hop-kick claim conflict to resolve). PT-6R-ML running (told guards spring = yes).
- #260 recorded (PT-8 = PT-DK). PT-9-qa (b25f0f2) REJECT: table overflow (major); hop conflict resolved — hops never kick (QA engine tests). PT-9-fix dispatched incl. narrow-screen scaling. QA5 and ML told of #260 criteria.
- PT-9-fix (bb84ab4): CSS-only table wrap + canvas max-width scaling; QA2 dispatched.
- PT-6R-ML (2fa2ab4): routes stay connected (static graph); TR-2 greedy b4 79W1L→70W10L; baselines still step onto spikes (F2, must be updated); guard spring changes no outcome. PT-6R-eval dispatched.
- PT-9-qa2 (3dc27d1) ACCEPT WITH NOTES: 20 Chrome runs clean; single-player full size where it fits, scaled below; F1 two-player canvas scales to non-integer 2.667x at 1920 (Saad design call); F2 panel wraps below at 1280; F3 stale comment. Gate 3 pending Saad's F1 choice.
- PT-DK Gate 3 PASS; PR opened (unmerged). #261 recorded. PT-6R-eval (faa4840) ACCEPT WITH NOTES: baselines must stop treating careful step as safe (Saad approval); model_player.py prompt false under #258; new behavioural tell (figure on spike cell = guard). PT-9 Gate 3 suite running.
- #262: PR #68 merged. PT-9 integrates after its Gate 3 suite.
- Shells: stopped 3 abandoned wait loops (waiting on empty files from earlier sessions). Left: PT-9 Gate 3 pytest (active), Saad's servers on 8000/8765 and RC3 server on 8452. PT-6R-STARTS dispatched.
- PROPOSAL-PT-4-7.md v2 committed (awaiting Saad).
- PT-9 Gate 3 suite at 3dc27d1: 1 failed, 3810 passed, 34 skipped, 12 xfailed. Failure: test_rl_train smoke wall-clock assertion (<60 s; took 220 s). Fails identically at 4568dbf under the same load (load average ~150 from ML scratch runs); PT-9 touches no agents/tools/pop. Merge held until that test passes at 3dc27d1 at normal load.
- PT-6R-STARTS (80d831a): all 134 losses = pushed from (5,2,2) onto spike (5,2,3) in Pit Hall; p11l both inherent timing + learned (no spike awareness); V7-5/B mainly learned; stand-clear probe wins 59/57/60 of 60. Saad questions: guard hit push onto spikes at full hearts; how to handle TR-2 exposure.
- #263: PT-9 merged; experiment/scroll 9b551c8. INT-89-qa dispatched.
- #264 recorded. TR-2 spike info: encoder has a per-cell 'hazard' channel for '^' (spike tiles), but not spikes_sprung — TR-2 sees where spikes are, but was trained when stepping/standing/pushes onto them were harmless; it failed to learn avoidance rather than lacking location data. PT-47-INV dispatched.
- INT-89-qa (1ba1d55) ACCEPT WITH NOTES: combined PT-8+PT-9 OK on 12 Chrome runs; F1 stale assertion in test_pt9_help_panel (fails on scroll 9b551c8) → INT-89-fix (bug-fix, #264 item 6); F3 timing test failed under load (unconfirmed); full suite and #263 re-check pending low load.
- INT-89-fix (e9eb09c on fix/INT-89-c1): stale assertion replaced (#264 item 6), stricter. QA2 review + low-load suite dispatched.
- PT-47-INV tech-lead stopped by the platform (no safety verdict) before committing anything; worktree clean at 9b551c8. Retry on Saad's next message.

- 2026-12-07 03:38 — INT-89-qa2 (gate/INT-89-qa2 @ 88b4df7, consumed INT-89-fix @ e9eb09c): assertion review ACCEPT WITH NOTES (source-string checks brittle; behavioural checks carry weight); tests/test_pt9_help_panel.py 11 passed. PARTIAL: full suite, #263 re-check and test_server_match.py:381 not run — load stayed 213–262 for 2 h (jellyfish job). Gate 3 on INT-89 held until those run on a quiet machine. PT-47-INV retry still awaiting Saad's next message.

- 2026-12-07 13:40 — #265 (Saad): resume. Cleanup: killed 4 orphaned orchestrator wait loops (scratch file gone). jellyfish run_sweep.py (PID 16108, 10 workers) still running at load ~200 — not touched. Dispatching INT-89-qa3 and PT-47-INV restart in parallel. Source-text assertions accepted as tech debt.

- 2026-12-07 15:59 — Saad: jellyfish not needed; killed run_sweep.py (PID 16108) and its 10 workers + resource tracker. Load now ~13.

- 2026-12-07 — INT-89-qa3 (gate/INT-89-qa3 @ edd7ca3) ACCEPT WITH NOTES; quiet full suite 3925 passed. Gate 3 passed. PR opened fix/INT-89-c1 → experiment/scroll; awaiting Saad's merge.

- 2026-12-07 — PT-47-INV done (task/PT-47-INV-r2 @ fe0a1d9, reports/PT-47-INV-tech-lead.md); read in full by orchestrator. Order: Step0 → PT-5 ∥ PT-4 → PT-6+6b → PT-7 p1 → PT-7 p2 (guards) → PT-9 sync → re-measure. ~39 author-h, ~4 days. 9 test fns contradict rules; 41 do not (#264.6). Awaiting Saad on D1 (shared planner), D3 (last-column throw), D4 (41 tests incl. 17 competence thresholds), D2 (guards in RC4).

- 2026-12-07 — #266/#267 recorded. Implementation approved, guards last. Dispatching PT-5-impl (bug-fix) and PT-4-impl (tech-lead) in parallel from e9eb09c. TR-2-affecting planner portion of PT-6b needs explanation to Saad before implementing (#267).

- 2026-12-07 — PT-5-impl (fix/PT-5-impl @ ae9aa15) reported: full suite 3937 passed, 35 skipped. Gaps: hang climb, hit push not cut. Dispatching PT-5-impl-qa. Note: VERSUS_REPIN needs re-pin again after PT-4.

- 2026-12-07 — PT-4-impl (task/PT-4-impl @ 862c95a) reported. Its full-suite line is identical to PT-5's (3937 passed, 755.98s) — treated as unverified; QA to re-run. Dispatching PT-4-impl-qa.

- 2026-12-07 — PT-5-impl-qa (gate/PT-5-impl-qa @ 35452ee) ACCEPT WITH NOTES; full suite 3936 passed (+12 new). N1 (body inside a slamming gate can pass) = design question for Saad. Dispatching PT-5-impl-eval (Gate 2).

- 2026-12-07 — PT-5 Gate 2 (gate/PT-5-impl-eval @ 254aab7) ACCEPT WITH NOTES; Gate 3 passed; PR opened into experiment/scroll (after #70). Evidence V7-1/B, V7-7/B re-measured on final commit per #264.7.

- 2026-12-07 — PT-4-impl-qa (gate/PT-4-impl-qa @ 6c69c6a) ACCEPT WITH NOTES; QA's own full suite 3955 passed, 34 skipped (implementer's line not relied on). Note: sword can rest on tower tile 't' (design call). Dispatching PT-4-impl-eval.

- 2026-12-07 — PT-4 Gate 2 dispatched. PT-6b-TR2-impact (ML, read-only) dispatched to produce the #267 explanation before the shared planner portion.

- 2026-12-07 — PT-6b-TR2-impact (ml/PT-6b-TR2-impact @ 990af17): planner affects only TR-2's macro expansion, not selection or mask. Options A–D; ML recommends C (new spike-aware subclasses + new baseline names; no pinned file; TR-2 unchanged). Awaiting Saad.

- 2026-12-07 — #268 recorded (Option C). PT-4 Gate 2 (gate/PT-4-impl-eval @ 7fa95d5) ACCEPT WITH NOTES; Gate 3 passed; PR #72. PT-6-impl (engine + Option C bots) dispatched to tech-lead from 254aab7.

- 2026-12-07 — #269 recorded. PR #70 merged 239f2cf; PR #71 merged a94303f (reviewed SHAs e9eb09c, 254aab7). PR #72 conflicts (VERSUS_REPIN only) → INT-PT4-merge (tech-lead) then QA. Gate-closure and tower-tile follow-ups to be separate tasks. PT-6-impl running from 254aab7.

- 2026-12-07 — PT-6-impl partial (task/PT-6-impl @ 911e516, report bac7ea0): 26 failed, 3999 passed. All 26 are competence tests of historical bots (unchanged under #268); spk1 bots still fail 11/20 baseline-4 ids. LLM prompt: versus variant added, frozen default kept. make_scripted gap for spk1 names. Awaiting Saad before QA.

- 2026-12-07 — #270 recorded. INT-PT4-merge (int/PT-4-on-PT-5 @ da6bd0e) full suite 3983 passed → INT-PT4-merge-qa. PT-6-impl-r2 dispatched (apply #270, versus prompt wiring, spk1 registration).

- 2026-12-07 — #271 recorded; PT-6-impl-r2 brief amended.

- 2026-12-07 — INT-PT4-merge-qa (gate/INT-PT4-merge-qa @ 7440668) ACCEPT. PT-4 merged via PR #73, merge commit 8f8072b98ba61ff5c01837817bad882b660f1cf7; PR #72 closed as superseded (branch kept). Next: PT-6 integration onto experiment/scroll after r2.

- 2026-12-07 — PT-6-impl-r2 (task/PT-6-impl @ 83e8821): 4015 passed, 61 skipped (35+26 history), 38 xfailed (12+26 pending), 0 failed; history runner 26 passed at 254aab7. Dispatching INT-PT6-merge; then QA + Gate 2 (incl. H7 comparability) on the integrated candidate.

- 2026-12-07 — INT-PT6-merge (int/PT-6-on-scroll @ 706c125): 4050 passed, 61 skipped, 38 xfailed, 0 failed; frozen agents/TR-2 files identical to 9b551c8; history runner 26 passed. Dispatching PT-6-impl-qa on the integrated candidate.

- 2026-12-07 — #272 recorded. PT-6-eval brief ready (dispatch after QA report). PT-7-p1-prep dispatched (planning only).

- 2026-12-07 — PT-6-impl-qa (gate/PT-6-impl-qa @ 003098e) ACCEPT WITH NOTES: 4050 passed / 61 skipped / 38 xfailed / 0 excluded / 0 failed; +21 QA probes. Dispatching PT-6-eval.

- 2026-12-07 — PT-7-p1-prep (task/PT-7-p1-prep @ b4f1a10): brief + inventory (2 must-change, 9 D4-kind fns, 4 historical competence → history). Full suite not completed (stopped at 20%, load); targeted runs only. Counter-disarm reproduced on base. 4 decisions for Saad.

- 2026-12-07 — #273 recorded. PT-7 part 1 implementation waits for PT-6 Gate 2 + merge request (#272).

- 2026-12-07 — PT-6-eval (gate/PT-6-eval @ 2c11867) ACCEPT WITH NOTES (provisional). Gate 3 passed. PR opened; awaiting Saad's merge approval + H7 decisions.

- 2026-12-08 — #274. PR #74 merged be6afaf34eab72812b3ba3859148f11289a7d875 (merge commit). Version lock verified: VERSUS_REPIN f6d20e6 reachable, pop/versus.py identical, t44/t44c1 pin tests 39 passed 1 skipped. Dispatching PT-7-p1-impl and H7-SPIKE-CHECK.

- 2026-12-08 — H7-SPIKE-CHECK (gate/H7-SPIKE-CHECK @ 72049d9): ALL VALID. Report contains method + result only (verified; filed at reports/H7-SPIKE-CHECK.md, root, not docs/final/orchestration/reports — path noted, content clean). No sealed data revealed.

- 2026-12-08 — PT-7-p1-impl (task/PT-7-p1-impl @ 3c6ebcd): 4115 passed / 65 skipped / 41 xfailed / 0 failed. Registration edits (modes.py, controllers.py) ruled in scope. Finding: spk2 sweeps 194 at V7-2/B vs bound 150 → Saad. Dispatching PT-7-p1-qa.

- 2026-12-08 — #275 recorded. PT-7-p1-spk2r dispatched on task/PT-7-p1-impl. PT-7-p1-qa continues on 3c6ebcd for the engine; spk2 delta gets a follow-up QA.

- 2026-12-08 — PT-7-p1-qa (gate/PT-7-p1-qa @ aa8cbbf) ACCEPT WITH NOTES on 3c6ebcd: 4115/65/41/0/0; engine rules verified; spk2 provisional (sweep chain reproduced, #275 pending). Gate 2 waits for spk2r + follow-up QA so it runs on the final candidate.

- 2026-12-08 — #276 recorded. spk2r redirected to new spk3 (spk2 preserved) + disguise invariant + RNG replay note. PT-7-p2-prep dispatched (planning).

- 2026-12-08 — spk3 (task/PT-7-p1-impl @ dab7c21): 4129/65/42/0/0; max sweeps 194→138, 0 runs over 150. Disguised+drawn is reachable via pickup and rolls → Saad. Dispatching PT-7-p1-qa2.

- 2026-12-08 — #277 recorded; PT-7-pickup dispatched. PT-7-p2-prep (task/PT-7-p2-prep @ 3de5b83): ~40-line engine change, 3 direct contradictions, 10 D4-kind ids; 6 decisions for Saad.

- 2026-12-08 — #278 recorded. PT-7-p1-qa2 still running (interim: all r2 claims confirmed; survey matches). PT-7-pickup running.

- 2026-12-08 — PT-7-p1-qa2 (gate/PT-7-p1-qa2 @ 1c9a5e1) ACCEPT WITH NOTES: 4129/65/42/0/0, +7 QA tests. Dispatching PT-7-p1-eval.

- 2026-12-08 — PT-7-pickup (task/PT-7-pickup @ 16b85ff): implementer ran with anaconda python (uv env lacked numpy): 1 failed (t14 bridge seat B, also fails at base there). Gate 2 ruled applicable (disguise = hidden info). Dispatching PT-7-pickup-qa with uv.

- 2026-12-08 — PT-7-pickup-qa (gate/PT-7-pickup-qa @ afa5da3) ACCEPT: uv full suite 4133/65/41/0 failed (+7 QA). Finding: tests/test_gate_t14_qa_bridge.py is skipped under uv (yaml missing) and its test_human_on_seat_b_uses_seat_b_keys_only FAILS when yaml is present, at dab7c21 and earlier — a pre-existing failure hidden by the environment; also means 'uv --all-extras' doesn't install yaml. Pickup Gate 2 queued after PT-7-p1-eval.

- 2026-12-08 — T14-HIDDEN dispatched to bug-fix (module-level yaml importorskip hides 18 tests under uv; one fails when run).

- 2026-12-08 — PT-7-p1-eval (gate/PT-7-p1-eval @ 09f444a) ACCEPT WITH NOTES (provisional): TR-2 greedy vs spk bots 0.685 → 0.410, driven by the disarm roll; spk3 removes knockdown chains; disarm rate compatible with 25%. Gate 3 passed. Dispatching PT-7-pickup-eval.

- 2026-12-08 — #279. PR #75 merged 8babd41fc93a017b3ac550cd5e0300f92d188eb9 (merge commit); VERSUS_REPIN e94b5d0 reachable and versus.py identical; pin tests rerun. PT-7-pickup-eval (gate/PT-7-pickup-eval @ 5d55eec) ACCEPT; Gate 3 passed. T14-HIDDEN fixed (stale assertion since T19; 15 hidden tests now run) → QA. TR3-PROPOSAL dispatched to ML (proposal only).

- 2026-12-08 — TR3-PROPOSAL (ml/TR3-PROPOSAL @ 125cf78): train on final rules after PT-7 p2 (X) or now + fine-tune (Y); scratch with TR-2 recipe; spk opponent mix; ~90 min per run; 3–4 working days; fallback ship TR-2 with disclosure. D1–D8 for Saad. main pushed (orchestration records only).

- 2026-12-08 — #280. T14-HIDDEN-qa (gate/T14-HIDDEN-qa @ 57498b5) ACCEPT: 4148/67/41/0; Gate 3 passed. PT-7-p2-impl dispatched from 8babd41.

- 2026-12-08 — #281. #76/#77 CI fails: 2 stale tests in tests/test_pt7_p1_qa2.py (contradicted by #277; HEAD-relative diff). Not merged. INT-76-fix (bug-fix) dispatched. LURK-SPK1 and TR3-RUNSPEC (ML) dispatched. Housekeeping: diff b6219b7..origin/main outside docs/final/orchestration is empty (verified).

- 2026-12-08 — TR3-RUNSPEC (ml/TR3-RUNSPEC @ c08d8d9): D6 command/config, D8 dates, C1–C8 criteria; weapon 10% kept (TR-2 beat old weapon bot 97.8% in training; weakness arose from rule/bot change). G4 date conflict in repo (12-11 internal vs 12-14 official). Presented to Saad.

- 2026-12-08 — LURK-SPK1 (ml/LURK-SPK1 @ e609f2d): 4158/65/42/0. Dispatching QA (game-level spike evidence required).

- 2026-12-08 — PT-7-p2-impl (task/PT-7-p2-impl @ ee01878): 1 failed (known r2 diff test), 4167 passed, 69 skipped, 42 xfailed. VERSUS_SPEC/GDD 'one hit' text and evaluation/monitors.py guard-hit metric still to update. Dispatching PT-7-p2-qa and LURK-SPK1-qa.

- 2026-12-08 — INT-76-fix (fix/INT-76 @ 19e85ed): 4159/67/41/0. Dispatching INT-76-qa.

- 2026-12-08 — PT-7-p2-qa (gate/PT-7-p2-qa @ 09ba565) REJECT: QA-PT7p2-1 major — 16 runs (D1-a/D1-c, weapon spk2/spk3) become time-up draws with 72–95 guard attacks: sweep knockdowns never cost a guard heart and the bots never lunge, so the guard rises forever. Everything else met. Intermittent test_broad_eval failure unverified. Design decision to Saad before Bug Fix cycle 1.

- 2026-12-08 — #282. INT-76-qa (gate/INT-76-qa @ 55f1f92) ACCEPT: 4159/67/41/0; Gate 3 passed. LURK-SPK1-qa (gate/LURK-SPK1-qa @ c0a1c42) ACCEPT WITH NOTES. Dispatching SPK4 (tech-lead) and LURK-SPK1-eval.

- 2026-12-08 — LURK-SPK1-eval (gate/LURK-SPK1-eval @ 566b18d) ACCEPT WITH NOTES: 2 spike deaths are lunge knockback onto spikes (engine as designed); suitable as TR-3 opponent. Gate 3 passed for LURK-SPK1; held for PR with TR-3 wiring (not merged, training opponent only).

- 2026-12-08 — PR #78 merged 90045f820f3cd872a0f8e1db1dd54a258773fc05 (carries #77 head 57498b5 — GitHub marked #77 merged — and the pickup engine change 16b85ff). VERSUS_REPIN e38c39c verified. Orchestrator error: closed #76 although its QA tests/reports (afa5da3, 5d55eec) were not in #78; reopened, merging after CI.

- 2026-12-08 — SPK4 (task/SPK4 @ 0b959f9): spk4 removes all guard loops (>30 attacks: 12 → 0; D1 draws → wins). Adds stance change before lunge (guards copy stance). New failure: spk2 test lists spk4 as non-existent → orchestrator ruled direct contradiction of #282 under #264.6; TL to change token to spk5 and rerun. Caveat: spk4 also lunges a disguised rival it saw knocked down (keys on figure kind). Gate 2 required (baseline change).

- 2026-12-08 — PR #76 merged a7f34ff77ed649a7889879c8b15b67356ffb643e (reviewed head 5d55eec; adds pickup QA tests and reports; CI green). Both #76 (5d55eec) and #77 (57498b5) heads now in experiment/scroll; VERSUS_REPIN e38c39c verified.

- 2026-12-08 — SPK4 token fix (task/SPK4 @ 5a278d5): 1 failed (known r2), 4216/69/50. Dispatching PT-7-p2-qa2 (cycle 1).

- 2026-12-08 — PT-7-p2-qa2 (gate/PT-7-p2-qa2 @ c86474b) ACCEPT WITH NOTES: QA-PT7p2-1 closed for spk4 (0 runs >30 guard attacks); 1 known failure; N1 stance change, N2 spk4 lunges risen disguised rival. Dispatching PT-7-p2-eval and INT-P2 in parallel.

- 2026-12-08 — INT-P2 (int/P2-on-scroll @ 4e4c229): 2 failed (HEAD-relative diff tests from SPK4/QA2), 4252/71/49; conflicts mechanical; VERSUS_REPIN → 5b7b54b. Orchestrator ruling: same pattern as INT-76 (#281) — pin task commit, not HEAD. INT-P2-fix dispatched.

- 2026-12-08 — PT-7-p2-eval (gate/PT-7-p2-eval @ f4402db) ACCEPT WITH NOTES (provisional): TR-2 greedy 0.402 → 0.438; uniform takes 879 → 336; N1 TR-2 sweeps a guard 20+ times in 9/800 sampled episodes (was 2), mostly time-up draws — consequence of #282 rule; spk4 no loops; N2 never occurred. Observed key paths a strict subset of base (to confirm it reflects fewer uniform takes, not a removed key). Gate 2 passed; awaiting INT-P2-fix QA, then PR. N1 to Saad.

- 2026-12-08 — #283. INT-P2-fix (fix/INT-P2 @ 872477f): 4254/71/49/0. Dispatching INT-P2-qa.

- 2026-12-08 — INT-P2-qa (gate/INT-P2-qa @ 8d183ae) ACCEPT WITH NOTES: 4254/71/49/0; schema unchanged vs 8babd41; risk: test_spk2_and_spk3_sources_are_byte_identical_to_the_prior_review still HEAD-relative. Gate 3 passed (QA, Gate 2 f4402db, #283). PR opened into experiment/scroll; awaiting Saad's merge approval.

- 2026-12-08 — #284. PR #79 merged 25f7f06 (merge commit; VERSUS_REPIN 5b7b54b verified). Killed abandoned wait loop pid 26018; only servers on reserved ports and IDE processes remain. Dispatching TR3-D6 (ml-agent) and DOCS-PT9 (tech-lead).

- 2026-12-08 — DOCS-PT9 (task/DOCS-PT9 @ 00312f8): 4260/71/49/0. Orchestrator: pending-note test contradicts approved rules → #264.6 change; revert OQ-5 in-row edit (Saad's voice). DOCS-PT9-r2 dispatched; then QA.

- 2026-12-08 — #285 recorded; DOCS-PT9-r2 in progress, then DOCS-PT9 QA and PR.

- 2026-12-08 — TR3-D6 (ml/TR3-D6 @ b4ba9a0): proposal ready; suite 7 failed (4 pins of unwired trainer — need Saad's route; 3 lurk QA tests fail at bare merge e367e7f). LURK-FINAL-qa dispatched. D6/D8/trainer route to Saad.

- 2026-12-08 — #286. Dispatching TR3-D6-r2 (ml-agent) and TR3-CRITERIA (eval). LURK-FINAL-qa running. Docs r2 running.

- 2026-12-08 — DOCS-PT9-r2 (task/DOCS-PT9 @ 11cdfb3); suite ran on dirty tree (3 T08 clean-tree failures), targeted 28 passed. Dispatching DOCS-PT9-qa.

- 2026-12-08 — #287 relayed to TR3-D6-r2 and TR3-CRITERIA.

- 2026-12-08 — LURK-FINAL-qa (gate/LURK-FINAL-qa @ 99a3090) ACCEPT WITH NOTES: all 3 failures stale (cause 0b628b2 guard combat, #278), lurk-spk1 0 crashes/fallbacks in 234 runs. The three assertion changes are applied on ml/TR3-D6 under #264.6 (documented), with independent QA in the launch gate. Lurk cleared for the TR3-CRITERIA protocol.

- 2026-12-08 — DOCS-PT9-qa (gate/DOCS-PT9-qa @ 73fe41a) ACCEPT WITH NOTES, 4260/71/49/0. N1: GDD:105 Saad decision row edited in place → DOCS-PT9-r3 restores it (#285); QA re-check then PR.

- 2026-12-08 — DOCS-PT9-r3 @ 143b3b3: decision row restored; 121/122 rows identical (Guards feature row descriptive). QA2 dispatched.

- 2026-12-08 — TR3-CRITERIA (gate/TR3-CRITERIA @ c85c081) ACCEPT WITH NOTES: TR-2 control 7,744 games, 0 errors/fallbacks; protocol manifest SHA-256 12478b09f36a093471d77a9a74304383a21c647b037614acd41afe3dab006790 (FROZEN). Notes: no out-of-sample start claim; 10 sampled seeds not 20; C5/C9 slack wide; C8 checks run at TR-3 time. Awaiting TR3-D6-r2, then launch QA + Eval on freeze commit.

- 2026-12-08 — TR3-D6-r2 (ml/TR3-D6 @ 70c991a): snapshot gate, N=2/K=15 stop, separate log keys, lock + lurk test updates, TR-2 hashes match; full suite not re-run after fixes. Dispatching TR3-LAUNCH-qa; Eval launch gate after.

- 2026-12-08 — DOCS-PT9-qa2 (gate/DOCS-PT9-qa2 @ cfcd3b6) ACCEPT, 4260/71/49/0. Gate 3 passed (docs-only, Gate 2 n/a). PR opened into experiment/scroll.

- 2026-12-08 — RC4 playtest (Saad): ../sm-play-rc4 @ 25f7f06, TR-2 254690a8, spk4; servers 8471 HvH / 8472 TR-2 / 8473 spk4. Issues 1, 1a, 2 logged (PLAYTEST-RC4-2026-12-08.md). RC4-TRIAGE (tech-lead, investigation only, brief 0cb4942) dispatched at Saad's request.
- 2026-12-08 — RC4-TRIAGE received (task/RC4-TRIAGE @ e831ad4; investigation only, report read by orchestrator). Issue 1: hit, heart loss and terminal on same tick; release frame 3 precedes art swing; options A epilogue (display), B THROW_RELEASE 3→4/5 (rule, pre-TR-3), C delayed drawn heart. Issue 2: flip→kick sequence is approved R-V10; look is display (pose snap, skipped frames); options 1 display, 2 rule, 3 art. Brief error: #261 is not dive kick (#250–#255, #260). Three decisions to Saad.

- 2026-12-08 — TR3-LAUNCH-qa (gate/TR3-LAUNCH-qa @ 3318747) ACCEPT WITH NOTES: 4337/71/49/0; TR-2 hashes reproduced; gate rejects all crafted snapshots; M1 two new files pinned by name only; M2 evaluation/controllers.py +8 lines (lurk factory) unlisted; workers=2 untested. Dispatching TR3-LAUNCH-eval.

- 2026-12-08 — freeze/TR3 @ 4912570 (70c991a + c85c081): manifest SHA unchanged; exactly the 3 expected file differences. TR3-LAUNCH-eval (gate/TR3-LAUNCH-eval @ cd19aad) ACCEPT WITH NOTES. Full suite on freeze: 1 failed test_eval_pt6_eval determinism test (passes alone ×2). Launch blocked pending FREEZE-TR3-qa.

- 2026-12-08 — FREEZE-TR3-qa (gate/FREEZE-TR3-qa @ c621b0c): F1 import-order monkeypatch clash between pt6_eval and tr3_criteria (introduced c85c081), not engine nondeterminism. Route: Bug Fix → QA → Eval re-freeze (new checksum, identical results) → launch report.
- 2026-12-08 — #288, #289. RC4-THROW and RC4-DK (tech-lead) dispatched in parallel. TR-3 launch BLOCKED until both pass QA, Gate 2 (AI re-evaluation under revised rules) and Saad playtest; TR-3 prep tasks continue.
- 2026-12-08 — RC4-THROW BLOCKED (task/RC4-THROW @ 8c0d253; no code): drawn strip index = frame-1, so release 4 draws index 3 (cocked back); forward swing index 4 needs THROW_RELEASE 5. #289 condition not met; options to Saad: 5 (rule), keep 4, or display re-index.

- 2026-12-08 — FREEZE-TR3-fix (fix/FREEZE-TR3 @ dd54d63): captures stack; 4358/71/49/0; hashes unchanged. Dispatching QA2 and Eval re-freeze in parallel.
- 2026-12-08 — RC4-DK submitted (task/RC4-DK @ 14e4f2a): 7 failed/4276/71/49 (4 from rule change in existing tests needing approval: t44 pins x2, pt6 spike landing, t41 driver; 3 unrelated: eval heldout on base, 2 T08 ledger under parallel load). 3 numbers, test edits and art look to Saad. Not yet to QA.

- 2026-12-08 — FREEZE-TR3-qa2 (gate/FREEZE-TR3-qa2 @ d6b1318) ACCEPT, 4358/71/49/0. Awaiting TR3-REFREEZE.

- 2026-12-08 23:35 — TR3-REFREEZE (gate/TR3-REFREEZE @ aa745eb) ACCEPT: control identical (7,744 games), manifest SHA c79332a35d4154ea379e9955366f842596886797a500a7b174b17b0dccf412ec (old 12478b09… in history); orchestrator verified 72/72 pinned files. Full suite on aa745eb, clean tree: 4358 passed, 71 skipped, 49 xfailed, 0 failed. Gate 3: launch-ready; awaiting Saad's explicit approval of aa745eb. No training run.

- 2026-12-09 — #290. PR #80 merged → experiment/scroll 1d2583d. TR-3 launch held: #289 conditions unmet (RC4-THROW blocked on Saad's THROW_RELEASE choice; RC4-DK awaiting Saad's 3 numbers, 4 test edits, art). aa745eb will need rebuilding on the final engine (TR-2 control re-measured, criteria re-frozen) once RC4 changes are accepted.
- 2026-12-09 — #290. RC4-DK-r1 and RC4-THROW-r1 (tech-lead) dispatched; orchestrator generating dive-kick art (PixelLab) for Saad look-check. TR-3 still blocked.
- 2026-12-09 — Dive-kick art NOT generated: PixelLab MCP tools are not loaded in this session (no API key in env, no script). Spec: docs/final/RC4_DK_ART_SPEC.md @ 14e4f2a. Awaiting Saad (reconnect PixelLab or provide strip).
- 2026-12-09 — Session restart interrupted RC4-DK-r1 (worktree .claude/worktrees/agent-a169127e82ced2383 @ baf6211, unpushed) and RC4-THROW-r1 (worktree agent-ac29deeda72ba998d @ 876d9a1 + uncommitted edits). Re-dispatched to resume in those worktrees. PixelLab tools still not loaded.
- 2026-12-09 — Resumed agents were sandboxed out of the old worktrees. Orchestrator pushed interrupted work: task/RC4-DK-r1 baf6211 (agent commit), task/RC4-THROW-r1 139fe5a (agent's uncommitted edits as labelled unreviewed WIP; no orchestrator code). Both tasks relaunched from those branches.
- 2026-12-09 — RC4-DK-r1 done (task/RC4-DK-r1 @ e1c061e): 4284/71/49/0 clean tree. t41 seed change evidenced (KICK in seed 0 ends game early; seeds 1,3 identical) not camera. 3 env failures = dirty-tree guard (#64). RC4-DK-qa dispatched. RC4-THROW-r1 still running.
- 2026-12-09 — RC4-THROW-r1 done (task/RC4-THROW-r1 @ bde708a): 6 shards sum 4290/71/49/0. WIP 139fe5a kept with death_age fix. EPILOGUE_TICKS 10. Legacy-bot release impact not measured (gap → QA). RC4-THROW-qa dispatched. RC4-DK-qa running.
- 2026-12-09 — RC4-DK-qa (gate/RC4-DK-qa @ d64250a) ACCEPT WITH NOTES: 4284/71/49/0 clean; 16 independent tests; minor ~10 px y gap first kick frame (art check); early press reach 3. RC4-DK-eval (Gate 2, targeted kick scenarios) dispatched. RC4-THROW-qa running.
- 2026-12-09 — RC4-THROW-qa (gate/RC4-THROW-qa @ 7cc6edf) ACCEPT WITH NOTES: 4 shards sum 4290/71/49/0; QA-THROW-1 minor (winner dropping in epilogue recorded as forfeit loss) → RC4-THROW-fix (bug-fix, cycle 1). Release 3→4: bots ±1 win; TR-2 0 throws on dev starts. RC4-THROW-eval dispatched in parallel. Integration needs combined VERSUS_REPIN.
- 2026-12-09 — RC4-THROW-fix (fix/RC4-THROW-c1 @ 461ee94): connection_lost no-op pause when engine terminal; targeted 46 passed; full shards only on dirty tree (3 dirty-tree-guard failures). RC4-THROW-fix-qa dispatched.
- 2026-12-09 — RC4-THROW-fix-qa (gate/RC4-THROW-fix-qa @ f5be954) ACCEPT WITH NOTES: QA-THROW-1 closed; clean shards 4303/71/49/0. New minor QA-THROW-FIX-1 (codeless lobby not reset after double drop in epilogue) → RC4-THROW-fix2 (cycle 2).
- 2026-12-09 — RC4-THROW-eval (gate/RC4-THROW-eval @ 6ac22f3) ACCEPT WITH NOTES: no display key in any observe()/legal/encoder; forced throws 340 hits both releases, 0 hit/miss flips; TR-2 identical 156/156; bots ±1 win. TR-2 has no THROW macro (CQ-1 → Saad). Gate 2 passed for throw; Gate 3 waits on RC4-THROW-fix2.
- 2026-12-09 — Duplicate decision number #290 found (TR-3 launch, 2b13d50; RC4, 09f102a). RC4 row relabelled #290-RC4; no content changed. experiment/scroll now 1d2583d (PR #80); RC4 branches based on 25f7f06 → integration onto 1d2583d plus combined VERSUS_REPIN; aa745eb freeze needs rebuilding on the final rules.
- 2026-12-09 — RC4-DK-eval (gate/RC4-DK-eval @ a0806b3) ACCEPT WITH NOTES: AI never kicks (no KICK macro; 1,794 legal opportunities, 0 chosen); 1,474 scripted kicks vs TR-2/bots; reach per #290-RC4.1; spikes/walls/gates correct; 224+208 standard games identical; obs unchanged. Notes: standing kick no longer hits 2 cells at mid/late press; TR-2 hit 70/96 vs 26/96. Gate 2 passed for DK. Saad: CQ-1 (THROW/KICK macros for TR-3), kick pool opponent.
- 2026-12-09 — RC4-THROW-fix2 (fix/RC4-THROW-c2 @ 98274fd): lazy lobby reset in join(); clean shards 4311/71/49/0. RC4-THROW-fix2-qa dispatched (cycle 2).
- 2026-12-09 — RC4-THROW-fix2-qa (d99855d) ACCEPT, 4315/71/49/0. Gate 3 PASS (gates) for RC4-DK and RC4-THROW; final approval pending art, integration QA, Saad playtest. RC4-INT (tech-lead) dispatched onto experiment/scroll 1d2583d.
- 2026-12-09 — RC4-INT (int/RC4-on-scroll @ 56f6712, work 81305ad): merges mechanical, VERSUS_REPIN 888172a; 1 failed/4369/71/49 — guard-hearts text test trips on eval harness self._hearts (name collision). RC4-INT-eval-fix (evaluation-specialist) dispatched.
- 2026-12-09 — RC4-INT-eval-fix (gate/RC4-INT-eval-fix @ 14fd665): 2-line rename; 4370/71/49/0 clean. RC4-INT-qa dispatched.
- 2026-12-09 — RC4-INT-qa (d312a56) ACCEPT; Gate 3 PASS (gates). RC5 playtest ../sm-play-rc5 @ d312a56, servers 8481 HvH / 8482 TR-2 / 8483 spk4 (PLAYTEST-RC5-2026-12-09.md). Awaiting Saad playtest, art, and answers on CQ-1 THROW/KICK macros, kicking opponent, standing-kick reach.
- 2026-12-09 — #291: THROW+KICK macros for TR-3, kicking opponent. TR3-ACT (ml-agent) and TR3-KICKBOT (tech-lead) dispatched from d312a56. TR-3 freeze aa745eb to be rebuilt after. RC5 playtest open.
- 2026-12-09 — TR3-ACT (ml/TR3-ACT @ b50bf5f): agents/rl/tr3.py, 11 slots, EncoderTR3 263 features, TR-2 files hash-pinned unchanged; 27 new tests. Suite at 4d997f3: 3 failed/4399 (1 fixed in b50bf5f; 2 existing pins contradicted by #291: no-KICK-in-agents, agents/rl byte-identical). Kicker hook pending TR3-KICKBOT. To Saad: mix (kicker 20), test-pin edits, knockdown reward credit, no warm start. Holding QA until KICKBOT lands and pins decided.
- 2026-12-09 — TR3-KICKBOT (task/TR3-KICKBOT @ cea972c): baseline-kick-v1 (spk4 + flip-kick executor), EXTRA_RIVALS only; 18 tests; 32 duels each: vs TR-2 24 kicks/22 landed, vs spk4 20/20, 0 fallbacks. Suite 4 failed/4389: test_dk3 no-KICK scan (contradicted by #291, same as TR3-ACT) + 3 heldout/T08 (dirty-tree guard pattern, unverified). Awaiting Saad on pin edits, mix, knockdown reward.
- 2026-12-09 — #292. TR3-ACT-r1 (ml-agent) dispatched: merge KICKBOT, wire pool (kicker 20/snapshot 25), metrics, narrow 2 pins, investigate 3 failures. Then QA, eval, freeze rebuild. TR-3 needs Saad's explicit approval of frozen commit+config.
- 2026-12-09 — TR3-ACT-r1 (ml/TR3-ACT @ 371df95, code 69c7b6a): 4427/71/49/0 clean single run. Mix 15/11/15/14/20/25. KickMeter (60-frame damage window, ML choice). 3 failures confirmed dirty-tree (#64). Third test narrowing (test_tr3_kickbot legacy-import test) outside #292.1 → Saad. Trainer wiring not yet done (later brief). TR3-ACT-qa dispatched.
- 2026-12-09 — TR3-ACT-qa (gate/TR3-ACT-qa @ 8220292) ACCEPT WITH NOTES: 4427/71/49/0 clean; legality and hidden-info probes OK; third narrowing flagged to Saad. TR3-ACT-eval (Gate 2, #292.4) dispatched.
- 2026-12-09 — TR3-ACT-eval (gate/TR3-ACT-eval @ e43afa6) ACCEPT WITH NOTES: no middle kicks = 6-frame cadence (no redesign); kicker 0 illegal in 7,326 decisions; kicker win rates 19–44%; 64 rival knockdowns of 558 attempts; TR-2 + 9 legacy controllers identical 1,152/1,152; no leak. D1 KickMeter disarms lost on reset → TR3-ACT-fix (bug-fix). Damage window: report 30 and 60. Gate 2 passed.
- 2026-12-09 — TR3-ACT-fix (fix/TR3-ACT-c1 @ 44fda47): idempotent per-tick hook; 4443/71/49/0 clean. Agent used a path-scoped git stash (shared stack) — noted. TR3-ACT-fix-qa dispatched.
- 2026-12-09 — TR3-ACT-fix-qa (acb9bd5) ACCEPT 4445/71/49/0. TR3-ACT Gate 3 PASS (gates). Next: TR3-WIRE.
- 2026-12-09 — TR3-WIRE (ml-agent) dispatched: acb9bd5 + merge aa745eb; vocab through trainer, kicker in pool/criteria, KickMeter 30/60, TR-2 control command, D6 command, manifest rebuild. No training.
- 2026-12-09 — TR3-WIRE (ml/TR3-WIRE @ 1d38538, code fc260b5): 4578/71/49/0 clean; manifest 49fc78f8… (provisional, control stale); D6 command drafted (tr3-run-1). Flags: 4th test narrowing (test_TR3_ACT_r1), guard-hearts allows 6 tools/rl paths, kicker 12th cell?. TR3-WIRE-qa and TR3-WIRE-eval (incl. TR-2 control re-run) dispatched.
- 2026-12-09 — TR3-WIRE-qa (gate/TR3-WIRE-qa @ 94692fc) ACCEPT WITH NOTES: 4578/71/49/0; TR-2 rollout hash identical; manifest reproduced 49fc78f8…. F1 (run --out resume/stale guard), F2 (no code guard vs existing D6 out dir) → TR3-WIRE-fix (bug-fix); manifest will change. Flags to Saad: test_TR3_ACT_r1 narrowing; guard-hearts 6 tools/rl paths.
- 2026-12-09 — TR3-WIRE-eval (gate/TR3-WIRE-eval @ 7234f00, pushed by orchestrator; worker had not pushed) ACCEPT WITH NOTES: RC4 TR-2 control 7,744 games, sha 846b67a4… (verified), 0 errors/fallbacks, W/L/D 4108/3353/283 vs 4110/3352/282; all nine thresholds identical. Kicker: train-only + reported ungated 12th cell recommended (TR-2 vs kicker 704 games, 157 knockdowns). Manifest must be regenerated from RC4 control (not provisional). C7 wording note. To Saad: kicker cell, control file pin, thresholds.
- 2026-12-09 — TR3-WIRE-fix (fix/TR3-WIRE-c1 @ 045545c): F2 guard in train_tr3.main, F1 _guard_out in tr3_criteria; 4611/71/49/0 clean; manifest 4b923791… (still provisional). TR3-WIRE-fix-qa dispatched.
- 2026-12-09 — TR3-WIRE-fix-qa (8fcc8a7) ACCEPT; 1 load-induced websocket timeout (passes alone). TR3-WIRE Gate 3 PASS (gates). Final freeze task held for Saad's 5 answers.
- 2026-12-10 — #293. TR3-FINAL (ml-agent) dispatched: final manifest on RC4 control, C7 wording, 12th ungated kicker cell, clean suite. TR-3 launch needs Saad approval of frozen config AND finished playtest.
- 2026-12-10 — #294 freeze review checks; #295 RC5 playtest PASSED. TR3-FINAL running. TR-3 launch needs explicit approval of frozen config.
- 2026-12-10 — TR3-FINAL (freeze/TR3-final @ 7996dc5, code 73ce79a): manifest c4a0034e… (orchestrator re-hashed: matches; control 846b67a4… and TR-2 254690a8… verified); 4630/72/49/0 (1 extra skip = report-command test before report existed). TR3-FINAL-qa brief committed; dispatch held briefly for Saad's restart window (PixelLab).
- 2026-12-10 — TR3-FINAL-qa ACCEPT (ab79d21) of 7996dc5; Gate 3 PASS. Frozen config presented to Saad; launch awaits explicit approval.

- 2026-12-10 — #296. TR-3 launched from ../sm-tr3-run @ 7996dc5 (clean; out dir absent; manifest c4a0034e… verified) with the exact §6 command; Chrome kept open at Saad's request, Token Meter closed. stdout ../tr3-run-1.stdout.log. One run; no auto-restart.

- 2026-12-10 03:35 — TR-3 run done: exit 0, time_cap 5111.8 s, 1722 updates, 27,552 episodes, 0 policy errors, 0 snapshots rejected; weights 7723bcee…7ab. In-run check vs baseline tuning 118/128. TR3-EVAL dispatched.

- 2026-12-10 — TR3-EVAL (gate/TR3-EVAL @ f511ea5) REJECT vs frozen criteria: C1 FAIL 146/256 (≥148), C5 FAIL 186 time-ups (≤71; 114 from lurk cells); C2–C4, C6–C9 PASS (C3 0 spike deaths). Kicker cell 672/704. Evaluation valid, no leak. TR-2 remains the game's AI. Policy decision to Saad.

- 2026-12-10 — #297. TR3-FT-PROPOSAL (ml-agent, proposal only) dispatched.

- 2026-12-10 — TR3-FT-PROPOSAL (ml/TR3-FT-PROPOSAL @ e5facd9): diagnosis = TR-3 rarely finds the lurker (58/64 greedy lurk games no sighting); time-up pays 0, engaging ≈ +0.03. Warm start actor + fresh critic (no optimizer state saved), 10 critic warm-up updates, new tools/rl_ft wrapper (no edits; manifest unchanged), lr 2e-4, 1,200 s seed 1, mix lurk 30/14/10/14/10/22, draw penalty −0.25. Cutoffs: approval 12-10 14:00, train start 22:00, eval start 12-11 06:00, Gate 3 verdict 12-11 12:00; else TR-2. To Saad.

- 2026-12-10 — #298. Kicker confirmed train-only (manifest) → mix unchanged. TR3-FT-IMPL (ml-agent) dispatched. Deadlines: train start 22:00, eval start 12-11 06:00, verdict 12-11 12:00.

- 2026-12-10 — TR3-FT-IMPL (ml/TR3-FT @ 4db0153, code c10be4a): 4663/72/49/0 clean; 33 tests; no existing files changed; command drafted. Dispatching TR3-FT-qa and TR3-FT-eval in parallel.

- 2026-12-10 — TR3-FT-eval (gate/TR3-FT-eval @ 41f1374) APPROVE wiring with conditions C-1 (approval quotes commit + sha256 of train_tr3_ft.py), C-2 (C7 uses FT_MIX), C-3 (any rejection/error = result, no retry). Awaiting TR3-FT-qa.

- 2026-12-10 05:27 — TR3-FT-qa (gate/TR3-FT-qa @ 8d6a8de) ACCEPT, 4664/71/49/0 + 10 QA tests. Gate 3 PASS. Frozen commit 4db0153 (code c10be4a); train_tr3_ft.py sha256 184a1f9c7098be560bb26e4605c931d61840bc5f9abe51cd62a9519f7f5f4cc7; manifest c4a0034e… verified. Run worktree ../sm-tr3ft-run prepared (clean except copied TR-3 weights 7723bcee… at tools/rl/logs/tr3-run-1, out dir absent). Awaiting Saad's approval.


## TR3-FT run (2026-12-10, #299)
Launched 11:24 at 4db0153 in ../sm-tr3ft-run; exit 0 at 11:44, time_cap, 1206.5 s. 423 updates, 6768 episodes, 787,301 steps (~650 steps/s). 0 policy errors, 0 snapshots rejected. Weights 4ce94660…76af. Final check 122/128 vs tuning baseline. Opponents: lurk-spk1 2065, 4-spk1 995, weapon-spk4 947, disguise-spk1 666, kick 666, snapshot 1429. Training time-ups 3117/6768; first-100-updates 45.4% vs last-100 47.5%; lurk 1794/2065. Load ~3.4 at start. Next: TR3-FT-RESULT-EVAL (evaluation-specialist).

## TR3-FT-RESULT-EVAL (2026-12-10)
Gate 2 report gate/TR3-FT-RESULT-EVAL @ 8664d9b, read by orchestrator. Verdict REJECT: C1 146/256 (<148), C5 180/704 (>71); C2, C3, C4, C6, C7 (FT_MIX), C8, C9 pass. 8,448 games, 0 errors/fallbacks. Lurk cells: 114 time-ups (same as TR-3); sighting 0.125; WAIT 41% vs lurkers. Per #298 TR-2 remains fallback; policy selection is Saad's (cutoff 12-11 12:00). Original TR-3 REJECT preserved (gate/TR3-EVAL @ f511ea5). Note: test_TR3_FT report-command test fails only when a finished run folder is present in the worktree (environmental). No further fine-tuning without approval.

## P02-TR3-BUILD (2026-12-10, #300) — Gate 3 PASS
Build task/P02-TR3-BUILD @ e7a3145 (code a116662). Gate 1 QA ACCEPT WITH NOTES (gate/P02-TR3-BUILD-qa @ c608b65; suite 4644 passed/71 skipped/49 xfailed; headless Chromium page clean). Gate 2 ACCEPT WITH NOTES (gate/P02-TR3-BUILD-eval @ a013464): shipped TR-3 vs evaluated TR-3, 768 games, 45,176 picks, 0 mismatches, 0 errors/fallbacks. All three reports read by orchestrator. TR-2 remains default and immutable. Launch: `SM_RIVAL=tr3 uv run --frozen python -m server --port 8791 --rival ai --playtest`. Not merged; playtest-ready for P02 12-11 pending Saad's edits to drafts/P02-P03-PLAYTEST-DRAFTS.md. Notes: runtime rebinding in sm_playtest.py (freeze workaround); stray root rival.json would select TR-3; bad SM_RIVAL fails at import web.

## P02 setup (2026-12-10, #301)
Worktree ../sm-play-rc4-tr3 @ e7a3145 (detached; no rival.json found). Server: `SM_RIVAL=tr3 uv run --frozen --extra online python -m server --host 127.0.0.1 --port 8791 --rival ai --playtest --neutral` (the online extra is required). manifest weights_sha256 = 7723bcee…7ab locally and via Cloudflare quick tunnel an address omitted from this record (G5-V2) (temporary account-less URL; changes on restart). Awaiting Saad's remote-browser smoke test before invitations.

## TR-3 finalized (2026-12-11, #302, #303)
Saad smoke-tested the remote build and approved TR-3 as the AI trained rival. PR #81 merged into experiment/scroll as f3fe8e1 (merge commit; parents 1d2583d + e7a3145; tree identical to the reviewed e7a3145; TR-3 weights sha verified). TR-2 stays the default without SM_RIVAL and remains the immutable fallback. Safeguard: P02 (12-11) and P03 (12-12) can still return the policy to Saad under #235. main untouched. Playtest server on 8791 plus the tunnel are still running from ../sm-play-rc4-tr3.

## G4 Gold preparation (2026-12-12)
- Saad: fresh audit, Cloudflare default to main, session evidence, then the G4 Gold preparation package (drafts first). Hard limits restated: no merge to main of gameplay, official push, gold tag, production deploy, paid calls or final Student decisions without Saad.
- Session evidence 22–28 committed to main (6535002); scan 0 findings.
- Cloudflare default: task/cloudflare-default 70ed1e2; local full suite 50 failed/2403 passed (local git-ignored playtest traces); clean-worktree verification running before merge.
- Running: G4-AUDIT-2 (requirements-auditor, brief e6e22d9, scope extended per Saad: GDF reader, official repo, matrix PASS/PARTIAL/MISSING/UNVERIFIED); G4-DRAFTS (tech-lead, brief 4f55349, branch release/G4-gold). Next: docs package + recording script on release/G4-gold after both reports, then QA.
- G4-AUDIT-2 received (audit/G4-AUDIT-2 @ 9a3bbaf), read in full by orchestrator. Key: graded build (scroll f3fe8e1) on neither main nor official (939a445); TR-3 opt-in only (TR-2 default) vs #302; no P02/P03 record, 1 external player; no origin note committed; R-C unapplied (agents/qa.md:44); no tag; official/Pages/local = three different builds. Auditor's main run 2 failed (wall-clock probes) / 2310 passed. Awaiting Saad on build route + default rival before the docs package brief.
- Cloudflare default (task/cloudflare-default 70ed1e2) NOT merged: clean-worktree full suite 4 failed/2390 passed/11 skipped/5 xfailed. Regression: tests/test_gate_t13_qa_online.py::test_cli_process_two_scripted_clients_real_clock_and_trace_dir spawns `python -m server` without --lan, so the new default starts a real cloudflared tunnel in the test (network in tests) and the websocket closes 1001; passes 2/2 with main's server/__main__.py. Other 3 failures are wall-clock probes also failing on main (audit §6). Fix needs Saad: add --lan to that existing test, or a launcher change. Branched to Saad's approvals packet.
- Running: G4-DRAFTS (release/G4-gold), TR3-DEFAULT (task/TR3-DEFAULT), G4-DOCS (release/G4-docs).
- G4-ART-SCOPE received (audit/G4-ART-SCOPE @ 28cbd71): no course/scope-lock requirement for new dive-kick art; Saad's #288/#289/#290.3 do require it. New art exists (art/RC4-DK-ART 769f5bc; fix/RC4-DK-ART-c1 2735527, qa2 pending, run from Saad's parallel session). Recommendation to Saad: ship it into the integrated RC if qa2 + clean suite + desktop smoke pass; else old strip with a waiver of #290.3 as a known limitation; record his art acceptance as a dated decision. RC4-DK-ART joins the RC inputs.
- G4-LIVE-PLAN received (eval/G4-LIVE-PLAN @ a0e21a2; plan only, nothing run). Recommends A: local repeated tuning suite on the integrated RC (138 rows, ~10 min est., $0; regression/integrity, not strength). B: paid LLM smoke, planning ~$0.28–0.55 (likely <$0.10; price from agents/providers.py 2026-10-26, to be re-checked), needs Saad + key. C: H7 once, hold until RC+weights frozen and separately approved. Open question for Gate 2: is TR-3 inference deterministic (greedy)? Into approval packet.
- G4-KIT received (release/G4-kit @ 8858436); QA dispatched (brief 2db3147).
- G4-LIVE-NEED received (audit/G4-LIVE-NEED @ 5849247): no source names an LLM or paid call; GDF "bounded live trials for current model behavior" read as fresh run of shipped model. Recommends skip B, run A on RC with disclosure block (PPO, local, cost N/A, legacy LLM last run 2026-10-26, A not strength evidence); optional staff question. Into packet.

## RC4-DK-ART (2026-12-12, #290-RC4.3) — Gate 3 PASS
Saad accepted PixelLab dive-kick strip (2 generations). art/RC4-DK-ART @ 769f5bc QA REJECT (F1 stale MANIFEST.tsv, gate/RC4-DK-ART-qa @ af93fc3); fix/RC4-DK-ART-c1 @ 2735527; QA ACCEPT gate/RC4-DK-ART-qa2 @ 77e19d3 (4653 passed/71 skipped/49 xfailed, clean tree). All reports read by orchestrator. PR into experiment/scroll opened; merge awaits Saad. Runtime models verified (REVIEW_LOG).
- Checkpoint (usage limit): Gate 3 PASS for G4-KIT, G4-DRAFTS, G4-DOCS, Cloudflare+CF-c1 (merge held per #311). Still running: TR3-DEFAULT (tech-lead, task/TR3-DEFAULT) → then QA + Gate 2. Next: integrated RC branch (scroll f3fe8e1 + TR3-DEFAULT + CF-c1/cd8f3c6 + G4-docs f9fc812 + G4-kit 32aaec0 + G4-gold 500e9d0 + RC4-DK-ART if qa2 passes), resolve [depends on] markers and G4-DOCS F1/F3/F4/F5, full suite + browser smoke, local regression suite A (#312), then consolidated approval packet.
- RC4-DK-ART (Saad's parallel orchestrator session): Gate 3 PASS (2293cc2); PR #82 fix/RC4-DK-ART-c1 2735527 → experiment/scroll, OPEN, mergeable; merge is Saad's. Clean-copy suite 4653/71/49/0 (that session's QA). Joins the integrated RC as an input (G4-ART-SCOPE condition met for qa2 + clean suite; desktop/browser in-game capture still unchecked). That session left undone: verify_models, its REVIEW_LOG row, its session-evidence record. Rebuild risk: tools/build_generated_art.py restores the old 6-frame strip.
- TR3-DEFAULT: still running; branch not yet pushed.

- 2026-12-12 — PR #82 merged into experiment/scroll by Saad's instruction ("Merge it") as 967f9d9 (merge commit). #290-RC4.3 dive-kick art done. main untouched.
- #313: PR #82 merged by Saad → experiment/scroll = 967f9d9. RC base = 967f9d9. TR3-DEFAULT (based on f3fe8e1) will be integrated onto it.
- TR3-DEFAULT received (task/TR3-DEFAULT f6f2165 code, 1c28441 report; base f3fe8e1): new tests 14 green; full suite 58 failed/4590 passed (3 hanging tests deselected) — all failures are existing tests pinning TR-2. Classified (a) TR-2 identity/parity (keep assertions, add tr2 fixture) vs (b) runtime default (update); exact edits verified in a scratch copy (335 + 111 passed). Option B (autouse legacy-TR-2 fixture) offered; tech-lead recommends explicit edits. Orchestrator concern for Gate 2: TR-3 policy catches its own inference error and returns WAIT, so the versus runner records it as a controller answer, not "source": "fallback" — conflicts with #311 item 3. Blocked on Saad's test-edit approval.
| 2026-12-12 | TR3-DEFAULT closed at Gate 3 (0de32d6; QA fe6d197; eval 7914c82). FB-COUNT-c1 in progress. Next: RC integration on experiment/scroll 967f9d9. Nothing merged. |

- 2026-12-13 — Release PR #83 opened (pre-approved; Saad: "Approve opening the pull request"). Head release/G4-RC-pr 5c1480f = RC 02b58ac + main merged; every code path taken from 02b58ac (diff vs 02b58ac: docs/final/orchestration/**, docs/agent-sessions/README.md, docs/final/EVIDENCE_INDEX.md only). Unexpected: main 31acb03 ("orchestration: #315 fallback labelling option B") carried ungated code (play.py, web/*.js/html, 2 tests); not carried; merging #83 replaces it. CI run 49087132956: smoke pass; pytest 3.11 and 3.12 FAIL, each 1 failed/4744 passed/72 skipped/49 xfailed: tests/test_tr3_default.py::test_the_server_entry_point_loads_tr3_by_default — SystemExit 2, "cloudflared is required for public play" (runner has no cloudflared; test calls main without --lan). Environment-dependent test defect, missed locally because cloudflared is installed. Release blocker; fix needs Saad's approval to edit an existing test, then Bug Fix → QA. Not merged.
- 2026-12-13 #329: 31acb03 excluded from Gold, archived at branch archive/G4-excluded-31acb03 (31acb03). Dispatched G4-CI-c1 (bug-fix, fix/G4-CI-c1) and G4-POST-c1 (tech-lead, docs/G4-POST-c1), both from release/G4-RC-pr 5c1480f; then QA on the combined head, then PR #83 CI.
- 2026-12-13: PR #83 CI green at b162b76; awaiting Saad's merge approval (step 5/6).
- 2026-12-13 #332: PR #83 merged, D = 58b2561 (head b162b76 confirmed, CI green, merged tree differs from head only in orchestration records). Pages run 49092236830 success; deployed artifact = build 140aa513, game.zip c5e16318…, weights 7723bcee… (TR-3), identical to clean local build of D and to the RC record. RELEASE SEQUENCE STOPPED at step 7: public URL fails. Pages cname shadowmasque.com, https not enforced; saadsatter.github.io/shadow_masque/ → 301 to http://shadowmasque.com/; shadowmasque.com is NXDOMAIN at 8.8.8.8 and whois "No match" (not registered). Pre-existing (CNAME since 2865ad9), not caused by D. No rollback: deployed build is correct, rollback would not restore reachability. Assets not built. Awaiting Saad.
- 2026-12-13: hosting corrected (#333); ALIGNED at 57876c5; assets built locally (scratch, unpublished); docs PR #84 open. Pending Saad: PR #84 merge, Gold tag + GitHub release, official push/tag, Gold request.
- 2026-12-13: gold tag + dev release published (G eb997e6). Final official dry run on gold running. Pending Saad: official push/tag, Gold request.
- 2026-12-13 #337: official PR https://github.com/columbia-university-ai-games/final-saadsatter/pull/7 (release/g4-gold 5092a46, base 939a445) opened; awaiting official CI.
- 2026-12-13: official PR #7 CI pass (run 49096167836); merged → M f5c2cc0 (tree ff9082f = dry-run tree). Official identity QA dispatched; tag pending its ALIGNED.
- 2026-12-13: official publication complete: PR #7 merged f5c2cc0, tag gold. Next: discussion-post final draft + Gold request draft (G4-FINAL-DRAFTS). Gold request pending Saad.
- 2026-12-13 #338: release complete and frozen. Drafts on docs/G4-FINAL-DRAFTS badef58 with Saad. Remaining (Saad): recording, posting post + Gold request, Braintrust replies, session-evidence records.

## 2026-12-13 — Workflow concluded (#344)

Documentation published (dev `dd003b9`, official `17863b3`); Gold tags and release unchanged. Handoff for the standalone session: `docs/final/orchestration/G4_FINAL_HANDOFF.md`. No further production-agent work is authorized.
