---
handoff_id: HO-G4-PUB-tech-lead
task_id: G4-PUB
date: 2026-12-13 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/G4-PUB.md@c0acd43; docs/final/orchestration/reports/G4-FINAL-FIX-tech-lead.md@957b07d; docs/final/orchestration/reports/G4-FINAL-FIX-qa.md@595c9ab
source_branch: docs/G4-PUB
source_commit: 6834ffb3fe0babf5f92bd789b4db30b063465175
reviewed_commit: n/a
verdict: n/a
scope: Two documentation-only PRs (development and official), allowlist, discussion post by the eight categories, three-part identity section. No runtime, asset, weight, result, workflow or release change; no tag moved; nothing merged.
next_action: QA checks both PRs against the allowlist and the identity outputs; Saad decides whether to merge (decision #341).
student_decision_required: yes
---

# G4-PUB: tech-lead report

Status: done. Both PRs are open and unmerged.

## Work completed

Branch `docs/G4-PUB` was made from 957b07d (`docs/G4-FINAL-FIX`) and merged with dev `main` c0acd43 (the brief names c22dd4b; `main` has since advanced to c0acd43, which adds only the G4-PUB and G4-SAAD-DRAFTS2 briefs and decision records). The allowlist was committed first (7ea18ed). The discussion post, Gold request draft, `RELEASE_ALIGNMENT.md` and `README.md` were then changed as the brief says. The official branch `docs/g4-final` was built in the scratch clone `official-fix` (base f5c2cc0, f889495 root README and `agent-team` fixes) and received the 36 documentation files that differ from `gold`. The official push used the explicit URL for this one branch only; the clone's own push URL setting was not changed.

## Pull requests

| Repository | PR | Head SHA | Base |
| --- | --- | --- | --- |
| Development | https://github.com/SaadSatter/shadow_masque/pull/85 | `docs/G4-PUB` (content head 6834ffb3fe0babf5f92bd789b4db30b063465175; the report commit that adds this file is the PR head, shown on the PR) | `main` |
| Official | https://github.com/columbia-university-ai-games/final-saadsatter/pull/8 | a6431ad (full sha on the PR) | `main` f5c2cc064372c4e64ae502b97bb06498396e8bf8 |

Neither PR is merged; "merge needs Saad" is in both descriptions. Tags `gold` (dev eb997e6, official f5c2cc0) were not touched. No comments were posted beyond the PR descriptions.

## Allowlist verification

Allowlist: `docs/final/G4_DOC_ALLOWLIST.md`. Check script: scratch, not committed (`/private/tmp/claude-501/s/308183572737/scratchpad/allow.py`). It applies the patterns literally: dev `docs/final/**/*.md`, `README.md`, `agent-config.json`, and the one named record `docs/final/orchestration/evidence-artifacts.tsv`; official adds root `README.md`, `agent-team/**`, `game/` + a dev-allowed path.

**Judgement call to review:** `evidence-artifacts.tsv` is not Markdown, so `docs/final/**/*.md` alone does not match it. It changed on `main` before this task (orchestrator commit 2683978, "gold tag and dev release published") and is an evidence index with no runtime reader. I listed it by name in the allowlist rather than leave an unmatched path. Remove that line from the allowlist if Saad prefers a stricter list; the file would then be a violation to explain.

Forbidden paths (`pop/ agents/ render/ server/ web/ tools/ tests/ evaluation/ assets/ rival_weights/ .github/` and the lock files): no changed path in either PR is under any of them.

### Development, `git diff --name-status gold HEAD` (36 files, 0 violations)

```
PASS M README.md
PASS M agent-config.json
PASS M docs/final/CONFIGURATION.md
PASS M docs/final/EVIDENCE_INDEX.md
PASS M docs/final/G4_DISCUSSION_POST.md
PASS A docs/final/G4_DOC_ALLOWLIST.md
PASS A docs/final/G4_GOLD_REQUEST_DRAFT.md
PASS M docs/final/G4_RECORDING_SCRIPT.md
PASS M docs/final/GAME_MODES.md
PASS M docs/final/GDD.md
PASS M docs/final/PROJECT_PLAN.md
PASS M docs/final/README.md
PASS M docs/final/RELEASE_ALIGNMENT.md
PASS M docs/final/REQUIREMENTS_CHECKLIST.md
PASS M docs/final/SCOPE_LOCK.md
PASS M docs/final/TRACKER.md
PASS M docs/final/WEB_BUILD.md
PASS A docs/final/orchestration/DECISION-340-G4-PUBLICATION-2026-12-13.md
PASS M docs/final/orchestration/DECISIONS-2026-11-28.md
PASS M docs/final/orchestration/REVIEW_LOG.md
PASS M docs/final/orchestration/STATUS.md
PASS M docs/final/orchestration/drafts/G4-SAAD-REVIEW-PACKET.md
PASS M docs/final/orchestration/evidence-artifacts.tsv
PASS A docs/final/orchestration/reports/G4-FINAL-DRAFTS-tech-lead.md
PASS A docs/final/orchestration/reports/G4-FINAL-FIX-tech-lead.md
PASS A docs/final/orchestration/tasks/G4-FINAL-AUDIT.md
PASS A docs/final/orchestration/tasks/G4-FINAL-DRAFTS.md
PASS A docs/final/orchestration/tasks/G4-FINAL-FIX-qa.md
PASS A docs/final/orchestration/tasks/G4-FINAL-FIX.md
PASS A docs/final/orchestration/tasks/G4-GOLD-qa.md
PASS A docs/final/orchestration/tasks/G4-OFFICIAL-DRY-r2.md
PASS A docs/final/orchestration/tasks/G4-OFFICIAL-ID-qa.md
PASS A docs/final/orchestration/tasks/G4-PUB.md
PASS A docs/final/orchestration/tasks/G4-SAAD-DRAFTS2.md
PASS M docs/final/playtest/LOG.md
PASS M docs/final/playtest/VERIFICATION_PROTOCOL_G4.md
files 36 violations 0
```

### Development PR diff, `git diff --name-status origin/main HEAD` (22 files, 0 violations)

```
PASS M README.md
PASS M agent-config.json
PASS M docs/final/CONFIGURATION.md
PASS M docs/final/EVIDENCE_INDEX.md
PASS M docs/final/G4_DISCUSSION_POST.md
PASS A docs/final/G4_DOC_ALLOWLIST.md
PASS A docs/final/G4_GOLD_REQUEST_DRAFT.md
PASS M docs/final/G4_RECORDING_SCRIPT.md
PASS M docs/final/GAME_MODES.md
PASS M docs/final/GDD.md
PASS M docs/final/PROJECT_PLAN.md
PASS M docs/final/README.md
PASS M docs/final/RELEASE_ALIGNMENT.md
PASS M docs/final/REQUIREMENTS_CHECKLIST.md
PASS M docs/final/SCOPE_LOCK.md
PASS M docs/final/TRACKER.md
PASS M docs/final/WEB_BUILD.md
PASS M docs/final/orchestration/drafts/G4-SAAD-REVIEW-PACKET.md
PASS A docs/final/orchestration/reports/G4-FINAL-DRAFTS-tech-lead.md
PASS A docs/final/orchestration/reports/G4-FINAL-FIX-tech-lead.md
PASS M docs/final/playtest/LOG.md
PASS M docs/final/playtest/VERIFICATION_PROTOCOL_G4.md
files 22 violations 0
```

### Official PR, `git diff --name-status f5c2cc0 HEAD` (39 files, 0 violations)

```
PASS M README.md
PASS M agent-team/external-agents.md
PASS M agent-team/handoffs/2026-11-24-qa-eval-to-tech-T18.md
PASS M game/README.md
PASS M game/agent-config.json
PASS M game/docs/final/CONFIGURATION.md
PASS M game/docs/final/EVIDENCE_INDEX.md
PASS M game/docs/final/G4_DISCUSSION_POST.md
PASS A game/docs/final/G4_DOC_ALLOWLIST.md
PASS A game/docs/final/G4_GOLD_REQUEST_DRAFT.md
PASS M game/docs/final/G4_RECORDING_SCRIPT.md
PASS M game/docs/final/GAME_MODES.md
PASS M game/docs/final/GDD.md
PASS M game/docs/final/PROJECT_PLAN.md
PASS M game/docs/final/README.md
PASS M game/docs/final/RELEASE_ALIGNMENT.md
PASS M game/docs/final/REQUIREMENTS_CHECKLIST.md
PASS M game/docs/final/SCOPE_LOCK.md
PASS M game/docs/final/TRACKER.md
PASS M game/docs/final/WEB_BUILD.md
PASS A game/docs/final/orchestration/DECISION-340-G4-PUBLICATION-2026-12-13.md
PASS M game/docs/final/orchestration/DECISIONS-2026-11-28.md
PASS M game/docs/final/orchestration/REVIEW_LOG.md
PASS M game/docs/final/orchestration/STATUS.md
PASS M game/docs/final/orchestration/drafts/G4-SAAD-REVIEW-PACKET.md
PASS M game/docs/final/orchestration/evidence-artifacts.tsv
PASS A game/docs/final/orchestration/reports/G4-FINAL-DRAFTS-tech-lead.md
PASS A game/docs/final/orchestration/reports/G4-FINAL-FIX-tech-lead.md
PASS A game/docs/final/orchestration/tasks/G4-FINAL-AUDIT.md
PASS A game/docs/final/orchestration/tasks/G4-FINAL-DRAFTS.md
PASS A game/docs/final/orchestration/tasks/G4-FINAL-FIX-qa.md
PASS A game/docs/final/orchestration/tasks/G4-FINAL-FIX.md
PASS A game/docs/final/orchestration/tasks/G4-GOLD-qa.md
PASS A game/docs/final/orchestration/tasks/G4-OFFICIAL-DRY-r2.md
PASS A game/docs/final/orchestration/tasks/G4-OFFICIAL-ID-qa.md
PASS A game/docs/final/orchestration/tasks/G4-PUB.md
PASS A game/docs/final/orchestration/tasks/G4-SAAD-DRAFTS2.md
PASS M game/docs/final/playtest/LOG.md
PASS M game/docs/final/playtest/VERIFICATION_PROTOCOL_G4.md
files 39 violations 0
```

`git diff --name-only f5c2cc0 HEAD -- game` lists 36 paths, all documentation. `diff -rq` of `game/` against the extracted development `gold` tree reports exactly the same 36 files, and `diff -rq` of official `gold` `game/` against development `gold` is empty (the identity of the frozen build). The G4-PUB report itself is not copied into official `game/` (it would name the official head, a circular reference); it is the only dev-allowlisted file that differs between dev PR head and official `game/`.

`agent-config.json`: loaded as JSON and compared with `gold`; only `status_note`, `model_choice`, `named_failure_modes`, `native_artifact`, `fallback`, `limitations`, `agent_team` and `playing_agent_interface` differ (descriptive text, two added `agent_team` entries); `limits` and `test_command` are equal.

## Diff summaries

- Dev PR vs `main`: 22 files, +819/-125 (documentation corrections of G4-FINAL-FIX, the allowlist, discussion post by eight categories, Gold request clarification, identity section, README wording).
- Dev vs `gold`: 36 files, +1231/-125, all Markdown under `docs/final/`, `README.md`, `agent-config.json`, and the one record tsv.
- Official PR vs f5c2cc0: 39 files, +1260/-130: root `README.md` (G4 index in the eight categories, relationship paragraph), two `agent-team/` status fixes, 36 documentation files in `game/`.

## Validate and render (official PR head a6431ad, scratch clone)

```
python -m team validate
agents=3 origin_notes=1        (exit 0)
python -m team render          (exit 0)
.agents/skills/team-qa/SKILL.md
.agents/skills/team-tech/SKILL.md
.claude/agents/team-qa.md
.claude/agents/team-tech.md
agent-team/board.html
agent-team/coverage-map.md
agent-team/team.json
git status after render: no change outside the committed files
```

## Identity outputs

**(a) Frozen Gold build** (dev `gold` checked out clean, the "Build-identity check" block unchanged, `EXPECT_COMMIT` = eb997e6, run with `uv run --frozen`):

```
build 140aa513 game.zip c5e1631847139efb1be53c1410120dede76adc9368cc2a993ae29fd78538ba67 weights 7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab
hosted build 140aa513
local weights 7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab
ALIGNED
```

Official copy: `diff -rq --exclude=.git --exclude=.venv --exclude=__pycache__ <dev gold tree> <official gold, game/>` prints nothing.

**(b) Runtime and artifact equivalence.** `tools/web/build.py` run at dev `gold`, at the dev branch head (6834ffb), and in `game/` of the official PR head:

```
diff -rq build-gold build-head   (empty; 77 files)
diff -rq build-gold build-off    (empty)
8b66ca0867be8b6300bd0637654b4a0c9948e235526680ae127a202405265fe7  manifest.json   (build 140aa513, all three)
c5e1631847139efb1be53c1410120dede76adc9368cc2a993ae29fd78538ba67  game.zip        (all three)
```

The path check for (b) is the dev `gold..HEAD` list above (0 violations).

**(c) Documentation differences.** `git diff --name-status gold HEAD` above (14 added, 22 modified); the summary text is in `RELEASE_ALIGNMENT.md`, section "Identity of the frozen Gold build, of later documentation-only commits, and of the documentation differences". Nowhere does any file claim that `game/` or the tree is byte-identical to `gold` after this change; `G4_GOLD_REQUEST_DRAFT.md` now says "at the official tag `gold`" for the byte-identical statement.

## Acceptance criteria to evidence

| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Allowlist written first and every changed path verified | Yes | 7ea18ed is the first commit on the branch; three listings above |
| 2 | Discussion post in the eight categories, exact titles and order; announcement note removed; official `main` and frozen `gold` links with one paragraph; category 6 and 7 statements | Yes | `G4_DISCUSSION_POST.md`; the eight headings are the decision #340 wording shortened to the title only where the post line begins with the bold title, in order |
| 3 | Gold request: #340 quoted, 6.6 unchanged | Yes | section "Hold conditions 3 and 4: decision #340"; `git diff` shows no change inside the quoted holds list |
| 4 | Identity section (a), (b), (c) in `RELEASE_ALIGNMENT.md` | Yes | the new last section |
| 5 | README wording | Yes | dev `README.md` and official root `README.md` |
| 6 | Dev PR opened with allowlist result and "merge needs Saad" | Yes | PR 85 |
| 7 | Official PR: `game/` only allowlisted doc files, root README, validate and render, identity | Yes | PR 8; sections above |

## Findings

- [minor] The discussion post and the official README link documentation on official `main`; those links return 404 or the old text until Saad merges PR 8. The post's checklist item 5 says so.
- [minor] The brief says `main` is c22dd4b; it is c0acd43. The merge added only orchestration briefs and records.
- [minor] `evidence-artifacts.tsv` allowlist entry (see above).
- [minor] Other dated records still say "official `game/` is byte-identical to the Gold candidate" (G4-FINAL-DRAFTS and G4-FINAL-FIX reports, STATUS history). They describe the tag at the time; I did not edit completed reports. The three active documents that would mislead after merge (Gold request, discussion post, README) are corrected.
- [note] The gold-tree builds created a `.venv` and build output only in scratch worktrees under the scratchpad (removed after). An accidental `tar -x -C /tmp` of the branch tree was cleaned by deleting only top-level entries that matched the repository byte for byte.

## Not run

The full suite (brief: CI on the PRs is the evidence). No paid calls, no training, no tag operation, no merge.

## Requested next action

Commit to review: the head of PR 85 (`docs/G4-PUB`) and a6431ad (PR 8, `docs/g4-final`)
What changed: documentation text and two PRs; no behaviour.
How to check it: run `python3 allow.py` logic (or the three `git diff --name-only` commands above); build at `gold` and at each head and `diff -rq`; run `python -m team validate` and `render` on the official branch.
What I am unsure about: whether to keep the named tsv in the allowlist; whether the category titles in the post should carry the full decision #340 wording (they do, in the post's bold titles).
Touches the knowledge boundary or AI seat: no (Gate 2 does not apply)

## Addendum 1 (amendment 1 of the brief at 597d2f7, after QA 9852b72 and audit b7b5cee)

Applied on both branches, identical documentation in dev and official `game/` (the official copy now also holds this report, so `diff` of the dev tree and `game/` lists no allowlisted doc as different).

| Item | Change |
| --- | --- |
| QA F1 | `G4_GOLD_REQUEST_DRAFT.md` quotes packet 6.6 verbatim (intro, holds 1 to 9, time paragraph and the "Removed from r1" line). Checked by script against `git show gold:...G4-SAAD-REVIEW-PACKET.md \| sed -n '/^### 6.6/,/^### 7/p'` (first 22 lines): equal. The "byte-unchanged" and "as written" labels are gone; the text states it is verbatim and gives the command. The #340 quote section stays |
| QA F2 | Post category 1 is "**Recording.**"; the "3 to 5 minutes" note is on a separate line. Official root README row 1 matches |
| Auditor contradictions | `REQUIREMENTS_CHECKLIST.md` rows 43 and 44 say "superseded 2026-12-13: see the status banner above" with the current status; `EVIDENCE_INDEX.md` line 8 is marked a G1 snapshot superseded by the dated status paragraph. History rows are otherwise kept |
| CI policy line | One statement (dev `main` has no protection or rulesets; official `main` has one ruleset with only `deletion` and `non_fast_forward`; passing CI before merge is a documented manual policy, not technically enforced) in the README relationship section (dev and official root README) and in `TRACKER.md` |
| Main moved | `origin/main` (orchestration records only, including the tsv line for QA's screenshot) merged into `docs/G4-PUB`; official `game/` refreshed from the new dev head |

Re-run results:

- Allowlist: dev `gold..HEAD` 39 files, 0 violations; dev vs `origin/main` 23 files, 0 violations; official PR vs f5c2cc0 and `game/` check re-run (see PR). No forbidden path.
- Build: `tools/web/build.py` at the new dev head against `gold`: `diff -rq` empty (manifest `8b66ca08...5fe7`, `game.zip` `c5e16318...ba67`, build `140aa513`).
- Official `python -m team validate`: `agents=3 origin_notes=1`, exit 0. `python -m team render`: exit 0, the same 7 files, no change outside the commit.
- Both branches pushed without force. Head SHAs are in the handback message (a report cannot contain its own commit sha).

## Addendum 2 (amendment 2 of the brief at c1af061, decision #343)

Fast-forwarded `docs/G4-PUB` to 3aca445 (orchestrator: fix/G4-ABBREV-c1 merge and the #342 allowlist exception), merged `origin/main` (c1af061), then:

- Official note `agent-team/handoffs/2026-12-13-tech-to-qa-T43.md` (from `drafts/G4-T43` d754d23). Its Student decision field now carries two verbatim texts, extracted by script from their sources, each labelled and stated not to be a 2026-12-02 decision: "Retrospective, written 2026-12-12, signed 2026-12-13 (#325)" (packet 3.2 H1 paragraph) and "Retrospective Student decision, 2026-12-13 (#343)" (Saad's sentence, `DECISIONS-2026-11-28.md` row 343). The contemporaneous Evidence section is unchanged and separate.
- Dev: the note under `drafts/official/`, `drafts/T43-H1-DECISION-DRAFT.md` (status line pointing to #343 added above the unchanged text) and `reports/G4-T43-HANDOFF-tech-lead.md`. Official `game/` copies of these and of every other allowlisted file equal the dev head (`diff -rq` excluding `tests/`, below).
- Allowlist: dev `gold..HEAD` and `origin/main..HEAD`: 0 violations; the only non-documentation path is `tests/test_TR3_WIRE.py` (one line, `--abbrev=7`, #342). It is not copied to official `game/tests/`, which stays identical to `gold`. Official PR: only the documentation paths, root README, and `agent-team/**` (with the regenerated `team.json`, `board.html`, `coverage-map.md` where the tool changes them).
- Official `python -m team validate` and `render`: recorded in the PR commit message and the handback.
