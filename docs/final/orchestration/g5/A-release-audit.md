# G5 Workstream A: release and requirements audit (read-only, 2026-12-17)

Auditor: requirements-auditor worker. Nothing was committed, pushed, tagged or commented. Dev = `SaadSatter/shadow_masque` main `851241a`
(2026-12-16 21:23 -0500). Course = `columbia-university-ai-games/final-saadsatter` main `291978a`. Course clone read at
`/private/tmp/claude-501/s/307667917809/scratchpad/g5/course-ro`; dev main extracted to `.../g5/devmain` for the sync diff.
Statuses: met / partial / missing. Items Saad stated as facts (Gold approved, post-Gold approved, QA verified, website reflects) are
reported separately from what the repositories record.

## 1. Where the G5 requirements are

- **Syllabus: NOT FOUND in either repo.** The Reader links to it as the "published syllabus" at
  `https://courseworks2.columbia.edu/courses/258228/assignments/syllabus` (`game-dev-f26` `docs/gdf.md` lines 13, 465). That needs a
  Columbia login and was not fetched. The dev repo only has a copy of the G1-era syllabus dates (`docs/final/PROJECT_PLAN.md:12`, "From the course syllabus").
  `docs/final/REQUIREMENTS_CHECKLIST.md:8` says plainly that the official guidelines and the course reader are not in the repo.
- **GDF Reader: FOUND, but it is not versioned "5.7".** The Reader is `game-dev-f26` `docs/gdf.md` (via `gh api repos/columbia-university-ai-games/game-dev-f26/contents/docs/gdf.md`;
  repo head `138973c`, 2026-11-21). Its title block reads "Version 2.1, November 10, 2026". "5.7" is **Section 5.7 After-Action Review (G5)**
  (`gdf.md` lines 370-389). A copy is at `/private/tmp/claude-501/s/307667917809/scratchpad/g5/ref/gdf.md`.
- **Saad's working checklist** `docs/final/orchestration/inputs/FINAL_REQUIREMENTS.md` (dated 2026-11-23, "verify against the actual announcement") section 6 "G5 / Finals".
- **Course issue #1 body** (`gh api .../issues/1`): "At G5, paste the archive checklist as a comment."
- Reader Gate 5 (`gdf.md` 248-258), G4 corrective-release rule (line 246) and 5.7 (370-389).

### Requirements found, mapped to the brief

Brief items (all confirmed): playable game + deployed agents + archived release runnable from replay instructions; `gold` preserved and corrective
releases with patch/tests/approval in issue #1 (Reader line 246); CI + deterministic fallback; six-part AAR (Reader 5.7: sections 1-5 right/wrong/learned, 6 Top Three, "account for the full agent team and decisions retained as Executive Producer and Creative Director");
Final Playtest Log (Reader line 252; checklist section 5); production tracker; submission link.

**Found in the sources but NOT in the brief's list (flag):**
1. Reader Gate 5: "project archive", "showcase evidence specified in the syllabus", "Follow the draft-sharing and Braintrust schedule"; "Publishing and Release checks the archive"; "instructor reviews closure"; "G5 requires no additional recording" (`gdf.md` 252-256).
2. Reader 5.7: the AAR must "use a specific event, its consequence, and supporting evidence" and distinguish plausible explanation from established cause (lines 385-387). Section 6 needs "the conditions under which each applies" (383).
3. Course issue #1 body: **paste the archive checklist as a comment at G5.** No such checklist text was found in either repo or in the Reader (search for "archive checklist" over dev main: no hits). Its content is therefore unknown to me.
4. Checklist section 6 G5/Finals (not in brief): peer review of the draft AAR; **Engineering & Design Retrospective** answering six questions (intent/outcome; causes; production team and boundary slips; failure/mitigation; research with at least two sources; transfer); six-line index with claim-to-evidence links; **appendix with `git shortlog`, `gh pr list --author`, human/agent authorship, tracker export linked to tests/decisions**; finals signup Dec 14 and live presentation Dec 18/21/22 (~4 min + 2 min Q); **retrospective plus separate 8-10 minute recorded walkthrough due Wed Dec 23 11:59 p.m.**
5. **Date conflict:** the brief says G5 deadline Dec 18 7:00 p.m.; the checklist lists Dec 23 for the retrospective and Dec 18/21/22 for the live show; `PROJECT_PLAN.md:26` says "Mon 14 Dec" for G5; `STATUS.md` top block says the G5 date is awaiting Saad. Only the brief's Dec 18 comes from Saad; I could not verify it against the syllabus. Treat the Dec 18 vs Dec 23 split as possibly two separate deliverables (G5 closure vs Finals retrospective); needs confirmation.
6. Checklist section 2: README must link game, gate documents, agent-team, tracker, and include launch/replay and asset attribution (already in official README; see section 7).

