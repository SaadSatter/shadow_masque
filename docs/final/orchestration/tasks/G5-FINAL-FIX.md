# G5-FINAL-FIX: minor release-readiness fixes from G5-FINAL-AUDIT

Owner: tech-lead (docs only), then QA. Base: g5/closure at this commit. Branch: task/G5-FINAL-FIX.
Authority: Saad 2026-12-17 "Option B ... 3. Approved" (DECISIONS-2026-12-17.md, last section). Audit: reports/G5-FINAL-AUDIT.md.

Two commits, in order:
1. Content:
   - FINAL_PLAYTEST_LOG.md header: approved by Saad (v1.0); drop "subject to the independent rubric review". Note in the
     P05 section that the GitHub Pages sessions took place before PR #108 was merged (Saad, before 7:27 p.m. ET Dec 17).
   - RELEASE_NOTES_G5.md, G5_REPLAY_AND_INSTALL.md, STATUS.md top block, G5-READINESS: G5 game build stays 851241a
     (Saad, option B). State that PR #108 (dev main 4d6b6ac, merged 2026-12-18T00:27Z) changed the GitHub Pages site
     afterwards (live build fc7b14e1) and is not part of G5; #109 and #110 deferred. AAR, log and tracker no longer
     "pending": cite their commits. Fill or clearly mark the final-PR CI row as "recorded after merge".
   - Proposed submission URL: https://github.com/columbia-university-ai-games/final-saadsatter/releases/tag/g5-final
2. Links: repin every link to the Final Playtest Log / tracker README / replay doc that points at 4d06f01c or another
   older draft (in docs/final/AAR.md, link targets only, no prose change; and elsewhere) to commit 1's hash.
Verify all touched links resolve. No gameplay, no AAR prose. Report reports/G5-FINAL-FIX-tech-lead.md, push (no force).
