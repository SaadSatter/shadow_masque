# G5 Workstream B: After Action Review evidence map (read-only audit, 2026-12-17)

Scope: outline for the six GDF 5.7 AAR sections, built only from committed records. Nothing here is Saad's
reflection, motivation or opinion. Where Saad's words appear they are quoted from the file named. "Learned"
bullets are **evidence-supported candidates for Saad to accept, rewrite or reject**, not his conclusions.
No repository, tag, issue or PR was changed. No tests, training, evaluation or paid calls were run.

Snapshot read: dev repo `SaadSatter/shadow_masque` `origin/main` = 851241a (extracted to the scratchpad; every
path below is at that commit); official repo `final-saadsatter` main 291978a (shallow clone); `gh` for issues,
PRs, tags, releases (2026-12-17).

## 0. Citation key and counting caveats

- `DEC23`, `DEC24`, `DEC26`, `DEC28` = `docs/final/orchestration/DECISIONS-2026-11-23|24|26|28.md`. `#N` = decision
  number; the file:line of the row is given in the Student-decisions table (section 6).
- `RL:n` = `docs/final/orchestration/REVIEW_LOG.md` line n. `ST:n` = `.../STATUS.md` line n.
- `AS-nn` = `docs/agent-sessions/nn-*.md`. `REP/<id>` = `docs/final/orchestration/reports/<id>.md`.
  `TASK/<id>` = `docs/final/orchestration/tasks/<id>.md`. Other paths are repo-relative.
