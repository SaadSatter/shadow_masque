---
handoff_id: HO-G5-REL-qa
task_id: G5-REL
date: 2026-12-17 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/G5-REL-tech-lead.md@fb1837e
source_branch: gate/G5-REL-qa
source_commit: see the commit that adds this file
reviewed_commit: fb1837ef00da6f00063debed737c49b555c8fb84 (task/G5-REL)
verdict: ACCEPT WITH NOTES
scope: facts, links, identities, archive reproduction and install walk-through for G5-REL (documentation and packaging only)
next_action: Tech Lead updates the notes (findings 1 to 4); orchestrator Gate 3
student_decision_required: no
---

# G5-REL: QA report (Gate 1)

Not gameplay. I checked facts against git, `gh` (both repositories) and files, rebuilt the archive, and
followed `G5_REPLAY_AND_INSTALL.md` from a fresh unpack. No production code or existing test touched.
Scope check: `git diff --name-status c1ea325 fb1837e` lists only the five dated-note docs, two new docs,
the issue draft, the Tech Lead report and `tools/release/build_archive.py`. Nothing under `pop/ agents/ web/
server/ render/` or tests.

## Verdict: ACCEPT WITH NOTES

No factual error that changes an identity, a hash or a claim of approval. One stale statement the brief asked me
to flag (finding 1) and three small inconsistencies.

## Findings

