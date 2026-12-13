**Status, 2026-12-13: superseded by decision #343** (Saad's retrospective Student decision on H1, `DECISIONS-2026-11-28.md` row 343, carried verbatim in the official note `agent-team/handoffs/2026-12-13-tech-to-qa-T43.md`). The proposal in B.3 below was not used and is kept as the draft it was. The original text follows unchanged.

# T43 H1: materials for Saad's decision on the Tech Lead → QA handoff

DRAFT, prepared 2026-12-13 by the Tech Lead worker under decision #342, for Saad's review. **This is not a decision.** No decision about the H1 report is recorded; nothing here is written in his voice or dated to the time of the handoff. He decides whether to sign, edit or strike the proposal in section B.3. Accompanying draft of the official handoff note: `drafts/official/agent-team-handoffs-2026-12-13-tech-to-qa-T43.md`.

The file has two labelled parts that are never mixed in one sentence:

- **Part A, Contemporaneous record:** facts and quotations dated then (2026-12-02 to 2026-12-05), each with a commit or decision row.
- **Part B, Retrospective documentation:** written on 2026-12-13; a summary, a proposal and blanks. It records no one's state of mind in December.

---

# Part A. Contemporaneous record

## A.1 The H1 report: what and where

- **What:** the Tech Lead's report on task T43 (the scripted opponent `baseline-disguise`), its handoff to QA. Header: `handoff_id: HO-T43-tech-lead`, `from: tech-lead`, `to: qa`, `source_branch: task/T43`, `source_commit: 65f8fde` (the code), `verdict: n/a`, `student_decision_required: no`, `date: 2026-12-02 (ET)`.
- **Commit and date:** `da00e71`, 2026-12-02 21:38:47 -0500, authored by "Claude Sonnet 5.5 (tech-lead worker)".
- **Where:** `docs/final/orchestration/reports/T43-tech-lead.md@da00e71` in `SaadSatter/shadow_masque` (branch `task/T43`; the file is also on `main`).
- **Its own text on a Student decision:** "## Student decision required / None."
- **Chain (decision #218, "Use T43"):** H1 `da00e71` Tech Lead → QA; H2 `91aaa92` QA → Bug Fix (REJECT); H3 `a518c71` Bug Fix → QA; H4 `ec1267c` QA → orchestrator. Brief: `docs/final/orchestration/tasks/T43.md@fb9a410` (2026-12-02 21:19:11 -0500).

## A.2 Acceptance criteria, quoted from the brief

Brief `tasks/T43.md@fb9a410`, section "Build" and "Evidence" (it has no numbered list; QA and the Tech Lead numbered it 1 to 9 in their tables):

> A new scripted opponent `baseline-disguise` that plays the disguise game: takes a uniform early, blends with guards, keeps suspicion low (stays under the B2 threshold where it can), approaches the rival disguised, and strikes from the disguise. **baseline-4 (path margin 1) is unchanged byte for byte** (test: its module and decisions identical on fixed seeds). Reuse the existing observation, macros, navigation and action infrastructure; no engine, observation or action-contract change. It sees only its own seat's observation (hidden-information tests as for baseline-4). Selectable by name wherever baseline-4 is (runner, server `--rival`, web `?play=`), without changing defaults.

> Failing tests first. Tests showing distinct behaviour vs baseline-4 on the same seeds (e.g. share of frames disguised, mean suspicion, TAKE timing, first-strike-while-disguised), on tuning/validation scenarios only (never `evaluation/heldout/**`). Recorded episodes: replay/trace files from 2–3 fixed seeds committed under `docs/final/orchestration/evidence/T43/` as JSON/text (no images). Full suite once at the end (one at a time, #190).

Saad's recorded standard for the deliverable (decision #194, section A.4): diversity, not dominance.

## A.3 Findings, with verdicts

From `T43-tech-lead.md@da00e71` (Tech Lead's own findings), `T43-qa.md@91aaa92`, `T43-c1-bug-fix.md@a518c71`, `T43-c1-qa.md@ec1267c`, `T43-eval.md@07a141e` and `REVIEW_LOG.md`.

| Id | Source | Finding | Severity | Verdict / outcome |
| --- | --- | --- | --- | --- |
| TL web-build gap = QA-F1 | Tech Lead (flagged, not edited: path outside the brief); QA (reproduced, strict xfail) | `tools/web/build.py:57` `AGENT_MODULES` omitted `disguise_baseline.py`, so `?play=baseline-disguise` could not import in the hosted build | minor (Tech Lead), **major** (QA) | QA **REJECT** `91aaa92` (criterion 5). Fixed by Bug Fix `a518c71` (one name added, regression test added; scope expansion approved by the orchestrator under #188). QA re-check `ec1267c` **ACCEPT WITH NOTES** (built the archive, ran the page's call under `python -I`, restored the old file and showed both tests fail). Real-browser load passed later: `T43-browser` `3286e3e` PASS |
| TL "uniform early" | Tech Lead | baseline-4 already takes the uniform at the same frame on D1 and F5 starts; the edge is keeping the disguise, not speed | minor | Eval Gate 2: "takes uniform early" unsupported; noted |
| TL SEARCH pacing | Tech Lead | inherited SEARCH can pace one room for a whole duel (V7-1, V7-2, V7-7); lives in frozen `agents/macros.py`; not fixed | minor | Not fixed; carried as a note |
| TL first strike while disguised | Tech Lead | draw is beside the target for both controllers on the synthetic start; draw-range override made no difference, dropped | minor | Noted |
| QA-F2 | QA | B2-c: uniform at frame 90 vs 42 for baseline-4 | minor | Not sent as a defect; not blocking (#194: record minor findings, do not expand repair scope) |
| QA-F3 | QA | V7-8 max suspicion 42 vs 16 (under 50); V7-3 never finds the rival where baseline-4 strikes at 793 | minor | For Gate 2; Eval recorded both as counter-findings |
| QA-F4 | QA | two of four recorded episodes show no behavioural difference | minor | Evidence honest but thin |
| Evaluation Gate 2 | Evaluation Specialist `07a141e` | fair, no leak, deterministic, no fallback path; distinct on 8 of 31 dev starts (B2 suspicion, F5-b uniform, no draw on a standing guard), identical on 23 | n/a | **ACCEPT WITH NOTES**, judged on diversity not dominance (#194); "do not describe it as stronger or broadly different" |
| Gate 3 | Orchestrator, `REVIEW_LOG.md` 2026-12-03 | full suite at `07a141e`: 2825 passed, 33 skipped, 6 xfailed in 1452.48 s | n/a | **ACCEPT WITH NOTES, CLOSED**; open notes: diversity narrow (8/31), arena-duel seed-independence, `evaluation/controllers.py` has no entry |
| Later tracked-PNG defect | `T43-browser` `3286e3e` added screenshots to git | `test_tracked_images_are_the_bundle_or_nothing` failed | n/a | Decision #201; repaired as T43-c2 (`cddd4db`); outside H1 |

QA verdict on H1 itself (`T43-qa.md@91aaa92`): REJECT; criteria 1 to 4 and 6 to 9 met, criterion 5 not met (hosted web).

## A.4 Saad's recorded decisions on T43, quoted

From `docs/final/orchestration/DECISIONS-2026-11-28.md` on `main`. Row number, date, quotation. Quotations are copied from the decision rows; "[...]" is the row's own elision.

| Row | Date | Quotation |
| --- | --- | --- |
| #187 (ARCH-2) | 2026-12-02 | "I approve ARCH-2 at b4f1d12, subject to the following adjustments." The row records that this approves the routing Tech Lead → QA; ML Agent → QA; QA → Bug Fix → QA, with committed handoffs and exact consumed references. |
| #188 (ARCH-2 adjustment 1) | 2026-12-02 | "Bug Fix may request a narrowly scoped expansion of its permitted file list … The orchestrator may approve ordinary implementation-related expansions. Design, architecture, reward, interface and acceptance-criteria changes still require my approval." |
| #190 (adjustment 3) | 2026-12-02 | "Initially allow only one full regression suite at a time." (the brief's "one at a time, #190") |
| #194 (T43 repair route and purpose) | 2026-12-02 | "Dispatch Bug Fix on T43-c1 using QA's committed defect report. The approved file-scope expansion stands." / "Require QA to [...] confirm that the expected-failure regression becomes a normal passing test, and verify that the built web application actually loads the disguise specialist." / "Preserve the complete Tech Lead → QA → Bug Fix → QA handoff chain [...] This is a genuine example of the friction that motivated the Bug Fix Agent and may be useful G4 production evidence." / "Do not require the disguise specialist to outperform baseline-4 universally. Its primary purpose is to introduce meaningful strategic diversity into PPO training. Have the Evaluation Specialist assess whether the observed behavioral differences justify its inclusion." / "Record the minor behavioral findings in the appropriate baseline or ML improvement backlog. Do not automatically expand T43's repair scope." |
| #201 (tracked screenshots) | 2026-12-03 | Chose "Bug Fix removes PNGs (Recommended)": delete both PNGs from git on the T43 and T44 lines, record SHA-256 and a text description, keep images outside git. (Concerns the later screenshots, not H1.) |
| #202 (integration) | 2026-12-03 | "I accept the reported closures of T43, T44, M2 and M3." "I authorize merging PRs #24, #32, #36 and #34 into their intended development integration branch." |
| #218 (G4 chain) | 2026-12-05 | Chain: "Use T43 (Recommended)". (Registration text: "I want both the ML Agent and Bug Fix Agent recognized as production agents [...] The Bug Fix Agent is particularly strong evidence of this requirement because it was introduced to address repeated interruptions to Tech Lead and ML Agent development caused by QA findings.") |

Also recorded, later, about how to document T43 (these are instructions, not decisions on H1):

| Row | Date | Quotation |
| --- | --- | --- |
| #322 item 3 | 2026-12-12 | "T43: keep recorded decisions and quotations; remove inferred statements about what he read; separate contemporaneous decisions from present retrospective interpretation; no invented approvals." And: "Do not interpret these instructions as approval of unsupported inferred statements." |
| #342 | 2026-12-13 | "Prioritize the T43 handoff gap ... prepare the missing official Tech Lead-to-QA handoff note using the original dated evidence ... Do not invent or backdate my decision." |

**What is not recorded:** no decision about the H1 report itself (its content, its acceptance, or whether QA should proceed). The chain's closure is accepted in #202 ("I accept the reported closures of T43 ..."). The audit and the earlier review packet agree (`drafts/G4-SAAD-REVIEW-PACKET.md` section 3.2: "No decision about the H1 report itself is recorded").

---

# Part B. Retrospective documentation (written 2026-12-13)

Everything below was written on 2026-12-13 from Part A. It is not a record of any December event, not Saad's decision, and says nothing about what he read.

## B.1 Summary of H1 (facts from Part A only)

The Tech Lead delivered the scripted opponent `baseline-disguise` with failing tests first, baseline-4 pinned unchanged, and a report that disclosed the hosted-build gap itself. QA reproduced that gap and rejected on it (criterion 5); the chain then ran Bug Fix → QA, Evaluation Specialist and Gate 3, and was closed. The official repository holds no Tech Lead → QA handoff note for T43 (audit `b7b5cee`, row 11; `G4-SAAD-DRAFTS2` report `5fe54c8`), and no decision of Saad's on the H1 report is recorded.

## B.2 Course-format limits (checked 2026-12-13)

The tool accepts `from: tech` and `to: qa` (see the validation result in `reports/G4-T43-HANDOFF-tech-lead.md`). It does not represent H2 and H3 (they name `bug-fix`). The G4 floor counts a chain of three roles with two handoffs, each with the student's decision; this draft supplies the H1 note with its Student decision field **blank**.

## B.3 PROPOSED Student decision for H1 (built only from the quotations in A.4; for Saad to edit, sign or strike)

Every sentence cites its source. A blank marks where no recorded words exist; the proposal does not fill it.

> **PROPOSED, NOT A DECISION. Not signed.**
>
> I chose T43 as the G4 three-role chain (#218: "Use T43 (Recommended)"). The routing it ran, Tech Lead to QA to Bug Fix to QA, is the routing I approved in ARCH-2 (#187: "I approve ARCH-2 at b4f1d12, subject to the following adjustments").
>
> The purpose I set for the disguise specialist, and so the standard for this handoff, is the one I recorded in #194: "Do not require the disguise specialist to outperform baseline-4 universally. Its primary purpose is to introduce meaningful strategic diversity into PPO training."
>
> After QA's rejection I asked that the chain be kept whole (#194: "Preserve the complete Tech Lead → QA → Bug Fix → QA handoff chain [...] This is a genuine example of the friction that motivated the Bug Fix Agent and may be useful G4 production evidence"), and I accepted the reported closure of T43 (#202: "I accept the reported closures of T43, T44, M2 and M3").
>
> My decision on the Tech Lead's report (da00e71) itself: [BLANK. No recorded words. Saad to write, or to leave this handoff without one.]
>
> Whether the report's disclosure of the hosted-build gap changes how I view this handoff: [BLANK. No recorded words.]
>
> What I would change about this handoff, if anything: [BLANK. No recorded words.]
>
> Date of this statement: [BLANK. To be the day Saad signs; it is not 2026-12-02.]

Alternative, if he prefers no new statement: leave the Student decision field of the official note blank and cite only the recorded rows in A.4 (the note already cites them under Evidence).

## B.4 Open for Saad

1. Sign, edit or strike B.3, or leave the field blank.
2. Whether the official note should be pushed at all (official pushes need his approval; nothing has been pushed to the official repository).
3. The note's `date` is 2026-12-13, the day it was written. If he signs later, the Student decision section carries its own date, not the front matter.
