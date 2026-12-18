# G5 closure: read-only audit brief (2026-12-17)

Saad's request (2026-12-17, his G5 closure instructions, summarised; quotes in quotation marks):
G5 final submission, deadline **December 18, 2026, 7:00 p.m.** "We are closing the project, not beginning
another development cycle." Saad states as student-provided facts: assume the original Gold release is
approved for now; he approved all post-Gold changes; QA verified them; the website reflects them; post-Gold
work = bug fixes, tutorial mode, additional selectable baselines, multiple TR-4 rival versions.
"Do not fabricate a formal approval record." "Complete the initial readiness report and stop for my approval
before making repository changes."

G5 requirements (from Saad):
- End-to-end playable game with deployed in-game agents, archived as a release another person can run from
  replay instructions.
- Approved `gold` tag preserved; any corrective release under its own tag with patch, tests, and approval in
  the Gate decisions issue (course repo issue #1).
- CI evidence; deterministic fallback working when the model is unavailable.
- AAR in six parts of GDF Reader 5.7: Process; Production; Team & Communication; Tech & Tools;
  Playtesting & QA; Top Three Lessons (first five: went right / went wrong / learned). Accounts for the whole
  agent team and decisions Saad kept as Executive Producer and Creative Director.
- Final Playtest Log: hypotheses, consent, anonymous observations, build/config versions, changes,
  verification, future recommendations; three classmates' Gold builds Saad played; showcase feedback on his.
  P04 was played against the spike-aware baseline, not the trained rival.
- Production tracker exported into `tracker/`.
- Final submission link to the release in the official repo, AAR and Playtest Log included or linked.

Repos: development https://github.com/SaadSatter/shadow_masque (main 851241a);
official https://github.com/columbia-university-ai-games/final-saadsatter (main 291978a, game under `game/`).
Known: tags `gold`, `gold-controls-panel`, `gold-end-screen` in both repos; GitHub Releases exist only in the
dev repo. Post-Gold dev PRs this session: #103/#104 TUT-1, #105 SPK-DEATH (Default rename), #106 AI3 + TR-4,
#107 WEB-PARITY; course PRs #23–#26. STATUS.md is stale (top block 2026-12-15).

Rules for every worker on this brief:
- **Read-only.** Do not commit, push, tag, comment, open issues/PRs, or edit any tracked file in either repo.
  Write your report ONLY to the path named in your prompt under
  /private/tmp/claude-501/s/307667917809/scratchpad/g5/ (Saad has not yet approved repo changes).
- Clone/inspect the course repo with `gh` or `git` into the scratchpad if needed; never edit Saad's checkout.
- No training, no evaluations, no paid calls, no gameplay runs beyond reading existing evidence.
- Cite every claim to a file+line, commit, tag, PR, issue or run id. Say "not found" plainly. Never invent
  dates, consent, participants, approvals, results or Saad's reflections.