- Counts from git (all refs, dev repo): 819 commits by `SaadSatter`; "Claude Sonnet 5.5 (tech-lead worker)" 464, orchestrator
  (Opus 5.5) 305, qa 239, evaluation-specialist 139, ml-agent 80, bug-fix 73, requirements-auditor 23 (+ older generic
  "Claude (...) subagent" authorships: orchestrator 18, tech-lead 21+14+3, qa 2+1, evaluation-specialist 1+1). No commits
  by telemetry-analyst or rules-reviewer (read-only or no write path). Remote branch prefixes: gate 301, task 115, fix 40,
  ml 36, docs 18, audit 17. These are raw counts, not friction evidence (Saad's own rule: friction must be specific examples, #192).
  Note that a `SaadSatter` author does not prove a human wrote the change: merges, Codex/Oz sessions and some agent
  commits made before the `--author` fix (AS-15, commit 2a76b0d) all show that name.

---

## 1. Lifecycle spine (what each AAR section can hang on)

| Phase | Dates | Facts (cited) |
|---|---|---|
| Midterm base and early development | 2026-10-26 to 2026-11-17 | One implementation-agent Claude Code session series (AS-01..AS-10, role "Implementation agent (instructions: CLAUDE.md)"), a live LLM player claude-haiku-4-5 (AS-03), independent review and audit (`docs/reviews/INDEPENDENT-REVIEW-session09.md`, `docs/audits/AUDIT-2026-10-26-*`), free-art download in Codex desktop (AS-11), PixelLab art and arena (AS-12), flip audit with `game-rules-audit` skill and `rules-reviewer` (AS-13, `docs/audits/AUDIT-2026-11-18-flip-r-v22.md`, `docs/reviews/INDEPENDENT-REVIEW-flip-r-v22.md`). |
| G1 Concept | post due Sun 2026-11-15; decision Tue 11-17 | `docs/final/PROJECT_PLAN.md:12-26` (gate table; G1 plan). Final-project PRs #1-#4 merged 2026-11-23 (`gh pr list`). |
| Orchestration set-up | 2026-11-23/24 | Work first orchestrated "from a claude.ai sandbox with generic subagents" (ST:77-78); four audits AUDIT-A (tech), B (qa), C (evaluation), D (requirements) in `REP/AUDIT-*`; plan in `PLAN-2026-11-23.md`; Saad's 25 answers `DEC23`; native Opus orchestrator + Sonnet workers built and smoke-tested (AS-15; SMOKE-01 chain brief 58ea6e7 -> tech-lead fc16525 -> qa 3bb36f5). |
| G2/G3 (combined) | build by Sat 2026-11-28; submitted 11-28 | T01-T37 chain; official repo move (official PR #2, #6/#104); P01 external playtest 2026-11-27; playtest kit approved #126; `SCOPE_LOCK.md` approved #127; audit-fix round #149; official main frozen at 1e24720 (ST:29-43). Scrolling-window line `experiment/scroll` started 11-29/30 (#108, #152). |
| Pre-G4 production (Alpha/Beta window) | 2026-11-30 to 2026-12-11 | ARCH-2 adds ml-agent + bug-fix (#187); M1-M5, TR-1 (#206), TR-2 (#212), PT-1..PT-9 playtest fixes (#226-#264), PT-4..PT-7 rule changes (#248-#282), TR-3 (#290-#300), P02 (#301). |
| G4 / Gold | RC 12-12; Gold 2026-12-13; G4 recording due 12-14 | RC `release/G4-RC` 02b58ac; PR #83 -> D 58b2561; PR #84 -> eb997e6 = tag `gold` (tag object 579cd8f, release 2026-12-13T09:53Z); official PR #7 -> f5c2cc0 = official `gold` (02f224a); workflow "concluded" #344 (`orchestration/G4_FINAL_HANDOFF.md:5`). |
| Gold successors | 2026-12-14/15 | `gold-controls-panel` (PR #87 c19f500, tag a6dce1a, release 12-14T04:24Z; Saad's Option B per TRACKER); `gold-end-screen` (PR #99 2841d2a, tag 516155e, release 12-15T01:29Z, marked "Latest"). Both tags exist in both repos (`gh api` / `git tag`). |
| Post-Gold | 2026-12-15 to 12-17 | TUT-1 (#103/#104 dev, official PR #23), BL3 three baselines (in #104), SPK-DEATH (#105, Default rename), AI3 + TR-4 (#106), WEB-PARITY (#107); official PRs #23-#26 (`gh pr list`). Records only in `REVIEW_LOG.md:479-485`, `TASK/{TUT-1-c1,BL3,SPK-DEATH,AI3,WEB-PARITY}.md`, `REP/*`. No numbered decision (see Gaps). |

---

## 2. AAR sections (each: went right / went wrong / learned)

### 2.1 Process

**Went right**
1. Decisions captured verbatim with the orchestrator's reading kept apart: "They are copied **verbatim** below. Agents quote them and never reword them in Saad's voice" (`DEC23:3-8`); 345 numbered decisions (#1-#345) in four files.
2. Hard gates with independent verification: Gate 1 QA, Gate 2 Evaluation (AI/observation/baseline/training), Gate 3 orchestrator, "Only you close a task" (`CLAUDE.md` section "The orchestrator, in one screen"; `HANDOFF_PROTOCOL.md`). Gate rows are in `REVIEW_LOG.md` (485 lines).
3. File-based handoffs with `consumed: <path>@<sha>` links and ids `HO-<TASK>-<role>` (`HANDOFF_PROTOCOL.md:19-70`); orchestrator checks the chain before Gate 3 (RL:131, RL:201 chain notes).
4. Pre-registered bars and no post-hoc threshold change: T09 bar fixed in #77 before the run (`DEC24:176`); TR-2 thresholds "Do not modify thresholds after observing TR-2 results" (#212, `DEC28:129`); TR-3 criteria C1-C9 frozen and applied as frozen (`REP/TR3-EVAL.md:84-88`, #293/#300).
5. Release verification chain: build identity ALIGNED checks, game.zip SHA-256 c5e16318... reproduced twice (RL:460), hosted build 140aa513 matches release asset (`orchestration/G4_FINAL_HANDOFF.md:30-45`), both gold tags frozen (#338, `DEC28:256`), documentation-only allowlist (`docs/final/G4_DOC_ALLOWLIST.md`, #340).
6. Honest disclosure rules written into the workflow: "Never claim a test... passed unless you ran it" (`AGENTS.md` Honesty); REJECT never relabelled (`G4_EVALUATION_SUMMARY.md:29`).

**Went wrong**
1. Schedule moved repeatedly: Alpha Wed 12-02 / Beta Fri 12-04 / Gold Sat 12-05 (#140, `DEC28:25`); G4 "Fri 2026-12-11" (#192/#195) then "G4 recording: Monday, December 14" (#215, `DEC28:132`); PROJECT_PLAN still lists G5 "Mon 14 Dec 2026" (`PROJECT_PLAN.md:26`, `REQUIREMENTS_CHECKLIST.md:45`).
2. Alpha/Beta acceptance checks were largely not run as dated checks: "A2 not recorded as a dated check ... A3 not recorded ... A4 not recorded ... B3 not run (decision #8, #146)" (`TRACKER.md:91`, status note 2026-12-13).
3. Rework from rules changed after training: PT-6 spike rule (#258) and PT-7 knockdown/disarm (#248-#251) landed after TR-2; TR-2 win rate 0.685 -> 0.410 under PT-7 (#279, `DEC28:196`), forcing TR-3 training (#280, #290).
4. First TR-3 launch approval was not executed: "Launch NOT executed: playtest not accepted (RC4 issues open) and #289 blocks TR-3" (#290, `DEC28:207`); relaunch #296 on frozen 7996dc5.
5. Process records fell behind: STATUS.md top block is 2026-12-15 and omits BL3/SPK-DEATH/AI3/WEB-PARITY (`ST:1-8`); TRACKER notes STATUS lagged earlier too (`TRACKER.md:3`).
6. Orchestrator process incident: a failed worktree creation made `git commit -qam` commit Saad's four uncommitted files on local main (b898462), never pushed, undone (RL:475; `reports`/incident row 2026-12-13).
7. Workflow was declared concluded (#344: "No further development ... or agent delegation is authorized") yet post-Gold tasks ran through the same gates (RL:479-485) with no new numbered decision.

**Learned (candidates)**
- Freeze rules before measuring (T09 NOT SUPPORTED honest outcome, `RESULTS-T09.md:1`; TR-3 REJECT kept).
- A rule change after training invalidates training evidence; the order "rules -> playtest acceptance -> train" is what #290 enforced (`DEC28:207`) and #280 "Option X, one run on final rules after PT-7 part 2" (`DEC28:197+`).
- Record keeping needs one owner file; STATUS.md/PROJECT_PLAN drift (see Gaps).

### 2.2 Production

**Went right**
1. Scope control: SCOPE_LOCK approved with one change (#127, `DEC26:108`); G2/G3 gameplay freeze (#118); scrolling line isolated (#108, #153 "Isolated line"); Cloudflare and screenshot changes held back from main until clean (#202/#310).
2. Throughput with gating: 402 reports in `reports/`, 455 files in `tasks/`; test suite grew from 419 passed (`PLAN-2026-11-23.md` section 1) to 4745 passed/72 skipped/49 xfailed on gold (RL:460; CI run 49094967543) to 4933 passed after WEB-PARITY (RL:485).
3. QA caught real defects before release: T13-QA-1 (stopped client freezes the tick loop) and QA-2 (RL:121); T43 QA-F1 hosted archive missing `disguise_baseline` (RL:301; `G4_RELEASE_TRIAGE.md` section 1); DK-1/1b (air attack threw sword) and QA-THROW-1 (winner overwritten by forfeit) (`G4_RELEASE_TRIAGE.md:9-13`).
4. Cost control: paid calls capped "< $1 total, smoke only" (#8, `DEC23:19`); PPO rival has "$0" external inference cost (`G4_EVALUATION_SUMMARY.md:43`); no live call for G4 (`:65`).
5. Release engineering: tagged annotated `gold`, assets with SHA256SUMS, rollback-safe successor tags rather than moving gold (#338, #340; official `gold` f5c2cc0).
6. Post-Gold fixes went through gates (RL:479-485): TUT-1 (4790 passed), BL3 (4839), AI3 (4889), WEB-PARITY (4933).

**Went wrong**
1. PT-DK dive-kick repair needed three QA-Bug Fix cycles: "two failed QA-Bug Fix cycles -> line stopped pending Saad" (RL:434); Saad then authorised a third cycle (#256, `DEC28:173`) and QA5 accepted (RL:435).
2. Gate 3 integration failures after targeted gate suites: PT-2 "6 failed, 3577 passed" (RL:424) and PT-1 "1 failed, 3524 passed" (RL:430): "All gates ran targeted suites only."
3. G4-RC integration "PARTIAL": suite 1 failed (CF-c1 probe vs `tests/test_TR3_WIRE.py:84` shell=True) and Eval A "as specified ran legacy ppo-run-1 ... not TR-3" (RL:454).
4. Hosting: after PR #83 deploy, "hosted leg FAILED -- shadowmasque.com unregistered (NXDOMAIN) ... Release sequence stopped" (RL:466); corrected by #333 (Pages URL github.io).
5. Dev PR #85 CI red from git abbreviation growth (`%h` 888172a -> 888172af) "not by the PR" (RL:474); one-line test fix #342. Earlier PR #83 CI red: `--lan` needed (RL:463; #329).
6. Resource contention: "parallel runs on this laptop drove the load average to about 130" (`proposals/ARCH-2-agents-and-plan.md:81`); load ~200 (ST:442); worker usage limits interrupted QA (RL:110, RL:171); "TR-2 storage overrun 1.3 GB" (RL:405) -> one-time exception #213, process lesson #214.
7. Four features built outside the agent chain: Codex sessions 22 (Cloudflare), 31 (Controls panel), Oz/Warp 32 (spike-aware default), Codex 33 (TR-4), each "builder's own checks" (AS-22, AS-31:5-12, AS-32, AS-33). Session 22's own full suite: "49 failed, 2386 passed" (AS-22) before fixes.

**Learned (candidates)**
- Evidence must name build + weights + command; the G4-RC "as specified" mismatch (legacy weights evaluated) shows a spec can silently target the wrong artifact (RL:454; `evidence/G4-RC/evalA/`).
- Do not rely on targeted suites to close integrations (RL:424, RL:430) -- Saad's #190 "one full regression suite at a time" is the later rule.
- Estimate storage from "maximum plausible training throughput" (#214, `DEC28:131`).

### 2.3 Team & Communication

Full per-agent accounting is in section 4. Section-level evidence:

**Went right**
1. Native hierarchy with enforced separation: orchestrator (Opus 5.5) delegates to Sonnet 5.5 workers with per-agent tool lists (`.claude/agents/*.md`, `.claude/settings.json`); models verified from transcripts with `tools/orchestration/verify_models.py` (RL:124, RL:201; AS-15, AS-20).
2. ARCH-2 split Tech Lead / ML Agent / Bug Fix with disjoint write sets, "three concurrent writers as an upper limit, not a target" (#190, `DEC28:108+`), two-cycle repair cap (`proposals/ARCH-2-agents-and-plan.md` section 3 rule 4).
3. Independence rules held: QA never edits production code; reviewer findings stay verbatim; rules-reviewer output "recorded verbatim by the orchestrator; the reviewer cannot write files" (RL:176); orchestrator found its own gap (A2 allowlist, RL:298) and fixed with Saad's approval (#193).
4. Evidence of independent QA catching Tech Lead errors across the project: REJECT verdicts at T07 (RL:110), T13 (RL:121), T20 (RL:171), T43 (RL:301), PT-DK cycle 2 (RL:434), G4-KIT (RL:443), RC4-DK-ART (RL:447).
5. Agent identity policy kept the claim honest: "Never misclassify an agent merely to satisfy an automated counter" (#220, `AGENT_IDENTITY_POLICY.md`); course tool limitation documented rather than worked around (`orchestration/drafts/PRODUCTION_AGENTS.md:5`; official `agent-team/external-agents.md`).
6. Saad kept sign-off over agent-written records: first-person texts T1-T4 (`SAAD-TEXTS-2026-12-12.md`, `...-13.md`), #324/#325 sign-off, #343 H1, #345 label correction.

**Went wrong**
1. The A2 defect: ARCH-2 passed review but the orchestrator `Agent(...)` allowlist omitted `ml-agent` and `bug-fix`, so they were not dispatchable; "A1 Gate 1/3 missed it" (RL:298; issue #26; PR #27); new agent types also require a session restart (RL:296).
2. Brief-quality fault traced to the orchestrator: RV-TL found QX-1/QX-7 "trace to the orchestrator's brief", "Systemic cause = orchestrator briefing practice" (RL:416).
3. H7 exposure incident: the E1-P Evaluation Specialist ran commands naming H7 files; contained after read-only audits (`INCIDENT-H7-2026-12-03.md`; RL:387 verdict CONFINED).
4. Image rule: QA committed PNG screenshots, breaking `test_tracked_images_are_the_bundle_or_nothing`; "Lesson: QA evidence must not include image files" (RL:382; T43/T44 REJECT row RL:375); led to R-C revision of QA (T3 in `SAAD-TEXTS-2026-12-12.md`; official `agent-team/COVERAGE-MAP-EXTENDED.md`).
5. Course tool could not represent the Bug Fix Agent; "The tool counts three agents ... Saad directs four production agents" (`drafts/PRODUCTION_AGENTS.md:5`). Official coverage map still reads "Agents: 3 of 3 by G4. Origin notes: 1 of 1" (official `agent-team/coverage-map.md`).
6. Communication friction around who authored what: #345 ("this was all me talking and is all signed off as me") required relabelling across packet, notes and coverage map (`DEC28:265`).
7. Telemetry analyst and Codex reviewer have no real-use record (section 4).

**Learned (candidates)**
- Origin notes need dated pre-existing friction (FINAL_REQUIREMENTS:48), and Saad wrote T1/T2 for Bug Fix/ML Agent from T20/T41 and #52-#55/#152 events respectively.
- Agent definitions need a static registration test (A2 PR #27) and QA instructions need explicit "evidence storage" rules (R-C).

### 2.4 Tech & Tools

Preserved evaluation record is in section 5. Section-level evidence:

**Went right**
1. One authoritative headless engine, same `engine.step` for humans and agents, per-seat observation only (`AGENTS.md` Engine); leak probes at every Gate 2 (e.g. RL:19, RL:105+, RL:194, RL:205: "No leak").
2. Pure-Python, hash-pinned policy inference with labelled fallback: TR-3 weights SHA-256 7723bcee...; "a failed TR-3 decision becomes one labelled WAIT" (`G4_EVALUATION_SUMMARY.md:7-11`, `:53`); fallback double-count found and fixed (#317, FB-COUNT-c1, RL:446+).
3. Deterministic replay: 120 games 0 mismatches; 52 training games replay to traces (`G4_EVALUATION_SUMMARY.md:50`); browser-vs-server parity 21/21 games identical (RL:485).
4. Hosted build via Pyodide + Phaser pinned versions (#25); browser smoke on gold; Cloudflare tunnel default (#304/#310, AS-22).
5. Tools: `verify_models.py`; `session-evidence`, `game-rules-audit`, `evaluate-rival` skills (`.claude/skills/*`); PixelLab art (OQ-8; AS-12; RC4-DK-ART PR #82); Playwright/Chromium for web checks.

**Went wrong**
1. Evaluation quality limits (all recorded): H6 held-out NOT SUPPORTED (13/16 vs bar 14); effective n near 8 because duels are deterministic (`RESULTS-T09.md`); H7 never run ("No held-out (H7) evaluation", `G4_EVALUATION_SUMMARY.md:63`); TR-3 REJECT 7/9; one seed (`:64`).
2. PPO inference errors were swallowed to WAIT and not recorded in H6 rows: "PPO inference errors ... were not recorded in the held-out rows" (`RESULTS-T09.md`, #84).
3. Training stalls and stalemates: TR-1 13 updates stalled >40 s ~60 % of wall time (`TR-1-CONSOLIDATED-REPORT.md` section 1); 62% stalemate rate on V7 (#202); TR-3 186 time-up draws (`REP/TR3-EVAL.md:84`).
4. Brittle tests pinned to environment: git abbreviation (RL:474), shell=True (RL:454), real tunnel opened by CLI test (RL:446), held-out ledger tests need clean tree (AS-31:34-35), `tests/test_t22_server.py:148` env-dependent (#331).
5. Browser latency for TR-3 not measured; two-machine online play never verified (`G4_EVALUATION_SUMMARY.md:41-42,66`; `TRACKER.md` T13 row "not run on two machines").
6. CI policy: development `main` "no branch protection" on 2026-12-13 (`TRACKER.md` merge-policy paragraph) vs GitHub API now `protected: true`.

**Learned (candidates)**
- Deterministic matchups need start-clustered statistics (#210, #200).
- A frozen protocol is only as good as the artifact it targets (G4-RC Eval A weights mismatch).
- Keep model-selection exceptions explicit in docs, never "passed" (#300).

### 2.5 Playtesting & QA

**Went right**
1. Playtest kit approved and frozen before sessions: hypotheses, consent, protocol, questionnaire (#126; `docs/final/playtest/LOG.md:1-10`; hypotheses frozen at commit 54445c2, #150/#151).
2. Observations kept separate from interpretation; Saad's records stored verbatim (`PLAYTEST-P02-2026-12-11.md`, `PLAYTEST-P03-2026-12-13.md`, `PLAYTEST-P04-COMPARATIVE.md`, `LOG.md` sections 11-13).
3. Findings drove changes: P02 onboarding/dive-kick -> Controls panel (PR #87) -> P03 "did not encounter the dive-kick difficulties" (`LOG.md` sections 7, 8, 12). Saad's own playtests drove PT-1..PT-9 (`PLAYTEST-FINDINGS-2026-12-05.md`; #226-#262) and RC4/RC5 gates (`PLAYTEST-RC4-2026-12-08.md`, `...RC5-2026-12-09.md`, #295). Cold-start tester Cold G4 Playtest -> end screen (shipped, gold-end-screen) and tutorial (TUT-1) (`playtest/COLD_START_NOTES.md`).
4. Honesty about verification type: "internal QA verification, a different kind of evidence and not external playtest verification" (`LOG.md` 11.7). Release triage lists defects with deterministic strict-xfail reproduction, and states "None of these defects was reproduced from a recorded playtest trace" (`G4_RELEASE_TRIAGE.md:5`).
5. Telemetry was built (T20, #67/#68) with consent sentence (#126, #130 publish rooms XGJT, XUKM).

**Went wrong**
1. The only G2/G3 session (P01) has no recording and no observation sheet: "(no sheet committed)" (`LOG.md` section 4); section 5 tallies empty; no Session B (H1/H2) record found: sealed-condition table empty (`LOG.md` section 2).
2. External player count is thin: P01, P02, P03; P04 "is not counted as an additional distinct external player" (`LOG.md` section 3). P02 was "a friend of the developer".
3. PT-1 visual design rejected after Saad's second playtest (#240, `DEC28:157`); PT-1R rework (#241-#247).
4. P04 opponent was mis-described and corrected (PRs #93, #94; correction note in `PLAYTEST-P04-COMPARATIVE.md`).
5. XUKM (online H-v-H) was not on two machines (#136, `DEC26`); third-party verification protocol (`VERIFICATION_PROTOCOL_G4.md`) vs "Do not present a verification session that never happened as a pending link" (#338).
6. QA-side: no external verification session for B2 triage items (`TRACKER.md:91` "verification internal QA only").
7. Combat-balance question from P01 left open: "No change yet; the finding is an open question" (`LOG.md` section 7, #147).

**Learned (candidates)**
- Players adapt to avoidance with throws/repositioning (P02 E1) while P04 found the scripted baseline exploitable (`PLAYTEST-P04-COMPARATIVE.md`); an onboarding aid changed outcomes between P02 and P03 but "different players, so the difference is not attributed to the panel alone" (`LOG.md` section 8).
- Cold-start testing found issues internal QA did not (end screen, tutorial).

### 2.6 Top Three Lessons

See section 3.

---

## 3. Top Three Lessons: candidates (all for Saad to choose/word)

Each is tied to Shadow Masque events; the sentence is a proposed topic, not Saad's belief.

**Candidate A: Freeze the evaluation contract before measuring, and keep failures visible.**
Events: T09 H6 pre-registered bar 14/16, result 13/16 NOT SUPPORTED (#77, `RESULTS-T09.md:1`); TR-2 thresholds frozen (#212); TR-3 REJECT on C1 (146 vs 148) and C5 (186 vs 71) shipped only by documented exception (#300; `G4_EVALUATION_SUMMARY.md:29`); H7 sealed and never opened (`INCIDENT-H7-2026-12-03.md`).

**Candidate B: Independent verification plus file handoffs catches what the builder misses, but only if the chain itself is checked.**
Events: QA REJECTs T07/T13/T20/T43/PT-DK (RL:110,121,171,301,434); A2 allowlist miss (RL:298); RV-TL: defects traced to the orchestrator's brief (RL:416); H7 exposure (`INCIDENT-H7`); screenshots in git -> R-C; targeted-suites-only integration failures (RL:424,430); Codex/Oz sessions outside the chain with builder-only checks (AS-22, AS-32, AS-33) later gated for AI3 (RL:484).

**Candidate C: Changing rules after training is expensive: playtest and lock mechanics before training.**
Events: PT-6 spike rule (#258) and PT-7 knockdown/disarm (#248-#251) -> TR-2 0.685 -> 0.410 (#279) -> TR-3 plan "After guard combat" (#280); first TR-3 launch deferred until mechanics playtest accepted (#290); RC5 playtest passed before launch (#295, `DEC28:211`); TR-3-FT no meaningful improvement (#300).

**Alternates**
- D: Playtests change design more than metrics (PT-1 rejection #240; P02 -> Controls panel -> P03; Cold G4 Playtest -> tutorial; PT-6 "I do not want this mechanic", #258).
- E: Be explicit about what an agent team is allowed to count as (identity policy #220; Bug Fix not representable in course tool; "Never misclassify an agent merely to satisfy an automated counter").
- F: Resource and environment fragility (load average 130-200; storage 1.3 GB; CI abbreviation drift; test pins on environment).
- G: Release reproducibility as a feature (archive hashes, ALIGNED checks, frozen gold tags #338, successor tags rather than moving gold).

---

## 4. Agent-team accounting

Legend: **P** persistent production agent (native definition, brief/report chain); **T** temporary specialist session; **D** dev tool/session outside the formal chain.

### 4.1 Roster table

| Agent | Class | Why introduced (decision / record) | Responsibilities, config, model | Contributions with evidence | Handoffs | Failures, disagreements, corrective actions |
|---|---|---|---|---|---|---|
| Production Orchestrator | P | Saad's request to formalise workflow into "a central Production Orchestrator running Claude Opus 5.5" (AS-15, quoted); #11 (commit orchestration files); #16 subagents Sonnet | `.claude/agents/orchestrator.md`: `claude-opus-5-5`, tools incl. `Agent(tech-lead, ml-agent, bug-fix, qa, evaluation-specialist, requirements-auditor, telemetry-analyst, rules-reviewer, Explore, claude-code-guide, web-fetch)`; `.claude/settings.json` agent=orchestrator; procedure `agents/orchestrator.md`. Routes, writes briefs, runs Gate 3, records. Not a course role (`COURSE_ROLE_MAP.md`) | 305 commits; REVIEW_LOG 485 lines; sessions AS-20..AS-29 (models from `verify_models.py`); briefs `tasks/` (455 files) | brief -> worker -> ... -> Gate 3 -> Saad (`HANDOFF_PROTOCOL.md`) | A2 allowlist miss (RL:298); briefing-practice cause (RL:416); H7 exposure by delegated worker (INCIDENT-H7); main-checkout commit incident (RL:475); STATUS.md stale. Corrective: A2 PR #27 regression test (#193); brief-template line proposed (RL:416) |
| `tech-lead` | P (course role `tech`, counted) | Native from AS-15; ARCH-2 narrowed scope (#187) | `.claude/agents/tech-lead.md`: `claude-sonnet-5-5`; Read, Grep, Glob, Edit, Write, Bash; isolation worktree; writes engine/web/server/baselines | 464 commits; e.g. T01, T04, T05, T13, T22, TUT-1, WEB-PARITY (RL:485), RC release assembly | Tech Lead -> QA (`reports/<T>-tech-lead.md`) | Early subagent records show `claude-opus-5-5` for T01/T04/T14 (AS-13-t01, AS-13-T04, AS-14-t14) vs #16 -- see Gaps. REJECTs: T07, T13, T20, T43 (RL:110,121,171,301). RV-TL: "No Tech Lead revision supported" (RL:416). Corrective: Bug Fix split (T1 in `SAAD-TEXTS-2026-12-12.md`) |
| `qa` | P (course role `qa`, counted) | Native from AS-15; course starter role | `.claude/agents/qa.md`: Sonnet 5.5; writes tests + reports on `gate/<T>-qa`; never production code; R-C revision 2026-12-12 (images stay outside git, T3) | 239 commits; Gate 1 on every task; e.g. RL:121, RL:301, RL:443, `gate/G4-PR-qa` ACCEPT WITH NOTES (#331); WEB-PARITY f5288ec | QA -> Bug Fix on REJECT (`reports/*-qa-defects.md`) or -> Eval/orchestrator | Committed PNG evidence (RL:375-384); interruptions by usage limit (RL:110,171); QA's F1 tests contradicting #317 replaced (#320). Corrective: R-C (T3) |
| `evaluation-specialist` | P (supporting; not registered, #218/`PRODUCTION_AGENTS.md:22`) | AUDIT-C (11-23) and plan; Gate 2 for AI/baseline/hidden info | `.claude/agents/evaluation-specialist.md`: Sonnet 5.5; writes eval code, probes, reports on `gate/<T>-eval`; skill `evaluate-rival` | 139 commits; leak probes (RL:19,105,194,205); T09 H6 run (`RESULTS-T09.md`); TR3-EVAL (`REP/TR3-EVAL.md`); AI3 Gate 2 (RL:484), WEB-PARITY parity (RL:485) | QA -> Eval -> orchestrator | T20-fix1 Gate 2 REJECT (RL:194); E1-P exposed H7 files (INCIDENT-H7); Eval A pointed at legacy weights (RL:454). T09 stopped before H6 on literal "0 stale" health check (RL:169, resolved #80) |
| `ml-agent` | P (registered by Saad under `bi`, #218) | ARCH-2 #187; Saad: "Another claude code session is working on the PPO and RL agent" (#52-#55 context), "We will worry about the retraining later" (#152) (official `handoffs/2026-12-12-student-to-bi.md`) | `.claude/agents/ml-agent.md`: Sonnet 5.5; `agents/rl/**`, `tools/rl/**`, backlog; never starts training without named approval (#189, #197) | 80 commits; M1-M5, TR-1 (#206), TR-2 (#212), TR-3 (#286-#296), TR-3-FT (#298), AI3 (`REP/AI3-ml-agent.md`) | ML -> QA -> (Eval) -> Gate 3 | Reward/behaviour issues: TR-3 time-up draws; TR-3-FT no improvement (#300); PT-2 `pt2ml_measure.py` imported evaluation package from RL code -> test failure (RL:424) |
| `bug-fix` | P (Saad: "recognized as production agents", #218; course tool cannot represent it) | #187 ARCH-2; Saad's origin text T1 (T20/T41 repair cycles) | `.claude/agents/bug-fix.md`: Sonnet 5.5; files named in defect handoff; max two cycles/defect; no test weakening | 73 commits; T43-c1 (RL:301), PT-DK fix1-fix5, CF-c1, FB-COUNT-c1, G4-ABBREV-c1, SPK-DEATH, TUT-1-c1, BL3-EVAL-1 | QA defect handoff -> Bug Fix -> QA | PT-DK needed 3 cycles (RL:434, #256). Third cycle approved by Saad |
| `requirements-auditor` | T (temporary, #218 "no claim") | AUDIT-D plan; G2/G3 audits (AUDIT-G23, G23-final); G4 audits (G4-AUDIT-2, G4-FINAL-AUDIT); H7-INC/INC2 (#203) | `.claude/agents/requirements-auditor.md`: Sonnet 5.5, read-only + Write for its report only; tools Read, Grep, Glob, Write, Bash | 23 commits (2026-11-26..12-13); 17 `audit/*` branches (AUD-ROLES, G23-final, H7-INC2, RV-TL, TOOL-X, G4-AUDIT-2, G4-MATRIX-2 ...) | auditor -> orchestrator -> Saad | G2/G3 audit found four blocking deficiencies fixed in T37 (#149). Corrective: T37 |
| `telemetry-analyst` | T (not formal, #69) | #67-#69 telemetry + analyst | `.claude/agents/telemetry-analyst.md`: Sonnet 5.5, read logs, Write report | Only `REP/T21-dryrun-telemetry-analyst.md` -- "This is a dry run, written by the Tech Lead following the analyst procedure ... not a real analyst's work" | none real | No real analyst run on P01/P02 telemetry found in `reports/`. Say so plainly |
| `rules-reviewer` (Claude) | T (review role; folded into QA rule check, `COURSE_ROLE_MAP.md`) | Midterm instrument (first commit 8295fc0); Saad-run review of flip (AS-13) | `.claude/agents/rules-reviewer.md`: Sonnet 5.5, tools Read, Grep, Glob only | `docs/reviews/INDEPENDENT-REVIEW-flip-r-v22.md`; `REP/{T09,PT,PT-6R-RR,PT-7-RR}-rules-reviewer.md` (4 reports saved by orchestrator, RL:176) | verbatim save by orchestrator | N/A besides read-only limit |
| `pop-rule-reviewer` (Codex) | D (defined, commit 43c5520 2026-11-16) | Course-style independent reviewer for Codex | `.codex/agents/pop-rule-reviewer.toml` ("Saad commits your output verbatim to docs/reviews/") | **No run record found** in `docs/reviews/`, `REVIEW_LOG`, or sessions; AUDIT-D "B1 omits Codex reviewer" (`REP/AUDIT-D-requirements.md:27`) | -- | Not found |
| Skills `game-rules-audit`, `session-evidence`, `evaluate-rival` | D (skills, not agents) | `.claude/skills/*/SKILL.md`; first 8295fc0/43c5520 | game-rules-audit used in AS-13, AS-32, AS-33 audits; session-evidence in every session record; evaluate-rival in AS-33 | `docs/audits/AUDIT-2026-11-18-flip-r-v22.md`, `...12-14-spike-safe-default.md`, `...12-16-tr4.md` | -- | Builder audits only ("not an independent rules audit", AS-31) |
| Helper subagents (`Explore`, `claude-code-guide`, `web-fetch`) | T | On orchestrator allowlist | Read-only helpers | AS-15 "Subagent and settings docs were read through a `web-fetch` subagent" | -- | Not found elsewhere |

### 4.2 Temporary sessions and other tools (not in the formal chain)

| Session / tool | Date | Evidence | Notes |
|---|---|---|---|
| claude.ai sandbox with generic subagents | 2026-11-23 to 11-24 02:00 | `ST:77-78`; AUDIT-A..D (`REP/`); `PLAN-2026-11-23.md` | Briefs name `/home/claude/sm/...` paths; "historical" |
| Claude Code implementation sessions AS-01..AS-10, 12, 13 | 2026-10-26 to 2026-11-23 | `docs/agent-sessions/` | Midterm; Claude Code CLI; AS-03 live model claude-haiku-4-5 |
| Codex desktop AS-11 (art download) | 2026-11-16/17 | AS-11 header | model not shown |
| Codex AS-22 (Cloudflare Tunnel default) | 2026-11-30/12-01 | AS-22 header: model `gpt-6.1-sol`, "Independent review: No" | Landed after QA/Bug Fix cycle (CF-c1, RL:446) |
| Headless orchestrator probe/smoke (SMOKE-01) | 2026-11-24 | AS-15 | Sessions 197da38f, 50115623 on Opus + Sonnet |
| Codex AS-31 (Controls panel) | 2026-12-14 | AS-31: "Model: Not independently verified"; "Independent review: No" | Merged as PR #87 -> `gold-controls-panel` |
| Oz in Warp AS-32 (spike-aware Default) | 2026-12-14 | AS-32: model setting "auto"; builder checks | Superseded by SPK-DEATH (Default rename), PR #105 |
| Codex GPT-6 AS-33 (TR-4) | 2026-12-16 | AS-33 | Trained/evaluated TR-4 on branch `training/tr4-five-opponent-rl`; committed unchanged at Saad's request (`TASK/AI3.md`); gated post hoc (RL:484) |
| "standalone Claude Code session" for G4 close-out | 2026-12-13 | `G4_FINAL_HANDOFF.md:3` (written so a new standalone session could continue) | No record found that it was used |
| Session 30 | 2026-12-13/14 | AS-31 refers to "local session 30" | **No `docs/agent-sessions/30-*` file** |

---

## 5. Tech & Tools: historical evaluation record (verbatim; nothing re-run)

### 5.1 Baselines
- T05-fix1 Gate 2 (RL:74, 2026-11-24): "1,040 swap-balanced duels: vs WAIT 513/520, vs Random 502/520, A 251/260 = B 251/260 (no seat-B effect)."
- T07-run1 Gate 2 (RL:145): "Rerun of the final check on the committed file: 120 W / 8 D / 0 L, 0 errors, 0 fallbacks (seat A 60/4/0, seat B 60/4/0)... The 8 draws are one stalemate... E3: seeds may give identical duels; count 32 scenarios, not 128."
- Baseline versions: baseline-4, -disguise, -weapon, -lurk (historical); `-spk1..spk4` spike-aware/weapon (PT-6/PT-7, #268, #273, #275, #282); `baseline-kick-v1` (#291/#293); Default/Hunter/Skirmisher/Disarmer (BL3, RL:482).
- PT-6 provisional table, PT-7: `be6afaf none baseline-4-spk1: G 54W 25L 1D 0A /80 0.675 [0.566,0.768] | TR-2 died spikes 16 guard 2 stabbed 7 | time-up draws 1` (`docs/final/evaluation/PT7-p1-eval-results.md`).
- BL3 (RL:482): "Hunter/Disarmer strong; Skirmisher strong vs default (77/100), parity vs spk4 as seat B, throws rare in arena. QA-1 standoff is a documented limitation. Online server only (TR-3 pin). No browser run."
- Spike-aware default: Saad's report "There is an issue or bug with the existing baseline, it dies almost immediately by being pushed into spikes when fighting the guard" and "Yes the spike aware is still dying immediately" (`TASK/SPK-DEATH.md:6-9`); fix PR #105.

### 5.2 Held-out H6 (T09, one run, 2026-11-25) -- NOT SUPPORTED
Verbatim top lines of `docs/final/evaluation/RESULTS-T09.md`: "Pre-registered verdict (decision #77): NOT SUPPORTED. The PPO rival won 13 of the 16 held-out duels; the bar was at least 14 of 16 with no aborted duel. 'Not supported' means the improvement over the scripted baseline was not shown at this bar. It does not mean the rival is worse." Table: "PPO rival, all 16 duels | 13 | 2 | 1 | 16 | 0.57 to 0.93"; seat A 7W 1D 0L / seat B 6W 1D 1L; "Starts won in both seat orders (sweeps): 5 of 8"; "the PPO seat did not stay at 0 stale on H6 ... PPO 21, baseline 18"; "No strength claim is made"; "Effective n near 8: the reported intervals are optimistic." Weights ppo-run-1 80e4a110...; H6.json d013152a... (ran once, ledger `evaluation/heldout/ledger.jsonl`). Disclosed gap: PPO inference errors not recorded in H6 rows (#84).

### 5.3 Held-out H7 (never run)
- Sealed `aa2c0dd`; "H7 retained, unmodified, under the original seal aa2c0dd, reserved for one final frozen candidate" (`INCIDENT-H7-2026-12-03.md`); exposure incident verdict "CONFINED".
- "No held-out (H7) evaluation. Every evaluation start is a training start; no claim about unseen starts." (`G4_EVALUATION_SUMMARY.md:63`); not authorised (#300, #312 C; `G4_RELEASE_TRIAGE.md` section 4).
- H7 frozen numbers #185 (8 starts / 16 games; FAIL if <=4.0 win-equivalents ...); E1 amendments (#235, #236 ledger residual accepted).

### 5.4 TR-1 (scroll-run-2), 2026-12-03/04, shipped policy unchanged
`TR-1-CONSOLIDATED-REPORT.md`: command, 324 updates / 5,184 episodes / 342,733 decisions, 0 policy errors, completion "successful: true", "13 updates stalled for more than 40 s each, about 60 % of the wall time", "It does not claim the new policy is better than the shipped one."

### 5.5 TR-2 (scroll-run-3, weights 254690a8...), 2026-12-05
RL:405: "Overall #212 verdict **PASS** (6/6 frozen pooled criteria; ml/TR-2-R 4b7b441; QA e2019b7 independent recompute; Gate 2 1bb3089)... Confounds: one seed; mix change (self-play 50->30, lurker 20); 9.3x more updates (3,018 vs 324); logging on vs off; development starts only... PASS does not authorise deployment..." RL:412: "6/6 criteria pass on pooled estimates; D2 clustered lower bound ~37.0% < 38.5% (qualifier travels with PASS)." Storage: #213 "one-time exception to the 500 MB storage budget" (1.3 GB overrun, RL:405); #214 "Record the failure to monitor storage during training as a production-process lesson". After PT-7 rules, #279: "TR-2 drop 0.685 -> 0.410 under PT-7".

### 5.6 TR-3 (tr3-run-1, weights 7723bcee...) -- REJECT, shipped by Saad-approved exception
Verbatim from `REP/TR3-EVAL.md:80-88`:

| # | Criterion | Threshold | TR-3 | TR-2 control | Result |
|---|---|---|---|---|---|
| C1 | in-sample strength, greedy, 256 games, wins | >= 148 | **146** (0.570, Wilson 0.509 to 0.629) | 116 (0.453, 0.393 to 0.514) | **FAIL** (2 wins short; Wilson lower 0.509 does not exceed the control's upper 0.514) |
| C2 | out-of-mix non-regression, greedy, 448 games, wins | >= 205 | 311 (0.694) | 227 (0.507) | PASS |
| C3 | spike deaths, greedy, 704 games | <= 64 | 0 | 128 | PASS |
| C4 | weapon class, wins of 64 vs spk4 / spk2 | >= 20 / >= 18 | 54 / 42 | 27 / 25 | PASS |
| C5 | time-up draws, greedy, 704 games (aborted must be 0) | <= 71 | **186** (aborted 0) | 36 | **FAIL** |
| C6 | losses on tuning starts, 352 games | <= 148 | 38 | 148 | PASS |
| C7 | training integrity | | all conditions met | | PASS |
| C8 | determinism, hidden information | 0 mismatches | see section 3 | not re-run | PASS |
| C9 | guard-sweep loop games | <= 12 / <= 124 | 4 / 26 | 12 / 124 | PASS (both) |

Report verdict: "REJECT (TR-3 fails frozen criteria C1 and C5; the evaluation itself is valid and found no defect)". Report text: "TR-3 has traded the control's spike deaths and losses for a passive, cautious style that often runs out the clock." (`:92`). Training: 1,722 updates, 2,486,210 steps, 5,111.8 s; 0 policy errors, 0 fallbacks in 8,448 rows. Totals greedy: "457 wins, 61 losses, 186 draws (control 343 / 323 / 38)" (`:93`).
TR-3-FT: "TR-3-FT no meaningful improvement" (#300). Saad-approved exception, his words: "Select Option 2: TR-3 as the intended shipping policy through an explicitly documented exception, subject to external playtest acceptance" and "Preserve all nine original thresholds ... never describe TR-3 as passed" (#300, `DEC28:218`). Signed texts: T4 and replacement sentence #325 (`SAAD-TEXTS-2026-12-12.md`, `...-13.md`). Hold clarification: "the previously disclosed TR3-EVAL REJECT under decision #300 is an accepted exception, not a new Hold condition" (#340/#341 duplicate rows, `DEC28:259-260`). Finalised: "Play test works and I approve, we can finalize this as our AI trained rival" (#302), safeguard kept (#303), P02 no trigger (#307).

### 5.7 Fallback
- Deterministic labelled `WAIT` fallback; seven forced-failure tests listed in `README.md`; "the fallback was never triggered in the 8,448 evaluation games (0 errors)" (`G4_EVALUATION_SUMMARY.md:53`).
- G4-RC forced-failure evidence `docs/final/orchestration/evidence/G4-RC/forced_failure/` (pygame, server, trace, runner = 1 each; web console logged 2 raw entries, RL:454).
- Double count found and fixed: #315-#321; `failed_decisions` is the authoritative count, `fallbacks` the raw diagnostic list (#321, `DEC28`). Online live AI seat never aborts on fallbacks (#49).
- Taxonomy and "TR-2 immutable policy fallback" wording corrected (RL:460 N2; #324 F2).

### 5.8 TR-4 and AI3 (post-Gold)
- `docs/final/evaluation/tr4/README.md` table (Development W-D-L / separate-start win rate): Default 53-1-10 / 77.1%; Hunter 51-0-13 / 82.3%; Skirmisher 55-0-9 / 75.0%; Disarmer 56-0-8 / 87.5%; Lurk 47-4-13 / 54.2%; TR-3 42-8-14 / 56.3%. "The frozen course H6 and H7 suites were outside this comparison." Selected update 20 "using development results"; scripted components "are part of the tested rival's strength"; actor-only won 0/64 vs Lurk, 5/64 vs TR-3 (timeouts 61/53).
- Provenance: Codex GPT-6 session AS-33 with builder-only checks; later agent Gate 2 (3bbb102): "hidden-info clean; deterministic; Aggressive>Average>Easy pairwise (46-14, 70-12, 50-26 of 96), all three beat Default about 90-6; Easy is weakest head to head. Latency within budget idle, 0.1 to 0.4% slow under 2x load. Online server only." (RL:484). Saad: "I played all three and its good, aggressive isn't necessarily the hardest, but different which is what I was going for" (RL:483).
- WEB-PARITY Gate 2 (RL:485): "21/21 browser-vs-server parity games identical; no leak; 0 over-budget at 1x and 4x CPU throttle, TR-4 picks 5.8% at 8x ... slow device stutters ... no on-page sign of fallback".

### 5.9 Other Saad-approved exceptions and waivers (each with decision)
| Exception | Decision | File:line |
|---|---|---|
| TR-3 shipped despite C1/C5 REJECT | #300, #302, #303, #340/#341 | `DEC28:218,220,221,259` |
| One-time 500 MB storage exception (TR-2, 1.3 GB) | #213, #214 | `DEC28:130-131` |
| Training-smoke wall-clock failure accepted as environmental; merge PT-9 | #263 | `DEC28:180` |
| 26 historical-bot tests marked "old-rules history" | #270 | `DEC28:187` |
| T44 byte pins re-pinned + evidence labelled pre-R-V22a | #232 | `DEC28:149` |
| H7.frozen_commit narrow exemption; ledger numstat residual | #235, #236 | `DEC28:152-153` |
| Greedy-vs-sampled inference: sampled closed as unsuccessful, greedy default | #210, #211 | `DEC28:127-128` |
| Guard-sweep loop learned by TR-3 accepted; disclosure | #283 | `DEC28:200` |
| Env-dependent test limitation accepted | #331 | `DEC28:249` |
| QA-1 expected failure kept as known limitation | #209 | `DEC28:126` |
| Human sees 11x3 view; AI 4x1 (disclosed asymmetry) | #226, #227, #241 | `DEC28:143-144,158` |
| T18 not required for G4 | #342 | `DEC28:262` |
| Disguise limitation accepted for G4 (P04) | P04 record sections 5 and 7 | `PLAYTEST-P04-COMPARATIVE.md` |

---

## 6. Student accountability: decisions Saad retained

All rows are Saad's words recorded in the named files (quotes verbatim). Orchestrator readings are omitted.

| Category | Decision / quote | File:line |
|---|---|---|
| Scope and priorities | "Online play demo it locally, and defer it." (#1; overturned by #35 "Build it for G2/G3"); "Traps is a G2 target" (#2); "Pyodide + Phaser" hosting (#12); "G2/G3, Sat Nov 28" (#13); "T28 as approved" scrolling window (#152); #153 "Isolated line"; #311 "Release readiness over new features" | `DEC23:12-14,30`; `DEC24:34`; `DEC28:69-70,229` |
| Scope and priorities | "Freeze after T23-fix1" (#118); SCOPE_LOCK "Approve with playtest line fix" (#127); close-out rule (#148, #149 "Approve option 1: one targeted fix round, then freeze."); official G4/G5 dates (#215) | `DEC26`; `DEC28:132` |
| Mechanics / creative | Duel limit "Make the duel time limit 5min" (#5); hop raises suspicion (#4, "48 per hop" #18); TAKE always legal (#15); traps spec "Accept recommendations" (#22); "Crouch is fine for now" (#73); flip default (#53); 2-tick grace (#54); "Yes, kneel takes it" (#94); trap key (#170); "Keep it as an intentional behavioral tell" (#171) | `DEC23:16-23`; `DEC24`; `DEC28:87-88` |
| Mechanics / creative | PT-6 "Careful stepping currently grants spike immunity ... I do not want this mechanic in Shadow Masque." (#258); knockdown design (#248, #250, #251); dive kick input fix (#253); RC4 "4. New art is needed, 3. yes the heart loss should wait for the sword to reach." (#288); PT-1 visual design "I reject PT-1's current visual design" (#240); "The side-scrolling and full-screen visibility are acceptable for now" (#247) | `DEC28:157,164-165,175,205` |
| Player experience / AI difficulty | AI rival = PPO RL policy (#3); "AI Model (trained)" honest names (#88); private AI rooms (#95); TR-3 default (#306); P02 "I recommend retaining the current TR-3 behavior" (#307); T4 "I do not want to force the AI into..."(`LOG.md` 11.6); AI3 picker: "Just like how baselines have different versions I want different AI model versions to pick from. 1. Aggressive (TR-4 Pressure) 2. Average (TR-4 Tactics) 3. Easy TR-3 or TR-4" and "Easy = TR-3" (2026-12-16); "different which is what I was going for" | `DEC23:14`; `DEC24`; `DEC28:224-225`; `TASK/AI3.md:5-9`; `REVIEW_LOG.md:483` |
| Player experience (post-Gold) | Cold start: "the second will be a bug addition I will try to add before the G5 date" (Cold G4 Playtest tutorial); TUT-1-c1: "1. Yes skip and back buttons are allowed. 2. No need for climb specifically. 3. Have the Bug fix agent fix it up."; "Tutorial looks good!"; WEB-PARITY "1. bring the browser-only page up to date"; SPK-DEATH "it dies almost immediately by being pushed into spikes" | `playtest/COLD_START_NOTES.md`; `TASK/TUT-1-c1.md:3-6`; `REVIEW_LOG.md:481`; `TASK/WEB-PARITY.md:5-8`; `TASK/SPK-DEATH.md:5-9` |
| Evaluation criteria / exceptions | Scenarios D1/B2/I3/F5/H6 approved (#9); B2 "Below 50/100" (#58); T09 bar "Approve the bar" (#77); "Go, run it once" (#79); H7 separations/tie-break (#165, #166, #185); TR-2 criteria "Approve all six proposed numeric acceptance criteria" (#212); TR-3 C1-C9 kept (#293); TR-3 exception (#300) | `DEC24:120,176,192`; `DEC28:82-83,102,129,218` |
| Evaluation criteria / exceptions | Weights/budgets: "Try less than $1 for a smoke test" (#8); "Go, 4,800 s cap" first PPO run (#51); TR-1 (#206); TR-2 (#212); TR-3 (#296 "I approve"); TR-3-FT "Approve 4db0153 with wrapper 184a1f9c, one 20-minute run" (#299) | `DEC23:19`; `DEC24:81`; `DEC28:123,129,214,217` |
| Agent responsibilities / verification | "Also for the subagents use Sonnet" (#16); ARCH-2 approval + adjustments (#187-#191); ml-agent/bug-fix allowlist (#193); "I want both the ML Agent and Bug Fix Agent recognized as production agents." (#218); #220 identity policy ("coverage categories, not restrictions"); T43 repair route (#194); course-tool extension TOOL-X (#221-#224); orchestrator pushing/PRs/commits to main under rules (#27-#29) | `DEC23:34`; `DEC24`; `DEC28:104-108,135,137` |
| Agent responsibilities / verification | Signed texts T1 (Bug Fix origin), T2 (ML origin), T3 (R-C), T4 (TR-3 exception) (#322, #324, #325); T43 H1 decision (#343); authorship labels (#345): "this was all me talking and is all signed off as me" | `SAAD-TEXTS-2026-12-12.md`; `SAAD-TEXTS-2026-12-13.md`; `DEC28:240,242-243,263,265` |
| Gold / release | "Git tag: gold" ... "Shadow Masque -- G4 Gold Candidate" (#335); "I approve official repository publication." (#337); "Freeze both Gold tags and preserve the published artifacts." (#338); "I prefer a controlled version of Option B." (#340); merges PR #85/#8 (#344); hosting "Approve Option A" (#333); "No further development, training, evaluation, production audits or agent delegation is authorized." (#344) | `DEC28:253,255-256,258,264,251`; `DECISION-340-G4-PUBLICATION-2026-12-13.md` |
| Post-Gold | Brief-supplied (student-provided facts, not recorded as decisions): original Gold approved, all post-Gold changes approved, QA verified, website reflects them (G5-BRIEF.md). Records found: Saad quotes in task briefs (above), REVIEW_LOG rows 479-485, merged PRs #103-#107 by `SaadSatter`. **No numbered decision after #345.** | see Gaps 1 |

---

## 7. Reflection questions Saad must answer before each section can be finalised

**Process.** (1) Which decisions do you want named as the ones that most shaped the project order (scope, gates, freeze)? (2) How do you want the Alpha/Beta acceptance checks (#140) described given `TRACKER.md:91` says several were not recorded as dated checks? (3) Why did you prefer the gate order QA -> Eval -> Gate 3 -> your merge, and what did you change after gates failed (PT-2, PT-1)? (4) State in your own words the boundary slips you want recorded (the retrospective question in FINAL_REQUIREMENTS:86). (5) What do you want said about the G5 date (Dec 18 per #215 vs the stale PROJECT_PLAN)?

**Production.** (1) Which task sequences do you regard as the model "went right" examples? (2) How do you describe the schedule shifts (Alpha/Gold, G4 Dec 11 -> Dec 14)? (3) What does the post-Gold work (TUT-1, BL3, AI3, WEB-PARITY) represent in your terms -- bug fix, polish, scope expansion -- and which decision of yours authorised each? (4) How should the Codex/Oz-built features (Cloudflare, Controls panel, spike default, TR-4) be characterised relative to the agent chain?

**Team & Communication.** (1) For each agent, what recurring friction (two dated instances) do you want cited, beyond T1/T2/T3? (2) Do you want the orchestrator, evaluation-specialist, requirements-auditor, telemetry-analyst, rules-reviewers and the Codex reviewer counted as production agents, supporting, or temporary (the course tool says 3; you direct 4)? (3) What do you want to say about telemetry-analyst, which has only a dry-run record? (4) Which disagreements with agents (e.g. QA F1 tests vs #317; H1 reject; #345 labels) do you want told, and how did you resolve them? (5) Your view of the orchestrator's own failures (A2, brief practice, commit incident).

**Tech & Tools.** (1) How do you want TR-3's REJECT/exception presented in the AAR? (2) How do you want TR-4/AI3 positioned given its provenance (Codex session, development-start evaluation only, no H6/H7)? (3) Which tools were worth the cost (Pyodide, PixelLab, Playwright, Cloudflare)? (4) What do you want said about never running H7 and H6's NOT SUPPORTED outcome? (5) How to describe the fallback evidence (never triggered in evaluation; forced-failure tests only)?

**Playtesting & QA.** (1) What do you conclude about P01-P04 and Cold G4 Playtest and your own playtests as evidence? (2) Which "went wrong" items do you accept (thin external sample; Session B not run; P04 mis-description)? (3) Which three classmate builds and showcase feedback will be cited (not in these records)? (4) Which findings changed your mind about the design, in your words?

**Top Three Lessons.** Which of A-G (or none) do you adopt, and what is your own wording and evidence link for each?

---

## 8. Gaps and inconsistencies between records

1. **Post-Gold decisions unrecorded.** Newest numbered decision is #345 (2026-12-14, `DEC28:265`). #344 says "No further development, training, evaluation, production audits or agent delegation is authorized" (`DEC28:264`; `G4_FINAL_HANDOFF.md:5`). Post-Gold work used tech-lead, qa, evaluation-specialist, bug-fix, ml-agent (RL:479-485; `TASK/*`). Authorisation exists only as quotes in briefs/REVIEW_LOG plus the brief's student-provided statements; no formal approval record found. Per the brief this must not be fabricated.
2. **STATUS.md stale and internally inconsistent**: top block 2026-12-15 says "No worker running"; omits BL3, SPK-DEATH, AI3, WEB-PARITY; says `main` is branch-protected (confirmed by `gh api` today: `protected: true`) whereas `TRACKER.md` (checked 2026-12-13) says development `main` has "no branch protection"; STATUS still carries a 2026-11-24 block claiming gameplay on `main` unchanged since 721b3e6 (flagged stale in `TRACKER.md:3`).
3. **Decision numbering**: #340 and #341 each appear twice (`DEC28:258-261`); #115 absent; in `DEC26` rows #109-#115 follow #118. Cite by date plus title where ambiguous.
4. **G5 date**: `PROJECT_PLAN.md:26` and `REQUIREMENTS_CHECKLIST.md:45` say Mon 14 Dec; #215 says Friday Dec 18, 7:00 p.m. (`DEC28:132`); ST:5 lists it as waiting on Saad. G4 dates also changed (Dec 5/7/11/14; #195, #215).
5. **Gate decisions issue**: course repo issue #1 "Gate decisions" has an empty-comment thread via the API (only the body text); Gold approval cannot be evidenced from it (and `G4_FINAL_HANDOFF.md:3` explicitly does not claim instructor approval).
6. **Tags and release naming**: `gold` (12-13), `gold-controls-panel`, `gold-end-screen` (marked Latest/"current Gold candidate", `REQUIREMENTS_CHECKLIST.md:19`); official `game/` was synced to successors (official PRs #10, #21, #23-#26), so official main is not byte-equal to the `gold` tag. AAR must state which build each claim refers to. GitHub Releases exist only in the dev repo (brief).
7. **TR3-EVAL control time-up count**: C5 row shows control 36 (`REP/TR3-EVAL.md:84`, also `:92` "the control had 36"), but the greedy totals line gives control 343/323/38 (`:93`; `G4_EVALUATION_SUMMARY.md:26`). Not reconciled in the sources read.
8. **"Eval A as specified"** evaluated legacy `ppo-run-1` (72 rows) rather than TR-3 (RL:454); the supplementary TR-3 driver fixed it (RL:459+); G4_EVALUATION_SUMMARY.md describes Evaluation A as regression, not strength.
9. **Model verification**: early REVIEW_LOG rows state "verified: transcript"; many later rows say "claude-sonnet-5-5 (configured; not verified)" (e.g. RL:301, 412, 416, 419). Session records AS-31/32 have no verified model. AS-13-t01, AS-13-T04, AS-14-t14 record Tech Lead subagents on `claude-opus-5-5` although #16 (11-23 22:16 ET) set subagents to Sonnet and exempted only T04-fix1 and T14 -- partly consistent (T14) but T01/T04 not explained in the sources read.
10. **Agent counts**: official coverage map "Agents: 3 of 3 by G4. Origin notes: 1 of 1" vs `external-agents.md` "Saad directs two such agents" beyond the starters (four total). Documented limitation; AAR should not restate "3".
11. **Telemetry-analyst** introduced by #69, but only a Tech Lead dry run exists (`REP/T21-dryrun-telemetry-analyst.md`). **Codex reviewer** defined (43c5520) with no run record. `docs/agent-sessions/30-*` missing though AS-31 refers to it; numbering clashes noted in `docs/agent-sessions/README.md`.
12. **Evidence label**: `inputs/FINAL_REQUIREMENTS.md:48` says "Existing agents can count with retrospective note"; #345 instructs removal of "retrospective" labels from signed texts and packet. Keep AAR wording consistent with #345.
13. **Storage and test pins**: TRACKER "Test evidence" line cites 2360/2373 test counts (2026-11-28 snapshot) while later counts are 4745-4933; use CI run ids (49094967543, 49211981243, REVIEW_LOG:485).
14. **TR-4/AI3 provenance**: AS-33 "Review: Builder's own checks"; `TASK/AI3.md` "Saad's pasted results are his, not verified by us"; later Gate 2 (3bbb102) verified ordering and hidden info only. TR-4 README's "majority wins" is on development and separate-start fixtures, not H6/H7.
15. **P04** was originally described with the wrong opponent; corrected in the same record and PRs #93/#94; `LOG.md` shows version rows out of order (1.4 before 1.3 in section 10).
16. **Not found** (state plainly in AAR): any real telemetry-analyst run on player logs; any Codex-reviewer run output; any recorded Alpha A2/A3/A4 check; any external two-machine online playtest; any H7 result; any decision numbered after #345; any approval comment on course issue #1.
