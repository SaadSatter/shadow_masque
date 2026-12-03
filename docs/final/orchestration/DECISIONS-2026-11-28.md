# Decisions 2026-11-28

## Tracker and plan refresh (orchestrator session after Saad's restart)

Saad's request (pasted, his whole message), quoted verbatim:

> I have completed the G2/G3 recording and am preparing the discussion post.
>
> I noticed that the official repository's TRACKER.md still has an empty weekly PPP, outdated task statuses and incomplete planning through Gold.
>
> Please prepare a targeted documentation refresh covering:
>
> - Current task statuses and evidence links.
> - Tasks through Alpha, Beta and Gold, with owner role, acceptance criteria, due date, dependencies and PR or test links.
> - A draft weekly PPP based on this week's actual progress, plans and problems, for my approval.
> - An updated Risk Register reflecting the external playtest, completed official migration, green development CI, queued official CI and PPO evaluation limitations.
> - The Final G3 production plan aligned with my approved scope lock and milestone acceptance checks.
> - Removal of outdated README statements describing the coverage map as undecided.
>
> Do not change gameplay. Show me the proposed PPP and any new production decisions for approval. Have QA verify the documentation refresh before updating the official repository.

| # | Question (short) | Saad's answer (verbatim choice) | Orchestrator's reading and effect |
|---|---|---|---|
| 139 | Tracker, PPP, risk register, Final G3 plan, README refresh | the request above | Task T35 (tech-lead → qa → Gate 3 → Saad approves the PPP and any new production decision → PR here → official refresh) |
| 140 | Approve slide 7's Alpha/Beta/Gold checks (quoted in the question: Alpha Wed Dec 2: dev CI green on main; all three modes launch from the menu; a full 5-minute duel vs the AI ends with 0 aborted; the combat-balance question has a test plan. Beta Fri Dec 4: second external player, post-Alpha playtest, logged before interpretation; findings triaged, each approved fix verified by test or trace; fuller live suite within the approved budget. Gold Sat Dec 5: playable end to end with deterministic fallback, replay instructions and an archived runnable release; final GDD and Configuration update; Gold recording submitted) | "Approve as on slide 7" | These are the approved milestone acceptance checks, verbatim |

## Saad's own weekly PPP and instructions (2026-11-28)

Saad's instructions, verbatim:

> Proceed with T35 as planned. Prioritize completing the documentation refresh and updating the official repository before tonight's deadline.
>
> Use my approved milestone acceptance checks from decision #140. Do not expand gameplay scope or initiate additional training or evaluation runs.
>
> Keep QA focused on factual accuracy, document completeness, consistency with approved decisions and working evidence links.
>
> Show me any remaining proposed production decisions together so I can approve them in one response. After approval and successful QA, prepare the final official repository update.
>
> Verify the final official main commit, push timestamp and all six discussion-post deliverable links. Report any remaining limitations explicitly.

Saad's written PPP, verbatim (his text replaces any agent draft):

> **Week: November 23–28, 2026**
>
> **Progress:** Completed the integrated first playable with the trained PPO rival, scripted baseline, disguise mechanics, traps and three playable modes. Conducted an external Human vs. AI playtest, completed the production-agent handoff, approved the scope lock, migrated the game to the official course repository and recorded the G2/G3 presentation.
>
> **Plans:** Complete Alpha, Beta and Gold according to the approved acceptance checks. Conduct further external playtesting, investigate combat balance, expand the evaluation and establish a third formal production agent based on documented production friction.
>
> **Problems:** The trained PPO rival fell short of its pre-registered evaluation threshold, winning 13 of 16 duels against a target of 14. The external playtest raised concerns about combat balance. Human comparisons between the PPO rival and scripted baseline remain untested, and the official repository's CI has experienced delays on the course runner.

