---
handoff_id: HO-G4-FINAL-FIX-tech-lead
task_id: G4-FINAL-FIX
date: 2026-12-13 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/G4-FINAL-FIX.md@5f7564d; docs/final/orchestration/reports/G4-FINAL-AUDIT-requirements-auditor.md@d5b568e
source_branch: docs/G4-FINAL-FIX
source_commit: 6d4fd966efd15daf766b544dbf1b25bcd8026008
reviewed_commit: n/a
verdict: n/a
scope: Documentation corrections from G4-FINAL-AUDIT in the dev repository (local branch), plus a scratch official clone with the root README G4 table and agent-team corrections. Nothing pushed. No gameplay, runtime code, weights, thresholds, results or release artifact changed.
next_action: QA verifies the dev branch and the official scratch clone against the issue list; Saad decides what, if anything, is published (decision #339).
student_decision_required: yes
---

# G4-FINAL-FIX: tech-lead report

Status: done (partial on the items listed under "Issues not fixed").

## Work completed

Branch `docs/G4-FINAL-FIX` was created from local `5f7564d` (not 94162b4) and `origin/docs/G4-FINAL-DRAFTS` (badef58) was merged first (merge a866aab). Documentation fixes for the auditor's issues were then committed in 6d4fd96 (this report is committed after it). In the dev repository the only code-adjacent change is description strings in `agent-config.json` plus two added agent entries; the one test that reads it passed. In a scratch clone of the official repository (push URL disabled) the root README gained a G4 deliverables table and two `agent-team/` status lines were corrected; `game/` is untouched. Nothing was pushed to either repository.

## Paths

Dev, changed: `README.md`, `agent-config.json`, `docs/final/{GDD,CONFIGURATION,PROJECT_PLAN,TRACKER,RELEASE_ALIGNMENT,GAME_MODES,WEB_BUILD,SCOPE_LOCK,REQUIREMENTS_CHECKLIST,EVIDENCE_INDEX,README,G4_DISCUSSION_POST,G4_GOLD_REQUEST_DRAFT,G4_RECORDING_SCRIPT}.md`, `docs/final/playtest/{LOG,QUESTIONNAIRE,OBSERVATION_TEMPLATE,VERIFICATION_PROTOCOL_G4}.md`, `docs/final/orchestration/drafts/G4-SAAD-REVIEW-PACKET.md` (one status line only; no signed wording edited), this report.
Official scratch clone: `/private/tmp/claude-501/s/308183572737/scratchpad/official-fix`, branch `docs/g4-readme`, base f5c2cc0, commit **f8894953f1da495ae3b69e069d7305a8f16ef7cb**, remote push URL `DISABLED_NO_PUSH`. Diffstat vs f5c2cc0: `README.md` +19/-1, `agent-team/external-agents.md` 1 line, `agent-team/handoffs/2026-11-24-qa-eval-to-tech-T18.md` 5 lines (3 files, 21 insertions, 5 deletions); `git diff f5c2cc0 HEAD -- game` is empty.

## Acceptance criteria → evidence

| # | Criterion (from the brief) | Met? | Evidence |
| --- | --- | --- | --- |
| A1 | Branch from 5f7564d; drafts merged first | Yes | `git log`: a866aab merges badef58 onto 5f7564d |
| A2 | I-01 to I-07 dive-kick art no longer pending | Yes, except I-07 (see not fixed) | rows I-01 to I-06 below; `grep -rn "PENDING (Saad" ` outside orchestration records returns only history text in this report |
| A2 | I-12 P02 in LOG as a new dated version; P01 unchanged; verbatim copy; "not recorded" lists; internal vs external verification separated | Yes | `docs/final/playtest/LOG.md` section 11; a script checked that every quoted or bulleted P02 line equals a line of `PLAYTEST-P02-2026-12-11.md` (0 mismatches); sections 1 to 10 changed only by the labelled one-row additions and the label corrections listed below |
| A2 | I-13 to I-16 tracker and risk register record release facts; no PPP written | Yes | TRACKER rows, PROJECT_PLAN rows; PPP gap marked "Saad's" |
| A2 | Check 4 wording; seven tests; agent-config only description strings | Yes | rows I-21 to I-27, I-30, I-25; `uv run pytest -q tests/test_orchestration_config.py` result below. Agent-config also gained two agent_team entries (I-08), which is data, not a description string: flagged under Findings |
| A2 | Check 5 status labels | Yes | I-20, I-31, I-32, I-33, I-34; no signed sentence edited |
| A2 | Check 7 placeholders get verified values; official identity evidence cited | Yes | I-17, I-40, I-41; `gate/G4-OFFICIAL-ID-qa` c2c3490 cited in RELEASE_ALIGNMENT outcome table |
| A3 | Discussion post | Yes | rows I-14 (CI), I-42, I-43, I-45, I-46; eight headings kept; recording link stays the only placeholder; checklist item 5 asks Saad to check the headings against the announcement |
| A4 | Gold request: hold 6.6 text not edited; separate clarification section; hold 9 status | Yes | `G4_GOLD_REQUEST_DRAFT.md`, section "Proposed hold-condition clarifications"; the quoted holds list is byte-unchanged |
| A5 | Nothing only Saad can write | Yes | "Saad's" section in the Gold request draft; PPP, T18 decision, recording, Braintrust untouched |
| A6 | History preserved | Yes | "Superseded" or "correction" markers added; original text kept in the rows (see tables) |
| B1 | Official: root README G4 table with direct links, P02, R-C commits; remove "no origin notes"; agent-team corrections; `game/` identical | Yes | commit f889495; `git diff f5c2cc0 HEAD -- game` empty |
| B2 | `python -m team validate` and `render` run and reported | Yes | below |

## Tests run

```
uv run pytest -q tests/test_orchestration_config.py
16 passed in 0.09s

(official scratch clone, at f889495)
python -m team validate
agents=3 origin_notes=1        (exit 0)
python -m team render          (exit 0; lists the files it wrote: .agents/skills/team-qa/SKILL.md, .agents/skills/team-tech/SKILL.md, .claude/agents/team-qa.md, .claude/agents/team-tech.md, agent-team/board.html, agent-team/coverage-map.md, agent-team/team.json; git status afterwards shows no change from render)
```
The full suite was not run, as the brief says. No gameplay or runtime file changed.

## Findings

- [minor] I-08 added two `agent_team` entries (ML Agent, Bug Fix Agent) to `agent-config.json`, which goes beyond "description strings only" in the brief; the brief also lists I-08 via "every documentation issue the auditor lists". The JSON parses and the config test passes. QA or Saad may revert that one hunk if the narrower reading was meant.
- [minor] The two `<SHA>` placeholders in `VERIFICATION_PROTOCOL_G4.md` (lines 27 and 147) are per-session blanks and were left, as the audit's list names only :28 and :44 for that file.
- [minor] The discussion post links the official `LOG.md` at tag `gold`, which will not contain P02, because the official `game/` must stay byte-identical to dev `gold` (brief B1). The post now links the P02 record and launch record (which are in the official tag) and says plainly that LOG v1.1 is only in the dev repository.
- [minor] The dev docs now say several things that are true on `docs/G4-FINAL-FIX` but not at tag `gold` (LOG v1.1; corrections). They become true for readers only after an approved sync or merge (#339).
- Dated historical records under `docs/final/orchestration/` (STATUS, REVIEW_LOG, DECISIONS, reports, briefs, `COURSE_ROLE_MAP`, `PRODUCTION_AGENTS` draft) are intentionally unchanged (I-29, I-37).

## Issues not fixed, and why

| Issue | Why not |
| --- | --- |
| I-07 (not an issue id in the audit text; the audit lists I-01 to I-06 under check 1) | Nothing further found |
| I-18, I-19 (`game/README.md:101-103`) | Done in the dev `README.md` (I-17b). The official `game/README.md` is a byte copy of dev `gold`, and `game/` must stay identical (brief B1). Reaches `game/` only by a later approved sync. The official root README (I-18) carries the table and is fixed |
| I-12 in the official repository | LOG v1.1 cannot reach the official `game/` (byte-identity). The official root README links the P02 record and launch record instead |
| I-16 weekly PPP | Saad's text (#141). Marked as a gap and "Saad's" |
| I-29, I-37 | Historical orchestration records; the audit itself says no change |
| I-36 Student decision | Only Saad writes it. Only the stale "Draft." header line was changed; the Student decision section is empty and untouched |
| I-38 | Done as a clarifying parenthesis in `GDD.md` |
| I-39, I-44, I-48, I-49 | The audit says no change |
| Hold wording 6.6 | Signed text not edited; proposals are in a separate section (brief A4) |
| Stale "awaiting QA" status lines in `MACROS.md`, `VERSUS_RUNNER.md`, `RL_POLICY.md`, `TRACKER.md:58` | Not in the audit's list; noticed while grepping; left as history |
| Official-repository `game/` fixes of all kinds (README placeholders I-17 in the official copy, GDD, LOG, etc.) | `game/` frozen to dev `gold` per brief; a publication-plan question |
| Check 8, post headings against the announcement | The announcement was not found; added as a checklist line for Saad |

## Remaining draft labels and placeholders

| Where | Remaining | Reason |
| --- | --- | --- |
| `G4_DISCUSSION_POST.md` line 34 | `<LINK: G4 recording, unverified; ...>` | No recording exists; Saad's act |
| `G4_RECORDING_SCRIPT.md` shot 6 | `<paste the real line here after it has been run on the gold commit>` | Must be a real result line; no clean local run on eb997e6 is on record |
| `VERIFICATION_PROTOCOL_G4.md` | observer blanks, `<SHA>` blanks, "DRAFT template ... not run" | No session was held (#338) |
| Post and Gold request status headers "DRAFT" | kept | Neither is posted or approved by Saad; "Gold candidate" wording kept: the instructor has not awarded Gold |
| Packet DRAFT headings | kept as history under a new status line | I-20 |
| Official root README row 1 | "Not recorded or uploaded" | Saad adds the link |

## Evidence for the filled values (all from the audit report, read-only checks of 2026-12-13; I did not re-query GitHub)

Dev Gold commit eb997e601fb676e5cc77caccb87e4e5129586c1c (tag object 579cd8f); dev CI run 49090498296 (PR #83) and 49094967543 (push on eb997e6), each 4745 passed, 72 skipped, 49 xfailed; official merge commit f5c2cc064372c4e64ae502b97bb06498396e8bf8 (PR #7), tag object 02f224a, CI runs 49096167836 and 49096658737; Pages https://saadsatter.github.io/shadow_masque/ build 140aa513; `game.zip` SHA-256 c5e16318...ba67. Decision numbers #332 to #338 are from `DECISIONS-2026-11-28.md`. Official identity evidence: `gate/G4-OFFICIAL-ID-qa` c2c3490.

## Every change (dev repository), file and line before edit, with before and after

Line numbers are those of the file at the moment of the edit. Text is clipped at 230 characters per cell; the full text is in the commit diff (`git show 6d4fd96`). Larger additions not in the table because they were appended, not replaced: `docs/final/playtest/LOG.md` section 11 (new, about 90 lines), `docs/final/RELEASE_ALIGNMENT.md` "Outcome 2026-12-13" (new table, end of file), `docs/final/G4_GOLD_REQUEST_DRAFT.md` two new sections ("Proposed hold-condition clarifications", "Saad's"), `docs/final/REQUIREMENTS_CHECKLIST.md` status banner.

| Issue | File:line (before edit) | Before | After |
|---|---|---|---|
| I-13e | `GDD.md:13` | It is **not on dev `main`** and **not in the official repository**; the route is "merge into `main` by PR, then one approved official push" (#306). Both steps are Saad's. Until they happen the hosted page and the official `game/` … | **Post-Gold correction, 2026-12-13: released.** It shipped as dev PR #83 (merged 58b2561, #332) and PR #84 (merged eb997e6, #334), dev tag and release `gold` (eb997e6, #335), and official PR #7 (merged f5c2cc0, #337) with official… |
| I-01 | `GDD.md:15` | `PENDING (Saad's art session)` marks the dive-kick art. Nothing else in this block is pending. | The dive-kick art marker is retired: the art was delivered (PR #82, #313; see the Dive-kick art row). Nothing else in this block is pending. |
| I-01 | `GDD.md:23` | **PENDING (Saad's art session):** the art is not delivered on this line (branch `art/RC4-DK-ART`, spec [`RC4_DK_ART_SPEC.md`](RC4_DK_ART_SPEC.md)); the kick works with the existing frames \| #290, #304 \| not on scroll \| | **Delivered (correction 2026-12-13).** Four frames at 48 x 48, PixelLab animation `dive-kick-diag-4b`, PR #82 merged as 967f9d9 (#313), in the Gold build; source in [`ART_PROVENANCE.md`](ART_PROVENANCE.md); spec [`RC4_DK_ART_SPEC.… |
| I-13e | `GDD.md:27` | Until scroll is merged that is the G2/G3 build. Browser latency is not measured | Since the release (2026-12-13, #333) the page is https://saadsatter.github.io/shadow_masque/ and serves the Gold build (manifest build `140aa513`); before that it showed the G2/G3 build. Browser latency is not measured |
| I-13e | `GDD.md:29` | `.claude/agents/` on `main`; not on scroll \| | `.claude/agents/` on `main` (in the Gold tag) \| |
| I-47 | `GDD.md:28` | The playtest log [`playtest/LOG.md`](playtest/LOG.md) is Saad's and is not edited by this task \| | The playtest log [`playtest/LOG.md`](playtest/LOG.md) is Saad's and was not edited by this task; the P02 entry was added afterwards (G4-FINAL-FIX, #339, LOG version v1.1) \| |
| I-01 | `GDD.md:66` | - **Dive-kick art** is **PENDING (Saad's art session)**. ⏎  | - *Dive-kick art: removed from this list (correction 2026-12-13). It was delivered by PR #82 (#313).* ⏎  |
| I-38 | `GDD.md:64` | (recorded p99 0.37 ms in the P02 Gate 2 report, recorded in G4-AUDIT-2 section 7, not re-run here) | (recorded p99 0.37 ms in the P02 Gate 2 report, recorded in G4-AUDIT-2 section 7, not re-run here; native and idle. The `TR3-EVAL` batch mean of 6.5 ms was measured under load, load average about 45, and is an upper bound) |
| I-13f | `CONFIGURATION.md:10` | Every value below was checked against the code on `release/G4-RC` (integrated; | Every value below was checked against the code on `release/G4-RC` (now tag `gold`, commit eb997e6; integrated; |
| I-02 | `CONFIGURATION.md:10` | Remaining markers: `PENDING (external playtest evidence)`, `PENDING (Saad's art session)`. | Remaining markers: `PENDING (external playtest evidence)`. The `PENDING (Saad's art session)` marker is retired: the dive-kick art was delivered (PR #82, #313). |
| I-22 | `CONFIGURATION.md:18` | \| Policy fallback rival \| TR-2: | \| Alternative policy (TR-2, selectable; not the fallback, which is `WAIT`) \| TR-2: |
| I-02 | `CONFIGURATION.md:30` | \| Dive-kick art \| **PENDING (Saad's art session)**: the approved 4-frame, 48 x 48 art is not delivered; the kick works with the existing frames \| #290, #304; [`RC4_DK_ART_SPEC.md`](RC4_DK_ART_SPEC.md) \| Pending \| | \| Dive-kick art \| Delivered (PR #82 merged as 967f9d9, #313): four frames, 48 x 48; see [`ART_PROVENANCE.md`](ART_PROVENANCE.md) and [`RC4_DK_ART_SPEC.md`](RC4_DK_ART_SPEC.md) \| #290, #304, #313 \| Done \| |
| I-25 | `CONFIGURATION.md:46` | \| Fallback demonstration \| the four-test command in the taxonomy table below \| | \| Fallback demonstration \| the seven-test command in the taxonomy table below (`8 passed`) \| |
| I-26 | `CONFIGURATION.md:85` | **Update 2026-12-05 (DOCS-TR2, decisions #213 to #217, #225): the current in-game agent is TR-2.** | **Superseded 2026-12-12: the default is TR-3 (#306); TR-2 is the selectable alternative policy; the fallback is `WAIT`. The 2026-12-05 text below is kept as history.** **Update 2026-12-05 (DOCS-TR2, decisions #213 to #217, #225): … |
| I-26 | `CONFIGURATION.md:142` | *2026-12-05 (DOCS-TR2, #213 to #217): the Weights, | *Superseded 2026-12-12: the default is TR-3 (#306); TR-2 is the selectable alternative policy; the fallback is `WAIT`; the scripted baseline is a selectable rollback mode, never substituted. The 2026-12-05 text is kept as history.… |
| I-13b | `PROJECT_PLAN.md:95` | \| Timeline / Release \| The graded build (`release/G4-RC`: scroll plus TR3-DEFAULT, FB-COUNT-c1, the Cloudflare default and the G4 docs) is on neither dev `main` nor the official repository; the official `game/` is the G2/G3 snap… | \| Timeline / Release \| **Correction 2026-12-13: released.** Dev `main` D = 58b2561 (PR #83, CI run 49090498296, #332), then eb997e6 (PR #84, #334), dev tag and release `gold` (CI run 49094967543 on eb997e6, #335); hosting correc… |
| I-13c | `PROJECT_PLAN.md:96` | official CI has not run G4 content. | official CI had not run G4 content on 2026-12-12; correction 2026-12-13: official CI passed on PR #7 (run 49096167836) and on `main` f5c2cc0 (run 49096658737). |
| I-03 | `PROJECT_PLAN.md:97` | \| Art \| The dive-kick art (4 frames, 48 x 48) is not delivered; the kick runs with the existing frames. **PENDING (Saad's art session)** \| #290, #304 \| Not re-scored \| | \| Art \| Dive-kick art delivered (PR #82 merged as 967f9d9, #313); the 2026-12-12 entry that called it pending is superseded. Not re-scored \| #290, #304, #313 \| Not re-scored \| |
| I-13d | `PROJECT_PLAN.md:98` | \| Process \| `STATUS.md` was last refreshed on 2026-12-03 in places; | \| Process \| (As of 2026-12-12; `STATUS.md` on dev `main` is current to 2026-12-13.) `STATUS.md` was last refreshed on 2026-12-03 in places; |
| I-12 | `PROJECT_PLAN.md:94` | further sessions are **PENDING (external playtest evidence)** \| `PLAYTEST-P02-2026-12-11.md` (Saad's record, #307) \| Not re-scored \| | further sessions are **PENDING (external playtest evidence)**. Correction 2026-12-13: P02 is now in the consolidated log, [`playtest/LOG.md`](playtest/LOG.md) v1.1 (#339). No external verification session was held (P03 not held) \… |
| I-04 | `agent-config.json:70` |  Dive-kick art is pending (Saad's art session). |  |
| I-25 | `agent-config.json:64` | the four-test command | the seven-test command (`8 passed`) |
| I-09 | `agent-config.json:40` | (GATE-T05-eval; T05-fix1 WIP) | (GATE-T05-eval; closed in T05-fix1) |
| I-09 | `agent-config.json:51` | (callable rival interface, orch/preview) | (callable rival interface, on main) |
| I-09 | `agent-config.json:147` | (orch/preview) | (on main) |
| I-30 | `agent-config.json:24` | is a selectable mode and the manual rollback rival (#217), never substituted automatically | is a selectable mode and a manual rollback option (#217), never substituted automatically; the failed-decision fallback is the labelled WAIT |
| I-10 | `agent-config.json:4` | for the G4 release candidate release/G4-RC (built on experiment/scroll 967f9d9). | for the G4 release candidate release/G4-RC (built on experiment/scroll 967f9d9); it shipped as tag gold (eb997e6) and this file's description strings were corrected after Gold on 2026-12-13 (G4-FINAL-FIX, #339). |
| I-11 | `agent-config.json:37` |     "inference error or timeout (labelled WAIT fallback)", |     "inference error or timeout (labelled WAIT fallback)", ⏎     "TR-3 avoidance and time-up draws (criterion C5 failed; Saad's P02 triage: accept with monitoring)", |
| I-08 | `agent-config.json:86` |     { ⏎       "role": "Tech Lead (course role: tech)", |     { ⏎       "role": "ML Agent (course role: bi, nominal; origin note 2026-12-12)", ⏎       "native_artifact": ".claude/agents/ml-agent.md", ⏎       "procedure": "docs/final/orchestration/agents/ml-agent.md", ⏎       "model": "cl… |
| I-40 | `docs/final/G4_RECORDING_SCRIPT.md:16` | Record on one named commit `<SHA>` in a clean worktree | Record on one named commit `eb997e601fb676e5cc77caccb87e4e5129586c1c` (tag `gold`) in a clean worktree |
| I-40 | `docs/final/G4_RECORDING_SCRIPT.md:29` | This is the Gold candidate, commit `<SHA>`. | This is the Gold candidate, commit `eb997e601fb676e5cc77caccb87e4e5129586c1c`. |
| I-40 | `docs/final/G4_RECORDING_SCRIPT.md:34` | show the green run `<LINK: CI run on the gold commit, unverified>` | show the green run https://github.com/SaadSatter/shadow_masque/actions/runs/49094967543 (push on eb997e6; Python 3.11 and 3.12 each 4745 passed, 72 skipped, 49 xfailed) |
| I-40 | `docs/final/G4_RECORDING_SCRIPT.md:34` | (included unchanged in this release candidate from f511ea5; not yet in the official repository) | (included unchanged in the Gold build from f511ea5; also in the official repository at tag `gold`, `game/docs/final/orchestration/reports/TR3-EVAL.md`) |
| I-06 | `docs/final/G4_RECORDING_SCRIPT.md:35` | ; no H7, no paid live run, browser latency unmeasured; dive-kick art pending (Saad's art session) \| | ; no H7, no paid live run, browser latency unmeasured \| |
| I-40 | `docs/final/G4_RECORDING_SCRIPT.md:36` | the release tag `<LINK: tag, unverified>` | the release tags https://github.com/SaadSatter/shadow_masque/releases/tag/gold (official tag: https://github.com/columbia-university-ai-games/final-saadsatter/releases/tag/gold) |
| I-41 | `docs/final/playtest/VERIFICATION_PROTOCOL_G4.md:28` | `<LINK: release note, unverified>` | https://github.com/SaadSatter/shadow_masque/releases/tag/gold |
| I-41 | `docs/final/playtest/VERIFICATION_PROTOCOL_G4.md:44` | Hosted page (`<LINK: hosted build URL, unverified>`) | Hosted page (https://saadsatter.github.io/shadow_masque/) |
| I-05 | `docs/final/RELEASE_ALIGNMENT.md:44` | the accepted defects (time-ups, humans' wider view, no H7, no live-model trial, unmeasured browser latency, dive-kick art pending) | the accepted defects (time-ups, humans' wider view, no H7, no live-model trial, unmeasured browser latency) |
| I-28 | `docs/final/RELEASE_ALIGNMENT.md:14` | scroll README names TR-2 as default; | scroll README names TR-2 as default (observed 2026-12-12, before TR3-DEFAULT); |
| I-13g | `docs/final/RELEASE_ALIGNMENT.md:31` | Nothing below is done yet. | Nothing below was done yet on 2026-12-12; see "Outcome 2026-12-13" at the end of this file for what happened to each step. |
| I-23 | `docs/final/GAME_MODES.md:43` | ("Baseline (scripted)") remains the fallback rival (#217; steps in `orchestration/proposals/INT-I-rollback.md`): | ("Baseline (scripted)") remains a selectable rollback mode (#217; steps in `orchestration/proposals/INT-I-rollback.md`), never substituted automatically; the failed-decision fallback is the labelled `WAIT`: |
| I-24 | `docs/final/WEB_BUILD.md:66` | The scripted baseline stays the fallback rival (`?play=baseline`, #217) and is chosen by a person | The scripted baseline stays a selectable rollback mode (`?play=baseline`, #217; the failed-decision fallback is `WAIT`) and is chosen by a person |
| I-27 | `docs/final/GAME_MODES.md:40` | **Update 2026-12-05 (DOCS-TR2, #213 to #217, #225).** | **Superseded 2026-12-12 (marker added 2026-12-13): the default is TR-3 (#306); TR-2 is the selectable alternative policy; the fallback is `WAIT`. The 2026-12-05 block below is kept as history.** **Update 2026-12-05 (DOCS-TR2, #213… |
| I-13h | `docs/final/RELEASE_ALIGNMENT.md:128` | These values are for the RC; the Gold values ⏎ are those of the commit `D` that Saad merges. Rebuild and compare on `D`. | These values are for the RC; the Gold values ⏎ are those of the commit `D` that Saad merges. Rebuild and compare on `D`. ⏎  ⏎ *Added 2026-12-13 (G4-FINAL-FIX):* the RC values above equal the Gold values, verified on 2026-12-13 aga… |
| I-13g | `docs/final/RELEASE_ALIGNMENT.md:140` | Live manifest `build` `140aa513`, weights `7723bcee...f0de7ab` \| #335 to #337 \| | Live manifest `build` `140aa513`, weights `7723bcee...f0de7ab` \| #334 (identity result accepted), #338 \| |
| I-13g | `docs/final/RELEASE_ALIGNMENT.md:142` | \| 10: dry run \| Done before the push \| #336 \| | \| 10: dry run \| Done: preliminary official dry run accepted at 9a14172 (#336); final official dry-run results accepted in #337 \| #336, #337 \| |
| I-12 | `LOG.md:6` | The other tables stay empty on purpose until later sessions. ⏎  | The other tables stay empty on purpose until later sessions. ⏎ > Status 2026-12-13 (version 1.1, approved by Saad in decision #339: "Incorporate P02 into the consolidated Playtest Log ..."): section 11 adds the second external ses… |
| I-32 | `LOG.md:31` | Drafts for Saad to accept, change or reject (from the G1 configuration A7 ⏎ and the GDD section 2 motivations; | Approved and frozen by Saad 2026-11-27 (decision #126; label corrected 2026-12-13, text unchanged). Originally drafted for Saad to accept, change or reject (from the G1 configuration A7 ⏎ and the GDD section 2 motivations; |
| I-12 | `LOG.md:71` | \| P01 \| 2026-11-27 XGJT \| \| yes \| ⏎  | \| P01 \| 2026-11-27 XGJT \| \| yes \| ⏎ \| P02 \| 2026-12-11 (see section 11) \| none recorded \| yes (a friend of the developer, per Saad's record) \| ⏎  |
| I-12 | `LOG.md:126` | \| 0 (T11) \| 2026-11-23 \| Initial kit \| 2026-11-27 (decision #126) \| none \| | \| 0 (T11) \| 2026-11-23 \| Initial kit \| 2026-11-27 (decision #126) \| none \| ⏎ \| 1.1 (G4-FINAL-FIX) \| 2026-12-13 \| Section 11 added (P02); one row each in sections 3 and 10; draft labels in section 1 corrected. P01 and sect… |
| I-12 | `playtest/LOG.md:209` | the dive-kick, spike, throw and fallback-count fixes found in Saad's own playtests were verified by QA reports (PT-DK-qa5, PT-6-impl-qa, RC4-THROW-fix2-qa) under | the dive-kick, spike and throw fixes made after Saad's own playtests were verified by QA reports (PT-DK-qa5, PT-6-impl-qa, RC4-THROW-fix2-qa) under |
| I-32 | `playtest/QUESTIONNAIRE.md:3` | **Status:** draft kit (T11). Saad approves before the first session. | **Status:** Approved by Saad 2026-11-27 (decision #126); frozen from this date. (Label corrected 2026-12-13, G4-FINAL-FIX; the kit was drafted in T11. The questions are unchanged.) |
| I-32 | `playtest/OBSERVATION_TEMPLATE.md:3` | **Status:** draft kit (T11). Copy this file per session as | **Status:** Approved by Saad 2026-11-27 (decision #126); frozen from this date (label corrected 2026-12-13, G4-FINAL-FIX; drafted in T11). Copy this file per session as |
| I-31 | `SCOPE_LOCK.md:3` | Saad approves, edits or rejects it; until he does, it is a proposal. | Saad approves, edits or rejects it; until he does, it is a proposal. **Status 2026-12-13: he approved it on 2026-11-27 (decision #127) and amended it in #137, so it is no longer a proposal; the sentence above is the original wordi… |
| I-33 | `REQUIREMENTS_CHECKLIST.md:34` | \| G2+G3 \| Sat 28 Nov \| Initial Playtest Log \| blocked \| No external playtest has been run. [`playtest/LOG.md`](playtest/LOG.md) is an empty template; the protocol, hypotheses and consent sentence are drafts that Saad has not … | \| G2+G3 \| Sat 28 Nov \| Initial Playtest Log \| done (status corrected 2026-12-13) \| *Original 2026-11-26 note: no external playtest had been run and the kit was a draft.* Superseded: Saad approved the kit and hypotheses 2026-1… |
| I-31 | `REQUIREMENTS_CHECKLIST.md:35` | \| G2+G3 \| Sat 28 Nov \| Scope-lock plan \| in progress \| Draft [`SCOPE_LOCK.md`](SCOPE_LOCK.md), not approved by Saad. Cut order: GDD Section 8 \| | \| G2+G3 \| Sat 28 Nov \| Scope-lock plan \| done (status corrected 2026-12-13) \| [`SCOPE_LOCK.md`](SCOPE_LOCK.md), approved by Saad 2026-11-27 (#127), amended #137. Cut order: GDD Section 8 \| |
| I-34 | `REQUIREMENTS_CHECKLIST.md:17` | ## Gates ⏎  | ## Status banner, 2026-12-13 (G4-FINAL-FIX, decision #339) ⏎  ⏎ The gate table below was last refreshed on 2026-11-26 and is history; rows are not rewritten. Status at 2026-12-13: G4 Gold build **met** (dev tag `gold` eb997e6, off… |
| I-34 | `EVIDENCE_INDEX.md:8` | Updated 2026-11-16, branch `final/g1-shadow-masque`. | Updated 2026-11-16, branch `final/g1-shadow-masque`. ⏎  ⏎ **Status 2026-12-13 (G4-FINAL-FIX):** this index is the G1 snapshot and is not rewritten. G4 evidence: the deliverables table in [`../../README.md`](../../README.md) ("G4 d… |
| I-34 | `EVIDENCE_INDEX.md:27` | \| First playable, playtest log, scope lock \| — \| — \| *planned* \| | \| First playable, playtest log, scope lock \| *(G1 row; now exist)* [`playtest/LOG.md`](playtest/LOG.md), [`SCOPE_LOCK.md`](SCOPE_LOCK.md), the G2/G3 and G4 builds \| — \| none for these three \| |
| I-34 | `README.md:31` | \| [`ENGINE_DECISION.md`](ENGINE_DECISION.md) \| Python/Pygame vs Godot (recommendation, pending Saad) \| | \| [`ENGINE_DECISION.md`](ENGINE_DECISION.md) \| Python/Pygame vs Godot (the 2026-11-16 recommendation; no separate Saad decision is recorded, and the build stayed on the Python engine) \| |
| I-34 | `README.md:1` | # Shadow Masque — final project (G1 Concept; G2/G3 updates dated 2026-11-26) | # Shadow Masque — final project (G1 Concept; G2/G3 updates dated 2026-11-26; G4 Gold 2026-12-13, see the root README) |
| I-31 | `README.md:17` | [scope lock (draft)] | [scope lock (approved 2026-11-27, #127)] |
| I-21 | `README.md:26` | TR-2 stays selectable as the immutable policy ⏎ fallback, and the scripted baseline is a selectable mode. | TR-2 stays selectable as the immutable alternative policy ⏎ (the deterministic failed-decision fallback is the labelled `WAIT`, not TR-2), and the scripted baseline is a selectable mode. |
| I-17b | `README.md:89` | Every file named here is on `release/G4-RC` (the TR-3 evaluation report and results came in unchanged from `gate/TR3-EVAL` f511ea5). Nothing here says Gold is approved; the build is the Gold *candidate* until Saad approves it. | Every file named here is in tag `gold` (commit eb997e6; the TR-3 evaluation report and results came in unchanged from `gate/TR3-EVAL` f511ea5). Nothing here says Gold is approved; the build is the Gold *candidate* until the instru… |
| I-17b | `README.md:97` | (both are on `release/G4-RC`) | (both are in tag `gold`) |
| I-17 | `README.md:98` | the run on the Gold commit `<LINK: CI run, unverified>` \| | the run on the Gold commit: https://github.com/SaadSatter/shadow_masque/actions/runs/49094967543 (push on eb997e6, Python 3.11 and 3.12, each 4745 passed, 72 skipped, 49 xfailed) \| |
| I-17b | `README.md:100` | \| G4 verification protocol (template, not yet run) \| | \| G4 verification protocol (a template that was not run; no external verification session was held) \| |
| I-17b | `README.md:101` | \| P02 release playtest record (Saad's own) \| `docs/final/orchestration/PLAYTEST-P02-2026-12-11.md` (on `release/G4-RC`) \| | \| P02 release playtest record (Saad's own), the P02 section of the log, and the launch record \| [`docs/final/orchestration/PLAYTEST-P02-2026-12-11.md`](docs/final/orchestration/PLAYTEST-P02-2026-12-11.md); [`docs/final/playtest/… |
| I-17b | `README.md:103` | handoff chain, R-C draft \| [`AGENT-TEAM.md`](AGENT-TEAM.md); drafts in `docs/final/orchestration/drafts/G4-SAAD-REVIEW-PACKET.md`; | handoff chain, R-C revision \| [`AGENT-TEAM.md`](AGENT-TEAM.md); the signed review packet (#324, #325) `docs/final/orchestration/drafts/G4-SAAD-REVIEW-PACKET.md`; R-C applied 2026-12-12 in commits [83f0cad](https://github.com/Saad… |
| I-17 | `README.md:109` | \| Gold tag, `game.zip`, `SHA256SUMS`, release note \| `<LINK: GitHub release, unverified>`; created only after Saad's approval (`RELEASE_ALIGNMENT.md` steps 8 and 9) \| | \| Gold tag, `game.zip`, `SHA256SUMS`, release note \| https://github.com/SaadSatter/shadow_masque/releases/tag/gold (official tag `gold`: https://github.com/columbia-university-ai-games/final-saadsatter/releases/tag/gold; the off… |
| I-31 | `docs/final/GDD.md:106` | [`SCOPE_LOCK.md`](SCOPE_LOCK.md) (draft, not approved) \| | [`SCOPE_LOCK.md`](SCOPE_LOCK.md) (approved 2026-11-27, #127; this row's earlier label "draft, not approved" is superseded) \| |
| I-31 | `docs/final/CONFIGURATION.md:102` | `SCOPE_LOCK.md` (draft) \| | `SCOPE_LOCK.md` (approved 2026-11-27, #127; earlier label "draft" superseded) \| |
| I-32 | `docs/final/playtest/LOG.md:35` | \| Id \| Hypothesis (draft) \| | \| Id \| Hypothesis (approved, #126) \| |
| I-20 | `docs/final/orchestration/drafts/G4-SAAD-REVIEW-PACKET.md:9` | **Every section below is DRAFT | **Status 2026-12-13: all sections are signed (#324, #325). The DRAFT labels below are the history of the drafting and are kept unchanged; no signed wording was edited.** **Every section below is DRAFT |
| I-14 | `docs/final/TRACKER.md:19` | \| none open; merge to `main` is Saad's \| #306 \| | \| merged into dev `main` via PR #83 (58b2561) and shipped in tag `gold` (correction 2026-12-13); none open \| #306, #332 \| |
| I-14 | `docs/final/TRACKER.md:21` | \| done on `release/G4-docs`; awaits QA \| QA to come \| | \| done; QA accepted; shipped in tag `gold` (correction 2026-12-13) \| none open \| |
| I-13 | `docs/final/TRACKER.md:22` | \| **not started; every step is Saad's approval** (#305) \| none yet \| #305, #306 \| | \| **Done 2026-12-13**: PR #83 (58b2561, CI run 49090498296), PR #84 (eb997e6), dev tag and release `gold` (CI run 49094967543), hosting correction #333 (Pages https://saadsatter.github.io/shadow_masque/, build `140aa513`), offici… |
| I-16b | `docs/final/TRACKER.md:46` | \| closed; Pages deploy returned 404; no URL \| | \| closed; Pages deploy returned 404; no URL (superseded 2026-12-13: the page is live at https://saadsatter.github.io/shadow_masque/ since #333) \| |
| I-16b | `docs/final/TRACKER.md:3` | Every "Proposed" line below needs his approval. | Every "Proposed" line below needs his approval (superseded for P1 to P6, approved in #144 to #146). |
| I-15 | `docs/final/TRACKER.md:81` | ### Alpha, Wed 2026-12-02 ⏎  | ### Alpha, Wed 2026-12-02 ⏎  ⏎ *Status note, 2026-12-13 (G4-FINAL-FIX): the state columns in the Alpha, Beta and Gold tables below are the 2026-11-28 snapshot and are history. What became of each check: A1 met (CI green; later run… |
| I-16 | `docs/final/TRACKER.md:125` | ## Weekly PPP (Progress, Plans, Problems) ⏎  | ## Weekly PPP (Progress, Plans, Problems) ⏎  ⏎ **Gap, 2026-12-13 (G4-FINAL-FIX): only the week of November 23-28 is below. No PPP exists for the weeks of Nov 29 to Dec 13. The PPP is Saad's own text (#141); no agent writes it. Saa… |
| I-15 | `docs/final/TRACKER.md:83` | A2 met per QA reports; | A2 not recorded as a dated check (the menu exists, T22-qa); |
| I-46 | `docs/final/G4_DISCUSSION_POST.md:14` | if the course announcement lists them differently, change the headings and keep the links. | Saad approved these eight headings (decision #329). If the course announcement lists them differently, change the headings and keep the links; the announcement was not found, so checklist item 6 asks him to compare them. |
| I-45 | `docs/final/G4_DISCUSSION_POST.md:39` | >    The README names where each deliverable is: https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/README.md (root README; the game README is https://github.com/columbia-university-ai-games/final-saadsatte… | >    The game README names where each deliverable is: https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/game/README.md (at tag `gold`). The root README, with a "G4 deliverables" table, is https://github.co… |
| I-14 | `docs/final/G4_DISCUSSION_POST.md:63` | CI evidence: development CI on release PR #83, Python 3.11 and 3.12, 4745 passed, 72 skipped, 49 xfailed: ⏎ >    https://github.com/SaadSatter/shadow_masque/actions/runs/49090498296 ; official CI on PR #7 (passed): ⏎ >    https://… | CI evidence: development CI on release PR #83, Python 3.11 and 3.12, 4745 passed, 72 skipped, 49 xfailed: ⏎ >    https://github.com/SaadSatter/shadow_masque/actions/runs/49090498296 ; development CI on the Gold commit eb997e6 (pus… |
| I-43 | `docs/final/G4_DISCUSSION_POST.md:71` | >    and the tracker https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/game/docs/final/TRACKER.md ⏎  | >    and the tracker https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/game/docs/final/TRACKER.md ; ⏎ >    the second external playtest, P02 (Saad's own record) https://github.com/columbia-university-ai-ga… |
| I-42 | `docs/final/G4_DISCUSSION_POST.md:77` | > 8. **Triage, accepted defects and verified fixes:** https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/game/docs/final/playtest/VERIFICATION_PROTOCOL_G4.md . ⏎ >    No external verification session was ru… | > 8. **Triage, accepted defects and verified fixes:** P02 triage (Saad's record, section 5): https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/game/docs/final/orchestration/PLAYTEST-P02-2026-12-11.md . ⏎ >… |
| I-45 | `docs/final/G4_DISCUSSION_POST.md:102` | \| 5 \| Posted by Saad before the deadline, | \| 6 \| The eight headings compared with the G4 announcement (not found by any agent: check the eight headings against the G4 announcement) \| \| ⏎ \| 7 \| The official documentation PR (root README "G4 deliverables" table and `ag… |
| I-45 | `docs/final/G4_DISCUSSION_POST.md:102` | \| 6 \| The eight headings compared | \| 5 \| The eight headings compared |
| I-45 | `docs/final/G4_DISCUSSION_POST.md:103` | \| 7 \| The official documentation PR | \| 6 \| The official documentation PR |
| I-45 | `docs/final/G4_DISCUSSION_POST.md:104` | \| 5 \| Posted by Saad before | \| 7 \| Posted by Saad before |
| I-46 | `docs/final/G4_DISCUSSION_POST.md:14` | so checklist item 6 asks him | so checklist item 5 asks him |
| I-45 | `docs/final/G4_DISCUSSION_POST.md:39` | (checklist item 7); do not link | (checklist item 6); do not link |
| I-14 | `docs/final/G4_GOLD_REQUEST_DRAFT.md:27` | \| Official CI (PR #7) \| passed: https://github.com/columbia-university-ai-games/final-saadsatter/actions/runs/49096167836 \| | \| Development CI (Gold commit, push on eb997e6) \| 4745 passed, 72 skipped, 49 xfailed on Python 3.11 and 3.12: https://github.com/SaadSatter/shadow_masque/actions/runs/49094967543 \| ⏎ \| Official CI (PR #7) \| passed: https://g… |
| I-12 | `docs/final/G4_GOLD_REQUEST_DRAFT.md:69` | - **P02 particulars** (commit, telemetry, seeds, questionnaire, round counts): not recorded. ⏎ - **Single external player across G2 to G4** beyond P01 and P02; whether that suffices is Saad's call. | - **P02 particulars:** the launch record gives the build commit (`e7a3145`), weights, seed and server build, but no telemetry file is tied to P02; questionnaire, round counts, consent option and session times are not recorded (`P0… |
| I-12 | `docs/final/G4_GOLD_REQUEST_DRAFT.md:95` | ## Open points for Saad before posting ⏎  | ## Proposed hold-condition clarifications (for Saad's decision; his signed text above is unchanged) ⏎  ⏎ Source: G4-FINAL-AUDIT report, "Signed review packet and Gold request (check 6)". These are wording proposals only. None is a… |
| I-26 | `docs/final/GDD.md:76` | **Update 2026-12-05 (DOCS-TR2, decisions #213 to #217, #225): the current AI Model (trained) rival is TR-2** | **Superseded 2026-12-12: the default is TR-3 (#306); TR-2 is the selectable alternative policy; the fallback is `WAIT`. The 2026-12-05 text is kept as history.** **Update 2026-12-05 (DOCS-TR2, decisions #213 to #217, #225): the cu… |

## Official scratch clone, changes

- `README.md`: new section "G4 deliverables (Gold candidate, tag `gold`)" with 10 rows (before "## Run it"); the G2/G3 table kept; row 4 sentence "No formal production agent has been added since G1, so there are no origin notes." replaced by "*As of G2/G3 (history):* no production agent beyond the first set had been added. Two were added for G4, with origin notes: see the G4 table below."
- `agent-team/external-agents.md:3`: "DRAFT, prepared 2026-12-12 for the one approved official push (not pushed)." became "Prepared 2026-12-12 and published 2026-12-13 in official PR #7 (merged as f5c2cc0)." (I-35)
- `agent-team/handoffs/2026-11-24-qa-eval-to-tech-T18.md:10-12`: "Draft. The orchestration repository holds it until `agent-team/` exists ... T03 then copies it ..." became "Copied from the orchestration repository (T03) into ...; the Student decision below is still empty: it is Saad's to write and no agent fills it." (I-36; the Student decision is untouched)

## Known limitations

Links in the official README were checked against the cloned tree for existence (`ls`), not opened in a browser. Commit links (83f0cad, 8a38361) point to the public dev repository and were not re-resolved by me. CI run ids and release facts are the audit's, not re-queried.

## Unresolved findings

None blocking; see Findings and "Issues not fixed".

## Requested next action

QA: verify branch `docs/G4-FINAL-FIX` (read this report and the diff 5f7564d..HEAD) and the scratch clone commit f889495. Saad: decide whether to publish the official documentation commit (a PR into official `main`), whether to sync the dev docs and LOG v1.1 into `main` and later into `game/`, and the items under "Saad's".

## Student decision required

Yes, Saad's own and not answered here: the T18 handoff Student decision, the weekly PPP for Nov 29 to Dec 13, the recording and Braintrust replies, whether to publish anything (#339), and the choices in the Gold request clarifications.

## Addendum 1 (after QA ed8418a; brief amendment 1 at de0ae35)

Applied exactly the amendment, locally, on `docs/G4-FINAL-FIX`. Nothing else changed; nothing pushed.

| Finding | Change |
| --- | --- |
| F1 | `docs/final/WEB_BUILD.md` `?play=ai` row: now states TR-3 is the Gold build's hosted AI (default, `tools/web/build.py --rival tr3`, `manifest.json` `weights_sha256` `7723bcee...f0de7ab`; TR-2 only with `--rival tr2`), with the old TR-2 sentence kept under a "Superseded 2026-12-12 (#306)" marker. The `?mode=ai` row's "TR-2 since INT-I" is now "TR-3 is the default since #306; TR-2 ... history". Line 66 "No H7 result exists for TR-2" became "for TR-2 or TR-3" (accurate per the GDD). |
| F2 | `GDD.md:241` Modes row: "TR-3 is the default since #306, TR-2 selectable; TR-2 was the mode since INT-I, history". |
| F3 | `G4_RECORDING_SCRIPT.md:33`: the placeholder is now https://github.com/columbia-university-ai-games/final-saadsatter/blob/gold/agent-team/coverage-map.md (the link QA verified at `gold`). |
| F4 | `playtest/LOG.md` header and section 11 now quote Saad's #339 item 2 exactly as the #339 row at de0ae35 does: "Incorporate P02 into the consolidated Playtest Log using my approved observations, interpretation, triage, and verified launch record. Preserve P01 and distinguish internal QA verification from external playtest verification." |
| F5 | `QUESTIONNAIRE.md` and `OBSERVATION_TEMPLATE.md` reverted to their 5f7564d content (relabels undone, no diff against the base). LOG section 11 no longer says "Sections 1 to 10 above are unchanged" without qualification: it now lists the edits recorded in the version 1.1 row (header status line, hypotheses label in section 1, one P02 row in section 3, new row in section 10). Note: the earlier report's table rows for those two files (I-32) are superseded by this revert; the LOG section 1 hypotheses label and `REQUIREMENTS_CHECKLIST` status corrections remain. |
| F6 | LOG 11.1 session row: "notes publishable: not recorded" followed by the consent line quoted as recorded. Packet status line now reads "#324 signs T1 to T3 and the P02 observations and interpretation; #325 signs T4 and records the packet as fully signed." |

No test was run (documentation only; `agent-config.json` not touched in this amendment).
