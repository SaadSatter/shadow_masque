# G4 final handoff: Shadow Masque

Written 2026-12-13 by the Production Orchestrator, after the documentation publication Saad approved. This file is self-contained: a new standalone Claude Code session can finish the G4 submission from it without reading the orchestration history. It records facts and paths. It contains no Student decision that Saad has not already made, and it does not say that the instructor has approved Gold.

**The formal production-agent workflow is concluded** (decision #344). No further development, training, evaluation, production audits or agent delegation is authorized.

## 1. Where things are

| Item | Location |
| --- | --- |
| Official repository (graded, private) | https://github.com/columbia-university-ai-games/final-saadsatter |
| Official `main` (documentation published) | `17863b36cbf54605263bda3b166a513e83c48e3f` (merge of PR #8) |
| Official `gold` tag (frozen) | tag object `02f224a`, pointing to `f5c2cc064372c4e64ae502b97bb06498396e8bf8` |
| Development repository (public) | https://github.com/SaadSatter/shadow_masque |
| Development `main` after PR #85 | `dd003b9837f1178063cfa8612c833c40d28f647f` (merge of PR #85) |
| Development `gold` tag (frozen) | tag object `579cd8f`, pointing to `eb997e601fb676e5cc77caccb87e4e5129586c1c` |
| GitHub release | https://github.com/SaadSatter/shadow_masque/releases/tag/gold, titled "Shadow Masque — G4 Gold Candidate" |
| Release assets (never overwrite) | `game.zip` SHA-256 `c5e1631847139efb1be53c1410120dede76adc9368cc2a993ae29fd78538ba67`; `shadow-masque-gold-source.tar.gz` SHA-256 `0a50ce3cf6cb4946b8a7d6168784ec31fd721c44be7ebee3a8808670e0756cba`; `SHA256SUMS` |
| Deployed browser game | https://saadsatter.github.io/shadow_masque/ (build `140aa513`, TR-3 weights `7723bcee…7ab`) |
| Local repository | `/Users/saadsatter/Classes/AI_Pract_Building_Games/princeofpersia_reconstruction`. Saad has uncommitted work there in `render/versus_view.py`, `web/draw.js`, `render/arena_camera.py`, `tests/test_arena_camera.py`, `docs/agent-sessions/`, `docs/final/EVIDENCE_INDEX.md` and `docs/audits/AUDIT-2026-12-12-arena-camera.md`. It is not part of Gold. Never commit, reset or check out over it. |

Inside the official repository, the game lives under `game/`, and the course agent-team files live under `agent-team/`.

## 2. Publication results, verified 2026-12-13 by the orchestrator

- **Merges.** PR #85 (dev) merged at head `12a7bb2`, and PR #8 (official) merged at head `8e6fab3`. Both used merge commits, with no squash and no force push.
- **CI before the merges:**
  - dev run 49174804484: pytest on Python 3.11 and 3.12, each 4745 passed, 72 skipped, 49 xfailed; smoke run 49174804462 passed;
  - official run 49174828883 ("Agent team and your tests") passed.
- **Allowlist** (`docs/final/G4_DOC_ALLOWLIST.md`):
  - dev `gold..main`: the only file that is not documentation is `tests/test_TR3_WIRE.py`. It has one approved line, `--abbrev=7` (#342; Bug Fix 5aa0ab4; QA `gate/G4-ABBREV-qa` f054580);
  - official: every changed file is allowlisted, and `game/` has no file that is not documentation changed against `gold`.
- **Tags.** Both `gold` tags are unmoved (dev `eb997e6`, official `f5c2cc0`). The release assets match `SHA256SUMS`.
- **Pages.** The run for `dd003b9` succeeded. The site returns 200. The hosted manifest reports build `140aa513`, and the hosted `game.zip` SHA-256 equals the release asset.
- **Gold identity check, built from the dev `gold` tag:**
  - build `140aa513`, `game.zip` `c5e16318…`, weights `7723bcee…`;
  - the hosted build matches;
  - `sm_playtest.install()` returns `tr3`;
  - the result is ALIGNED.
- **Official `main` runtime equivalence.** The web build from `17863b3:game/` is byte-identical to the Gold build (`diff -rq` empty).
- **Links.** The official README has 57 repository links, and all resolve at `main`. Its external links to the release and the site return 200. The official repository is private, so anonymous visitors get 404 by design.

**What "Gold" means here:**
- (a) the frozen Gold build is exactly the two `gold` tags above;
- (b) later `main` commits are documentation-only and runtime-equivalent;
- (c) the documentation differences are listed in `docs/final/RELEASE_ALIGNMENT.md`.

Never claim `game/` on `main` is byte-identical to `gold`, because its documentation differs.

## 3. G4 assignment requirements (quoted)

Source 1, the course Game Development Framework, `columbia-university-ai-games/game-dev-f26` `docs/gdf.md`, Gate 4, verbatim:

### Gate 4: Final / Pre-Launch Review

**Decision question:** Is this identified build ready for release or showcase?

**Work before the review.** Complete and integrate the approved features, reach Alpha, finish and lock content at Beta, and verify the release candidate. Observe an external release playtest after Alpha and before the Gold recording. Triage findings and verify fixes. Complete budgeted live evaluation, release documentation, and the final configuration record.

Across the course's G2-to-G4 window, use at least two distinct external players. Between the combined G2/G3 review and G4, test a revised encounter with an external player and link a finding to a change. The syllabus supplies the exact timing and submission requirements.

Classify problems by their consequences. A broken ending or leaked hidden state may block release. A minor presentation defect may be accepted with a recorded explanation. Name the affected build, reproduction steps, owner, and verification result.

**Evidence for the review.** Bring the Gold candidate and recording, Final GDD and Configuration Document, evaluation harness and results, Update Playtest Log and Risk Register, release instructions, and evidence that triaged fixes work. Show every development role accounted for in the coverage map. Identify any accepted defects and the deterministic fallback. The release should be runnable by another person following its instructions.

**Roles and handoffs.** The Tech Lead identifies the exact build and configuration. QA verifies fixes and release checks. BI summarizes outcomes, failures, latency, cost, and the limits of the evidence. Design checks the intended experience; Art, Narrative, and Audio check integrated readability and consistency. Publishing and Release verifies packaging and player instructions. The Producer assembles readiness evidence. You accept the proposed release and disclose unresolved issues; the instructor approves Gold.

**Signal Station at G4.** The fictional release test finds that a model timeout leaves the hint control disabled. QA reproduces it, the Tech Lead repairs the recovery path, and QA verifies it with a forced timeout. The student keeps a minor animation defect on the accepted-issues list. The final report records the tested model/configuration, including unavailable or failed runs, rather than displaying only successful conversations.

**Decision and next commitment.** Approval applies to the identified Gold build. Preserve its tag. After G4, corrective releases require recorded patches, tests, and instructor approval linked from your repository's "Gate decisions" issue. Keep approved Gold reproducible while making any authorized corrective release separately identifiable.

Source 2, Saad's working checklist, `docs/final/orchestration/inputs/FINAL_REQUIREMENTS.md` (2026-11-23), G4 lines, verbatim:

```
- [ ] [R] G4: at least three production agents; at least one added based on evidence; routed chain of three roles (two handoffs); at least one agent revised because a handoff exposed a weakness.
- [ ] [R] Add agent after friction occurs twice (repeated command/correction/slow step). Origin note links two real instances dated before first agent commit. Existing agents can count with retrospective note and predating evidence. Keep origin notes and handoffs as plain Markdown in `agent-team/handoffs/` per announcement/course tool conventions.
- [ ] [R] Between G2/G3 and G4: external test of revised encounter; link finding to change.
- [ ] [R] G4: external release playtest after Alpha and before Gold recording; triage findings and verify fixes. At least two distinct players across G2–G4.
- [ ] [R] Final playtest log: hypotheses, consent, anonymous observations before interpretation, build/config versions, changes, verification and future recommendations.
### G4 — Saturday Dec 5
- [ ] [R] End-to-end playable game, deployed in-game AI, deterministic fallback, CI evidence, replay instructions and archived runnable release.
- [ ] [R] Final dated GDD/config update, executable extension and complete manifest.
- [ ] [R] Three production agents, evidence-backed origin note, three-role chain/two handoffs, handoff-driven revision and student decisions.
- [ ] [R] Fuller live suite, revised encounter playtest, post-Alpha release playtest, triage and verified fixes; two distinct external players across gates.
- [ ] [R] Push graded version to main before recording deadline; 3–5 minute recording; three Braintrust replies before class. Confirm exact deadline time in course schedule.
```

The dated deadline in force is decision #215/#216: official G4 is **Mon 2026-12-14, 23:59 ET**. G5 is 2026-12-18. Confirm both, and the Braintrust reply timing, on the course schedule and the "Gate decisions" issue before submitting.

The rubric scoring itself is not in the repository. Use the GDF text above as the review criteria, and check the course site for any separate rubric.

## 4. Compliance status

`audit/G4-MATRIX-2` @ `b7b5cee`, `docs/final/orchestration/reports/G4-MATRIX-2-requirements-auditor.md`, has 45 rows. Its projection after the documentation merges is PASS 26, PARTIAL 10, MISSING 7, N/A 2. Read that report for each row. It was not re-run after the merge, and no further audit is authorized.

## 5. Approved Student statements (use verbatim; never rewrite or backdate)

| What | Where |
| --- | --- |
| T43 H1 decision (retrospective, 2026-12-13, #343) | `DECISIONS-2026-11-28.md` row 343, and the official `agent-team/handoffs/2026-12-13-tech-to-qa-T43.md` |
| T43 H1 packet paragraph (written 2026-12-12, signed 2026-12-13, #325) | the same note, and `drafts/G4-SAAD-REVIEW-PACKET.md` section 3.2 |
| All other signed packet texts (#322, #325) | `SAAD-TEXTS-2026-12-12.md`, `SAAD-TEXTS-2026-12-13.md`, `drafts/G4-SAAD-REVIEW-PACKET.md` |
| Consent sentence, discussion-post headings (#329) | decision row 329; `docs/final/G4_DISCUSSION_POST.md` |
| Student decision on holds: the TR3-EVAL REJECT is an accepted exception under #300, not a hold (#340) | decision row 340; quoted in `docs/final/G4_GOLD_REQUEST_DRAFT.md` |
| TR-3 selection exception; the dive-kick test failure kept as unexplained history | decisions #300 and #320s; `docs/final/RELEASE_ALIGNMENT.md` |

All paths without a repository prefix are under `docs/final/orchestration/` on dev `main`.

## 6. Remaining submission tasks (Saad)

1. **Record the 3–5 minute G4 video.** Script: `docs/final/G4_RECORDING_SCRIPT.md`. The recording is the only placeholder left in the post.
2. **Fill in and post the discussion post.** Source: `docs/final/G4_DISCUSSION_POST.md`. It has eight categories: recording; official repository and gold tag; deployed link and how to play; final GDD and Configuration; handoffs, origin notes and the revision commit; evaluation and CI; playtest log and triage; tracker, risk register and accepted defects. It has not been posted.
3. **Submit the Gold request.** Source: `docs/final/G4_GOLD_REQUEST_DRAFT.md`, posted to the official repository's "Gate decisions" issue. Check that issue for Holds first. The instructor approves Gold.
4. **Post three Braintrust replies.** None are drafted; never fabricate them.
5. **Review the weekly progress drafts.** Branch `drafts/G4-SAAD-2` @ `5fe54c8`, file `docs/final/orchestration/drafts/G4-PPP-DRAFTS.md`, covering Nov 29–Dec 5, Dec 6–12, and Dec 13–14 (partial). Saad may edit, accept or discard them. *Done 2026-12-14: Saad's approved PPP for Nov 29 to Dec 14 is in `docs/final/TRACKER.md`, "Weekly PPP".*
6. **Write the personal reflections.** These are Saad's to write.
7. **Final writing**, including G5 AAR and retrospective preparation, per FINAL_REQUIREMENTS section 6.

Preserved, not required for G4: the T18 analysis (`drafts/G4-SAAD-2`, `T18-STUDENT-DECISION-DRAFT.md`; #342 item 1).

## 7. Disclosed evidence gaps (do not paper over)

- No live or paid model evaluation suite was run. The PPO rival makes no paid calls, and no repeated live-model runs exist.
- No held-out (H7) evaluation result exists. A unit test of the held-out ledger is not a held-out evaluation.
- TR-3 received a REJECT from evaluation and ships under Saad's selection exception (#300).
- No external player verified a fix. P03 was never held. No external finding is linked to a change.
- P02's specific details are limited to what was recorded. Verified launch evidence is kept separate from observations that cannot be attributed.
- Browser latency was never measured, and online play was never verified on two machines.
- The dive-kick test failure is unexplained and kept as history; it is not resolved.
- CI before a merge is a manual policy. Neither repository's ruleset enforces required checks.
- `test_t22_server` line 148 limitation (#331).

## 8. Commands (from the repository root)

```sh
uv run pytest -q                                          # full suite (~12 min)
uv run python play.py --placeholder                       # local game, no original art
python -m team validate && python -m team render         # in an official clone; expect agents=3 origin_notes=1
git ls-remote origin 'refs/tags/gold^{}'                # expect eb997e6…
curl -fsS https://saadsatter.github.io/shadow_masque/manifest.json   # expect build 140aa513
```

Release identity and local run instructions: `docs/final/RELEASE_ALIGNMENT.md` and the README at the `gold` tag.

## 9. Preserve

Keep all of these unchanged:
- agent configurations (`.claude/agents/`, `.codex/agents/`, official `agent-team/`);
- handoffs and origin notes;
- `DECISIONS-2026-11-28.md`, `STATUS.md`, `REVIEW_LOG.md`, `tasks/` and `reports/`;
- `evidence-artifacts.tsv` and the images in `../shadow_masque_evidence_images/`;
- every `audit/*`, `gate/*`, `drafts/*` and `archive/*` branch.

Never move either `gold` tag or overwrite release assets. Corrective releases after G4 need recorded patches, tests and instructor approval (GDF Gate 4).
