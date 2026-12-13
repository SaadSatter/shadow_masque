# G4 consolidated approval packet (working copy)

Orchestrator record. Started 2026-12-12 on main after #318, and kept up to date as gates report.
- Nothing in this file is an approval or a Student decision.
- **PENDING** means the evidence does not exist yet.
- Each item names the source it comes from.

## 1. Student-decision drafts (for Saad to edit and sign)

All drafts are in `docs/final/orchestration/drafts/G4-SAAD-REVIEW-PACKET.md` on `fix/G4-DRAFTS-c1` 500e9d0. QA re-checked them: G4-DRAFTS-c1-qa ACCEPT, Gate 3 PASS 44f1999. The drafts cover:
- the Bug Fix and ML Agent origin notes;
- the T43 H1–H4 decisions;
- the R-C QA revision, with its diff (`drafts/G4-RC-qa-image-rule.diff`);
- the coverage map and its companion;
- the trade-offs;
- the accepted defects;
- the TR-3 exception statement;
- the P02 mapping;
- the Gold request;
- the 10 Hold conditions.

Saad should check these first:
- Strike the unsourced sentence "TR-2 passed its criteria earlier".
- Prefer T41/T20 over #93.
- Every `[INFERRED — confirm]` mark.

## 2. QA and gate verdicts, and unresolved findings

| Task | Gate 1 | Gate 2 | Gate 3 | Open |
| --- | --- | --- | --- | --- |
| G4-AUDIT-2 | n/a (audit) | n/a | read | findings feed section 4 |
| G4-DRAFTS (+c1) | ACCEPT | n/a | PASS 44f1999 | Saad's edits |
| G4-DOCS | ACCEPT | n/a | PASS with notes a475061 | F1 dangling links, F3 "6 passed"→5, F4 ONLINE_PLAY "same Wi-Fi", F5 "7 of 9" wording, `[depends on …]` markers: resolve on RC |
| G4-KIT (+c1) | ACCEPT after c1 | n/a | PASS 5cd1d12 | 8-link grouping inferred; consent sentence wording (#126 frozen) |
| Cloudflare default + CF-c1 | ACCEPT (2402 passed) | n/a | PASS with notes 943ddb5 | N2: in-process `main()` calls at `test_t22_server:144` and `test_qa_T22_probes:135` lack `--lan` (existing-test edit, needs approval) |
| TR3-DEFAULT | ACCEPT WITH NOTES fe6d197 (4651 passed, 0 failed) | PASS-with-notes 7914c82 | PASS with notes (closed) | F1 → FB-COUNT-c1; N1 rename approved #318; N2 → RC browser smoke |
| FB-COUNT-c1 | ACCEPT WITH NOTES 938f5c7 (4666 passed) | PASS-with-notes 7fe0c05 | PASS with notes (closed) | F1 tests replaced (#320); trace schema note → RC |
| RC4-DK-ART (Saad's session) | ACCEPT | n/a | PASS 2293cc2 | that session's verify_models, its REVIEW_LOG row and its session record were not done |

Dive-kick timing test (`test_pt_dk_qa.py::test_desktop_window_dive_kick_with_wasd_f`):
- passed 20/20 under load and in the full suite;
- one earlier failure remains unexplained (F2, minor).

## 3. Branch integration order (on `experiment/scroll` 967f9d9)

1. `task/TR3-DEFAULT` 0de32d6, then `gate/TR3-DEFAULT-qa` fe6d197 and `gate/TR3-DEFAULT-eval` 7914c82 (gate tests).
2. `fix/FB-COUNT-c1` (after its QA). Then:
   - remove the strict-xfail markers from QA's two tests, keeping the assertions (#318);
   - make the N1 rename, name only (#318).
3. `task/cloudflare-default` 70ed1e2, `fix/CF-c1` 0d6ef45, `gate/CF-c1-qa` cd8f3c6.
4. `release/G4-docs` f9fc812. Resolve the `[depends on …]` markers and F1/F3/F4/F5.
5. `fix/G4-KIT-c1` 32aaec0.
6. `fix/G4-DRAFTS-c1` 500e9d0. This is drafts only: Saad-voiced files go in only after he signs them.
7. Then:
   - run the full suite in a clean worktree;
   - run the browser smoke (#318 list, both the TR-3 and TR-2 builds);
   - capture a dive kick in game;
   - run the local regression suite A (#312), labelled as regression and integrity checks, not rival strength.

## 4. Remaining G4 gaps (from G4-AUDIT-2 9a3bbaf, updated)

The graded build is on neither `main` nor the official repository.
- It needs Saad's merge of the RC into `main`.
- Then the official push. Pages builds from `main`, so the merge also deploys.

Still open:
- No Gold tag.
- Release-identity alignment: the official repo, Pages and the local instructions point to different builds. `docs/final/RELEASE_ALIGNMENT.md` has 13 steps.
- R-C revision not yet applied (`.claude/agents/qa.md` / `agents/qa.md:44`; needs approval).
- Origin notes not committed (Saad-voiced; drafts exist).
- P03 playtest: no record. P02 is recorded (`PLAYTEST-P02-2026-12-11.md`).
- Recording not made. The script is `docs/final/G4_RECORDING_SCRIPT.md` and the post is `G4_DISCUSSION_POST.md`.
- The duplicate session record (`evidence/session-cb3e2471` vs record 26) is not reconciled.

Resolved since the audit:
- TR-3 default: implemented, all three gates passed with notes (not merged).
- Dive-kick art merged (#313).

## 5. Proposed accepted defects (Saad decides)

- TR-3 C1/C5 evaluation failures. It ships by documented exception (#300/#302) and is never called passing.
- The dive-kick timing test's single unexplained failure (F2).
- The N1 test name, if it is not renamed before the RC.
- Anything Gate 2 or the RC smoke raises. **PENDING**

## 6. Evaluation recommendations

| Option | Recommendation | Basis |
| --- | --- | --- |
| A, local regression suite | run on the frozen RC (approved #312), about 10 min, $0 | eval/G4-LIVE-PLAN a0e21a2 |
| B, legacy LLM smoke | skip, with a disclosure block. Optional: ask course staff | audit/G4-LIVE-NEED 5849247; deferred #312 |
| C, H7 held-out | only after the RC, weights, eval config and criteria are frozen; separate approval | #312 Hold |

## 7. Recording and release prep

The kit is accepted (G4-KIT-c1):
- the verification protocol;
- the 8-shot, 4:45 recording script;
- the discussion post with 8 links;
- the README links.

It needs the RC build and Saad's recording.

Approvals Saad must give, in order:
1. Sign or edit the drafts.
2. Apply R-C.
3. The CF N2 test edits.
4. Approve the integrated RC.
5. Merge into `main` (this deploys Pages).
6. The official push.
7. The Gold tag.
8. Optional: H7.
