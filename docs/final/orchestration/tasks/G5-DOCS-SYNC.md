# G5-DOCS-SYNC: post-submission documentation consistency correction

Owner request: Saad, 2026-12-18 (pasted in session; summarised here, his words govern).
Class: documentation. Worker: tech-lead, then qa (Gate 1). Gate 2 not required (no AI/eval change). Gate 3: orchestrator.
Not a new release. Stop for Saad's approval before any merge.

## Problem
The course repo root README (columbia-university-ai-games/final-saadsatter, main 8cb8b92, which includes the
merged Retrospective PR #29) still presents G4 as the latest milestone, with stale statements about the deployed
build, release tags and gameplay instructions.

## 1. Audit (write findings in your report)
Verify remote state of both repos: course main and merged G5 (#28) and Retrospective (#29) PRs; all five tags
(gold, gold-controls-panel, gold-end-screen, g5-final, g5-final-v2) and their commits; both published G5 releases
and assets; current deployed browser build; root README.md, game/README.md, game/docs/final/README.md, release
notes and release-alignment docs. List every stale statement (G4 as current, G5 proposed/unpublished, obsolete
gameplay instructions). Separate historical records (leave alone) from live docs (fix).

## 2. Corrections
Course root README: present G5 as the latest completed milestone before the G4 and G2/G3 sections, with:
g5-final and its corrective successor g5-final-v2 (current); deployed browser link (only if verified; otherwise say
how to run it); verified install, play and replay instructions; tutorial, four scripted baseline options and three
learned AI opponent styles; accurate TR-3/TR-4 explanation including evaluation limitations (take wording from
existing committed evidence, do not invent results); G5 deliverables index linking AAR, Final Playtest Log, release
notes, tracker, replay instructions, evidence; Retrospective link; release/tag history marking current vs
superseded; online multiplayer: users run their own server (existing README steps).
Update game/README.md and other live docs only where needed to remove contradictions. Mirror any game/ change into
the dev repo (SaadSatter/shadow_masque) on a matching branch.
Never invent recording links, instructor approvals, evaluation results or release identities.

## 3. Boundaries
Docs only. No tag moved/created/deleted. No change to release artifacts, archives, weights, manifests or runtime
code. Do not edit historical QA/audit reports or Saad-voiced files. No training, evaluation, Cloudflare tunnel or
server left running. No merge, no publish. Work in your own clone/worktree under the scratchpad; branch
docs/G5-DOCS-SYNC in the course repo (and dev repo if needed); open PRs, do not merge.

## 4. Deliverable
Commit your report docs/final/orchestration/reports/G5-DOCS-SYNC.md on dev branch task/G5-DOCS-SYNC (based on this
brief's commit): exact files changed per repo, audit findings, PR URLs, commit SHAs, remaining discrepancies.

## QA (Gate 1) will verify
Every new link resolves; release identities match published releases; install/launch commands match the delivered
build; no contradictory current-release statements remain in live docs; historical evidence intact; full diff is
documentation-only; all tags and release assets unchanged.
