# G5-AAR: verify Saad's AAR roster and evidence links

Owner: tech-lead (docs only), then QA. Base: g5/closure at this commit.
Source: DECISIONS-2026-12-17.md "AAR delivered by Saad (G5-AAR)".
`docs/final/AAR.md` is Saad's own text, committed unchanged at this commit.

Allowed edits to `docs/final/AAR.md`, and ONLY these (Saad's request):
1. Evidence links: replace broad links (folders, whole files, branch names)
   with specific commits, reports (`reports/<T>-<role>.md`), PRs, or
   file#line locators wherever one clearly supports the sentence. Prefer
   permanent links (commit SHA or merged PR) over branch-dependent ones.
2. Agent roster (section 3 "Whole-team accountability" and anywhere agents
   are listed): verify each agent against `.claude/agents/*.md`,
   `.codex/agents/*`, decisions #187, #218, #220 and
   `docs/final/orchestration/g5/B-aar-evidence.md` section 4. Distinguish
   formally configured production agents (tech-lead, qa, ml-agent, bug-fix,
   evaluation-specialist, orchestrator — as the records class them) from
   supporting reviewer roles (requirements-auditor, rules-reviewer, Codex
   pop-rule-reviewer, telemetry-analyst) and from tools/sessions outside the
   chain. Correct factual errors (names, models, counts, classes) only.
3. Do NOT change Saad's sentences, opinions, lessons, tone or structure. If a
   sentence is factually contradicted by the records, do not rewrite it:
   list it in the report with the evidence for Saad to decide.
4. Branch-dependent links (to g5/closure or task branches): list them in the
   report as "update after G5 merge"; do not invent post-merge SHAs.
5. No participant first names; no "Braintrust" wording.

Report `docs/final/orchestration/reports/G5-AAR-tech-lead.md` on branch
`task/G5-AAR` with a table: every link before -> after, every roster change
with its source, every flagged sentence. Commit and push (never force-push).
Docs only; no suite run.
