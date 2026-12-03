# H7-INC: H7 exposure incident investigation (requirements-auditor → Gate 3; #202 item 2)

handoff_id: HO-H7-INC-orchestrator · Read-only. Branch `audit/H7-INC` from `experiment/scroll` at 852d1d7. Output only `docs/final/orchestration/reports/H7-INC-audit.md`.

**Saad's words (#202):** "Investigate and document exactly which sealed H7 files E1-P accessed." Determine whether starts, seeds or other configuration details were exposed, whether they influenced the proposal, whether they reached implementation agents, and whether any games or results were generated. "Do not regenerate, modify or execute H7."

**Isolation rule (this brief and your report).** Never open, print, quote, paraphrase or copy the *contents* of `evaluation/heldout/H7*`, `ledger.jsonl` or any tool result that displayed them. Your report must contain no start cell, pair, seed, coordinate or digest prefix beyond what is already public on `main` in this brief. It is an incident record kept apart from every implementation brief.

**Evidence sources:**
1. The E1-P worker transcript: `~/.claude/projects/-Users-saadsatter-Classes-AI-Pract-Building-Games-princeofpersia-reconstruction/cb3e2471-03af-4c1e-a5de-658b7376571d/subagents/agent-a2d19bd423db6a3b4.jsonl`. Parse with a script that prints only `tool_use` inputs (tool name, file path, command) and, for each matching `tool_result`, only its byte/line count and whether it was truncated. Flag every call whose input names `H7`, `heldout`, `ledger` or `run_h7`.
2. Every other subagent transcript in that `subagents/` folder and the E1-P worktree's git history: same scan, to establish whether any implementation agent (tech-lead, ml-agent, bug-fix) touched H7.
3. Containment check, mechanical and silent: a script that loads H7's start identifiers in memory and counts (prints counts only, never values) occurrences in `proposals/E1-revised.md@f05a7ab`, `reports/E1-P-eval.md@f05a7ab`, every file under `docs/final/orchestration/tasks/`, every ML/Tech Lead report and backlog on `main` and on the merged `experiment/scroll`. State that V7 (`validation_b.json`) and H7 may legitimately share nothing; report count = 0 or the file names with nonzero counts.
4. Generated results: was `run_h7` or `h7_decision.decide` invoked; does `ledger.jsonl` differ from `aa2c0dd`; do H7 files hash identically to the seal (`git diff aa2c0dd 852d1d7 -- evaluation/heldout/`, `shasum -a 256`).

**Verdict:** one of CONFINED (read by the independent Evaluation Specialist only, no influence, no games) → propose retaining H7 with a transparent disclosure (draft the disclosure text); or CONTAMINATION SUSPECTED → list evidence and stop. Name exact calls (transcript line numbers), not impressions. No full suite.
