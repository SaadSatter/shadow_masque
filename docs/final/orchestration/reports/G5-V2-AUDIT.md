---
handoff_id: HO-G5-V2-AUDIT-requirements-auditor
task_id: G5-V2-AUDIT
date: 2026-12-18 ET (read-only GitHub reads)
from: requirements-auditor
to: orchestrator
configured_model: claude-sonnet-5-5
consumed: docs/final/orchestration/tasks/G5-V2-AUDIT.md@9e1dc38f
source_branch: audit/G5-V2-AUDIT
reviewed_commit: task/G5-V2 aa105692 (dev); official PR #28 head 05abe2a3 (unmerged)
verdict: n/a
scope: independent rubric reassessment of the g5-final-v2 candidate
student_decision_required: yes
---

# G5-V2-AUDIT: requirements-auditor report

Read-only. I ran no tests, no paid calls, no training, and wrote nothing to GitHub. I assessed from files at `aa105692` and read-only `gh` queries. Build, suite and browser results are taken from the Tech Lead and QA reports (QA `6889d66b` independently rebuilt the archives and matched both hashes); I did not re-execute them.

## 1. Scores

"Now" = what exists today (g5-final published; PR #28 open, its CI in progress; no v2 tag, release or issue comment). "If planned" = PR #28 merged with green CI, `g5-final-v2` tagged and published with both archives, Saad posts `ISSUE1-FINAL.md`.

| # | Criterion | Now | If planned complete | Gap class |
| --- | --- | ---: | ---: | --- |
| 1 | Working game | 7.5 | 10 (9.5 effective, see 2.1) | minor now; one non-closable external item |
| 2 | Integrated agents | 7.5 | 10 | minor (CI row) |
| 3 | AAR: events and causes | 10 | 10 | none substantive |
| 4 | Agent team and retained decisions | 7.5 | 7.5 to 10 | minor, optional |
| 5 | Final Playtest Log | 10 | 10 | none |
| | **Total /50** | **42.5** | **47.5 to 50** | |

No substantive gap remains. The #108 mismatch that cost 2.5 on criterion 1 in G5-FINAL-AUDIT is closed by the v2 design on paper; it is realised only when v2 is published.

## 2. Criterion detail

### 2.1 Working game (now 7.5, planned 10)
Checked:
- Gold tags unchanged in both repos: dev `gold` 579cd8f, `gold-controls-panel` a6dce1a, `gold-end-screen` 516155e; official `gold` 02f224a, `gold-controls-panel` 3ade30c, `gold-end-screen` abaf114 (`gh api .../git/matching-refs/tags`). Same object ids as G5-FINAL-AUDIT.
- `g5-final` unchanged: tag object `4597725` on official `62dd7ea`; one Release with the two archives (`ae08401c...64e4`, `475e76bf...e64b` digests). No `g5-final-v2` tag or release exists yet.
- #109 and #110 are both still OPEN PRs, not merged; QA's diff shows `851241a..f1f1adab` runtime change is only #108 (pages.yml, web-smoke.yml, tools/web/build.py, web/{index.html,main.js,online.js}, tests/test_web_parity.py). `pop/ agents/ render/ server/` untouched. #108 is the only runtime change, as Saad required. Deferred status is stated in release notes section 1 ("in neither release").
- Online-play statement is accurate. README at `aa105692` (and official PR #28 `game/README.md`) has "Online play: run your own server", with the `cloudflared` install, `python -m server`, `--lan`, and a pointer to `ONLINE_PLAY.md` (which has those facts, lines 19 to 39). The notes say the zip is built with no online origin, so Human vs Human reads "No online server is configured" (QA loaded it and saw this). No tunnel was started and no temporary address is quoted. The live page's `fc7b14e1` vs archive `d97d98f3` difference is disclosed as the Pages variable only.
- Independently runnable: `G5_REPLAY_AND_INSTALL.md` has an update box naming the v2 archive names, hashes and `--commit f1f1adab`; local modes work from the zip with no server. QA: 5 fallback tests pass from the unpacked archive; web/room tests 126 passed; the one failure (`test_dist_is_gitignored`) is a no-`.git` artefact and passes in a worktree.
- Corrective-release approval path: `ISSUE1-FINAL.md` section 2 states honestly that no instructor approval is recorded; section 9 requests approval of `g5-final-v2` with Saad's approved text, the SPK-DEATH patch evidence is in section 6. Course issue #1 is open with 0 comments now.

Deductions now: v2 not tagged or published (the archive and the hosted page still differ for anyone reading g5-final); issue #1 empty; PR #28 CI in progress. Planned: the 2.5 returns once v2 is published. I hold the planned score at "10 (9.5 effective)" because instructor approval of the corrective patch cannot be produced by an agent or by Saad's comment alone; the comment requests it and records the assumption honestly. That is not a defect in the package.

### 2.2 Integrated agents (now 7.5, planned 10)
In-game agents, weight pins, fallback tests and the README fallback taxonomy are unchanged from the prior audit and are carried into v2 by the notes. New v2 evidence: full suite `5091 passed, 71 skipped, 55 xfailed, 16 xpassed` on the `f1f1adab` tree (Tech Lead; QA did not reproduce the 16-minute run, and said so), five fallback tests from the archive (5 passed, QA reproduced). Official CI: run 50227516044 on `9c83e928` passed; the current head `05abe2a3` (docs only) has run 50228669708 in progress. Deductions: ISSUE1-FINAL section 5 still says "v2 CI runs: TO FILL"; no Evaluation or separate QA existed for #108 before this task (disclosed). To full credit: fill CI row with the final run id after PR #28 is green, and merge.

### 2.3 AAR (now 10)
The stale-link finding from G5-FINAL-AUDIT is fixed: the AAR links the Final Playtest Log at `983b1cc1` (v1.0). The AAR, Final Playtest Log and tracker README exist in official `game/` at `g5-final` (sizes 22,810, 54,876 and 6,726 bytes). v2 did not edit the AAR or log (QA: diff empty). The general "went wrong" paragraphs in Process, Production and Team noted before are minor prose, not a rubric miss. Residual: the AAR does not mention #108 or v2; that is correct, since it is a retrospective of events up to G5 and Saad said not to reopen it.

### 2.4 Agent team and retained decisions (now 7.5, planned 7.5 to 10)
Unchanged by v2. The earlier minor items stand: Orchestrator row cites the whole `REVIEW_LOG.md`; the ML Agent row cites PR #106, not `reports/AI3-ml-agent.md`; no G5-window retained decision (#349, #359, #348/#362, and the new #108 scope revision) in the table. Optional; Saad said not to reopen documentation unnecessarily. If left, planned stays 7.5.

### 2.5 Final Playtest Log (now 10)
v1.0 header now reads "Approved by Saad (v1.0, 2026-12-17...)", so the obsolete "subject to the independent rubric review" language is gone. Content as scored in G5-FINAL-AUDIT. Residual P05 timing issue is moot: v2 archive and hosted build now include #108, so the log's "latest deployed G5 build" wording is not contradicted.

## 3. Non-substantive findings to fix before publishing (docs only)
1. **Stale statements inside `G5_REPLAY_AND_INSTALL.md`** sections 3 and 5 (lines 87 to 108): still say `0378fa32`, "not part of G5 (Saad, option B)". The update box at the top overrides them and says so, but a reader following the lower text gets the `g5-final` commands. Acceptable as disclosed; a one-line pointer at those lines would help.
2. **`STATUS.md` line 15** still says "G5 game build stays `851241a` ... #108 is not part of G5" below the new v2 block (history, but unlabelled).
3. **CI and head ids are stale in places:** `STATUS.md` and ISSUE1 cite PR #28 head `9c83e928` and CI 50227516044; the head is now `05abe2a3` (docs-only, run 50228669708 in progress). QA N1/N2 apply. ISSUE1-FINAL must not claim green CI for the final head until it is.
4. **Release commit and v2 URL are TO FILL** by design (merge commit of PR #28). The release URL in the comment header is fixed in advance as `.../releases/tag/g5-final-v2`; confirm it after publishing.
5. ISSUE1-FINAL archive-checklist header still reads "State 2026-12-17"; section 8 title still says "G5 release identity" (fine).
6. The official `game/docs` differs from the archive's by documentation and tracker files only (QA: no runtime file differs); the archive is built from `f1f1adab`, which predates the final docs sync. Disclosed in release notes section 0.

## 4. Steps still needed for the "if planned" column
Merge PR #28 after its CI is green; tag `g5-final-v2` on the merge commit; attach `shadow-masque-f1f1ada-source.tar.gz` and `shadow-masque-web-d97d98f3.zip` (hashes above, QA-confirmed); fill TO FILL rows (release commit, CI run ids) in `ISSUE1-FINAL.md` and release notes; Saad posts the comment on course issue #1; re-verify tag target, asset digests and links after publication.
