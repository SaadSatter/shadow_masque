---
handoff_id: HO-G4-PUB-qa
task_id: G4-PUB
date: 2026-12-13 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/G4-PUB-qa.md@6a2cf1f; docs/final/orchestration/reports/G4-PUB-tech-lead.md@771e13f (branch docs/G4-PUB)
source_branch: gate/G4-PUB-qa
source_commit: 771e13fe2336d4dc7c9e2d5f2398510b7bce517f
reviewed_commit: dev 771e13fe2336d4dc7c9e2d5f2398510b7bce517f (PR #85 head); official a6431ad4d3183996d334ddadda9cc04b897301b2 (PR #8 head)
verdict: ACCEPT WITH NOTES
scope: Gate 1 of the two G4 documentation PRs (dev #85, official #8) and a clean game.zip smoke. Read-only; report only; no tests added, nothing merged, tagged or commented.
next_action: orchestrator reads the findings (one minor to fix or accept, one cosmetic), waits for PR CI to finish, then puts both PRs to Saad for the merge decision (#340, #341).
student_decision_required: yes
---

# G4-PUB: QA report

Status: done. Verdict **ACCEPT WITH NOTES**. No blocker or major finding. The full suite was not run (brief); CI on both PRs was still running when I looked.

## Work completed

I recomputed all path lists with my own script (`qa/allow.py`, scratch, not committed), checked both frozen tags and the release assets, re-ran the original identity block at `gold`,
built at `gold`, at the dev head and at the official head's `game/`, downloaded `game.zip` into an empty directory and ran an "AI Model (trained)" browser smoke, read the post, the Gold request and both READMEs against decision #340/#341, resolved the links, and ran `python -m team validate` and `render` in a throwaway clone with its push URL disabled.

## Paths

Only this report. Screenshot (outside git): `.claude/worktrees/shadow_masque_evidence_images/G4-PUB-qa/ai-ready.png` (the `../shadow_masque_evidence_images/G4-PUB-qa/` directory relative to this worktree).

## Acceptance criteria to evidence

| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Allowlist, all three diffs, no forbidden path | Yes | below |
| 2 | Frozen tags and release assets unchanged | Yes | below |
| 3a | Original identity block at `gold` prints ALIGNED | Yes | below |
| 3b | Builds: manifest `8b66ca08...5fe7`, build `140aa513`, game.zip `c5e16318...ba67` at all three trees | Yes | below |
| 3c | `RELEASE_ALIGNMENT.md` summary matches `git diff --name-status gold <head>`; no current claim of byte equality | Yes, with one note | below |
| 4 | Clean `game.zip` smoke | Yes | below |
| 5 | Content (eight categories, links, cat. 6, cat. 7, placeholder, request, README, links) | Yes, with one minor and one cosmetic | below |
| 6 | `team validate` and `render` | Yes | below |
| 7 | CI | Not finished | below |

### 1. Allowlist

Own script (regex per allowlist row; official adds root `README.md`, `agent-team/**` minus generated `team.json`/`board.html`/`coverage-map.md`, and `game/` + a dev-allowed path):

| Diff | Files | Violations |
| --- | --- | --- |
| dev head `771e13f` vs merge base with main (what PR #85 shows; `gh pr view 85 --json files` = 23) | 23 | 0 |
| dev head vs `origin/main` 6a2cf1f (includes the two later briefs on main as deletions) | 25 | 0 |
| dev head vs `gold` | 37 (15 A, 22 M) | 0 |
| official head `a6431ad` vs `f5c2cc0` (`gh` PR files = 39) | 39 | 0 |

The 23 and 37 are the Tech Lead's 22 and 36 plus the Tech Lead's own report. The 37 dev files are all `docs/final/**/*.md`, `README.md`, `agent-config.json`, and the one tsv. Paths outside `game/` in the official PR: `README.md`, `agent-team/external-agents.md`, `agent-team/handoffs/2026-11-24-qa-eval-to-tech-T18.md` (status lines only; the Student decision stays empty). No path under `pop/ agents/ render/ server/ web/ tools/ tests/ evaluation/ assets/ rival_weights/ .github/ ci/ uv.lock pyproject.toml` changed (0 paths in both). `diff -rq` of official `game/` against dev `gold` lists exactly the 36 files; official `gold` `game/` against dev `gold` is empty (excluding `__pycache__` that my own build wrote).

`agent-config.json`: keys that differ from `gold` are `status_note, model_choice, named_failure_modes, native_artifact, fallback, limitations, agent_team, playing_agent_interface` (text; two `agent_team` entries added); `limits` and `test_command` are equal. Official `game/agent-config.json` equals dev head's byte for byte.

**`evidence-artifacts.tsv`: yes, keep it in the allowlist, by name.** It is a tab-separated evidence index with no runtime reader, it is the only non-Markdown file that differs, and `docs/final/**/*.md` does not match it, so naming it is the honest option; dropping it would turn a harmless record into a violation to explain. It stays a literal single-file entry, not a `*.tsv` pattern.

### 2. Frozen items

- `git ls-remote`: dev `refs/tags/gold` object `579cd8f`, peeled `eb997e601fb676e5cc77caccb87e4e5129586c1c`; official peeled `f5c2cc064372c4e64ae502b97bb06498396e8bf8` (tag object `02f224a`). Both resolve as required.
- `gh release view gold`: three assets, not a draft; digests `game.zip c5e16318...ba67`, `SHA256SUMS 5e59b26e...c823f`, source `0a50ce3c...0cba`, all stamped 2026-12-13T09:53 (unchanged since publication). Re-download: `shasum -a 256 -c SHA256SUMS` prints OK for both listed files and my hash of `SHA256SUMS` equals the digest above.

### 3. Identity

(a) Clean clone at `eb997e6`, the "Build-identity check" block copied from `gold` `RELEASE_ALIGNMENT.md` with only `<D>` filled, `uv run --frozen`:

```
build 140aa513 game.zip c5e1631847139efb1be53c1410120dede76adc9368cc2a993ae29fd78538ba67 weights 7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab
hosted build 140aa513
local weights 7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab
ALIGNED
```

(b) `tools/web/build.py` at `gold`, dev head, and official head `game/`: `diff -rq` between the three outputs is empty (10 top-level entries); `manifest.json` SHA-256 `8b66ca0867be8b6300bd0637654b4a0c9948e235526680ae127a202405265fe7`, `build` `140aa513`, `game.zip` `c5e1631847139efb1be53c1410120dede76adc9368cc2a993ae29fd78538ba67` in all three; the built `game.zip` is byte-equal to the downloaded release asset.

(c) The summary in `RELEASE_ALIGNMENT.md` ("Identity of the frozen Gold build ...", last section) matches the diff: 22 modified and 15 added, all Markdown under `docs/final/`, root `README.md`, `agent-config.json` strings and two added agent entries, and the tsv; the "version 1.1 with the P02 section" claim holds (`LOG.md` section 11). The section says the tree and `game/` are not byte-identical after the change. Grep of current README and `docs/final/*.md` for byte-identical, byte for byte, equals gold: no current claim of tree or `game/` equality with `gold`. The only hits are TR-2 weights and baseline files (about the weights) and the Gold request's "at the official tag `gold`" (scoped correctly). Older dated records (STATUS history, G4-FINAL-* reports) still say official `game/` was byte-identical; the Tech Lead disclosed this and they describe the tag at the time. Note (not a defect): the "(36 files at the time of the check)" text in section (b) is now 37 with the report; harmless.

### 4. Clean `game.zip` smoke

- Downloaded `game.zip` into an empty directory: SHA-256 `c5e1631847139efb1be53c1410120dede76adc9368cc2a993ae29fd78538ba67`. Copied to `game-copy.zip` and extracted only the copy (41 files, `pop/ agents/ render/ web/ rival_weights/tr3-run-1.json`...). The original was not touched (`cmp` equal to the copy afterwards).
- What it is: `game.zip` is the Python archive Pyodide runs, not a whole page (no `index.html`). Documented local route (`WEB_BUILD.md` "Build and run locally": build, `cd web/dist && python3 -m http.server`): I built the gold page with `tools/web/build.py` into a new directory, replaced its `game.zip` with the verified copy (`cmp` equal to the release asset), and served it with `python3 -m http.server 8765` (needs internet for the pinned Pyodide/Phaser CDN files).
- Playwright script (`qa/smoke_ai.cjs`, scratch): modes listed `["AI Model (trained)","Baseline (scripted)","Human vs Human"]`; clicked "AI Model (trained)" (URL `?play=ai`); `#status` `data-state` = `ready`; frame counter 1 -> 38 in about 3 s with D held; page text shows `build 140aa513`; console errors, page errors and failed requests: 0. The server log shows `GET /game.zip 200`.
- Browser: Playwright's `chrome-headless-shell` 159.0.8154.6 (chromium_headless_shell-1255, launched by `executablePath` because the installed Playwright wanted a newer build; I did not install anything).
- Screenshot, not in git: `shadow_masque_evidence_images/G4-PUB-qa/ai-ready.png`, SHA-256 `2a0b8b842932102941912442f755d26bbab9fc023bb13b4aba631b8f03fb307e`, 1280 x 2700, full page after ready with AI Model (trained) running, build commit `eb997e6` (gold build, identical to the PR-head build). I did not add the `evidence-artifacts.tsv` line (the brief says change nothing except the report); the orchestrator can add it from this note.

### 5. Content

- Eight categories: post items 2 to 8 use the exact decision #340 titles in order. **Item 1 reads "Recording (3 to 5 minutes):" where #340 says "Recording."** (cosmetic, F2).
- Link split: documentation links name official `main`; build and release links name `gold`; a paragraph ("Which link is which") explains it. Present in the post and in both READMEs.
- Category 6: "no live-model or paid evaluation was run, and no live-evaluation record exists". Present. TR-3 failed C1 and C5 stated, no "passed".
- Category 7: "There was no external fix verification and P03 was not held; the fixes were verified only by internal QA reports." No external-verification claim.
- Placeholder: exactly one `<LINK: ...>` in the post (recording, plus its two mentions in prose and the checklist); the Gold request has none; the official README's recording row says "Not recorded or uploaded".
- Gold request quotes #340 section 3 (first two paragraphs) accurately, word for word. The packet's section 6.6 and signed request text in `G4-SAAD-REVIEW-PACKET.md` are unchanged: its only change versus `gold` is the one status line above the DRAFT labels. **But the hold list quoted in the Gold request is abbreviated, see F1.**
- README relationship wording (dev and official): accurate. I confirmed "official `gold` `game/` = dev `gold`", "official `main` differs only in allowlisted documentation", and "deployed build `140aa513`, documentation commits leave manifest and `game.zip` unchanged" (my builds). The statement that the Pages workflow rebuilds from `main` is consistent with the workflow named in `RELEASE_ALIGNMENT.md`.
- Links: official README has 44 relative links; all 44 exist at the PR head; 42 exist on current official `main`, 2 resolve only after PR #8 merges (`game/docs/final/G4_DOC_ALLOWLIST.md`, `game/docs/final/G4_GOLD_REQUEST_DRAFT.md`), which is the stated post-merge state. All 31 official `blob`/`tree` URLs in the post and READMEs resolve via `gh api repos/.../contents/<path>?ref=<cited ref>` (28 at `main`, 3 at `gold`) and also at `docs/g4-final`. The two official CI run URLs are `success`; official issue #1 is open, PR #7 closed. Dev runs 49090498296 (head b162b76, PR) and 49094967543 (eb997e6, push) are `success`; the "4745 passed, 72 skipped, 49 xfailed" figure I did not re-read from the logs. Anonymous `curl` returns 404 for the official repository (private), so graders without access would see 404: unchanged, not introduced by this PR.

### 6. Course tool (throwaway clone, `origin` push URL set to `DISABLED`, official head a6431ad)

```
python -m team validate  -> agents=3 origin_notes=1   (exit 0)
python -m team render    -> .agents/skills/team-qa/SKILL.md, .agents/skills/team-tech/SKILL.md, .claude/agents/team-qa.md, .claude/agents/team-tech.md, agent-team/board.html, agent-team/coverage-map.md, agent-team/team.json   (exit 0)
git status --porcelain after render: empty
```

### 7. CI at the time of checking

| PR | Checks |
| --- | --- |
| dev #85 (`771e13f`) | smoke: pass (40 s); pytest 3.11 and 3.12: pending |
| official #8 (`a6431ad`) | "Agent team and your tests": pending |

Not a pass: re-read both before Saad merges.

## Tests run

No suite run (brief). No test added: nothing in the brief needed one, and the checks above are one-off. Commands: `git diff --name-status`, own `allow.py`, `git ls-remote`, `gh release view`, `shasum -c`, the unchanged identity block, `tools/web/build.py` x3 plus `diff -rq`, `python -m http.server`, Playwright script, `python -m team validate` and `render`, `gh api` per link.

## Findings

Reproduced:

- **F1 [minor]** `docs/final/G4_GOLD_REQUEST_DRAFT.md` "Hold conditions (packet section 6.6, as written ...)" and the new paragraph "The signed section 6.6 text quoted above is **byte-unchanged**": the quoted list is not the packet's 6.6 text. Reproduce: `git show gold:docs/final/orchestration/drafts/G4-SAAD-REVIEW-PACKET.md | sed -n '/^### 6.6/,/^### 7/p'` against the request's list. Differences: the intro drops "do not tag" and "you would name" (to "named above"); hold 1 drops "that is on the approved route" and the parenthesis about the main checkout failing 50 tests; hold 2 drops ", or TR3-DEFAULT has not passed QA and Gate 2 (it has: #319)". Expected: either the verbatim 6.6 text, or "abridged from 6.6; the packet's text is unchanged". Actual: "as written" and "byte-unchanged" are attached to an abridged copy. The packet itself is unchanged, so the signed wording is intact; the risk is a reader (the instructor) taking the abridged list for the signed one. The abridgement predates G4-PUB (G4-FINAL-DRAFTS), but G4-PUB added the "byte-unchanged" sentence. Fix is a wording change before Saad posts.
- **F2 [cosmetic]** `docs/final/G4_DISCUSSION_POST.md:30`: title "Recording (3 to 5 minutes):" vs #340 "Recording." Expected the exact title (the duration can follow outside the bold text, as item 4 does).

Unverified or informational:

- **N1** CI on both PRs pending (see 7).
- **N2** The dev PR's recorded base is `c0acd43`; `main` is now `6a2cf1f` (two briefs added). No overlap with the 23 changed files, so no conflict is expected, but I did not run a merge.
- **N3** `evidence-artifacts.tsv`: keep, by name (see 1).
- **N4** Official `main` links resolve today to the older text until PR #8 merges (the post's checklist item 5 says so).
- **N5** No `evidence-artifacts.tsv` line added for the screenshot (brief: report only); the facts are in section 4.

## Requested next action

Commit to review: `gate/G4-PUB-qa` report on top of dev `771e13f`; official `a6431ad`.
What changed: report only.
How to check it: rerun the commands in "Tests run"; the smoke needs internet for the CDN.
What I am unsure about: whether Saad wants F1 fixed in the draft before he posts (a Tech Lead wording change, no gate needed beyond a re-read). If F1 and F2 are fixed, rerun only the allowlist check on the new head.
Touches the knowledge boundary or AI seat: no (Gate 2 does not apply)

# Round 2 (amendment 1, 2026-12-13)

Reviewed: dev PR #85 `docs/G4-PUB` d776de861a285ee54b517b38d79108e4bfc63623 (against amendment brief on `main` 597d2f7); official PR #8 `docs/g4-final` 657250ce3d2be761ce560d1649a380ca71006dc7. Verdict for round 2: **ACCEPT WITH NOTES** (no open defect; CI still pending).

| Item | Met? | Evidence |
| --- | --- | --- |
| F1: 6.6 verbatim | Yes | The section "Hold conditions (packet section 6.6, quoted verbatim)" holds the packet text from `### 6.6` through the "(Removed from r1 ...)" line; after stripping the `> ` quote prefix, `diff` against `git show gold:...PACKET.md \| sed -n '/^### 6.6/,/^---/p'` is empty. The intro and holds 1 and 2 are now in full. "As written" and "byte-unchanged" are gone; the text now says "verbatim from the packet at `gold` and is not edited here", which my diff supports. |
| F2: category 1 title | Yes | Post item 1 is `**Recording.**`; the 3-to-5-minute note and the one `<LINK: ...>` placeholder are on the next line. |
| REQUIREMENTS_CHECKLIST:43,44 | Yes | Both G4 rows now read "superseded 2026-12-13: see the status banner above ..." with the current status (build met; recording is Saad's and not made; harness partial; Playtest Log updated with P02). |
| EVIDENCE_INDEX:8 | Yes | Line now says "Updated 2026-11-16 ... (G1 snapshot; superseded for G4 by the dated status paragraph below, 2026-12-13)". |
| CI-policy line accurate | Yes | Present in `README.md:97` and `TRACKER.md:24`. Checked live: dev `main` `protected` false, 0 rulesets, `branches/main/protection` 404; official ruleset `protect-main` (id 27810164, enforcement active) has rules `["deletion","non_fast_forward"]` only. The line says it is documented manual policy, not technical enforcement. (I checked with read-only `gh api`; the official repo's required-status-check absence follows from the rule list.) |
| Allowlist, own script | Yes, 0 violations | dev head vs merge base with main: 23 files, 0; dev head vs `gold`: 39 files, 0; official head vs f5c2cc0: 42 files, 0. Changes since my round 1 (771e13f to d776de8, dev): `README.md`, `EVIDENCE_INDEX.md`, discussion post, Gold request, `REQUIREMENTS_CHECKLIST.md`, `TRACKER.md`, `evidence-artifacts.tsv`, the Tech Lead report and three briefs (G4-MATRIX-2, G4-PUB-qa, G4-PUB), all allowlisted. Official since a6431ad: root `README.md` plus the same set under `game/` plus `game/README.md`; nothing else. |
| Dev tree = official `game/` | Yes | `git archive` of the dev head against `git archive` of official head `game/`: `diff -rq` empty (so the Tech Lead's copy of its report into `game/docs/final/orchestration/reports/` is identical and is allowlisted: `game/docs/final/**/*.md`). Note this makes the earlier statement "the G4-PUB report is not copied into official `game/`" obsolete; harmless. |
| Build hashes | Yes | Builds of the dev head and of official `game/`: `diff -rq` against my `gold` build empty; manifest `8b66ca0867be8b6300bd0637654b4a0c9948e235526680ae127a202405265fe7`, `game.zip` `c5e1631847139efb1be53c1410120dede76adc9368cc2a993ae29fd78538ba67`. |
| validate / render | Yes | Throwaway clone, push disabled, at 657250c: `agents=3 origin_notes=1`, exit 0; `render` exit 0; `git status --porcelain` empty afterwards. |
| CI | Not finished | PR #85: `smoke` pass (40 s); pytest 3.11 and 3.12 pending (run 49162404166). PR #8: "Agent team and your tests" pending (run 49162421580). Not a pass; re-read before merging. |

New findings: none. Open notes unchanged from round 1: N1 (CI pending), N4 (official `main` links show older text until PR #8 merges). The frozen tags and release assets were not re-queried in round 2 (nothing in the amendment touches them).