1. **[minor, requested] Stale "no QA" for Controls panel and end screen.**
   `docs/final/RELEASE_NOTES_G5.md` section 2 table (rows "Controls panel" and "End-of-duel popup"), section 7 last
   row ("none exists"), section 8, and `orchestration/g5/ISSUE1-DRAFT.md` section 5 (bullet "have no dedicated QA...
   A new targeted QA check is a separate task") all predate
   `orchestration/reports/G5-QA-UI-qa.md` (fdbbf35, in `g5/closure` 05899fe, verdict ACCEPT WITH NOTES, reviewed
   `851241a`). `task/G5-REL` does not contain it (`git merge-base --is-ancestor 05899fe HEAD` fails).
   Expected: say historical QA still does not exist, and cite G5-QA-UI as a **new check dated 2026-12-17, not
   historical** (its own instruction; decision #357), with its NOTE-1..4 (no live "You Won", browser script not in CI).
   Merge `g5/closure` and update the two rows, section 7, and the draft bullet.
2. **[minor] Course PR range inconsistent.** Release notes section 2: "course repository's post-Gold pull requests are
   #9 to #26", but the table row says docs "#8 to #22" and `gh` shows Gold = course #7 (`f5c2cc0`), so #8 is post-Gold:
   the range is #8 to #26. Also "#8 to #22" is labelled documentation yet includes code syncs #10 and #21 (the notes
   list those two correctly in the next sentence). Same label problem for dev "#85 to #101" (includes feature PRs #87 and
   #99). Wording only.
3. **[minor] CI run 49436636849 is a PR run on `a02058f`** (head of PR #99, the popup follow-up commit, an ancestor of
   merge `2841d2a`), not on the `gold-end-screen` merge commit. Section 6 lists it under "Earlier candidates ...
   `gold-end-screen`". Accurate enough but say "PR #99 head `a02058f`". (Runs 49211981243 = `c19f500`, 49094967543 =
   `eb997e6` are exact.)
4. **[info] Draft course PR numbers** the Tech Lead flagged as unverified are all correct (below). The note to Saad
   that "BL3 has no separate course PR" is true: dev #104 (BL3) and #105 (SPK-DEATH) are both in course #24.
   One more caution for the draft: the TR-4 development-set README (`evaluation/tr4/README.md`) says TR-4 "won a majority"
   against TR-3 (56.3% separate starts). The notes do not claim it beats TR-3 (correct under #359), but a reader may ask;
   consider one clause pointing out the claim is withheld because it is development data only.
5. **[info] Port 8765** was already in use on this machine by another session's process; my server run used 8791. Not a
   defect in the docs.

## Verification of claims

| Claim | Result |
| --- | --- |
| Gold identity: dev tag `gold` object `579cd8f` -> `eb997e6`; official tag object `02f224a` -> `f5c2cc0` | Verified by `git rev-parse` and `git ls-remote --tags` on both repos |
| `gold-controls-panel` dev `c19f500`, `gold-end-screen` dev `2841d2a` | Verified |
| Official tag ids: `gold-controls-panel` -> `d6cb1ec`, `gold-end-screen` -> `d6772d0` (flagged unverified) | **Verified** (`d6cb1ec51746511c0bfabf8a669ea7126a4568bc`, `d6772d02c6ed35ed52b7d89284c5360db380e51b`); also equal to course PR #10 and #21 merge commits |
| Gold tags untouched | Remote dev and official tag lists unchanged and equal to the notes; all three tag messages still say "pending" (gold) or Saad approval only |
| Dev PRs #87 `c19f500`, #99 `2841d2a`, #103 `ff4bd4a`, #104 `6b3f840`, #105 `f5b339b`, #106 `24a0452`, #107 `851241a` and dates | Verified with `gh pr view` (all MERGED; dates match in local time) |
| Course PRs #10, #21, #23, #24, #25, #26 (`291978a`) (flagged unverified) | **Verified** by `gh pr list` (titles: sync controls panel, sync end-screen, TUT-1, BL3-SPK, AI3, WEB-PARITY) |
| CI runs: dev 49958823017 (3.11 and 3.12 each 4942 passed, 72 skipped, 49 xfailed), Pages 49958823059, 49211981243, 49094967543 (4745), 49436636849 (4746), official 49961055622 (579 passed, 21 skipped, 1 xfailed), 49959694461, 49927450990 | Verified by `gh run view` and logs, all success |
| Weights SHA-256 pins (tr3, tr4-run-1, tr4-pressure, tr4-melee, tr4-throw, TR-2) | Recomputed from files at `851241a`; all equal the notes and the pins in `sm_playtest.py`; `server/ai_trio.py` file lists match the configuration table |
| `agents/` and `pop/` unchanged since Gold | `git diff --stat gold 851241a -- pop agents` empty |
| Live Pages build `0378fa32` | Manifest fetched from the live site: `"build": "0378fa32"` |
| Issue #1: 0 comments, last updated 2026-11-21 | Verified with `gh issue view` |
| Quotes in the draft (REVIEW_LOG, DECISIONS #347, #348, #350, task files, tag message) | Verified by exact-string search; "Okay the three baselines are good, and the default", "it is running normal now", "aggressive isn't necessarily the hardest...", "Tutorial looks good", "Keep \"Baseline\"" all found |
| QA and Eval report index (names, verdicts, reviewed commits) | All 21 named files exist; verdicts and reviewed commits match the front matter. SPK-DEATH numbers (4818 passed; 0 of 90 vs 90 of 90 spike deaths; 7 of 10 failed before the fix; 13 of 30 seeds sword losses) match the reports |
| Test line refs: `test_ai3_difficulty.py:188`, `:155`, `sm_playtest.py:31`, README fallback table rows | Match |
| Relative markdown links in the 8 changed docs | All resolve; only the AAR, Final Playtest Log and `tracker/` are absent and they are labelled pending |

## Identity and claim rules

- Three identities distinct and correctly sourced: yes (Gold `eb997e6`/`f5c2cc0`; delivered `851241a`/`291978a`; final commit "to be named").
- Gold tags untouched: yes. No tag, post or publication made.
- No claim of instructor approval: yes. The notes and draft say none is recorded and that Gold approval is an assumption.
- TR-4 not claimed to beat TR-3; Aggressive not called hardest; no held-out evaluation stated (notes section 4, GAME_MODES, GDD, CONFIGURATION, draft section 3): yes.
- SPK-DEATH Evaluation waiver preserved as history (notes section 5, section 7, draft section 6): yes.
- Dated notes only: `git diff` of README, GAME_MODES, GDD, CONFIGURATION and G4_EVALUATION_SUMMARY is additions only, except one GAME_MODES heading line that gained "unmerged at the time; superseded 2026-12-17" (annotation, not a result). P04 results untouched.

## Archive and install walk-through

```
python3 tools/release/build_archive.py --commit 851241a --out <new dir> --official https://github.com/columbia-university-ai-games/final-saadsatter.git
ae08401c1a83f7bf52cad7c6d7e95cb4b115e875ab9d66ea73ec850e4af664e4  shadow-masque-851241a-source.tar.gz
475e76bfe04767469bc99fc65c856c33dd28e85be996f50613e6ae7d5131e64b  shadow-masque-web-0378fa32.zip
official main 291978a61bd107db7342d9583c2a615971845137: 2098 archive files, 2098 in game/, differ 0, only-archive 0, only-official 0, tolerated doc differences 0: MATCH
```
Both hashes equal the notes. A second run is byte-identical (SHA256SUMS). Pointing `--official` at a dev
checkout exits 1 (the comparison can fail). From a fresh unpack (`shasum -a 256 -c`: both OK):

| Step | Result |
| --- | --- |
| Section 2 duel replay (`uv run --extra train`) | `won:A replay identical: True` |
| Section 6 headless trace replay | `won:A`, 87 frames, state hash `d7096984...6f5c`, `same again: True`, as documented |
| Section 7 five fallback tests | `5 passed in 1.60s` |
| Section 5 local build `python3 tools/web/build.py` | built 82 files, build `0378fa32`; `web/dist` is byte-identical (`diff -rq`) to the unzipped `shadow-masque-web-0378fa32.zip` |
| Section 4 `python -m server --lan --host 127.0.0.1 --port 8791` | served; page says build `0378fa32` |
| Browser (Playwright 1.49 + system Chrome), server page | lobby shows CONTROLS, AI MODEL, BASELINE, HUMAN VS HUMAN, TUTORIAL; AI offers Aggressive, Average, Easy; started AI (Aggressive): "Playing AI Model (Aggressive) hearts 3/3", no page errors |
| Browser, unzipped web build via `http.server`, `?play=baseline&choice=baseline-hunter` | status ready, frames 6 -> 43 after holding D, no console or page errors (CDN/Pyodide reached) |
| `play.py --replay` | not repeated: the doc's own GNU `timeout` is absent here; the Tech Lead's 90 s dummy-driver run is theirs, unverified by me |

The doc's untested rows (interactive desktop menu, `cloudflared` public tunnel) remain untested; the doc says so.

## Evidence images (kept outside git)

Directory `../shadow_masque_evidence_images/G5-REL/` (scratchpad `/private/tmp/claude-501/s/307667917809/scratchpad/shadow_masque_evidence_images/G5-REL/`), build commit `fb1837e` / archive `851241a`:

| File | SHA-256 | Size | Shows |
| --- | --- | --- | --- |
| `qa_pages_local.png` | `2a37d3d84446d4492b2236d92519d2517309bd811667be1693d2fc43f4ccfe25` | 1280x720 | Unzipped web build, Hunter baseline running |
| `qa_server_ai.png` | `7f135ea2e5c98e4df778d14e1047506e579633eadce741afd0b82f53f7136750` | 1280x720 | Local server, AI (Aggressive) match running, build `0378fa32` |

Lines added to `docs/final/orchestration/evidence-artifacts.tsv`. No image committed.

## Tests

No new test files: the change adds no runtime code. Test runs: the five fallback tests above (5 passed); I did not
run the full suite (the Tech Lead recorded `5075 passed, 72 skipped, 55 xfailed, 16 xpassed` on merge commit `512120c`
and made two documentation-only commits after it; not re-run by me).

## Acceptance criteria

| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Release notes: identities, changelog, configs and pins, CI, fallback, SPK-DEATH, report index, TR-4 limits, pending links | Met, with finding 1 and 2 | tables above |
| 2 | Replay and install instructions work from a fresh archive | Met | every command in sections 2, 4, 5, 6, 7 run by me; section 3 and tunnel not run |
| 3 | Drift fixed by notes only | Met | additions-only diff |
| 4 | Reproducible archive script, hashes, official match | Met | rebuilt, identical hashes, MATCH |
| 5 | Issue #1 draft, no approval claimed, facts accurate | Met, with findings 1, 3, 4 | verified numbers and quotes |

## Requested next action
Tech Lead: merge `g5/closure` (05899fe), fix findings 1 to 3 in `RELEASE_NOTES_G5.md` and `ISSUE1-DRAFT.md`, then Gate 3.
Touches the knowledge boundary or AI seat: no (Gate 2 not applicable).
