---
handoff_id: HO-G5-DOCS-SYNC-2-tech-lead
task_id: G5-DOCS-SYNC-2
date: 2026-12-18
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/G5-DOCS-SYNC-2.md@c97df710
source_branch: docs/G5-DOCS-SYNC-2 (course repo)
source_commit: 72a2fb5867e7e1d3ea30bb4e89611e10d7daccea
reviewed_commit: n/a
verdict: n/a
scope: course root README.md only; PR https://github.com/columbia-university-ai-games/final-saadsatter/pull/31 (base main dd176460)
next_action: QA checks the diff is README-only and the quoted text matches
student_decision_required: no
---

# G5-DOCS-SYNC-2: tech-lead report

Status: done

## Work completed
Edited root README.md of the course repo on branch docs/G5-DOCS-SYNC-2 (one commit, 72a2fb58, 6 insertions, 4 deletions). Opened PR #31; not merged. No tag, release, server or tunnel. TR-3/TR-4 evaluation results kept.

## Paths
Course repo: README.md only. Dev repo: this report only.

## Before / after
1. Line 18, before: `**Play in the browser (no install):** <https://saadsatter.github.io/shadow_masque/> (the live page reported build `fc7b14e1` when this README was written; it is rebuilt from development `main`). Online multiplayer is not hosted for you (see below).`
   After (new block):
   ```
   ### How to start playing

   1. **GitHub Pages (no install):** open <https://saadsatter.github.io/shadow_masque/>. Tutorial, Baseline and AI play run in the browser.
   2. **Your own server with Cloudflare (for Human vs Human):** install cloudflared once (`brew install cloudflared`, no account needed), clone this repository, then `cd game` and run `uv run --extra online python -m server`. Share the public URL it prints, or add `--lan` to play on the same Wi-Fi. See [`ONLINE_PLAY.md`](game/docs/final/ONLINE_PLAY.md).
   ```
2. Line 35 bullet removed: "No instructor approval of Gold or of any post-Gold change is recorded in this repository's Gate decisions issue."
3. Line 39, before: "Full instructions, with what was and was not tested: [...]". After: "Full instructions: [...]".
4. Line 63, removed: "The live page reports build `fc7b14e1`, while the archive's web zip is `d97d98f3`. [`RELEASE_NOTES_G5.md`] attributes the difference to the online-lobby setting that the zip omits; this was not independently reproduced (no rebuild was run)." Kept: "No tag has been moved. The full SHA-256 values and the identity checks are in [`RELEASE_NOTES_G5.md`] section 0."

## Acceptance criteria to evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Four caveats removed | yes | `grep fc7b14e1 README.md` returns nothing |
| 2 | Start-playing block with Pages and Cloudflare, existing commands only | yes | commands copied from existing README / ONLINE_PLAY.md text |
| 3 | README only, no merge | yes | `git diff --stat`: README.md only; PR #31 open |

## Tests run
Not run: documentation-only change to the course repo; dev repo code untouched.

## Findings
- [minor] The "Online multiplayer: run your own server" paragraph (line ~51) still says "Nothing is hosted for you" and describes the web zip lacking an online server. Left as is (not in the brief's list); Saad may judge it a limitation too.
- Same limitation wording remains in game/ docs (RELEASE_NOTES_G5.md, G5_REPLAY_AND_INSTALL.md), out of scope.
