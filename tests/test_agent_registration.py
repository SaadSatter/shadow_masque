"""Static check: native agent definitions and the orchestrator allowlist agree.

Why: ARCH-2 added ml-agent and bug-fix but the orchestrator's Agent(...)
allowlist omitted them, so neither could be dispatched until a restart (A2).
Stdlib only; reads files under .claude/ and CLAUDE.md, no network.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AGENTS = ROOT / ".claude" / "agents"
# Lookup-only built-in subagent types the orchestrator may also use.
BUILTIN = {"Explore", "claude-code-guide", "web-fetch"}


def _front_matter(path: Path) -> tuple[dict[str, str], str]:
    text = path.read_text(encoding="utf-8")
    _, fm, body = text.split("---\n", 2)
    fields: dict[str, str] = {}
    for line in fm.splitlines():
        if ":" in line:
            key, _, value = line.partition(":")
            fields[key.strip()] = value.strip()
    return fields, body


def _definitions() -> dict[str, tuple[dict[str, str], str]]:
    return {p.stem: _front_matter(p) for p in sorted(AGENTS.glob("*.md"))}


def _allowlist() -> list[str]:
    tools = _definitions()["orchestrator"][0]["tools"]
    match = re.search(r"Agent\(([^)]*)\)", tools)
    assert match, "orchestrator has no Agent(...) allowlist"
    return [n.strip() for n in match.group(1).split(",") if n.strip()]


def _tool_names(fields: dict[str, str]) -> list[str]:
    # Drop any parenthesised arguments so commas inside them do not split.
    flat = re.sub(r"\([^)]*\)", "", fields["tools"])
    return [t.strip() for t in flat.split(",") if t.strip()]


def test_name_matches_file_stem() -> None:
    for stem, (fields, _) in _definitions().items():
        assert fields.get("name") == stem, stem


def test_every_worker_is_in_orchestrator_allowlist() -> None:
    workers = set(_definitions()) - {"orchestrator"}
    missing = workers - set(_allowlist())
    assert not missing, f"not dispatchable by the orchestrator: {sorted(missing)}"


def test_every_allowlisted_name_has_a_definition() -> None:
    unknown = set(_allowlist()) - BUILTIN - set(_definitions())
    assert not unknown, f"allowlisted without a definition: {sorted(unknown)}"


def test_every_worker_pins_a_model() -> None:
    for stem, (fields, _) in _definitions().items():
        assert fields.get("model", "").startswith("claude-"), stem


def test_no_worker_has_agent_tool() -> None:
    for stem, (fields, _) in _definitions().items():
        if stem != "orchestrator":
            assert "Agent" not in _tool_names(fields), stem


def test_orchestrator_text_names_every_worker() -> None:
    fields, body = _definitions()["orchestrator"]
    text = fields["description"] + body
    for worker in set(_definitions()) - {"orchestrator"}:
        assert worker in text, f"orchestrator definition never names {worker}"


def test_orchestration_procedure_table_names_every_worker() -> None:
    proc = (ROOT / "docs/final/orchestration/agents/orchestrator.md").read_text(
        encoding="utf-8"
    )
    for worker in set(_definitions()) - {"orchestrator"}:
        assert f"| `{worker}` |" in proc, f"worker table lacks {worker}"


def test_claude_md_roles_exist() -> None:
    text = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
    refs = set(re.findall(r"\.claude/agents/([\w-]+)\.md", text))
    assert refs, "no agent definitions referenced"
    for ref in refs:
        assert (AGENTS / f"{ref}.md").is_file(), ref
    # The worker list in the "named worker" row.
    row = next(line for line in text.splitlines() if "A named worker" in line)
    for name in re.findall(r"`([a-z]+(?:-[a-z]+)*)`", row.split("|")[2]):
        assert (AGENTS / f"{name}.md").is_file(), name
