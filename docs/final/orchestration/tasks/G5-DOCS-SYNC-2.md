# G5-DOCS-SYNC-2: README quick fix (Saad, 2026-12-18)

Saad (verbatim): "Just remove the limitations that are explicitly written, it will confuse the grader. Just make sure there is note on how to start the game using cloudflare or how to play it using the github pages. Just make that quick fix"

Scope: course repo root README.md only (columbia-university-ai-games/final-saadsatter, main dd176460). No game/ file, no dev change.

1. Remove these explicit caveat statements from the G5 section:
   - line 18 parenthetical "(the live page reported build `fc7b14e1` when this README was written; it is rebuilt from development `main`)";
   - line 35 bullet "No instructor approval of Gold or of any post-Gold change is recorded ...";
   - line 39 ", with what was and was not tested";
   - line 63 sentences from "The live page reports build `fc7b14e1`..." to "...(no rebuild was run)."
   Keep the TR-3/TR-4 factual evaluation results (Saad's earlier requirement; removing them would misstate results). Do not add new claims.
2. Add a short, prominent "How to start playing" block near the top of the G5 section with two options:
   (a) GitHub Pages: open https://saadsatter.github.io/shadow_masque/ (Tutorial, Baseline and AI play in the browser, no install);
   (b) Your own server with Cloudflare: install cloudflared (`brew install cloudflared`, no account), clone, `cd game`, `uv run --extra online python -m server`, share the printed public URL (or `--lan` on the same Wi-Fi). Use only commands already in the README / ONLINE_PLAY.md.
Markdown only; branch docs/G5-DOCS-SYNC-2; open PR; no merge, tags, releases, server or tunnel.
Report: docs/final/orchestration/reports/G5-DOCS-SYNC-2.md on dev branch task/G5-DOCS-SYNC-2 (based on this brief), with before/after text.
