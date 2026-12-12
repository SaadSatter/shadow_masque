---
handoff_id: HO-G4-AUDIT-2-requirements-auditor
task_id: G4-AUDIT-2
date: 2026-12-12 ET
from: requirements-auditor
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/G4-AUDIT-2.md@e6e22d9
source_branch: audit/G4-AUDIT-2
source_commit: e6e22d9 (base; the report's own commit is the branch tip)
reviewed_commit: n/a
verdict: n/a
scope: fresh G4 compliance audit against main e6e22d9, origin/experiment/scroll f3fe8e1, the P02 build e7a3145 and the G4-PKG drafts
next_action: orchestrator takes the prioritised list (final section) to Saad; agent-doable items can be briefed now, Saad-only items need Saad
student_decision_required: yes
---

# G4-AUDIT-2: fresh G4 compliance audit (requirements-auditor)

Status: done. Read-only. Supersedes the Dec 5 picture in `reports/G4-PKG-r1-auditor.md` (audit/G4-PKG-r1 @ 6976c71) and `audit/G4-readiness` (dab3def). Deadline: G4 recording Mon 2026-12-14 23:59 (decision #215). Today is 2026-12-12.

## 0. Method, sources and what I did not verify

- Requirements source for every row: `docs/final/orchestration/inputs/FINAL_REQUIREMENTS.md` (Saad's checklist, 2026-11-23), section and label as written. The newer course announcement controls where it changes something: the G4 dates in decision #215 (G4 Dec 14 23:59; team-tool warnings until Dec 16, errors from Dec 17) and the official tool at official `main` 939a445. The official `team/README.md` was not re-read in this task; the tool behaviour I cite comes from `G4-PKG-r1-auditor.md` (source-read at 939a445) and from the official coverage map, which I read now.
- Status words: `PASS`, `PARTIAL`, `MISSING`, `BLOCKED`, `N/A`. The brief's "met / partly / not met / unverifiable" map to PASS / PARTIAL / MISSING / BLOCKED (unverifiable from this workspace).
- Branches read: `main` e6e22d9 (my base; local `main` is two commits ahead of `origin/main` 924d666: the PixelLab-tools permission ed999e0 and this brief e6e22d9, neither changes gameplay); `origin/experiment/scroll` = f3fe8e1 (merge of PR #81, 2026-12-11; `git merge-base --is-ancestor f3fe8e1 main` is false); P02 build e7a3145 (inside scroll); drafts on `audit/G4-PKG` 0a90df2 and `audit/G4-PKG-r1` 6976c71; gate branches by name.
- GitHub reads (read-only, `gh` signed in as SaadSatter): development repo `SaadSatter/shadow_masque` runs, PRs, releases, tags, branch protection; official repo `columbia-university-ai-games/final-saadsatter` commits, tree, `agent-team/`, README, Gate decisions issue.
- **Test run on `main` (e6e22d9):** `uv run --frozen --extra train --extra online pytest -q -p no:cacheprovider` in this worktree. Result: see section 6 (written last). Other test numbers below are copied from committed reports and are labelled as recorded, not re-run by me.
- Not verified: the live GitHub Pages site (one request from this sandbox returned nothing); the course schedule and any grader-side message not in the repository; anything in Saad's uncommitted work in the main checkout; the content of Drive recordings; whether Saad sent invitations or ran P02 on 12-11 or P03 on 12-12 (no record exists in the repository, see rows 5.x).
- I ran no paid call, no training, no `python -m team` command, and pushed nothing except as the brief orders at the end (see "Finish").

## 1. Where things stand, in one table (done vs planned)

| Item | `main` (dev, e6e22d9) | `origin/experiment/scroll` (f3fe8e1) | Official `main` (939a445) |
| --- | --- | --- | --- |
| Game content | G2/G3-era engine + six-room arena + PPO run-1 rival (`agents/rl/weights/ppo-run-1.json` only); no scrolling camera, no TR-2/TR-3, no kick bot, no `pop/display_view.py` | scrolling camera, PT-1R full viewport, PT-4..PT-9 rules, RC4 throw and dive kick (RC4-INT 56f6712 is an ancestor), TR-2 default rival, TR-3 opt-in (`sm_playtest.py`, `rival_weights/tr3-run-1.json`) | `game/` = snapshot of dev `main` a1d6e64 from 2026-11-29 (G2/G3 freeze); last push 2026-12-05T04:00:26Z is the professor's tool-date PR #6, not game work |
| Docs | GDD/CONFIGURATION: one dated "Changes since" block (2026-11-26, G1 to G2/G3) | adds 2026-12-05 (TR-2) and 2026-12-08 (PT-4..PT-7) updates; **no TR-3 text anywhere** (`git grep -i tr-3` over GDD, CONFIGURATION, RL_POLICY, GAME_MODES, README is empty) | G2/G3 versions |
| Production agents | `.claude/agents/{ml-agent,bug-fix}.md` and procedures exist (9d50736, 2026-12-02); no origin notes, no `PRODUCTION_AGENTS.md`, no `agent-team/` | those two agent files are absent on scroll (scroll predates the ARCH-2 merge to main) | `agent-team/`: roles `tech`, `qa`; handoffs 2 (2026-11-24); coverage map warning "floor: 2 agents and 0 origin notes; G4 needs 3 and 1"; `bi`/`release` still `student` |
| Release | no tag, no GitHub release (checked both repos) | same | same |

The graded G4 build (decision #217: "Scroll + TR-2", now TR-3 per #302/#303) has **not** reached dev `main` and has **not** reached the official repository. Both moves are Saad's (merge; official push).

## 2. Compliance matrix

Columns: Section | Requirement (short) | Label | Status | Evidence | Gap. "Owner" is folded into Gap: **A** = agent-doable now, **S** = Saad-only (voiced text, merges, official push, playtests, recording, `--live` calls), **S/A** = Saad decides, an agent drafts or builds.

### Section 6, G4 (the primary rows)

| Section | Requirement (short) | Label | Status | Evidence | Gap |
| --- | --- | --- | --- | --- | --- |
| 6 G4 | End-to-end playable game | [R] | PARTIAL | Scroll builds play end to end: Saad's own RC5 playtest passed (#295, `PLAYTEST-RC5-2026-12-09.md`, d312a56), remote-browser smoke of e7a3145 passed (#302, Saad's words); QA's full-suite run for the P02 build: 4644 passed / 71 skipped / 49 xfailed (`gate/P02-TR3-BUILD-qa` c608b65, recorded, not re-run by me) and headless Chromium loaded the hosted build (99-101 state payloads, 0 console errors). `main` is the G2/G3-era game, and the official repo is too. | The graded build is on neither `main` nor the official repo. **S**: merge scroll to `main` (route not yet decided on record; #217 says "each merge still Saad's"); **S**: official push (approval "official repository updates" still required, #300/#301). Dive-kick art (#290-RC4.3) still the 2026-11-17 art (`assets/generated/rival/dive_kick.png`, last change fbcff5b); PixelLab tools were only allowed to the orchestrator on 2026-12-12 (ed999e0). **A/S**: art. |
| 6 G4 | Deployed in-game AI | [R] | PARTIAL | Scroll: `AI Model (trained)` loads TR-2 by SHA-256 (`254690a8...`) by default; TR-3 (`7723bcee...`, 446,687 bytes) loads only with `SM_RIVAL=tr3` or `tools/web/build.py --rival tr3` (`reports/P02-TR3-BUILD.md`, 4648a11..e7a3145; Gate 1 ACCEPT WITH NOTES c608b65; Gate 2 ACCEPT WITH NOTES a013464, 768 games, 0 mismatches). Decision #302: "finalize this as our AI trained rival"; #303 merged the opt-in build only. Dev `main` ships ppo-run-1, which is encoder-invalid on scroll (INT-I rollback note) and failed the T09 pre-registered bar (13 of 16, bar 14; `docs/final/evaluation/RESULTS-T09.md`). | (1) TR-3 is not the default: a player who runs `play.py` or the hosted page without `SM_RIVAL`/`--rival tr3` gets TR-2, so "TR-3 is our AI rival" is not true of the release as built. Making it default touches `agents/modes.py` and the frozen manifest hash (the P02 report's own warning); needs Saad (**S/A**: Saad decides, Tech Lead builds, QA, Gate 2). (2) Evidence is a documented exception: TR-3 failed C1 (by two wins) and C5, 7 of 9 criteria passed (`gate/TR3-EVAL` f511ea5 REJECT; #300). It must never be described as "passed". (3) No docs text names TR-3 (see Docs row). (4) Not on `main` or official. |
| 6 G4 | Deterministic fallback | [R] | PARTIAL | `docs/final/CONFIGURATION.md` rows "Timeout and fallback" and A5; `RL_POLICY.md` ("an inference error returns `WAIT` and is counted", `"source": "fallback"`); `GAME_MODES.md`: scripted baseline selectable as the rival (#217 rollback plan `proposals/INT-I-rollback.md`); #300: "TR-2 remains an immutable fallback". P02 duels: 0 policy errors, 0 fallbacks (P02-TR3-BUILD report criterion 5). | Three different things are called "fallback" and no single sentence says which one a grader should see: (a) labelled `WAIT` on inference error, (b) scripted baseline as the rival the player picks, (c) TR-2 as the policy fallback for TR-3. CONFIGURATION A5 still says "Scripted-baseline action" for timeout (midterm LLM runner text) while the PPO row says `WAIT`. **A**: one reconciling paragraph in the G4 docs update; **S**: approve wording if it changes a design statement. No test run by me proves the fallback fires on the scroll build. |
| 6 G4 | CI evidence | [R] | PARTIAL | Dev CI "Deterministic checks (dev)" success on `main` pushes, e.g. 2026-12-10 20:10:42Z at f216068 (`gh run list`); PR #81 head e7a3145: Deterministic checks success and Web smoke success (2026-12-11T05:20:30Z). The three latest `main` pushes (0fceb40, 05d45b5, 924d666) are `cancelled`; I did not verify why. No CI run exists for `experiment/scroll` itself (`ci.yml` triggers on `main` pushes and PRs only). Official repo: workflow "Final" success on 939a445 (2026-12-05, run 47476287844, 6m52s) and on 1e24720 (run 46214127397). | The official green run is for the G2/G3 `game/` subset, not the G4 build, so it is not G4 evidence. After the official push a new run is needed. **S**: push; **A**: record the run id. No branch protection on either repo (`gh api .../branches/main/protection` returns 404), so "passing checks required to merge" is not enforced by GitHub (section 2 row). Dev workflow comment: "A green run here does not satisfy rubric check 3c". |
| 6 G4 | Replay instructions | [R] | PARTIAL | `README.md` "Launch and replay" block lists `play.py` and the server only; replay is delegated to `docs/final/VERSUS_RUNNER.md` (exists on main and scroll). Scroll README differs from main by 4 lines. | The root README gives launch commands but no replay command itself; no replay of a TR-3 duel is documented; no G4 README. The official README "Run it" block likewise has no replay line. **A**: add three-line replay block and a TR-3 launch line to the README. Not run by me. |
| 6 G4 | Archived runnable release | [R] | MISSING | No tag, no release in `SaadSatter/shadow_masque` (`gh release list` empty, `git/refs/tags` 404) or in the official repo. The only archive-like artifact is `game.zip` from `tools/web/build.py` (unzip-and-run test `test_the_tr3_archive_runs_the_rival_on_its_own` in `tests/test_p02_tr3_build.py`, recorded). | Nothing archived with a version, hash and run instructions. **S/A**: Saad picks the commit; an agent can write `RELEASE.md` (build command, SHA-256 of `game.zip`, weights hash, launch line); **S**: tag/release/push. |
| 6 G4 | Final dated GDD/Configuration update | [R] | MISSING | `main`: top block dated 2026-11-26 (G1 to G2/G3), last touched ceee595 2026-11-28. Scroll: updates dated 2026-12-05 and 2026-12-08, labelled DOCS-TR2 / DOCS-PT9, not "G4". Neither mentions TR-3, the kicker/throw vocabulary change (CQ-1, #291), RC4 dive-kick/throw rules, the P02 results or the exception in #300. | A dated "Changes since the last gate (G2/G3 to G4)" block that records the release implementation. **A** draft (docs task), **S** approves any design wording; model identifier, config version and boundary rows must name TR-3 (7723bcee...) and TR-2's eight macros plus THROW and KICK (#291). |
| 6 G4 | Executable extension | [R] | PARTIAL | `.claude/skills/evaluate-rival/SKILL.md` (executable evaluation skill; `agent-config.json` `native_artifact` names it); `make_rl_rival` callable interface. The brief's checklist says a rival interface "is a candidate, not automatically verified compliance". | No document states which artifact is **the** extension for grading, or shows it running in this cycle. **S**: choose; **A**: a short run record of `evaluate-rival check` on the TR-3 hash (no training, no H7). |
| 6 G4 | Complete manifest | [R] | PARTIAL | `agent-config.json` has all required fields: purpose, tools, prohibited actions, memory policy, context sources, model, prompts, failure modes, evaluation cases, logging, human override points, `test_command`, `ci_workflow_path`. `tests/test_orchestration_config.py` reads it. | `"updated": "2026-11-24"` on `main` and on scroll; scroll adds only TR-2 weights lines (3 lines changed). `status_note` still says the PPO code is "on branch orch/preview", and nothing names TR-3 or the 12-macro vocabulary. The manifest is complete in shape and stale in content. **A**. |
| 6 G4 | Three production agents | [R] | PARTIAL | Floor by the tool: `tech` and `qa` role files plus `bi: agent .claude/agents/ml-agent.md` (decision #218) = 3 (G4-PKG-r1 section 1, source-read). Native files for `ml-agent` and `bug-fix` exist on `main` (9d50736, 2026-12-02 21:18:38 -0500). | Official repository still reports "2 of 3 agents, 0 of 1 origin notes" (coverage map read now). The `bi` line, both files and the origin notes are not in the official repo. The team-tool floor becomes an **error** on 2026-12-17 and #215 says treat the warnings as mandatory G4 items. **S** (official push) with **A** drafts (G4-PKG-r1 section 3 text exists). Bug Fix cannot be counted by the tool (limitation, G4-PKG-r1 section 1); the companion file and limitation statement are drafts only, not committed anywhere. |
| 6 G4 | Evidence-backed origin note | [R] | MISSING | Evidence exists: two dated friction instances per agent that predate 9d50736 (`audit/AUD-ROLES-2` report: Bug Fix BF-1 2026-11-24 23:27 ET and BF-2 2026-11-25 22:52 ET; ML ML-1 2026-11-24 21:46 ET and ML-2 2026-11-29 23:17 ET). Drafts on `audit/G4-PKG` 0a90df2 and `audit/G4-PKG-r1`. `git grep "kind: origin"` finds a note only inside the TOOL-X fixtures (`task/TOOL-X`), not as a real handoff. | No origin note is committed to `agent-team/handoffs/` anywhere, official or dev. The "why" and "accepted when" lines are Saad's voice and are blank. **S** writes the voiced text; **A** places the file and runs `validate`/`render` in a scratch clone first. Whether BF-1/BF-2 show "repeated interruptions caused by QA findings" (Saad's #218 wording) is his call; AUD-ROLES-2 marks that claim only partly supported. |
| 6 G4 | Three-role chain, two handoffs | [R] | PARTIAL | A real chain exists on scroll: Tech Lead `reports/T43-tech-lead.md` (da00e71, 2026-12-02 21:38:47 -0500) to QA `T43-qa-defects.md` (91aaa92, REJECT, `from: qa to: bug-fix`) to Bug Fix `T43-c1-bug-fix.md` (a518c71) to QA `T43-c1-qa.md` (ec1267c, ACCEPT WITH NOTES). All three agents' commits are authored by their worker identities and all post-date 9d50736. Chosen in decision #218 ("Use T43"). Saad's closure: #202, 2026-12-03, "I accept the reported closures of T43, T44, M2 and M3." | None of the T43 handoffs is in the official `agent-team/handoffs/` (only the 2026-11-24 `qa` to `tech` notes). The tool rejects `from: bug-fix` front matter (G4-PKG-r1 F8), so the Bug Fix edges cannot go there; the route in the drafts is a companion table in `agent-team/external-agents.md`. The T43 report files carry an empty "Student decision required" section. **S/A**: Saad's decision text per handoff; place the course-format H1 (`tech` to `qa`) note. |
| 6 G4 | Handoff-driven revision | [R] | MISSING | Candidate R-C (trigger `reports/GATE3-screenshots-defects.md`, `HO-GATE3-screenshots-orchestrator`, 76b18b8, 2026-12-03; decision #201; ruled "Do R-C, cite R-A/R-B" in #218). Evidence that it is **not done**: `docs/final/orchestration/agents/qa.md:44` on `main` still says "save screenshots as evidence"; `git log` for `.claude/agents/qa.md` and `agents/qa.md` ends at ec19fac (2026-12-05, INSTR-1 policy references, unrelated). `reports/RV-TL` (audit/RV-TL 469a457) concluded no Tech Lead revision is supported (#222). The official `roles/qa.md` change f306dbc (2026-11-27) is a permission decision, not a handoff-exposed weakness. | The three-file diff is drafted (G4-PKG-r1 section 5) but unapplied. It must be dated the day it is really made, never backdated. **S/A**: apply and cite; edits to `.claude/agents/**` are Saad-approved only. |
| 6 G4 | Student decisions | [R] | PARTIAL | Recorded decisions exist in Saad's words (`DECISIONS-2026-11-28.md`: #201, #202, #218, #222, #224, #295 to #303). One routed QA to Tech handoff has Saad's decision filled in the official `agent-team/handoffs/2026-11-24-qa-to-tech.md` (G2/G3). | The G4 chain and the origin notes have no Student-decision text in handoff files. **S** only (never drafted by an agent as his). |
| 6 G4 | Fuller live suite within budget | [R] | PARTIAL | Budget in force: decision #8, under $1, smoke only; #146: "fuller live suite" = local deterministic + PPO suite (TRACKER P3). Recorded evaluation: TR3-EVAL on the frozen protocol, 11 gated cells = 7,744 games + kicker cell 704 games, 0 aborted, 0 policy errors, 0 fallbacks (`gate/TR3-EVAL` f511ea5; verdict REJECT, C1 and C5 fail); TR3-FT evaluation REJECT (REVIEW_LOG 2026-12-10; no meaningful improvement, #300); P02 Gate 2 shipped = evaluated (768 games, 0 mismatches, a013464). | No paid `--live` smoke is on record (`grep --live` in REVIEW_LOG and decisions finds only the budget rows). No H7 held-out run exists for TR-2 or TR-3 ("no further ... H7 execution ... without explicit approval", #300). The TR3-EVAL report and results live on `gate/TR3-EVAL`, not on `main` or scroll. Whether #146's definition satisfies the course line is Saad's/staff's call (the checklist wording is "repeated live-model evaluation"). **S**: any `--live` call and any H7; **A**: copy a pointer into `EVIDENCE_INDEX.md`. |
| 6 G4 | Revised-encounter playtest | [R] | MISSING | No session record. Saad's RC4 (2026-12-08) and RC5 (2026-12-09) playtests are his own, not external. #302: Saad ran a remote-browser smoke test of e7a3145. Drafts for P02 (12-11) and P03 (12-12) exist (`drafts/P02-P03-PLAYTEST-DRAFTS.md`, placeholders unfilled). | Nothing shows P02 or P03 happened; the playtest LOG on `main` and scroll has only the 2026-11-27 XGJT session. **S** (runs and writes the log). |
| 6 G4 | Post-Alpha release playtest, triage, verified fixes | [R] | MISSING | No post-Alpha external session recorded. LOG sections 5 (tallies), 7 (changes) and 8 (verification) are empty tables except the 2026-11-27 row with "No change yet". The #235 thresholds are approved but no session has been scored against them. | Needs the release build (not yet fixed), at least one fresh player, consent, observations before interpretation. **S**. |
| 6 G4 | Two distinct external players across gates | [R] | PARTIAL | LOG section 3: P01 (2026-11-27 XGJT, ppo-run-1 build, external yes). | Only one distinct external player on record. A second (P02, planned 12-11) is not recorded. **S**. |
| 6 G4 | Push graded version to `main` before recording deadline | [R] | BLOCKED | Official `main` = 939a445 (2026-12-05); the decision to push is Saad's (#300: "no ... official repository updates ... without explicit approval"). | **S**. No local clone of the official repo is needed to audit; any push needs the scratch-clone `validate`/`render` run first (not run). |
| 6 G4 | 3 to 5 minute recording | [R] | BLOCKED | No recording or recording plan in the repository for G4. | **S**. |
| 6 G4 | Three Braintrust replies before class | [R] | BLOCKED | Not verifiable from this workspace. | **S**. |
| 6 G4 | Confirm exact deadline | [R] | PASS | `DECISIONS-2026-11-28.md` #215 (Saad, 2026-12-05): G4 recording Mon 2026-12-14 23:59; the official tool commit 6c575d2 ("G4 on December 14", merged in 939a445, 2026-12-05T04:00:26Z) matches. I did not read the course schedule itself. Superseded dates in older docs (Dec 5, Dec 11) are history. | None. The internal target of 12-11 (#284) has passed. |

### Section 5, evaluation and playtests (the G4-dependent rows)

| Section | Requirement (short) | Label | Status | Evidence | Gap |
| --- | --- | --- | --- | --- | --- |
| 5 | Extend deterministic and repeated live-model evaluation; small live suite on change; bound spend and record unavailable runs | [R] | PARTIAL | Deterministic suite is large: scroll 4644 passed / 71 skipped / 49 xfailed (recorded, QA c608b65). `tools/eval`, frozen protocol with manifest hashes (`evaluation/results/TR3-CRITERIA/PROTOCOL_MANIFEST.json`), run-once held-out ledger. | Rival is a trained policy, not a live model; no `--live` call on record; the in-game agent never calls a model. Only the legacy midterm LLM player uses a provider (cap $1, decision #8). Say plainly in the G4 text that the "live suite" is the local PPO suite (#146). |
| 5 | Human playtests assess experience; validate any model-grading rubric against human judgment | [R] | N/A (rubric) / PARTIAL (playtests) | No model-graded rubric exists (the evaluation is outcome-based). One external playtest recorded. | N/A for the rubric because nothing is model-graded. See the playtest rows above. |
| 5 | Final playtest log: hypotheses, consent, anonymous observations before interpretation, build/config versions, changes, verification, recommendations | [R] | PARTIAL | `docs/final/playtest/LOG.md` has the ten sections; section 2 records the XGJT build (cca7002, ppo-run-1, weights `80e4a110...`); section 6 interpretation is Saad's words dated 2026-11-27. | Sections 5, 7 (beyond one row), 8 are empty; no session on the G4 build. The LOG records the pre-scroll build, so build/config versions for G4 are absent. **S**. |
| 5 | G2/G3 external core-loop playtest | [R] | PASS | LOG section 3: XGJT 2026-11-27, P01 external, consent option (b) read (#130). Caveat: no sheet committed, tallies empty, H3 "not assessed" (#147). | None for the gate; weak evidence quality, disclosed in the LOG. |
| 5 | Between G4 and G5: three classmates' builds | [R] | BLOCKED | Future item; nothing to audit. | **S**. |
| 5 | Retain five-operation interface, scenarios, leakage tests, replay determinism, symmetry [+] | [+] | PASS (as recorded) | `pop/interface.py`; `tests/test_leakage.py`; TR3-FINAL manifest + C8 replay checks (`gate/TR3-EVAL` `c8_replay.out`); P02 Gate 2 "no leak". Recorded, not re-run by me. | Humans see a wider viewport than the AI (#241, #227 `hud.opponent_hp`); disclosed in the docs on scroll. Keep the disclosure in the G4 update. |

### Sections 1 to 4 (dependencies of G4)

| Section | Requirement (short) | Label | Status | Evidence | Gap |
| --- | --- | --- | --- | --- | --- |
| 1 | Design contract (stealth duel, disguise, traps, scripted guards, observation boundary) | [G1] | PARTIAL | `main`/scroll GDD and `RULE_SOURCE_MAP.md`; scroll changes (guards with 2 hearts #254, spikes lethal #258, throw #249) all carry Saad decisions (#248 to #264, #266 to #283). | Scope changes since G1 and their dated Saad decisions are recorded (list in section 3). The GDD on `main` does not carry them. |
| 1 | Macro vocabulary approx. every four seconds; record approved changes | [G1] | PARTIAL | #23, #24 (6-frame cadence). CQ-1 change: THROW and KICK added to TR-3 (#291, 2026-12-09); TR-2 stays at 8 macros. | The G1 text lists eight macros; CONFIGURATION on scroll has no row for TR-3's vocabulary (TR-2's eight plus THROW and KICK). **A**. |
| 1 | Budget re-measured on current build; keep model rival in release even if hypothesis fails | [G1]/[+] | PARTIAL | P02 Gate 2: p99 0.37 ms per controller call locally (a013464), no per-call dollar cost (policy is local). | Browser/Pyodide latency not measured (QA ran the page only). Historical $0.0023/call figure is for the legacy LLM rival. |
| 2 | Official repository migration, README links | [R] | PASS (G2/G3), PARTIAL (G4) | Official README links game, gate docs, tracker, `agent-team/`; migrated 2026-11-27/28 (a251335 onward). | The README "G2/G3 deliverables" table has no G4 section. |
| 2 | Tracker: Tasks, Weekly PPP, Risk Register | [R] | PARTIAL | `docs/final/TRACKER.md` last refreshed 2026-11-28 (T35); no rows after T37; rows from T38 to P02-TR3-BUILD, TR-3, RC4 are absent from it. | **A** refresh from REVIEW_LOG; the Weekly PPP is Saad's text (**S**). `STATUS.md` top block is 2026-12-03 and is stale against REVIEW_LOG (which runs to 2026-12-11). |
| 2 | Deterministic CI on every PR; passing checks required to merge | [R] | PARTIAL | CI runs on PRs (PR #81: success). | No branch protection, so passing is not required (see CI row). |
| 3 | Living GDD/Configuration with dated changes | [R] | PARTIAL | See the G4 GDD row. | Same. |
| 4 | Two tailored starters, coverage map with every role, routed handoff with Student decision | [R] | PASS (G2/G3) | Official `coverage-map.md` (read now): producer/design/art/bi/release `student`, narrative `not needed`, tech/qa agents; `2026-11-24-qa-to-tech.md` has the decision. | For G4 the map must change (see the three-agents row). |
| 4 | Add an agent after friction occurs twice; origin note with two dated instances before the first commit | [R] | MISSING | Evidence located (AUD-ROLES-2) but no note written. | See the origin-note row. |
| 4 | Do not hand-edit generated files; follow the tool | [R] | PASS | G4-PKG-r1 route leaves `coverage-map.md`, `team.json`, `board.html` generated. | Keep it that way when the official push is prepared. |

## 3. Scope changes since G1 and their dated Saad decisions

All from `DECISIONS-2026-11-28.md` and earlier files; none inferred.

| Change | Decision (Saad's date) |
| --- | --- |
| Online play replaces local split screen | 2026-11-16 (docs branch `final/agent-setup-online`) |
| Scrolling camera, full-viewport human sight, humans see more than the AI | #240 to #247 (2026-12-06 to 12-09) |
| Opponent heart HUD, display only | #226, #227 (2026-12-05) |
| TR-2 as the rival; scripted baseline fallback; "Scroll + TR-2" graded build | #213 to #217, #225 (2026-12-05) |
| Rule changes PT-4 to PT-7 (thrown sword into next room, gate stop, lethal spikes, knockdown protection, 25% disarm, guards 2 hearts) | #248 to #264, #266 to #283 (2026-12-07 to 12-10) |
| RC4: killing throw timing, new dive-kick art required | #288, #289, #290 (2026-12-08/09) |
| TR-3 training and macro vocabulary +THROW +KICK (CQ-1) | #280 to #299 (2026-12-08 to 12-10) |
| TR-3 chosen by documented exception despite C1 and C5 failure | #300 (2026-12-10) |
| TR-3 finalized as the AI trained rival; opt-in merged to scroll | #302, #303 (2026-12-11) |

**Gap:** the first two rows have a dated GDD entry on scroll; TR-3 and the macro change have none. The dive-kick art decision (#288/#289) has an approved spec but no delivered art.

## 4. Production friction on record (paths and dates only)

- Bug Fix: `DECISIONS-2026-11-24.md` rows for #62/#63 (Saad, 2026-11-24 23:27 ET, "let's add the server crash fix") and #93 (T23 playtest bug report, 2026-11-25 22:52 ET). Source: `audit/AUD-ROLES-2` report, instances BF-1 and BF-2; three more usable (BF-3 to BF-5).
- ML Agent: `DECISIONS-2026-11-24.md`, 2026-11-24 21:46 ET ("Another claude code session is working on the PPO and RL agent...", ML-1); 2026-11-29 23:17 ET ("We will worry about the retraining later", ML-2); latest ML-5 2026-11-30 23:13 ET. All predate 9d50736 (2026-12-02 21:18:38 -0500). ARCH-2 request (21:00 ET) and approval (21:16 ET) predate it but are rationale, not friction.
- I did not re-verify the line numbers inside those decision files in this task.

## 5. Contradictions between documents

1. **Which rival is "the AI".** Decision #302 says TR-3 is final; `reports/P02-TR3-BUILD.md` says TR-2 stays the default and TR-3 is opt-in; scroll GDD/CONFIGURATION/RL_POLICY name TR-2; `agent-config.json` still names ppo-run-1/TR-2. Nothing in the repository says TR-3 is the build a grader will run.
2. **"Deterministic fallback".** CONFIGURATION A5 "Scripted-baseline action" vs the PPO row "labelled `WAIT`" vs #217 "baseline-4 default AI ... further fallback official 939a445" vs #300 "TR-2 remains an immutable fallback". Four statements, one word.
3. **Fuller live suite.** The checklist asks for repeated live-model evaluation; #146 defines it as the local suite; no live-model rival exists in the release. Not a conflict in the repository, a risk that staff read it differently.
4. **STATUS.md vs REVIEW_LOG.md.** STATUS's top block is 2026-12-03 ("G4 = Fri 2026-12-11" in its 12-02 block); REVIEW_LOG and #215 give 2026-12-14. `PLAN-2026-12-05-G4.md` already supersedes it, STATUS is stale.
5. **`PLAN-2026-12-05-G4.md` row 5** schedules H7 for Dec 9-10; #300 requires explicit approval before any H7 execution. Record, not a code issue.
6. **`docs/final/orchestration/agents/qa.md:44`** ("save screenshots as evidence") contradicts decision #201 and `tests/test_frontend.py::test_tracked_images_are_the_bundle_or_nothing`.
7. **Official README** says no origin notes exist because "no formal production agent has been added since G1", true at 2026-11-28 and false for the G4 claim (two native agents since 2026-12-02).
8. **Pages deploy.** `.github/workflows/pages.yml` builds from `main` on every push, so the hosted page is whatever `main` holds (the G2/G3 build, ppo-run-1), not scroll. The TRACKER T14 row says "Pages deploy returned 404; no URL" (2026-11-28). I did not check the live URL. Whether `shadowmasque.com` (CNAME) serves anything is unverified.

## 6. Test evidence by me

- `uv run --frozen --extra train --extra online pytest -q -p no:cacheprovider` on `main` e6e22d9 in worktree `.claude/worktrees/agent-a7b76568306f3df69`: **`2 failed, 2310 passed, 48 skipped, 5 xfailed, 2 warnings in 905.07s`** (CPython 3.13.5 venv, machine shared with other agent sessions). Failures: `tests/test_qa_T22_probes.py::test_server_ai_seat_gets_only_seat_b_and_a_slow_policy_is_a_logged_fallback_never_sent[baseline]` (worst `advance()` 0.153 s vs 0.15 s bound) and `tests/test_rl_train.py::test_smoke_training_runs_logs_exports_and_loads_back` (wall clock over 60 s). Re-run of those two files alone: `2 failed, 1 passed in 191.87s` (this time the `[ai]` parameter of the T22 probe failed and `[baseline]` passed; the smoke-training test failed again). Both are wall-clock bounds; decision #263 already called the training-smoke failure environmental under load, but I did not prove that cause, and the T22 probe flips between parameters, so `main` is **not shown green by me on this machine**. The dev CI run at f216068 (2026-12-10) was green. Under the CI 10-minute limit a 15-minute run would not fit, so my number is not CI-equivalent
- Recorded (not run by me): scroll e7a3145 `4644 passed, 71 skipped, 49 xfailed, 11 warnings in 642.29s` (QA c608b65) and `in 769.16s` (Tech Lead a116662); TR3-FINAL freeze `4631/71/49/0` clean (QA ab79d21).

## 7. Scope addition (Saad, 2026-12-12): course reader, official repository, build identity, fallback, live records

Matrix format here: requirement | evidence | status | owner | next action. Status: PASS / PARTIAL / MISSING / UNVERIFIED. **Observed** = something committed, run or read; **planned** = a draft, brief or decision with no result.

Sources read: course reader `columbia-university-ai-games/game-dev-f26` `docs/gdf.md` (via `gh api`, read-only; section 3.1 milestones, Gate 4 playbook, section 5.2 Configuration Document). Official repo `columbia-university-ai-games/final-saadsatter`: `main` head 939a445 (2026-12-05T04:00:26Z); branches `main`, `g23-close`, `g23-final`, `g23-migration`, `scope-lock-t34`; tags 0 (`git/matching-refs/tags` length 0); Gate decisions issue #1 open with no comments; CI runs listed in the G4 CI row.

What the reader adds beyond the checklist (Gate 4 playbook): "The release should be runnable by another person following its instructions"; "Identify any accepted defects and the deterministic fallback"; "Preserve the approved tag" (Gold milestone); QA verifies fixes "with a forced timeout"; the final report records "unavailable or failed runs"; Configuration Document lists models/settings, timeout/retry/spending limits, fallback, configuration versions, executable artifact locations, test commands and CI paths.

| Requirement | Evidence (path@commit / URL) | Status | Owner | Next action |
| --- | --- | --- | --- | --- |
| Alpha criteria (Wed Dec 2, #140): dev CI green on `main`; three modes launch from the menu; 5-minute duel vs AI ends with 0 aborted; combat-balance test plan | Observed: dev CI success on `main` pushes (e.g. f216068, 2026-12-10, `gh run list`); modes: `agents/modes.py` MODES, `tests/test_t22_modes.py` (recorded); 0 aborted: P02 Gate 2 duels 0 fallbacks (a013464), T22 Gate records. Combat-balance plan: LOG section 9 open question only (`playtest/LOG.md`@e6e22d9); no dated Alpha acceptance record found in REVIEW_LOG | PARTIAL | A (record), S (accept) | Write one Alpha record citing the three checks; nobody recorded Alpha as accepted |
| Beta criteria (Fri Dec 4): second external player; post-Alpha playtest logged before interpretation; findings triaged, fixes verified; fuller live suite within budget | Observed: none for the first three (LOG has P01 only). TRACKER B3 "Not started" (`TRACKER.md`@e6e22d9, stale). TR3-EVAL is the largest evaluation (`gate/TR3-EVAL` f511ea5) | MISSING (players, triage); PARTIAL (suite) | S | See playtest rows |
| Gold criteria (Dec 5): end to end, deterministic fallback, replay instructions, archived release, final docs, recording | See section 2 G4 rows; Gold date superseded by #215 (G4 Dec 14) | MISSING / PARTIAL per row | S/A | Section 2 |
| P02 / P03 playtest records | Planned only: `docs/final/orchestration/drafts/P02-P03-PLAYTEST-DRAFTS.md`@f216068, decisions #300, #301. Observed: nothing. No file in `playtest/` names P02 or P03 as a session; #302 records Saad's own remote smoke test of e7a3145 | MISSING (observed) / planned | S | Run the sessions; fill LOG; do not count Saad's smoke test as a player |
| Distinct external players G2 to G4 (2 needed) | LOG section 3: P01 only (`playtest/LOG.md`@e6e22d9) | PARTIAL (1 of 2) | S | Second player on the G4 build |
| Revised-encounter external test with a finding linked to a fix | None. LOG section 7 has the one "No change yet" row (#147). RC4/RC5 findings (PT-1..PT-9, `PLAYTEST-FINDINGS-2026-12-05.md`, `PLAYTEST-RC4/RC5`) are Saad's own and led to many fixes, but he is not an external player, so they do not meet the line | MISSING | S | One external player on the post-PT build; write the finding-to-change row with commit |
| Fallback when the model is unavailable or times out | Config: versus runner `DEFAULT_TIMEOUT_S = 5.0` (`pop/versus_runner.py:50`), failure gives a labelled `WAIT` (`CONFIGURATION.md` row "Timeout and fallback"); online AI seat budget 0.04 s (`server/rival.py:18`); midterm LLM runner `DEFAULT_CALL_TIMEOUT_S = 20.0` (`pop/runner.py:37`), not 5 s as the old A4 row says. Forced-failure test (no network, no paid call): `uv run --frozen --extra train --extra online pytest -q tests/test_qa_T22_probes.py::test_server_ai_seat_gets_only_seat_b_and_a_slow_policy_is_a_logged_fallback_never_sent` (injects a blocking policy at line 313). **Observed by me:** this test failed on this machine in both runs (one parameter each time) on a 0.15 s timing bound, so the forced timeout is reproducible as a command but not stably green here | PARTIAL | A (QA/Bug Fix), S (test edits need approval) | Run it on the CI-like Python 3.11/3.12 and record result; if the bound is machine-sensitive, Bug Fix proposes a fix (existing-test edits need Saad). Also add a forced-timeout check on the scroll TR-3 path |
| Live-evaluation records: failed/unavailable trials, latency, cost | Observed: TR3-EVAL 8,448 games, 0 aborted, 0 policy errors, 0 fallbacks (`gate/TR3-EVAL`); P02 Gate 2 p99 0.37 ms per call, Browser latency not measured (a013464, c608b65); cost: none, the PPO rival makes no provider call (`CONFIGURATION.md`, row Spending). Legacy LLM player: one recorded live run, mean 3.0 s, max 3.5 s (`traces/live/20261026T180142Z`, per CONFIGURATION A4); no `--live` since | PARTIAL | S for any live call; A for the summary | One "evaluation limits" table: run counts, failed/unavailable (0), latency, cost ($0 for PPO), stating no live-model trial exists in G4 |
| TR-3 C1/C5 REJECT and Saad's #302 exception | `gate/TR3-EVAL` f511ea5 (REJECT; C1 and C5 fail; 7 of 9); #300 (documented exception, "never describe TR-3 as passed"); #302/#303 (finalized; merged opt-in) | PASS (recorded accurately) / PARTIAL (disclosed to graders) | A | Put the exception sentence in the final GDD/Configuration and README; the EVAL report is not on `main` or scroll |
| Official repo, hosted/browser deployment and local instructions identify the same build | Observed: official `game/` = G2/G3 snapshot (`game/agent-config.json` "updated 2026-11-24", only `ppo-run-1.json`); dev Pages builds `main` (`pages.yml`), also G2/G3-era; local instructions in README say `play.py` (default TR-2 on scroll, TR-3 only with `SM_RIVAL=tr3`); P02 report: a page built without `--rival tr3` plays TR-2. Three places, three different builds, and none equals the TR-3 build Saad approved | MISSING | S (choose and push) / A (build id) | Pick one commit; print the commit, weights SHA-256 and build id in the README, the page manifest and the release note; make official, Pages and local instructions agree |
| Configuration doc vs code: model id, settings, timeouts, retries, spend, fallback, boundary | Model id `claude-haiku-4-5` default (`agents/providers.py:17`) matches A-section; PPO rival is not a model id: weights SHA only. Timeouts: 5 s and 0.04 s match code; 20 s runner default is undocumented. Retries 0 (A4) not checked in code. Spend: $1 cap is a decision, not code. Fallback: see rows above. Boundary: leak tests (recorded). Not found: TR-3, 0.04 s budget row in the G4 text, config version labels | PARTIAL | A | Add TR-3 rows; document the 20 s runner default; label configuration versions |
| QA role file vs image rule | Official `agent-team/roles/qa.md`@939a445 line 135 still says "save screenshots as evidence"; official map marks `qa` revised (f306dbc) | PARTIAL | S/A | R-C patch (section 2) |
| Official coverage map and tool state | `agent-team/coverage-map.md`@939a445: 2 agents, 0 origin notes; warning "floor: 2 agents and 0 origin notes; G4 needs 3 and 1" | PASS (observed state) / MISSING (G4 content) | S | Section 2 production-agent rows |
| Official CI runs | "Final": success 47476287844 at 939a445 (2026-12-05, 6m52s); 46214127397 at 1e24720; PR #6 branch run success | PASS for G2/G3 content; UNVERIFIED for G4 | S (push) | Re-run after the G4 push |
| Official tags / release | none (`matching-refs/tags` length 0, no releases) | MISSING | S | Tag the Gold build only after Saad approves |
| Gate decisions issue | Issue #1 open, no comments (read via `gh api`) | UNVERIFIED (no G2/G3 decision or Hold posted, or not visible) | S | Check the issue before the push |

### Planned versus observed, short form

- **Observed:** scroll build exists and passes recorded suites; TR-3 trained, evaluated, REJECT on C1/C5, exception recorded; P02 equivalence check (768 games); Saad's RC5 playtest; one external player (P01); official repo at G2/G3 state with green CI; my `main` run above.
- **Planned only:** P02/P03 sessions; origin notes and companion file; R-C revision; PRODUCTION_AGENTS inventory; archive/tag; G4 docs; official push; recording.

## G2/G3 blockers

None open. The G2/G3 submission is on official `main` 1e24720 (Final run 46214127397 success, 2026-11-29). Residual from `AUDIT-G23-final` was fixed by T37 (ceee595) per the tracker. Not re-audited in depth here.

## G4 blockers (prioritised; blocking for G4 first)

Blocking for the 2026-12-14 23:59 deadline, in the order I would work them:

1. **[S] Choose and fix the graded build.** Scroll (f3fe8e1) is not on `main` or official. Saad decides: merge route (scroll to `main`, or push scroll contents as the official `game/`), which rival is the default (TR-3 as default needs a code change past the frozen manifest and a new Gate 2; leaving TR-2 default contradicts #302), and the dive-kick art question (#290-RC4.3). Everything below depends on it.
2. **[S/A] Make "the AI rival" one statement.** Either a gated change that makes TR-3 the default, or an explicit documented statement that the graded build ships TR-2 with TR-3 selectable. Record the choice in GDD/CONFIGURATION/RL_POLICY/GAME_MODES/README/`agent-config.json`, with the C1/C5 exception (#300) worded without the word "passed".
3. **[S] External playtests for the G4 build.** P02 (planned 12-11) and P03 (12-12) have no record. Without a second distinct external player, the revised-encounter playtest, the post-Alpha release playtest, triage and verified-fix lines, and the "two distinct players across G2-G4" line all stay open. Play against the exact G4 build, fill LOG sections 2, 3, 4, 5, 7, 8 before interpreting; P01 remains the only distinct external player until then.
4. **[S writes, A places] Production-agent package in the official repository.** Origin notes (two dated instances each, Saad's words), `bi: agent .claude/agents/ml-agent.md` line, the agent file copy, the Bug Fix companion and limitation statement, Student decisions on the T43 handoffs. The tool counts 2 of 3 agents and 0 of 1 origin notes today. The warning is an error from 2026-12-17 and #215 says it is mandatory. Run `python -m team validate` and `render` in a scratch clone first (not run by me), then Saad's one approved push.
5. **[S/A] Handoff-driven revision.** Apply R-C (three files) on the day it is actually made, citing `GATE3-screenshots-defects.md`@76b18b8 and #201, with R-A/R-B cited as in #218. Date it honestly; the tool will already show `qa` as revised.
6. **[A] G4 docs update.** A dated "Changes since the last gate (G2/G3 to G4)" block in GDD and CONFIGURATION covering section 3 above, TR-3 hashes, the macro vocabulary, the playtest results, limitations (time-up weakness, humans' wider view, no H7, fuller-suite definition). Refresh `agent-config.json` (dated 2026-11-24), `TRACKER.md` (2026-11-28), `STATUS.md` (2026-12-03) and add a `docs/final/orchestration/PRODUCTION_AGENTS.md` inventory (G4-PKG-r1 section 4.1 drafted it; it is not committed anywhere).
7. **[A then S] Release archive.** Tag or release with a version, the `game.zip` hash, weights hash, build and replay commands. Needs Saad for tag/push.
8. **[A] README launch and replay.** Add a replay command and a TR-3 launch line; update the official README table with a G4 section.
9. **[S] Recording and Braintrust replies.** 3-5 minute G4 recording; three replies before class.
10. **[S] CI on the official push.** Record the run id after the push; nothing official is green for the G4 content yet.

Not blocking G4, but open:

- Session evidence (see below).
- `--live` smoke or H7: none authorised, none on record; no paid evidence exists and none should be implied.
- Branch protection is absent on both repositories.
- TOOL-X (course-tool extension) is development-complete (#224) but not merged into the official tool and not required by the floor.
- Browser/Pyodide latency not measured; real two-player online duel against the TR-3 server not exercised (QA c608b65 limits).

## Session evidence through 2026-12-12 (the brief's separate check)

Status: **PARTIAL, behind**. `docs/agent-sessions/` on `main` and on scroll ends at record 21 (orchestrator, G2/G3 submission, 2026-11-28, `c612c020`). `evidence/session-cb3e2471` (pushed) adds record 23 (orchestrator, 2026-12-03) and index rows; it is not on `main`. `evidence/TR-2` holds local-only evidence (#219). No session record covers 2026-12-04 to 2026-12-12 (PT-1..PT-9, RC4, TR-3 training, TR3-FT, P02). `AGENTS.md` asks for a session record at the end of substantial work. **A**: the orchestrator writes records with the `session-evidence` skill (transcript-backed; I did not invent any); **S**: merge route for `evidence/*`. I did not read transcripts, so I cannot say which sessions exist; the orchestrator must check `~/.claude/projects` before writing.

## Friction on record

See section 4.

## Contradictions

See section 5.

## Findings

No code defects found. I did not review code in this task. Process findings are the blockers above.

## Known limitations

- Source-read only for the course tool (per G4-PKG-r1); no scratch-clone run.
- GitHub Pages, Drive, course schedule, Braintrust: not verifiable here.
- Saad's uncommitted work in the main checkout was not read.
- Test counts other than my own run are recorded, not reproduced.

## Unresolved findings

None from a reviewer. Items 1 to 10 above are open work.

## Requested next action

Orchestrator: take the prioritised list to Saad; brief agent-doable items (6, 7, 8, session records, a scratch-clone `validate`/`render` dry run for item 4, the R-C patch text for item 5) now and keep voiced text, merges, the official push, playtests and the recording for Saad. Read this file at the audit branch tip.

## Student decision required

Yes: items 1, 2, 3, 4, 5, 7, 9 and 10 above need Saad.
