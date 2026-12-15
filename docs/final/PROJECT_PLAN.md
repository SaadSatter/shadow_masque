# Shadow Masque — Initial Project Plan

**Version:** Initial (G1), 2026-11-15
**Owner:** Saad Satter, as Producer
**Drafted by:** the implementation agent (Claude Code). Saad reviews and owns it.
**Current plan (2026-11-24):** this G1 plan is kept for the record. The plan in force is [`orchestration/PLAN-2026-11-23-v2.md`](orchestration/PLAN-2026-11-23-v2.md) with [`orchestration/PLAN-2026-11-23-v3-delta.md`](orchestration/PLAN-2026-11-23-v3-delta.md) (hosting by G2/G3). Task state is in [`orchestration/STATUS.md`](orchestration/STATUS.md). Where this file disagrees with them, they win; the changes that matter are in the risk notes below and in [`GDD.md`](GDD.md) and [`CONFIGURATION.md`](CONFIGURATION.md), "Changes since the last gate". Gate dates are unchanged. **Dates corrected 2026-11-26:** the G2/G3 deliverables, the official-repository move and the first playable recording are due **Sat 28 Nov 2026, 11:59 p.m.** (`orchestration/inputs/FINAL_REQUIREMENTS.md` section 6, the newer course announcement). The Mon 30 Nov dates below are the G1 syllabus text and are marked superseded; Mon 30 Nov, 11:59 p.m. is the date for the three Braintrust replies.
**Update 2026-11-28 (T35):** see "Risk Register update, 2026-11-28" and "Final G3 production plan (2026-11-28)" below the 2026-11-26 risk notes. They supersede the dates and statements they name; nothing above is rewritten.
**Next step (G1 text):** after the G1 decision, this plan moves into Asana, with owners, acceptance criteria and dependencies per task. The full Risk Register follows at G2/G3.

## Gate dates

From the course syllabus (weeks 9–13 and finals).

| Date | Gate or event | Due |
|---|---|---|
| Sun 15 Nov 2026, 11:59 p.m. | G1 post | Recording, deck, Initial GDD and Configuration Document, this plan and Risk Register |
| Mon 16 Nov 2026 (week 9) | **G1 Concept** review | — |
| Week 9, after the G1 post | Silent-playtester notes | Notes on three assigned midterm recordings (Saad) |
| Tue 17 Nov 2026 | G1 decision (Approve or Hold) | — |
| Thu 19 Nov 2026, 11:59 p.m. | Braintrust | Two replies in the G1 discussion |
| Mon 23 Nov 2026 (week 10) | Working session; **checkpoint**; graded G1 feedback | Deployed model call, isolated session state and forced-timeout fallback, in class or by recording |
| Sat 28 Nov 2026 | First playable recording | Recording |
| Mon 30 Nov 2026 (week 11) | **G2 Prototype and G3 Production**, combined *[Superseded 2026-11-26: deliverables due Sat 28 Nov 2026, 11:59 p.m.; only the Braintrust replies fall on Mon 30 Nov, 11:59 p.m.]* | First playable; Initial Playtest Log; Scope-lock plan; Update GDD and Configuration Document; updated Risk Register; Braintrust notes |
| Sat 5 Dec 2026 | Gold build recording | Recording |
| Mon 7 Dec 2026 (week 12) | **G4 Final / Pre-Launch Review** | Final GDD and Configuration Document; Harness; Gold build; Update Playtest Log; Braintrust notes |
| Mon 14 Dec 2026 (week 13) | **G5 Retrospective / Closure**; showcase | Final game and AAR; Playtest Log; optional System Card Response |
| 17–23 Dec 2026 | Capstone presentations | Engineering & Design Retrospective with recorded walkthrough; live presentation |

## Goal through G2

By Sat 28 Nov (the first playable recording), two players can fight a full duel in a greybox arena, with disguises and traps, against each other or against the AI rival. At least one external playtest has been observed, so we know whether players misidentify the disguised rival.

## First tasks through G2

G2 is two weeks after G1, so the cut order in GDD Section 8 applies from the start.

