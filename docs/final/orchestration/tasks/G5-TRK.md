# G5-TRK: tracker export, playtest-issue closure drafts, Final Playtest Log structure

Base: `g5/closure` @ c3f2976. Worker: Tech Lead (documentation). Gate: QA (Gate 1).
Decisions: `DECISIONS-2026-12-17.md` #351, #352, #355, #356 (Saad's words win). Evidence: `g5/C-playtest-evidence.md`,
`g5/B-aar-evidence.md`, `g5/A-release-audit.md`. **No gameplay, AI or test changes.**

Deliver, on branch `task/G5-TRK`:
1. `tracker/`: export of the existing production tracking system covering the whole lifecycle, through
   post-Gold work and G5 closure (#355):
   - REVIEW_LOG as CSV;
   - TRACKER.md tasks as CSV, with the post-Gold rows (TUT-1, TUT-1-c1, BL3, BL3-EVAL-1, SPK-DEATH,
     AI3, WEB-PARITY, G5 tasks) added from REVIEW_LOG and briefs;
   - the PR list and issue list of both repos (`gh pr list` / `gh issue list --state all --json`);
   - the decisions index (#1 to #362);
   - a README explaining the fields and the sources, and a generator script under `tools/tracker/`
     so the export can be regenerated.
   GitHub Projects: the token cannot read projects, and the GraphQL user query shows 0 visible
   projects; no doc references GitHub Projects. Say so, and do not request permissions.
2. `docs/final/orchestration/g5/PT-ISSUE-DRAFTS.md`: one draft comment per PT-1 to PT-7 and PT-9
   (SaadSatter/shadow_masque issues #52-54 and #63-67). Classify each as resolved, accepted
   limitation, deferred, or unresolved defect, with implementation, verification and decision
   evidence. Recommend close or keep open. **Do not post or close anything** (#356).
3. `docs/final/playtest/FINAL_PLAYTEST_LOG.md`, a structure-first draft:
   - per playtest (P01 to P04, the 14 Dec cold-start session as an anonymous code, Saad's post-Gold
     verification sessions from REVIEW_LOG), give hypothesis, consent, anonymous participant id, and
     build/config; then **observations (behaviour) before interpretation**, findings; and a chain
     Observation → Finding → Student decision → Implementation → Verification with links, or the
     resulting decision or recommendation where nothing changed;
   - P04 = `baseline-4-spk1` (2 matches) then TR-3 (3 matches), on the build before SPK-DEATH, with
     the caveat;
   - P02: present the conflict as-is and mark it "pending Saad (#352)"; the telemetry analyst is
     investigating in parallel. P03 and cold-start consent: "pending Saad". Anonymisation is not
     consent;
   - sections for the 3 classmates' Gold builds and for showcase feedback, with every field listed and
     marked "Saad to provide" (#351);
   - an appendix "Unclassified telemetry" for the 5 unexplained 27 Nov rooms, excluded from findings;
   - human playtests separated from automated QA and evaluation;
   - corrections to historical records shown transparently (keep LOG.md as is and link to it).
   Never invent consent, dates, participants, observations or builds.
Run the full suite on a clean tree, commit `docs/final/orchestration/reports/G5-TRK-tech-lead.md`
and push (no force).