## 2. Gold tags and releases

| Tag | Dev commit | Date (Dec 2026) | Tag object | Release assets (dev) | Official tag |
| --- | --- | --- | --- | --- | --- |
| `gold` | `eb997e6` (PR #84 merge) | 13 04:51 -0500; tag 04:53:49 -0500; release published 09:53:55Z | `579cd8f` annotated | `game.zip` (351117 B), `SHA256SUMS`, `shadow-masque-gold-source.tar.gz` | `f5c2cc0`, tag obj `02f224a`, 13 05:11 |
| `gold-controls-panel` | `c19f500` (PR #87 merge) | 13 23:23; release 14 04:24Z | `a6dce1a` | `game.zip`, `manifest.json`, `SHA256SUMS`, `shadow-masque-controls-web-1023d542.zip`, source tar.gz | `d6cb1ec`, tag obj `3ade30c`, 14 00:07 |
| `gold-end-screen` | `2841d2a` (PR #99 merge) | 14 20:28; release 15 01:29Z (Latest) | `516155e` | `game.zip`, `manifest.json`, `SHA256SUMS`, `shadow-masque-end-screen-web-37566ffd.zip`, source tar.gz | `d6772d0`, tag obj `abaf114`, 14 20:46 |

- **Never moved (as far as readable):** tag object `579cd8f` and official `02f224a -> f5c2cc0` match what `REVIEW_LOG.md` recorded at creation ("Tag gold (annotated 579cd8f -> eb997e6)", 2026-12-13 rows; "Official annotated tag gold (02f224a -> f5c2cc0)"); `a6dce1a` matches `RELEASE_ALIGNMENT.md`. The tagger date equals the release creation time. The publication row "both gold tags unmoved" (REVIEW_LOG 2026-12-13 PUBLICATION #344) is the last explicit check. GitHub exposes no tag-move history, so I cannot prove no move after 2026-12-13; all three current refs match the recorded ids.
- The `game.zip` is identical in size across all three releases (351117 B; sha `c5e16318...` in RELEASE_ALIGNMENT).
- **Official repo has no GitHub Release objects** (`gh release list` empty); tags only. The official README says the tag page is the "release". A "link to the release in the official repo" therefore currently resolves to a tag page, not a release with assets.
- **What the later tags are:**
  - `gold-controls-panel` = PR #87 "Add accessible Controls panel to online gameplay": **feature** (onboarding, response to P02 feedback; web only; engine/AI/weights unchanged). Tag message: "Saad-approved Gold successor". PR #87 CI 3.11/3.12/smoke SUCCESS; build `1023d542`.
  - `gold-end-screen` = PR #99 "web: end-of-duel banner and Main menu button": **feature** (Saad's request 2026-12-14; 4 web files; "Approved by Saad 2026-12-14" in the tag message). CI success.
- **Approval in course issue #1: none.** Read in full: issue #1 "Gate decisions", opened 2026-11-21, `comments: 0`, last update 2026-11-21 (`gh api .../issues/1`, `gh issue view 1 --comments`). There is no instructor Gold decision, no Hold, no Gold request post (the request is `docs/final/G4_GOLD_REQUEST_DRAFT.md`, "Saad posts it ... an agent never posts it"), no Saad reply, and nothing for `gold-controls-panel`, `gold-end-screen` or any post-Gold change. All three tag messages say candidate / instructor decision pending / "not instructor-approved". The only approvals are Saad's own (tag messages, `DECISION-340-G4-PUBLICATION-2026-12-13.md`, PR bodies). Course Discussions are disabled (HTTP 410), so a discussion post can't exist there.
- Under Reader line 246 ("corrective releases require recorded patches, tests, and instructor approval linked from your repository's Gate decisions issue"), **neither later tag has instructor approval linked**, and neither is a corrective release (both are features). Saad's "assume Gold approved" is the brief's assumption, not a recorded fact.

## 3. Post-Gold inventory (dev, `gold..origin/main`)

117 non-merge commits; 35 merged PRs/first-parent entries (#85-#107 plus direct orchestration commits). Classification by content:

| Item | What | Class | Impl PR / commits | QA | Eval | REVIEW_LOG | Saad approval evidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| #85 G4-PUB, #86, #88-#98, #100, #101 | G4 docs, P02 record, P04, triage, official refs, Cold Start Notes (Cold G4 Playtest, 2026-12-14) | documentation (no runtime) | dev PRs; course #8-#22 | G4-PUB-qa `gate/G4-PUB-qa` | n/a | rows 2026-12-13 (PUBLICATION #344) | Decision #340-#344 |
| #87 Controls panel | online Controls panel, build `1023d542` | **feature** (UX); tagged `gold-controls-panel` | merge `c19f500` | **none found** (PR text: focused tests, two-Chrome check; session `docs/agent-sessions/31-online-controls-panel.md`); CI run 49211981243 | none | **no row** | "Saad-approved" in tag; P03 playtest verified |
| #99 End screen | You Won/You Lost/Draw popup + Main menu, build `37566ffd` | **feature**; tagged `gold-end-screen` | `2841d2a` | **none found**; CI run 49436636849 (4746 passed) | none | **no row** | "Approved by Saad 2026-12-14" in tag/PR |
| #103 TUT-1 | web tutorial (guided practice room); TUT-1-c1 = Skip/Back + wording fix | **feature** (c1 is a bug fix inside the feature) | PR #103; `tasks/TUT-1.md`, `reports/TUT-1-tech-lead.md`, `TUT-1-c1-bugfix.md`, `TUT-1-c1-tech-lead.md` on main | `gate/TUT-1-qa` c735322, `gate/TUT-1-c1-qa` 0d59365 (**branches only, not on main**) | `gate/TUT-1-eval` ad6f628, `gate/TUT-1-c1-eval` d05440b (branches only) | 2026-12-15 TUT-1 and TUT-1-c1 rows | Saad quotes in REVIEW_LOG ("Tutorial looks good!"; Skip/Back allowed) |
| #104 BL3 | three selectable baselines (Hunter, Skirmisher, Disarmer), server only at merge; BL3-EVAL-1 repair | **feature** (additional baselines) | PR #104; `reports/BL3-tech-lead.md`, `BL3-EVAL-1-bugfix.md` | `gate/BL3-qa` ea627ec, `gate/BL3-EVAL-1-qa` e9b02d3 (branches only) | `gate/BL3-eval` e5ef082, `gate/BL3-eval-r2` c65a3a7 (branches only) | 2026-12-15 BL3 row | Saad request 2026-12-15 (PR body) |
| #105 SPK-DEATH | Default baseline stops dying to spikes beside a guard; renamed playable controller `default` | **corrective bug fix** (+ rename of the playable baseline) | PR #105; `reports/SPK-DEATH-bugfix.md`, `SPK-DEATH-c1-tech-lead.md`; audit `docs/audits/AUDIT-2026-12-14-spike-safe-default.md` | `gate/SPK-DEATH-qa` 903c27f (ACCEPT WITH NOTES on `0a5c152`; branch only) | **none** (PR #105: merged "without the QA/Eval review of the rename or Gate 2 on the guard-wary planning") | **no SPK-DEATH row** | Saad decision 2026-12-15 in PR body and `tasks/SPK-DEATH-c1.md` |
| #106 AI3 + TR-4 | three selectable AI rivals (Aggressive TR-4 Pressure, Average TR-4 Tactics, Easy TR-3) + TR-4 weights, pinned by SHA-256 | **AI opponent addition** | PR #106; `reports/AI3-ml-agent.md`; `docs/audits/AUDIT-2026-12-16-tr4.md`; `docs/final/evaluation/tr4/**` | `gate/AI3-qa` cf6e4d5 (4889 passed; branch only) | `gate/AI3-eval` 3bbb102 (branch only) | 2026-12-16 AI3 rows (Saad browser play-through; Gate 3 closed) | Saad quote in REVIEW_LOG. **Training scripts the TR-4 README cites (`tools/train_tr4.py` etc.) are not committed** (PR #106 note) |
| #107 WEB-PARITY | GitHub Pages page gets lobby, Controls, AI picker, Baseline picker, Human vs Human, Tutorial (Pyodide; byte-identical controller copies in `web/srv/`) | **feature** (hosting parity) | PR #107; `reports/WEB-PARITY-tech-lead.md` | `reports/WEB-PARITY-qa.md` (on main; f5288ec ACCEPT) | `reports/WEB-PARITY-eval.md` (on main; 393da2d, 21/21 parity games identical) | 2026-12-16 WEB-PARITY row | Saad quotes in PR #107 body; **Saad-approved test edits** (`test_tut1_tutorial.py`, `test_ai3_difficulty.py`) |

Course repo post-gold: PRs #9-#26; code syncs are #10 (controls panel), #21 (end screen), #23 TUT-1, #24 BL3-SPK, #25 AI3, #26 WEB-PARITY (merge `291978a` 2026-12-16 21:39 -0500). #12-#20, #22 are docs.

Findings: (a) QA/Eval reports for TUT-1, BL3, SPK-DEATH and AI3 exist only on `origin/gate/*` branches; they are not on dev main and so **not in the official repo**; only WEB-PARITY's are on main. (b) #87 and #99 have no QA or Eval report and no REVIEW_LOG row; evidence is CI plus Saad's approval plus P03 playtest for the panel. (c) SPK-DEATH has no REVIEW_LOG row and no Gate 2. (d) `STATUS.md` top block is 2026-12-15 and says PR #103 is open: stale. None of the post-Gold work is tagged or released.

## 4. Hosted site

- **Last Pages deploy:** workflow "Web page (GitHub Pages)", run `49958823059`, **commit `851241a`** (PR #107 merge), success, 2026-12-17T02:23Z. Earlier: `49926719432` (24a0452, #106), `49683667513` (f5b339b, #105). Pages rebuilds on every push to main (`.github/workflows/pages.yml`); `curl https://saadsatter.github.io/shadow_masque/` returns 200, `manifest.json` build `0378fa32` (the gold-end-screen build was `37566ffd`). I did not rebuild locally to confirm `0378fa32` equals a clean build of `851241a`.
- **Offers (PR #107 body, `web/main.js:16`, live page text contains Tutorial, Controls):** Tutorial, Controls panel, Human vs Human, AI picker (Aggressive = TR-4 Pressure, Average = TR-4 Tactics, Easy = TR-3), Baseline picker (Default, Hunter, Skirmisher, Disarmer), all in-browser via Pyodide; SHA-256-pinned weights fetched lazily. The online server offers the same room modes (`server/modes.py`: `tutorial`, `ai`, `baseline`, `human`, plus `BASELINE_CHOICES` and `AI_CHOICES`).
- **Current default rival:** **TR-3** (decision #306). `sm_playtest.py:31` `DEFAULT = "tr3"`; `SM_RIVAL` overrides (`tr2`, `tr4`, `tr4-tactics`, `tr4-pressure`; `sm_playtest.py:4,48,CHOICES`); `tools/web/build.py:185` `rival or SM_RIVAL or "tr3"` and `--rival ... default="tr3"` (line 263); `server/__main__.py` `--rival` default `none`, and `sm_playtest.install()` runs at server and `play.py` start. Plain `ai` mode = TR-3. TR-4 rivals are reached only through the AI picker. Default baseline = `default` (spike-guard-wary, SPK-DEATH).
- **Doc drift for the website:** `README.md:99` still says the deployed build is gold-end-screen build `37566ffd`; `docs/final/GAME_MODES.md` still describes TR-2 as the AI Model and the baseline update as "unmerged"; GDD, CONFIGURATION, TRACKER, README and RELEASE_ALIGNMENT contain **zero** mentions of tutorial, Hunter/Skirmisher, TR-4 (`git grep -ci`), except `ONLINE_PLAY.md` (tutorial 6) and `EVIDENCE_INDEX.md` (TR-4 twice). "Website reflects them" is true of the deployed code, not of the documentation.

## 5. CI and fallback evidence

- **Dev main `851241a`:** "Deterministic checks (dev)" run `49958823017`: pytest 3.11 and 3.12 success; counts in section below. Pages run `49958823059` success. Prior main runs `49926719310` (24a0452), `49683667532` (f5b339b), `49681156643` (6b3f840) success. Branch protection requiring `pytest (3.11)`, `pytest (3.12)` and `smoke` since 2026-12-14 (README line 96).
- **Official main `291978a`:** workflow "Final" run `49961055622` success; job "Agent team and your tests": `579 passed, 21 skipped, 1 xfailed` (the fast subset; the official README says the full suite runs only in dev CI). PR runs `49959694461` (WEB-PARITY), `49927450990` (AI3) success. Official `main` has no required-checks rule (README line 98).
- **Full-suite counts recorded:** WEB-PARITY 4933 passed, 72 skipped, 49 xfailed (REVIEW_LOG); dev run `49958823017` (main `851241a`) log: `4942 passed, 72 skipped, 49 xfailed` on both Python 3.12 (951 s) and 3.11 (992 s), read from `gh run view --log`. **I did not run the suite.**
- **Fallback:** the documented demonstration is a labelled `WAIT` with `"source": "fallback"` when the model is slow, errors or answers illegally, taxonomy row 3 in `README.md:58-77` and `docs/final/CONFIGURATION.md:54`. Tests named there: `tests/test_versus_runner.py::test_slow_decision_on_injected_clock_is_a_labelled_timeout_fallback`, `tests/test_t22_server.py::...slow_ai_seat_is_a_logged_fallback`, `tests/test_t22_modes.py::test_a_policy_error_is_a_labelled_fallback_too`, `tests/test_qa_T22_probes.py::...`. Post-Gold: `tests/test_ai3_difficulty.py:188 test_a_failing_controller_is_a_labelled_fallback_not_a_replacement` (asserts every `fallback_log` entry has `source == "fallback"`). Forced-failure evidence: `docs/final/orchestration/evidence/G4-RC/forced_failure/` and `reports/G4-RC-tech-lead.md` section 4. Wrong or missing weights are a refusal, not a fallback (taxonomy row 4; `test_ai3_difficulty.py:155`). Note: the model is a local PPO policy, not an external LLM; "model unavailable" = weights error or inference failure. These tests run in the CI above; I did not re-execute them.

## 6. Archived runnable release and replay instructions

- **Exists:** `gold-end-screen` dev release (assets: `game.zip`, web zip, `manifest.json`, `SHA256SUMS`, source tar.gz) plus the two earlier releases; README "Launch and replay" (`README.md:32-47`, seeded duel replay prints `replay identical: True`, trace replay with `play.py --replay`); `RELEASE_ALIGNMENT.md` hashes; deployed page; `uv run --extra play python play.py`, `uv run --extra online python -m server`.
- **Could a fresh person run it?** The gold-end-screen archive plus README is runnable by someone with `uv`; the dev repo is public. **The official repo is private** (`gh api` private=true), so reviewers need access, and the release assets live only in the dev repo. Gaps:
  1. **No archive of the post-Gold build.** Nothing after `gold-end-screen` is tagged or released: the current main (tutorial, baselines, TR-4 rivals) has no source archive, `SHA256SUMS` or identity record. The deployed site is the only artifact.
  2. Official repo has no Release objects or assets; README "Run it" in official points to `game/`.
  3. README/GAME_MODES/GDD describe the gold-end-screen state, not current (see section 4).
  4. TR-4 training scripts missing from the repo (PR #106 note), so TR-4 weights are reproducible only as pinned files, not retrainable.
  5. Whether the archive checklist demanded by issue #1 is satisfied is unknowable (text not found).

## 7. Dev vs official sync

- `diff -rq` of `git archive origin/main` (dev, 2098 files) against `course-ro/game/` at `291978a` (2098 files): **no differences, no drift** (`.../g5/syncdiff.txt` is empty). `game/` is byte-identical to dev main `851241a`.
- Outside `game/`, the official repo differs by design (course template `team/`, `tests/` for the team tool, `agent-team/`, root README, root `AGENTS.md`/`CLAUDE.md`). The **root README was last changed 2026-12-14** (`83883b1`) and now contains false statements: "Official `main` holds the same runtime code, assets, weights ... as `gold-end-screen`" (34 runtime-path files differ in `web/`, `server/`, `sm_playtest.py` etc.; `pop/` and `agents/` are unchanged between the tag and main), and "The deployed build ... is the web build of `gold-end-screen` (build `37566ffd`)". Neither tutorial, TR-4, nor new baselines appear in the root README. `agent-team/` was not touched since the G4 sync (`d6772d0`); I did not audit whether post-Gold agent work (ML Agent, Bug Fix, QA, Eval handoffs for TUT-1/BL3/AI3/SPK/WEB-PARITY) is reflected in the coverage map.

## 8. Tracker

- **`tracker/` does not exist** in either repo (`git ls-tree -r origin/main | grep tracker` and the course clone: only `docs/final/TRACKER.md`, in dev and under `game/docs/final/` in official). The requirement text "exported into `tracker/`" is Saad's; the course README points to `game/docs/final/TRACKER.md` as "the tracker".
- `TRACKER.md` last meaningful update is the 2026-12-14 block (tasks through P04, Controls panel, End-of-duel popup); **no rows for TUT-1, BL3, SPK-DEATH, AI3/TR-4, WEB-PARITY, Cold Start Notes**; weekly PPP covers Nov 23 to Dec 14 only.
- **Exportable data that exists:** `REVIEW_LOG.md` (485 lines; Gate rows with commits), `STATUS.md` (stale), `DECISIONS-*` and `DECISION-*` files, `tasks/` (task briefs) and `reports/` on main, gate branches `origin/gate/*` (QA/Eval reports), 84 dev PRs (`gh pr list`), 25 official PRs, 23 dev issues (open: PT-1 to PT-7, PT-9, M1-M4, T13, T15, T21, T33, T43..., many playtest defects still shown OPEN; closed: A2, ARCH-2). `gh project list` failed (token lacks `read:project`), so whether a GitHub Project board or Notion tracker exists is **unknown**. The Weekly PPP is Saad's own text in TRACKER.md. A "tracker task export linked to tests/decisions" does not exist as a file.

## 9. Does G5 need an extra release tag / archive / approval? (recommendation only)

Evidence says the following, and Saad decides:
1. **No instructor approval of Gold or of any post-Gold change is recorded** (issue #1 empty). A requirement to link approval for corrective releases cannot be met from existing records; Saad's statement is not a repository record, and the brief says not to fabricate. Options for Saad: post the Gold request and the post-Gold change list to issue #1 himself, or state in the AAR that approval was Saad's, with the evidence above.
2. Post-Gold work is mostly **features**, not corrective releases (only SPK-DEATH is a bug fix). If it is to be a documented, runnable, archived deliverable, a **new, separately named tag and release on a single commit** (not touching `gold`, `gold-controls-panel`, `gold-end-screen`) would be needed, with `game.zip`/web zip/`SHA256SUMS`/source archive, in the dev repo and an official tag; otherwise the "archived release" is the earlier `gold-end-screen`, which does not match the website or the post-Gold story. Deployed Pages already differs from every tag.
3. Docs would need a G5 "Changes since the last gate" block and README/RELEASE_ALIGNMENT/TRACKER/GAME_MODES corrections (listed above), the missing QA/Eval reports for TUT-1/BL3/SPK-DEATH/AI3 copied from `gate/*` branches (or linked by commit), and missing REVIEW_LOG rows for #87, #99, SPK-DEATH.
4. The G5 archive checklist for issue #1 must be obtained from course staff/syllabus; it is not in the repos.

## Requirements coverage matrix

| Requirement | Status | Evidence | Remaining action |
| --- | --- | --- | --- |
| End-to-end playable game | met | Pages run 49958823059 (851241a) success, site 200; modes list section 4 | none, apart from docs drift |
| Deployed in-game agents | met | TR-3 default (`sm_playtest.py:31`), TR-4 picker, 3 baselines; PR #106/#107 | none |
| Archived release runnable from replay instructions | partial | `gold-end-screen` release assets + README 32-47; no archive of current build; official repo has tags only and is private | decide on a final tag/release for the delivered build; add replay/launch notes for current features |
| `gold` tag preserved | met | `579cd8f` -> `eb997e6`; official `02f224a` -> `f5c2cc0`; match REVIEW_LOG records; release assets present | none (cannot prove no move; ids unchanged) |
| Gold approved by instructor | missing | issue #1 has 0 comments; tag messages say pending | Saad to supply real approval or state the assumption |
| Corrective release under own tag with patch, tests and approval in issue #1 | missing | only SPK-DEATH is corrective (PR #105, reports, tests) and is untagged; no approval in issue #1 | decide tag; link approval honestly |
| Later tags `gold-controls-panel`, `gold-end-screen` approved | partial | Saad-approved in tag messages/PR text; no instructor approval; no QA/Eval reports for #87/#99 | record as Saad-approved features, not corrective |
| CI evidence | met | dev run 49958823017, official run 49961055622 (579 passed fast subset); dev branch protection; full-suite counts in REVIEW_LOG | none; official CI is a subset (documented) |
| Deterministic fallback when model unavailable | met | README 58-77 taxonomy and tests; `test_ai3_difficulty.py:188`; `evidence/G4-RC/forced_failure/` | none; I did not re-run tests |
| AAR, six parts of Reader 5.7 | missing | no file with AAR/after-action/retrospective in its name in either tracked tree | Saad writes (reflections are his); agents compile evidence only |
| Final Playtest Log | partial | `docs/final/playtest/LOG.md` P01-P04 + `COLD_START_NOTES.md` (Cold G4 Playtest, 2026-12-14); Saad states three classmate builds and showcase feedback | `LOG.md` has no entry mentioning classmates, showcase or assigned builds (grep: none); the three classmate-build sessions and showcase feedback are not recorded in the repo; add post-Gold verification and recommendations |
| Production tracker exported into `tracker/` | missing | no `tracker/` dir; `TRACKER.md` ends at 2026-12-14; GitHub Projects unreadable (token scope) | export REVIEW_LOG/TRACKER/PR/issue data into `tracker/` after Saad approves |
| Final submission link to release in official repo, AAR/log included or linked | missing | official has no Release objects; no AAR; README stale | create/link after approval |
| Dev/official sync | met | `diff -rq` dev main vs `game/`: zero differences (2098 files each) | keep in sync after any doc edit; update root README claims |
| Docs reflect current build | partial | README:99 and GAME_MODES stale; GDD/CONFIGURATION/TRACKER lack tutorial, baselines, TR-4 | docs-only update with G5 "Changes since the last gate" |
| QA verification of post-Gold work | partial | QA/Eval reports for TUT-1, BL3, SPK-DEATH (QA only), AI3 on `gate/*` branches; WEB-PARITY on main; none for #87, #99; SPK-DEATH merged without Eval/Gate 2 | copy or link reports; state the gaps honestly |
| Approval of post-Gold changes | partial | Saad quotes in PR bodies and REVIEW_LOG; no issue #1 record | as above |
| Course G5 extras (Braintrust schedule, archive checklist, retrospective, appendix, Dec 23 walkthrough, finals show) | missing / unknown | checklist section 6; issue #1 body; syllabus not accessible | obtain syllabus text; confirm which deadlines apply to this submission |