| By | Task | Delegated role | Acceptance (initial) |
|---|---|---|---|
| Wed 18 Nov | Move this plan into Asana; add owners and acceptance criteria | Producer (Saad) | Asana project exists, linked from this file |
| Wed 18 Nov | Close OQ-2 and OQ-5 (disguise rules, downing guards) on paper | Design Lead (Saad) | GDD updated with decisions |
| Wed 18 Nov | Rule-map rows for sword, hearts, disguise and traps, labelled `design` | Design Lead, implementation agent | Rows in `docs/RULE_SOURCE_MAP.md` |
| Sun 22 Nov | Greybox arena: 3 rooms of our own layout; two rivals in one `GameState` | Tech Lead (implementation agent) | Two seats move in separate rooms through the interface; tests green |
| Sun 22 Nov | Game server (authoritative, WebSocket) and browser client on localhost; each client receives only its seat's observation | Tech Lead | Two browser tabs play one duel; leak test on the server's outgoing messages; tests green |
| Sun 22 Nov | **Checkpoint work:** AI rival seat makes a deployed model call through the runner; each seat has its own isolated session state; forced-timeout fallback | Tech Lead | Fake-provider tests for isolation and forced timeout in CI; one live call shown in class or by recording on Mon 23 Nov |
| Tue 24 Nov | `STRIKE` and `BLOCK`; 3 hearts, 1 per stab, trap or damaging fall; failing tests first | Tech Lead | Rule-invariant tests pass; rules-reviewer has no blocking findings |
| Wed 25 Nov | Disguise and scripted guard rule; leak test for disguise identity | Tech Lead, QA (`game-rules-audit`) | Audit report shows no leak |
| Wed 25 Nov | Traps: loose floor and gate plate, 4 per rival; leak test for trap ownership | Tech Lead, QA | Tests pass; audit report |
| Thu 26 Nov | Scripted rival on the existing baseline; AI rival in versus play | Tech Lead | Scripted rival beats a do-nothing rival on fixed seeds; CI green, no live calls in CI |
| Thu 26 Nov | Live tuning runs within the $5 cap; re-measure latency and cost (CQ-4) | Tech Lead, BI | Results JSON in `traces/live/` |
| Thu 26 Nov | Host the server (OQ-10) with our own or placeholder art (OQ-8) | Producer (Saad), Tech Lead | Two testers on different computers reach one duel |
| Fri 27 Nov | First playtest with external testers; Initial Playtest Log (CQ-6) | Design Lead, QA, BI | Observations recorded before interpretation |
| Fri 27 Nov | Scope-lock plan: what stays, what is cut | Producer, Design Lead | Document in `docs/final/`: a draft is [`SCOPE_LOCK.md`](SCOPE_LOCK.md), not yet approved by Saad |
| Sat 28 Nov | **First playable recording** | Saad | Recording linked from `docs/final/README.md` |
| Sun 29 Nov | Update GDD, Configuration Document and Risk Register; Braintrust notes *[Superseded 2026-11-26: the GDD and Configuration update is due Sat 28 Nov, 11:59 p.m. (done as the dated "Changes since the last gate" entries of 2026-11-26); only the Braintrust notes stay on Mon 30 Nov]* | Producer (Saad) | Documents labelled "Update" |

## Risk updates since G1 (2026-11-24)

The original rows below are kept. These dated notes record what changed in them. Ratings are not re-scored here; Saad owns the Risk Register update at G2/G3.

