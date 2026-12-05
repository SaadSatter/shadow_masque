"""QA gate tests for INSTR-1 (decision #220): one authoritative identity policy."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORCH = ROOT / "docs/final/orchestration"
POLICY = ORCH / "AGENT_IDENTITY_POLICY.md"
DECISIONS = ORCH / "DECISIONS-2026-11-28.md"
REFERRERS = [
    ROOT / "CLAUDE.md",
    ORCH / "README.md",
    ORCH / "COURSE_ROLE_MAP.md",
    *sorted((ORCH / "agents").glob("*.md")),
]
# files that must point at the policy after INSTR-1 (r1 included)
MUST_REFERENCE = [
    ROOT / "CLAUDE.md",
    ORCH / "README.md",
    ORCH / "COURSE_ROLE_MAP.md",
    *[ORCH / "agents" / n for n in (
        "orchestrator.md", "requirements-auditor.md", "qa.md", "tech-lead.md",
        "evaluation-specialist.md", "telemetry-analyst.md", "ml-agent.md",
        "bug-fix.md")],
]


def _flat(text):
    return re.sub(r"\s+", " ", text)


def test_policy_quotes_match_decision_220_exactly():
    policy = _flat(POLICY.read_text())
    decision = _flat(DECISIONS.read_text())
    quotes = re.findall(r'"([^"]+)"', policy)
    assert len(quotes) >= 9
    for q in quotes:
        assert q in decision, q


def test_every_instruction_file_references_policy():
    for f in MUST_REFERENCE:
        assert "AGENT_IDENTITY_POLICY.md" in f.read_text(), f


def test_policy_text_not_duplicated_elsewhere():
    policy = _flat(POLICY.read_text())
    quotes = re.findall(r'"([^"]+)"', policy)
    for f in REFERRERS:
        body = _flat(f.read_text())
        for q in quotes:
            assert q not in body, (f, q)


def test_no_counter_language_in_instruction_files():
    bad = re.compile(
        r"does not count toward|count (yourself|the evaluation)|"
        r"counts as a formal|formal course role|formal production role",
        re.I)
    for f in REFERRERS:
        assert not bad.search(f.read_text()), f


def test_policy_links_resolve():
    for f in MUST_REFERENCE:
        for m in re.finditer(r"`((?:\.\./)*AGENT_IDENTITY_POLICY\.md)`", f.read_text()):
            assert (f.parent / m.group(1)).resolve().exists(), (f, m.group(1))