| # | Decision | Effect |
|---|---|---|
| 141 | Saad's PPP for the week of 2026-11-23, written and approved by him | `TRACKER.md` Weekly PPP carries it verbatim, attributed to Saad; the agent draft is not used. No new training or evaluation runs; no gameplay scope change |

## Discussion-post deliverables (2026-11-28)

| # | Decision | Effect |
|---|---|---|
| 142 | Saad gave the course's six discussion-post categories (verbatim in `tasks/AUDIT-G23-final.md`) and asked that existence **and completeness** be verified on official `main` after the final update | Audit AUDIT-G23-final (requirements-auditor) after the official update; replaces the orchestrator's inferred list |
| 143 | Discussion post already published with links to the deliverables | "Preserve the existing document paths so that my published links remain valid." | No file under `game/` or `agent-team/` in the official repository may move or be renamed; T35 and the final refresh edit files in place only |
| 144 | P1 owners, P4 balance-plan rule, P6 CI re-reads, stale coverage lines (CONFIGURATION B2, official README line 37) | "Approve all (Recommended)" | Approved as proposed in TRACKER.md; both stale lines become "decided, #121" |
| 145 | P2: what counts for Alpha A3 | "One duel, AI Model, seed 0 (Recommended)" | "Aborted" = the runner ends the duel by abort (not win, draw or time-up); one full duel, AI Model vs the scripted baseline on the other seat, seed 0, Alpha build, trace kept |
| 146 | P3: the budget for Beta B3 | "Decision #8: under $1, smoke" | "Fuller live suite" = the local deterministic + PPO suite; any paid --live smoke stays under $1 total and needs Saad's go |
| 147 | LOG.md additions for category 5 | "Add all three (Recommended)" | §9 row: open question (Saad's wording from his presentation spec) → source §6 → for Beta (A4); §7 row: "No change yet; the finding is an open question (§9)"; §3 note: "Session type A1 — tests H3 (core loop without help); H3 not assessed in this session". P5 (G4 date) stays proposed |
| 148 | Close-out rule for G2/G3 | "If the audit finds no blocking deficiencies and Final passes on that commit, consider G2/G3 submission complete and freeze official main for tonight." Also: no official refresh for housekeeping alone; defer the worker-thread test to a pre-Alpha reliability task; no G4 implementation, retraining, additional evaluation or gameplay changes without approval | Official `main` frozen at 39cbb58 if both conditions hold. Task T36 queued (not dispatched): flaky `tests/test_eval_t18_rooms.py::test_expired_baseline_rooms_stop_their_worker_threads` (failed on dev runs 46210678040, 46211093016), pre-Alpha, needs Saad's go |
| 149 | Close-out after AUDIT-G23-final@564ab3c | "Approve option 1: one targeted fix round, then freeze." (full text: fix only the four audit findings; preserve paths, decisions, observations and history; QA verifies and repeats the six-category audit; check Final on 39cbb58 first; one official update by 10 p.m. ET; confirm Final on the new commit; hard cutoff 11:15 p.m. ET, else keep 39cbb58 if its Final passes; a Final failure takes priority; then freeze; nothing else authorised) | Task T37; then official update; then freeze (#148) |
| 150 | Fill LOG.md §1 test question and freeze date | "**Test question:** Can a first-time player understand and complete the core gameplay loop against the trained AI rival without external assistance? **Freeze date:** 2026-11-27." (one final documentation-only update to development and official repositories; no QA rounds or audits; confirm official Final; freeze again) | LOG.md §1 only; H3 note and all other content unchanged |
| 151 | LOG.md §1 "Commit that froze them" | "pick the last commit of yesterday, enter it and push it" | 54445c2fdc2deb7acb02b92fa55f3e401be45c98, the last commit on development `main` dated 2026-11-27 ET (17:25:33 -0500); entered in both repositories; official Final checked; refrozen |
| 152 | 2026-11-29: "Can we work on making the game a side scroller on continuous maps? We will worry about the retraining later." Map shape? | "T28 as approved (Recommended)" | Lifts the #118/#149 hold for T28 only. Six rooms joined into one world over the 3x2 loop and shaft, 10x3 window (#109, #110). No retraining (#111) |
| 153 | Where T28 lands | "Isolated line (Recommended)" | task/T28 from development main 43784bb; integrates into experiment/scroll only. Not into main or Alpha without Saad |
| 154 | T28 `view` field (window left/top, absolute world position) in the observation | "Allow it" | `view` is part of the observation schema on the scrolling line (CQ-1 amended for `experiment/scroll`); world size and layout still never sent |
| 155 | 10-wide window is asymmetric (4 left, 5 right) | "Mutual sight rule (Recommended)" | Window stays 10x3 on screen; the other rival counts as visible only within 4 columns either way (and the window rows), so rival sight is always mutual |
| 156 | Next T28 round | "Fix + re-tune baseline (Recommended)" | T28-fix1: apply #155, re-tune the baseline for the window; then QA updates room-rule tests and verifies; PPO marked not valid on this line |
| 157 | T28-fix1 finding: #155 lets a seat tell a disguised rival from a guard at 5 columns | "4-column rule for all figures (Recommended)" | Every figure (rival, guard, disguised rival) is visible only within 4 columns either way and 1 row; tiles stay 10x3. Task T28-fix2 |
| 158 | Loose swords: window rule or #157 figure rule? | "Keep window rule (Recommended)" | Loose swords stay on the 10x3 window, like tiles and own traps |
| 159 | Send T28 line (task/T28-fix2 d64336b) to QA, incl. updating room-rule tests and the online-boundary test to 4 columns | "Go to QA (Recommended)" | Task T28-QA (Gate 1); then Gate 2; FLEE ending change reviewed by QA and Eval |
| 160 | Flying swords (Gate 2 N1 extension): figure rule or window rule? | "Figure rule (4 col) (Recommended)" | A flying sword is visible only within 4 columns and 1 row; once landed it is a loose sword on the window (#158) |
| 161 | Guard sight 5 vs seat sight 4 | "Guards see 4 too (Recommended)" | Guard sight becomes 4 columns on the scrolling line; rule-map row, failing test first |
| 162 | Final T28 round, then integrate | "Go ahead (Recommended)" | T28-fix3 (#160, #161, E-1, E-2, R-V23 text), short QA and Gate 2, Gate 3, then create `experiment/scroll`. Nothing into `main` |
| 163 | 2026-11-30, Saad: "Proceed with one targeted cleanup round on experiment/scroll, followed by browser validation." (full text in `tasks/T28-fix4.md`) | Cleanup: sword-landing tell fixed (failing test first); baseline sight 4, 5-column results kept as history; timing test investigated, deterministic sync preferred, no plain loosening; VERSUS_SPEC.md and affected docs updated. Then automated browser checks, separate from Saad's own human playtest. Retraining proposal prepared, not run. Stop for Saad after browser validation and the proposal | Task T28-fix4; `experiment/scroll` isolated from `main`; existing build and trained rival preserved; no training, paid calls or merges |
| 164 | Retrain method (2026-11-30, Saad) | "Train from scratch. Do not spend additional compute fine-tuning the old weights unless new evidence justifies it." | One arm: scratch |
| 165 | H7 separations | "Approve the minimum rival separation of 9 columns and the existing guard separation of 5 columns." | Step-0 rule values |
| 166 | Tie-break | "Approve the tie-break margin of 2 wins, favoring scratch … Currently, only scratch is the intended training option." | Kept in proposal; only scratch runs |
| 167 | Opponent mix | "Approve 50% scripted baseline and 50% earlier versions of the trained policy." | As `tools/rl/train.py`; reported as such |
| 168 | D1 "on screen" | "Define 'on screen' using actual player-facing visibility within 4 columns and 1 row, not merely presence inside the 10 × 3 camera window." | D1 uses the figure-sight predicate |
| 169 | Upper-ledge starts | "Include valid upper-ledge starts in training and tuning. Have the Evaluation Specialist propose a distribution covering both ground-floor and upper-ledge starts. Preserve strict separation from the held-out starting configurations." | Eval proposes distribution; documented before training |
| 170 | Human trap key | "Add a human-accessible trap-placement key binding, consistent with existing trap rules and limits. Update the controls and verify it across pygame, local web and online multiplayer." | Task T38 on `experiment/scroll` |
| 171 | Guard-draw tell (N5) | "Keep it as an intentional behavioral tell. Document it as such, distinguishing it from unintended implementation leaks." | Documented in T38 docs |
| 172 | Scope of #164–#171 | "These decisions authorize preparation and the targeted trap-control change, not execution of training. Wait for my playtest feedback and explicit training approval." Also: five step-0 corrections; protocols consistent with final rules; H7 measures generalisation to unseen starts on a known map; preserve `main` and trained rival; present final command, budget, criteria, rollback; keep experimental servers running | No training until Saad approves |
| 173 | Playtest feedback (2026-11-30, Saad, local web port 8000): "the side scrolling is not very smooth". Fix? | "Camera follows rival (Recommended)" | Task T39: the camera tracks the rival's exact position every frame (display only); visibility stays cell-based; any partial edge column draws tiles only, never figures. After T38 lands |
| 174 | Training start mix (proposal 2029fff) | "Approve 50%, 1/3 each (Recommended)" | 16 pairs: 8 ground-ground, 4 ground-ledge, 4 ledge-ledge (latter two doubled); 12 new cells by rule `tr|`; H7 reported by stratum |
| 175 | S2 keep-out around training cells | "Keep-out on (Recommended)" | H7 and batch (b) exclude cells one column from a training cell: 64 cells, 21 pairs |
| 176 | Guard layouts in training; ledge tuning scenarios | "Approve both (Recommended)" | Default guard posts only in training; eight ledge tuning scenarios authored in Step B |
| 177 | Housekeeping (2026-12-01, Saad) | "Move the trap-key evidence screenshots outside the repository. Preserve the original evidence, provenance and references. Resolve the screenshot test failure without weakening or removing the underlying validation." and "Update the protected README.md with the trap-key control and any directly necessary control instructions. No unrelated README changes." | Task T40 on `experiment/scroll` |
| 178 | T39 camera, Saad's playtest feedback (2026-12-01, Saad's words) | "I personally playtested the smooth camera and am satisfied with its current behavior. Approve the horizontal and vertical camera tracking as implemented. Keep the current jump bob. No vertical dead zone is needed. Keep the scrolling back wall. No further camera changes are requested." | Recorded as Saad's playtest feedback and design approval for T39 (already through Gates 1–3, `experiment/scroll` 328a753) |
| 179 | CQ-1 encoder change (2026-12-01, Saad) | "Option A. Approve the proposed encoder changes, including view_left and view_top, world-column figure tracking and the corrected sight distance. Keep the input size at 251 and the existing action interface. Verify that position information comes exclusively from the legitimate player observation." | Task T41 |
| 180 | H7 margin | "Option A. Accept the 62-cell pool and 19 guaranteed non-overlapping pairs for the 16 required. Preserve the fail-closed generation rule. Do not weaken the separation or keep-out constraints to make generation succeed." | Rule unchanged |
| 181 | Player-B ledge mirrors | "Option A. Accept the eight ledge tuning scenarios without additional mirrors. Document this as a screening limitation. Preserve both seat orders in H7." | Documented in T41 |
| 182 | Training preparation, steps 1–2 | "I authorize steps 1–2, including the encoder implementation, required proposal corrections, independent QA, Gate 2 and sealing the evaluation starts." Before sealing: define failure / inconclusive / acceptance for H7; exactly how W/L/D decide; matched baseline reference; independent start configurations vs total games; acceptance ≠ statistical superiority; criteria frozen before results. Ground and ledge reported separately where sufficient; no ground-floor claim from an insufficient sample | T41, then seal (T42) |
| 183 | Training configuration, in principle (step 3 NOT authorised) | "Seed 0. Two workers. 5,100-second wall-clock budget. Zero API expenditure. Approved 50/50 training opponent mix. No additional training attempts without approval." Clarify wall-clock cap vs minimum useful progress vs successful completion; a normal completion before the cap is not automatically a failure if it meets predefined requirements. "Wait for my explicit authorization before executing step 3." | Readiness report to Saad after T40, T41, T42 |
| 184 | T41 F1: add "view" to `SHOWN_TOP` in `tests/test_rl_encoder.py` | "Approve (Recommended)" | QA makes the one-word edit; `HIDDEN_TOP` unchanged |
| 185 | Frozen H7 numbers | "Approve + draw cap (Recommended)" | 8 starts / 16 games; W=1, D=0.5, L=0; Wilson 95 % over n=16. FAIL: any policy error or aborted game, or ≤ 4.0 win-equivalents. ACCEPT: not FAIL, W−L ≥ baseline's own, ≥ 7.5 win-equivalents, **and ≥ 4 wins**. INCONCLUSIVE: otherwise. Strata reported only with ≥ 4 starts. Frozen at the seal |
| 186 | Training completion floor | "Approve (Recommended)" | ≥ 100 updates, ≥ 50,000 decisions, baseline win rate over the last 20 updates > first 20; complete = integrity + floor, cap or normal end |
| 187 | ARCH-2 (2026-12-02, Saad) | "I approve ARCH-2 at b4f1d12, subject to the following adjustments." Approves ML Agent and Bug Fix Agent native definitions, narrowed Tech Lead, routing (Tech Lead → QA; ML Agent → QA; QA → Bug Fix → QA; accepted repairs back through the orchestrator to the originating agent; Eval where methodology or claims are affected), two repair cycles before escalation, separate worktrees and file ownership, one issue and one draft PR per task, committed handoffs with exact consumed references | Migration A1 |
| 188 | ARCH-2 adjustment 1 | "Bug Fix may request a narrowly scoped expansion of its permitted file list … The orchestrator may approve ordinary implementation-related expansions. Design, architecture, reward, interface and acceptance-criteria changes still require my approval." | In bug-fix procedure |
| 189 | ARCH-2 adjustment 2 | "The ML Agent may independently perform read-only investigation, maintain its improvement backlog and recommend experiments. It must obtain approval for material training-methodology changes and training execution." | In ml-agent procedure |
| 190 | ARCH-2 adjustment 3 | "Keep three concurrent writers as an upper limit, not a target. Initially allow only one full regression suite at a time. Avoid full regression runs during training unless explicitly coordinated. Lightweight targeted tests may run concurrently when machine load permits." | Orchestrator dispatch rule |
| 191 | ARCH-2 adjustments 4–5 | "Aim to bring forward the first training iteration to December 5–6 if feasible." "Keep the ambush/trap specialist optional. Do not expand the PPO action interface to support trap placement without a separate proposal and my approval." | Schedule; T45 optional |
| 192 | Course roles, schedule, training, housekeeping | Auditor verifies friction for both agents with specific examples (not branch counts); prepare origin notes, tailored role definitions, coverage-map updates for Saad; official repo untouched. G4 = Fri 2026-12-11 confirmed; Alpha/Beta/Gold pending clarification; 12-10–12-11 reserved for submission. aa2c0dd preserved as fallback; no training anywhere yet; every attempt needs separate approval; H7 reserved for one final frozen candidate. Stop the 8791 server if obsolete; leave the Cloudflare changes; clean confirmed-obsolete worker processes | Done 2026-12-02: 8791 server (T22-fix2 worktree, closed 2026-11-25) and an idle 2-day shell stopped; 8000/8765 untouched |