| Risk row | What changed | Source |
|---|---|---|
| Technology (AI decisions at about 3 s) | The AI rival is a small PPO policy deciding at 6-frame runner decisions with no model latency, not an LLM. The 3 s latency concern applies only to the legacy LLM player. The new risks are the untrained policy (no weights yet, so no strength claim), over-fitting to two tuning starts and a leak through the features | #3, #24; `agent-config.json` |
| Network (online delay) | Online human vs human is deferred, so network delay is not a G2/G3 risk. The hosted page runs the engine in the browser, so devtools could read hidden state: acceptable for human vs AI, not for online human vs human | #1, #12 |
| Business / Audience (pairs of testers) | Local two-panel human vs human is available on one computer and a human vs AI mode on the hosted page. Whether testers are found is unchanged | #1, #12 |
| Timeline (combat) | Combat, disguise and loose-floor traps are built on branches but not merged or playtested. The hosted build must be live by Sat 28 Nov (#13). New: the official-repository move is due the same day | #13, #6; `STATUS.md` |
| Spending (the "$5 live budget" in tasks below) | Replaced by under $1 total, smoke only; the PPO rival needs no paid call | #8 |
| IP / Concept | Unchanged. The hosted page is a static public build, so it must serve only our own art (OQ-8) | #12 |

Task rows in the G1 task table above that name Asana, a WebSocket server, two browser tabs, a live model call or the $5 cap are superseded by #10, #1/#12, #3 and #8 respectively; they are left as written.

## Risk updates as of 2026-11-26

Dated notes that supersede the 2026-11-24 table above where they differ. Ratings are not re-scored here; Saad owns the Risk Register update.

| Risk row | What changed | Source |
|---|---|---|
| Technology (the AI rival) | The PPO rival is trained and shipped. The one held-out comparison against the scripted baseline won 13 of 16 duels, short of the pre-registered bar of 14: "NOT SUPPORTED". No claim that the rival beats the baseline is made. The rival never rigs traps. No external player has played against it | #51, #77, #43; [`evaluation/RESULTS-T09.md`](evaluation/RESULTS-T09.md) |
| Network (online delay) | Online human vs human is back (reverses #1) as a LAN server on Saad's laptop. It is built and tested on localhost only: no two-machine run and no latency measurement exist (OQ-12 open). A laptop-hosted server is reachable only on the same Wi-Fi | #35 to #38; [`ONLINE_PLAY.md`](ONLINE_PLAY.md) |
| Business / Audience (pairs of testers) | One person can test against the AI Model or Baseline modes. An external playtest has not happened; the playtest kit is an unapproved draft | [`playtest/LOG.md`](playtest/LOG.md) |
| Timeline | Deliverables are due Sat 28 Nov, 11:59 p.m. Open items on Thu 26 Nov: CI red on `main` (T29), official-repository move (T03), the Student decision and the external playtest (Saad). T23-fix1 may land only if its gates close by Fri 27 Nov night; after that gameplay is frozen | #117, #118; [`TRACKER.md`](TRACKER.md) |
| Scope (new) | Saad asked about a side-scroller and about smaller left/right steps. The studies are done; the build waits until after Sat 28 Nov on `experiment/scroll`, isolated from the graded build | #106 to #108, #118 |
| Hosting (new) | The GitHub Pages deploy returned 404 (Pages not enabled). No hosted URL exists; the fallback in the cut order is two computers on one local network | #12, #13, #36; [`WEB_BUILD.md`](WEB_BUILD.md) |
| Spending | Unchanged: under $1 total, smoke only; no paid call is needed by the PPO rival | #8 |
| IP / Concept | Unchanged | #12 |

## Risk Register update, 2026-12-12 (G4)

Dated note (task G4-DOCS, decisions #305, #308). It supersedes the 2026-11-28 table where they differ; the history above is kept. **Ratings are not re-scored here; Saad owns them.** Every rating text below is "Not re-scored" or "Proposed: for Saad's approval". Sources are the DECISIONS files, `orchestration/reports/G4-AUDIT-2-auditor.md` (audit/G4-AUDIT-2 @ 9a3bbaf) and `RELEASE_ALIGNMENT.md`.

| Risk row | What changed | Source | Rating |
|---|---|---|---|
| Technology (AI rival strength and pacing) | TR-3 is the AI trained rival, shipped by a documented exception. It failed frozen criteria C1 (146 wins against 148) and C5 (186 time-ups against a cap of 71); 7 of the 9 numbered criteria C1 to C9 met; no threshold was changed and it is never called passed. Time-ups and avoidance are the known weakness. Saad's P02 triage: avoidance "Accept with monitoring"; excessive avoidance could hurt match pacing | #300, #302, #307; `orchestration/reports/TR3-EVAL.md` (from `gate/TR3-EVAL` f511ea5); `PLAYTEST-P02-2026-12-11.md` | Proposed: for Saad's approval (owner of the rating) |
| Technology (evaluation evidence) | No H7 held-out result for TR-2 or TR-3; every evaluation start is a training start; no external LLM trial (the live local evaluation is TR3-EVAL, 8,448 games of TR-3 inference, `evaluation/G4_EVALUATION_SUMMARY.md`); TR-3 browser latency is unmeasured | #300; G4-AUDIT-2 section 7 | Not re-scored |
| Genre / Mechanics, Business / Audience (external playtest) | A second external player, P02, played on 2026-12-11: Saad's record states no reproducible software defects and no new release-blocking defect, and he recommends keeping TR-3. One external player is not a generalisation; Correction 2026-12-13: P02 is now in the consolidated log, [`playtest/LOG.md`](playtest/LOG.md) (#339). **Update 2026-12-14:** P03, a new external player, played the Controls-panel build `1023d542` on 2026-12-13 and verified the change made after P02's onboarding and dive-kick feedback (Saad's record: panel used, no dive-kick difficulty, TR-3 beaten in the first match, no new release-blocking defect; P02 and P03 are different players, so the difference is not attributed to the panel alone). Three distinct external players across G2 to G4. **P04 (comparative; session date not recorded; added 2026-12-14):** against the spike-aware scripted baseline `baseline-4-spk1` (in Gold, not its default; session 2026-12-14 about 01:00 ET on Gold plus a local baseline-selection change, per Saad) the player won 2 of 2 using sword throws and traps; against TR-3, 1 of 3, and TR-3 had to be pursued and fought; the player preferred TR-3. Disguises mostly recovered weapons (an accepted G4 design limitation). One participant, not counted as distinct; qualitative | `PLAYTEST-P02-2026-12-11.md` (#307); `PLAYTEST-P03-2026-12-13.md`; `playtest/LOG.md` sections 7, 8, 12, 13; `PLAYTEST-P04-COMPARATIVE.md` | Not re-scored |
| Timeline / Release | **Update 2026-12-14 (later): current Gold candidate `gold-end-screen`** (`2841d2a`, PR #99, build `37566ffd`; end-of-duel popup only; release and tag `gold-end-screen`). **Update 2026-12-14: successor Gold candidate.** Saad chose the Controls-panel build: dev tag and release `gold-controls-panel` on `c19f500` (PR #87; CI run 49211981243, 4746 passed on Python 3.11 and 3.12), Pages serving build `1023d542`; official tag `gold-controls-panel` (see `RELEASE_ALIGNMENT.md`). The original `gold` tags are unchanged. **Correction 2026-12-13: released.** Dev `main` D = 58b2561 (PR #83, CI run 49090498296, #332), then eb997e6 (PR #84, #334), dev tag and release `gold` (CI run 49094967543 on eb997e6, #335); hosting correction #333, Pages https://saadsatter.github.io/shadow_masque/ serving build `140aa513`; official `game/` = eb997e6 via official PR #7 (merged f5c2cc0, CI runs 49096167836 and 49096658737, #337) and official tag `gold`; both tags frozen (#338). Rating not re-scored. *History, 2026-12-12:* the graded build (`release/G4-RC`: scroll plus TR3-DEFAULT, FB-COUNT-c1, the Cloudflare default and the G4 docs) was on neither dev `main` nor the official repository; the official `game/` was the G2/G3 snapshot; Pages built `main`. The G4 recording is due Mon 2026-12-14 23:59. Mitigation: `RELEASE_ALIGNMENT.md` (13 steps, owners and approvals named) | #215, #306; G4-AUDIT-2 section 1 | Proposed: for Saad's approval |
| Technology (CI) | Development CI runs the full suite on Python 3.11 and 3.12 with a 45-minute limit; the official repository runs a fast subset within the course runner's 10-minute limit; official CI had not run G4 content on 2026-12-12; correction 2026-12-13: official CI passed on PR #7 (run 49096167836) and on `main` f5c2cc0 (run 49096658737). Two wall-clock tests failed under load on `main` in the audit run, and the slow-policy probe was not stable there; on scroll the probe carries no wall-clock bound | G4-AUDIT-2 section 6; `ci.yml` | Not re-scored |
| Art | Dive-kick art delivered (PR #82 merged as 967f9d9, #313); the 2026-12-12 entry that called it pending is superseded. Not re-scored | #290, #304, #313 | Not re-scored |
| Process | (As of 2026-12-12; `STATUS.md` on dev `main` is current to 2026-12-13.) `STATUS.md` was last refreshed on 2026-12-03 in places; REVIEW_LOG and the DECISIONS files are the source of truth. Session-evidence records for 2026-12-04 to 2026-12-12 are incomplete on this branch | G4-AUDIT-2 section 5 and the session-evidence note | Not re-scored |

## Risk Register update, 2026-11-28

Dated note (task T35, decision #139). It supersedes the 2026-11-26 table where they differ. The G1 history above and below is kept. Ratings are not re-scored here; Saad owns them. Any new rating is written as "Proposed — for Saad's approval". Sources are REVIEW_LOG and the DECISIONS files on `main` (577a6bf), and GitHub read with `gh` on 2026-11-28.

| Risk row | What changed | Source | Rating |
|---|---|---|---|
| Genre / Mechanics, Business / Audience (external playtest) | One external session was run on 2026-11-27: player P01, Human vs the trained AI, room XGJT, one duel, build `main` cca7002. Saad's entry in LOG.md section 6 raises a combat-balance question; it is open and no test plan exists yet. Only one external player has played; the course needs at least two distinct players across G2 to G4, so a second is needed (planned as the Beta check, #140). An online Human vs Human session (room XUKM, two duels) ran on one machine only (#136) | [`playtest/LOG.md`](playtest/LOG.md) sections 3, 4, 6; #130, #132, #136, #137 | Proposed: keep Genre / Mechanics at High until the second player and the balance test plan exist |
| Timeline (official repository) | The official migration is complete. Official PR #2 merged into official `main` a251335 on 2026-11-27 19:38Z (Saad #131); official PR #3 (SCOPE_LOCK.md playtest row, #137) merged into official `main` 3e6c769 at 22:25Z. The task "official-repository move is due Sat 28 Nov" is done. Remaining at this date: the discussion-post links and the refresh of the official `TRACKER.md` and README (T35 and the step after it) | REVIEW_LOG T03, T03-fix1, T34 rows; `gh pr list -R columbia-university-ai-games/final-saadsatter` | Proposed: Timeline stays Medium |
| Technology (development CI) | Development CI on `main` is green: `Deterministic checks (dev)` push run 46076569276 success on 54445c2 (2026-11-27 22:25Z); earlier run 46040129893 success on 271d1ee. Run 46210678040 on 577a6bf was `in_progress` when first read and later completed `failure` (T35-fix1, 2026-11-28): `test_expired_baseline_rooms_stop_their_worker_threads` in `tests/test_eval_t18_rooms.py`, a timing-sensitive test that passes locally (QA F1). Latest successful dev run read with `gh`: 46210916708 (push, 504c083). Run 46211093016 (049f44f) shows `failure`; its cause was not read. CI had been red on `main` from a93d36a until the T29 fix reached `main` with PR #12 | `gh run list` (this repository); REVIEW_LOG T29, PR #12/#13 rows | Not re-scored |
| Technology (official CI) | The earlier text "queued on the course runner" is out of date. Re-read with `gh run list -R columbia-university-ai-games/final-saadsatter` on 2026-11-28: the `Final` workflow completed with **success** on official `main` a251335 (push run 46058158697, 2026-11-27 19:38Z) and on 3e6c769 (push run 46076565357, 22:25Z), and on the pull-request runs 46057961937 (9caa5a1) and 46076546183 (0182a63). Six earlier pull-request runs (for example 46044541653, 46047660306) show `cancelled`; the cause is not recorded in REVIEW_LOG. The only `failure` in the last 30 official runs is run 44949063621 (push, 32fa606, 2026-11-21), before the migration. The official run uses a fast deterministic subset (574 tests, `timeout-minutes: 10`; #125) while the full suite runs in this repository's CI | `gh run list -R ...`; T31 QA report; #125, #128 | Not re-scored |
| Technology (PPO evaluation limits) | The one held-out run is NOT SUPPORTED: 13 W, 2 D, 1 L of 16, bar 14 (T09, #77); the bar was not changed afterwards (#123). The 16 duels are not independent: the controllers are deterministic, the three trials of a cell are identical, and the two seat orders of a start share a layout, so the effective n is nearer 8. PPO rival stale actions were not 0 on H6 (PPO 21, baseline 18; the relaxed check applied to the step-1 health check only, #80). The rival's own inference errors were not recorded in the held-out rows (#84). Hypotheses H1 and H2 (human identification and tension, policy rival vs scripted rival) are untested: no Session B has been run. No paid live evaluation run is recorded for the final project in REVIEW_LOG or the decisions (decision #8: under $1 total, smoke only); the PPO rival needs none. The rival never rigs traps (`RIG_TRAP` masked, #43) | [`evaluation/RESULTS-T09.md`](evaluation/RESULTS-T09.md); `playtest/LOG.md` section 1; #8, #43, #77, #80, #84, #123 | Proposed: keep the Technology (AI rival) concern; add that no claim of "beats the baseline" is made |
| Hosting | The Pages deploy now runs from GitHub Actions (`pages.yml` run 46040177615 success); custom domain `shadowmasque.com` still has no public DNS records (registrar, Saad) | REVIEW_LOG 2026-11-27 "Pages, PR #6" row | Not re-scored |
| Scope | The scrolling-window line (T28) stays held (#118); retraining, AI trap use and movement changes are deferred items needing Saad's approval (#123). The graded build is frozen | `SCOPE_LOCK.md` | Not re-scored |
| Process (new) | `STATUS.md` was not updated after 2026-11-24 in places (it still says gameplay on `main` is unchanged since 721b3e6). REVIEW_LOG and the DECISIONS files are the source of truth | `orchestration/STATUS.md` header | Proposed: Team (review capacity) stays Medium; refresh STATUS.md as part of orchestration records |

## Final G3 production plan (2026-11-28)

Dated section (task T35, decisions #139, #140). It is aligned with the approved [`SCOPE_LOCK.md`](SCOPE_LOCK.md) (#127, amended by #137) and the milestone checks Saad approved in #140. It adds no commitment. Where it differs from the G1 text of this file, this section wins; the G1 text is kept.

**Baseline and freeze.** The current playable build on `main` is the scope baseline (#123). The graded build is frozen (#118). Evidence-driven improvements before Gold stay possible, each with Saad's approval; the deferred items are retraining the PPO rival, the AI rival rigging traps, movement adjustments including a side-scrolling view, and other gameplay improvements (`SCOPE_LOCK.md`, "Deferred"). Documentation, CI and the official-repository copy may still change.

**Milestones and acceptance checks.** Alpha Wed 2026-12-02, Beta Fri 2026-12-04, Gold Sat 2026-12-05, each with the checks quoted verbatim from #140. Per-check owner role, due date, dependencies and links are in [`TRACKER.md`](TRACKER.md), "Tasks through Gold". The owner roles there are proposals.

| Milestone | Checks (verbatim, #140) |
|---|---|
| Alpha, Wed 2026-12-02 | "dev CI green on main"; "all three modes launch from the menu"; "a full 5-minute duel vs the AI ends with 0 aborted"; "the combat-balance question has a test plan" |
| Beta, Fri 2026-12-04 | "second external player, post-Alpha playtest, logged before interpretation"; "findings triaged, each approved fix verified by test or trace"; "fuller live suite within the approved budget" |
| Gold, Sat 2026-12-05 | "playable end to end with deterministic fallback, replay instructions and an archived runnable release"; "final GDD and Configuration update"; "Gold recording submitted" |

**Fallbacks (from `SCOPE_LOCK.md`, unchanged).** Cut order if time runs out: rooms 6 to 3; suspicion meter to a yes/no rule; one trap type (already the case); AI vs AI test-only; public hosting to two computers on one local network (already the case for online play, #36). Never cut the duel or the disguise.

**Constraints that stay.** Paid model calls under $1 total, smoke only (#8); no new training or evaluation runs without Saad's approval (#141); the PPO result and its NOT SUPPORTED label are not changed (#123); the hosted page and the LAN server stay distinct (#123).

**Dated notes that supersede stale statements above (history kept).**

- "Goal through G2" and the first-tasks table ("Sat 28 Nov first playable recording", "Sun 29 Nov update documents"): the G2/G3 deliverables fell on Sat 28 Nov (note of 2026-11-26); Saad wrote on 2026-11-28 that the recording is completed (`DECISIONS-2026-11-28.md`). The Mon 30 Nov date remains only for the Braintrust replies.
- "Next step (G1 text): this plan moves into Asana": superseded by decision #10; the tracker is [`TRACKER.md`](TRACKER.md).
- "G4 Final / Pre-Launch Review Mon 7 Dec" in the gate-dates table is the G1 syllabus text. `orchestration/inputs/FINAL_REQUIREMENTS.md` section 6 lists G4 as Saturday Dec 5 and says to confirm the exact deadline time. Which date applies is Proposed P5 in `TRACKER.md`; this file does not choose.
- "Host the server (OQ-10)", "Two testers on different computers reach one duel": not met; online play was run on one machine only (#136) and no hosted public server is required (#123).
- Task rows naming the $5 cap, a WebSocket server on a hosted machine, Asana or a live model call: superseded by #8, #123, #10 and #3.

## Initial Risk Register

The six-dimension Risk Profile from the pitch, in the reader's Section 5.4 form. It will be expanded at G2/G3.

| Risk | Evidence or trigger | Rating | Responsible role | Mitigation | Contingency |
|---|---|---|---|---|---|
| **IP / Concept:** if original art or names appear in a public build, the project infringes Ubisoft's rights | *Prince of Persia* belongs to Ubisoft; the source README grants no rights | High | Producer | Original title and rooms; original art only on the private course branch; placeholders in public | Ship with placeholder art only |
| **Technology:** if AI decisions stay at about 3 s, the AI rival cannot keep up in a sword fight | Measured mean latency 3.0 s (single player) | High | Tech Lead | Macro-actions only; scripted frames; 5 s timeout with labelled fallback | Scripted rival only; AI vs AI becomes test-only |
| **Genre / Mechanics:** if the greybox duel is not fun, the concept fails | Combat was deferred in the midterm; disguise and traps are untested | High | Design Lead | Greybox duel and paper test in week 1, before art | Cut to 3 rooms and one trap type |
| **Business / Audience:** if pairs of testers are hard to find, the playtest question goes unanswered | Needs two people online at the same time; no playtest yet | Medium | Producer | AI seat lets one person play | Test human vs AI only |
| **Network:** if network delay makes sword timing feel unfair, the duel fails online | Online play decided 2026-11-16; nothing measured yet | Medium | Tech Lead | One authoritative server; small messages (one seat's observation); measure round-trip time at the first playtest (OQ-12) | Two computers on one local network |
| **Team:** if Saad's review capacity runs out, changes ship unreviewed | One student plus an agent team | Medium | Producer | Independent reviewer agent; small, explainable changes | Reduce scope per the cut order |
| **Timeline:** if combat takes longer than a week, everything after it slips | G2 is Mon 30 Nov *[Superseded 2026-11-26: G2/G3 deliverables are due Sat 2026-11-28, 11:59 p.m.]*, two weeks after G1; combat, two players and traps are new | Medium | Producer | Cut order in the GDD, Section 8 | Rooms 6 → 3, then the suspicion meter, then one trap type |

**Shared cause:** the Technology and Genre/Mechanics Highs both come from real-time combat that is not built yet. The IP High is separate, and online play raises it: a reachable server must not serve the original sprites (GDD OQ-8).
