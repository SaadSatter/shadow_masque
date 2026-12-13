# G4 consolidated approval packet (final)

Orchestrator record, 2026-12-13 (decisions #326, #327, #328). It replaces the working copy of 2026-12-12.
- Nothing in this file approves a release action.
- Merge, deployment, official synchronization and the Gold tag wait for Saad's explicit approval.
- Values I checked myself in this session are marked **(orchestrator-verified)**.

## 1. Final release commit and weight hashes

| Item | Value |
| --- | --- |
| Final release commit (dev repo `SaadSatter/shadow_masque`) | `release/G4-RC` @ **`02b58ac78c8c20be5e59475a2a4b13ab8a81fea2`** |
| Clean full-suite commit | `40f5560` (see "Why the 40f5560 suite result applies" below) |
| Base | `experiment/scroll` 967f9d9 (dive-kick art, #313) |
| TR-3, the shipping default | `rival_weights/tr3-run-1.json`, sha256 `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab` **(orchestrator-verified at 02b58ac)** |
| TR-2, the immutable, selectable alternative | `agents/rl/weights/ppo-scroll-run-3.json`, sha256 `254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab` **(orchestrator-verified at 02b58ac)** |
| Failed-decision fallback | deterministic WAIT, labelled `"source": "fallback"`. The count is `failed_decisions`; `trace["fallbacks"]` is the raw diagnostic list |

**Why the 40f5560 suite result applies to 02b58ac.**
- `git diff --name-only 40f5560 02b58ac` lists only Markdown files and `agent-config.json` **(orchestrator-verified)**:
  - `README.md`, `docs/final/{CONFIGURATION,GAME_MODES,GDD,RL_POLICY,TRACKER,G4_RECORDING_SCRIPT,G4_DISCUSSION_POST}.md`;
  - the signed packet and the Tech Lead report.
- None of these paths changed: `pop/ agents/ server/ web/ tools/ tests/ evaluation/ rival_weights/ sm_playtest.py play.py pyproject.toml uv.lock .github/`.
- `agent-config.json` is descriptive only.
  - The one code reference to it is `tests/test_orchestration_config.py:136` (a test); no game, server, web or evaluation code reads it **(orchestrator-verified by `git grep`)**.
  - The diff changes only three description strings (`status_note`, `weights`, `fallback`).
- The nine doc-consistency test files covering the changed docs: `132 passed, 3 skipped` on 02b58ac (Tech Lead).

**Preserved (orchestrator-verified at 02b58ac):**
- T1, T2 and T3 appear in the packet verbatim, every paragraph.
- T4 is verbatim except paragraph 3's first sentence, which is Saad's signed replacement (#325), present verbatim.
- Evaluation files differ from 967f9d9 only by additions: the 15 TR3-EVAL files, blob-identical to f511ea5 (Gate 2). No modified or deleted evaluation file, no threshold change.
- Both weight hashes are as above.

## 2. Gate verdicts and test results

| Task | Gate 1 (QA) | Gate 2 (Evaluation) | Gate 3 |
| --- | --- | --- | --- |
| TR3-DEFAULT (TR-3 default, TR-2 selectable, labelled WAIT on TR-3 error) | ACCEPT WITH NOTES fe6d197; 4651 passed, 0 failed | PASS-with-notes 7914c82: shipped default byte-identical to the evaluated TR-3 | PASS with notes, closed |
| FB-COUNT-c1 (Bug Fix: one failed decision counted once) | ACCEPT WITH NOTES 938f5c7; 4666 passed, 0 failed | PASS-with-notes 7fe0c05 | PASS with notes, closed |
| Cloudflare launcher + CF-c1 | ACCEPT cd8f3c6; 2402 passed | n/a | PASS with notes 943ddb5 |
| G4-DOCS, G4-KIT, G4-DRAFTS (+c1, r2, r3) | ACCEPT / ACCEPT WITH NOTES | n/a | PASS (r3 applied Saad's sign-off) |
| **G4-RC (integrated)** | **ACCEPT WITH NOTES** 2770ec4. **Release suite at 40f5560, fresh clean worktree, online+train+play extras: `4745 passed, 72 skipped, 49 xfailed, 13 warnings in 1093.78s` (0 failed).** Accepted by Saad (#327) | **PASS-with-notes** 5951fbb: Evaluation A driver re-run reproduced; TR3-EVAL blob-identical; signed T4 figures match f511ea5 | **PASS with notes** (this packet). No release blocker |

QA notes, all resolved by the docs-only commits f6f1203 and 02b58ac:
- N1: signed T4 now in the packet.
- N2: TR-2 relabelled as the selectable alternative.
- N4: the TR3-EVAL location is now correct.
- N3: T4's "passed seven of nine criteria" is accurate; it is Saad's text and stays.

Launch check at 02b58ac (#327), Tech Lead, real output:
- `SM_RIVAL=tr2 env -u SM_RIVAL uv run --frozen python -c "import sm_playtest; print(sm_playtest.install()); from agents import modes; print(modes.verify_shipped())"` printed `tr3` and `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab`.
- With `SM_RIVAL=tr2` left set, the same command printed `tr2` and TR-2's hash. That is why the recording uses `env -u SM_RIVAL`.
- `play.main(["--mode","ai","--placeholder"])` under `env -u SM_RIVAL`, run with the SDL dummy driver and no window, built `agents.rl.tr3.Tr3MacroController`.
- Shot-3 / README fallback command (seven test ids): `8 passed in 3.96s`.

## 3. Evaluation A: results and limitations

Run on 374d911 (code identical to 40f5560 and 02b58ac for `agents/ evaluation/ tools/eval`). Local, $0, no provider call.

| Run | Rival in the M seat | Rows | Aborted | Fallbacks / policy errors | Terminations | Replays |
| --- | --- | --- | --- | --- | --- | --- |
| As specified (`tools/eval/run_versus_suite.py --split tuning --configs MvS,SvM --trials 3`) | legacy ppo-run-1 (80e4a110, encoder-invalid), **not TR-3** | 72 | 0 | 0 / 0 | 20 won:A, 20 won:B, 32 time-up | 72, 0 mismatches |
| Default rival (`tools/eval/run_default_rival_suite.py`, same plan) | TR-3 `ppo-tr3-7723bcee` | 72 | 0 | 0 / 0 | 21 / 21 / 30 | 72, 0 mismatches |

Gate 2 re-ran the TR-3 run at 40f5560 and reproduced it exactly.

Limitations, to be stated wherever Evaluation A is cited:
- It is **regression and integrity evidence, not independent evidence of TR-3's strength.**
- The plan yields 72 rows. The earlier figure of 138 was planning arithmetic and is withdrawn.
- Scenario `success` flags were 20/72 (legacy) and 3/72 (TR-3). They are development task metrics, not TR-3 criteria, and no conclusion is drawn from them.
- The TR-3 record stays **REJECT**: C1 146/256 vs ≥148 and C5 186 vs ≤71, 7 of 9 criteria (f511ea5). TR-3 ships by Saad's documented exception (#300, #302; T4 signed #325). Thresholds are unchanged.
- "Higher win rate" is a point estimate; the Wilson intervals overlap (Gate 2 N3).
- There are no unseen-start or held-out results: H7 is held (#312 C).
- Option B (the legacy LLM smoke) was skipped, with a disclosure block (#312, G4-LIVE-NEED 5849247). No paid call was made.

## 4. Release archive reproducibility and deployment alignment

**Web build, rebuilt twice per commit.** The Tech Lead built it at 374d911, 41c6839 and 51635df; QA built it at 40f5560. Every build was identical:

| Build | `manifest.json` build | weights | `game.zip` sha256 |
| --- | --- | --- | --- |
| Default (TR-3), what `pages.yml` builds | `140aa513` | 7723bcee… | `c5e1631847139efb1be53c1410120dede76adc9368cc2a993ae29fd78538ba67` |
| `--rival tr2` | `9e5bdf8b` | 254690a8… | `5d62aed9f712a6c4be75df0444bbe2180b04fb299d4fa231894b280d631edd2a` |

`02b58ac` changes no web, tool or weights file, so these values carry over.

**Source archive:** `git archive` gave `230f5ee4…` on 51635df, built twice, identical. It changes with every commit, so it is rebuilt on the Gold commit `D`.

**Alignment:**
- `pages.yml` builds `tools/web/build.py`, the TR-3 default.
- RELEASE_ALIGNMENT, the README hashes and QA's rebuilds agree.
- The README launch lines need no `SM_RIVAL` to get TR-3.
- The recording uses `env -u SM_RIVAL`.
- One rival per server process is intentional and documented (ONLINE_PLAY, CONFIGURATION). Three simultaneous AI rooms all ran TR-3.

**Not yet aligned** (it cannot be until Saad approves steps 5, 9 and 11):
- The official repo is still the G2/G3 snapshot (939a445).
- Pages still serves the old `main`.
- No tag or release exists.

**Not verified:**
- whether `shadowmasque.com` (CNAME) serves Pages;
- browser (Pyodide) latency;
- a two-machine online duel;
- GitHub CI on the RC, which first runs on the PR (step 2).

## 5. G4 requirements mapped to evidence (FINAL_REQUIREMENTS section 6, G4)

| Requirement | Evidence | Status |
| --- | --- | --- |
| End-to-end playable game | Browser smoke: full games vs TR-3, TR-2 and the baseline, no console errors (G4-RC report section 3); P02 played the TR-3 build (Saad's record) | Met on the RC |
| Deployed in-game AI | TR-3 default in `play.py`, server and web build; hashes above | Met on the RC; **deployment pending step 5/6** |
| Deterministic fallback | Labelled WAIT; forced TR-3 failure counted 1 in pygame, server, trace and runner, play recovers; shot-3 command `8 passed` | Met |
| CI evidence | Dev CI workflow; local release suite 4745 passed. **No GitHub CI run on the RC yet** | Gap until the PR CI run (step 2) |
| Replay instructions | README replay block; Evaluation A 72/72 replays match | Met |
| Archived runnable release | Reproducible `game.zip`; source archive procedure | **Gap: no tag or release yet** (step 9) |
| Final dated GDD/config update | GDD and CONFIGURATION G4 "Changes since" blocks, conditions resolved against the code | Met on the RC |
| Executable extension and complete manifest | `.claude/skills/*`, `agent-config.json` | Met (G4-AUDIT-2) |
| Three production agents | Validator in a read-only official clone: `agents=3 origin_notes=1`, no warnings; `PRODUCTION_AGENTS.md` draft | Met on the RC; **official push pending** |
| Evidence-backed origin note | Bug Fix and ML notes with T1/T2 (signed), T41/T20 and ML-1/ML-2 links | Met; official copy pending |
| Three-role chain, two handoffs | T43: Tech Lead → QA → Bug Fix → QA (da00e71, 91aaa92, a518c71, ec1267c). Also this session: TR3-DEFAULT QA → FB-COUNT-c1 Bug Fix → QA → Gate 2 | Met; Bug Fix is not representable in the course tool (companion `external-agents.md`) |
| Handoff-driven revision | R-C applied to both QA files (83f0cad), rationale T3 signed, image check 8a38361 | Met on the RC |
| Student decisions | Packet fully signed 2026-12-13 (#324, #325) | Met |
| Fuller live suite | Evaluation A (local; regression only); B skipped with disclosure; H7 held | **Partial, disclosed.** No repeated live-model suite |
| Revised-encounter playtest (between G2/G3 and G4) | G4-AUDIT-2 9a3bbaf mapping | Per audit; not re-audited this session |
| Post-Alpha release playtest, triage, verified fixes | P02 (2026-12-11, external, consented, triage table in Saad's record; launch record committed) | **Partial: P02 did not verify a corrective change; P03 not held** |
| Two distinct external players across gates | 2026-11-27 XGJT (G2/G3) + P02 | Met |
| Graded version on `main` before the recording deadline | — | **Gap: pending Saad's merge approval (step 5)** |
| 3–5 minute recording | Final script (section 8) | **Not recorded yet** |
| Three Braintrust replies before class | No record in the repository | **Unknown; Saad's** |

Other open record-keeping:
- The session-evidence record for this orchestrator session is not yet written.
- The duplicate cb3e2471 record (`evidence/session-cb3e2471` vs record 26) is not reconciled.
- Saad's dive-kick session still lacks verify_models, its REVIEW_LOG row and its session record.

None of these block the release; they are G4 evidence hygiene.

## 6. Accepted defects and release limitations (proposed for Saad's acceptance; the signed packet section 6.2 is the student version)

1. TR-3 evaluation REJECT: C1 146/256 vs ≥148, C5 186 vs ≤71. Excessive avoidance and time-up draws are a known balance limitation. Ships by exception (#300, #302, T4).
2. No unseen-start or held-out evidence (H7 held). Evaluation A is regression only, and its win-rate claim is a point estimate.
3. One rival per server process. All online AI rooms share it; it is chosen at server start with `SM_RIVAL`.
4. The hosted page's rival is fixed at build time. The page cannot switch TR-3 and TR-2; the baseline stays selectable.
5. The browser console logs raw diagnostic entries (2 per failed TR-3 decision). The authoritative count is `failed_decisions`. Labels stay honest (#88).
6. Unmeasured: browser latency, a two-machine online duel, and the CNAME.
7. The dive-kick timing test failed once, unexplained (F2, minor). It passed 20/20 under load and in every later full suite.
8. The image pre-commit hook is opt-in per clone; CI enforces only the `--tracked` check.
9. The browser smoke used playwright-core 1.63 from outside the repository, not the pinned 1.49.1.

Resolved (not defects):
- the dive-kick art (#313);
- the fallback double count (FB-COUNT-c1; verified integrated, 4745 passed).

## 7. Exact release sequence (every step marked APPROVAL needs Saad's explicit word)

`D` is the merge commit on dev `main`. It differs from 02b58ac, so identity is re-checked on `D`.

| # | Step | Who | Approval |
| --- | --- | --- | --- |
| 1 | Open PR `release/G4-RC` (02b58ac) → dev `main`, with the decisions in the description. Expect docs conflicts with main's orchestration records; resolve keeping both, no behaviour change. GitHub CI runs on the PR | orchestrator via tech-lead | pre-approved (PR) |
| 2 | Wait for PR CI green on Python 3.11 and 3.12; record the run URL and the result line. A red run is a release blocker and goes back to the gates | QA | none |
| 3 | `git diff --name-only 02b58ac <PR head>` limited to orchestration and docs records; if code differs, QA re-runs the full suite on the PR head | QA | none |
| 4 | Decide recording source: record from a local clean checkout of the PR head before merge, or after step 5 from `D`. Both are the same code if step 3 holds | Saad | decision |
| 5 | **Merge the PR into dev `main`** (merge commit, no squash, no force-push) → `D` | Saad | **APPROVAL: merge** |
| 6 | Pages deploys automatically on that push (`pages.yml`). **This is the production deployment.** Rollback: revert the merge commit on `main` (Pages redeploys the previous build) | automatic | **APPROVAL: deploy (same act as step 5)** |
| 7 | Build-identity check on `D` (RELEASE_ALIGNMENT block): local build `140aa513` / `c5e16318…`, hosted `manifest.json` build equal, weights 7723bcee…, `install()` → `tr3`; prints `ALIGNED` | QA | none |
| 8 | Release assets on `D`: `game.zip`, `shadow-masque-<tag>-source.tar.gz` (`git archive D`), `SHA256SUMS`, release note (D, build hash, zip hash, weights hash, CI URL, suite line, fallback command and result, accepted defects, TR-3 REJECT and exception) | tech-lead | none (local) |
| 9 | **Annotated Gold tag on `D`** (name chosen by Saad) and the GitHub release with the assets | Saad | **APPROVAL: Gold tag, publish** |
| 10 | Official dry run: scratch clone of `final-saadsatter`, copy `D` into `game/`, apply `drafts/official/` (qa.md R-C, other-roles `bi`/`release`, `external-agents.md`, origin notes, handoffs), `python -m team validate` and `render` (expect `agents=3 origin_notes=1`, no warnings), the official fast CI subset locally | tech-lead + auditor | none (scratch) |
| 11 | **The one official push:** PR into `final-saadsatter` `main` with `game/` = `D` and the team files; merge after official CI is green; the same tag on the official repo | Saad | **APPROVAL: official push, official tag** |
| 12 | Official identity check (`diff -rq` dev tag vs official `game/`, then the build-identity block); prints `ALIGNED` | QA | none |
| 13 | Gate decisions issue #1 (official): Saad posts the Gold request (packet 6.5, student → instructor) naming `D`; the recording link; Braintrust replies | Saad | **APPROVAL: Gold request** |

If step 11 cannot be completed, the official repo stays at 939a445. Never push part of the G4 build. Deadline: Mon 2026-12-14 23:59 ET (#215); confirm it in the course schedule. The deadline is not a reason to skip a check (#322).

## 8. Final recording script and discussion post

Both files are on `release/G4-RC` @ 02b58ac:
- `docs/final/G4_RECORDING_SCRIPT.md` (8 shots, 4:45);
- `docs/final/G4_DISCUSSION_POST.md`.

The two command cells were approved in #327.

Recording script setup:
- Row 1: `unset SM_RIVAL`, then `env -u SM_RIVAL uv run --frozen python -c "import sm_playtest; print(sm_playtest.install()); from agents import modes; print(modes.verify_shipped())"`. It must print `tr3` and `7723bcee…7ab` before recording.

Shots:
1. Title card, naming the commit (fill in `D`).
2. A full game, `env -u SM_RIVAL uv run --frozen --extra play python play.py --mode ai`. Keep any waiting or time-up in the cut, and name it as the known weakness.
3. Forced fallback, the seven-test command (`8 passed`). Say: "The shipped TR-3 errors, the seat gets WAIT labelled `source: fallback`, play continues, and `failed_decisions` is the authoritative count, 1 per failed decision."
4. P02, from Saad's own record (in this RC); read only his lines.
5. The T43 three-role chain, then R-C approved and applied (83f0cad, `.claude/agents/qa.md`).
6. CI and evaluation. Show the TR-3 REJECT (C1 146/148, C5 186/71, 7 of 9) and the #300 exception in Saad's words. TR3-EVAL is included unchanged in this RC, not yet in the official repository.
7. As in the file.
8. The Gold request and holds, from signed packet 6.5/6.6. Name the tag after step 9.

Placeholders to fill after the release steps:
- `<SHA>` = `D`;
- the CI run URL (step 2);
- the local full-run line;
- the official coverage-map link (step 11);
- the tag link (step 9).

Discussion post: 8 links. The grouping of those links is inferred (G4-KIT open question). The consent sentence wording is new; #126 is frozen. Official-URL placeholders remain until steps 9 and 11. R-C and the TR3-EVAL location are updated.

Decisions Saad still owns:
- steps 4, 5/6, 9, 11 and 13;
- the 8-link grouping and the consent sentence;
- whether to accept the section 6 list.
