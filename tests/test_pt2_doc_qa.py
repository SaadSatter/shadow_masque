"""QA doc tests for PT-2-DOC (#234). Documents only; no heldout access."""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LABEL = "Measured under the previous combat rule (before R-V22a, #228)"
LABELLED = [
    "docs/final/orchestration/reports/TR-2-I-ml-agent.md",
    "docs/final/orchestration/proposals/TR-2-intervention.md",
    "docs/final/MACROS.md",
    "docs/final/RL_POLICY.md",
]
IMPACT = ROOT / "docs/final/PT2_IMPACT.md"
H7 = ROOT / "docs/final/orchestration/proposals/H7-authorisation-package.md"


def _t(p):
    return (ROOT / p).read_text()


def test_labels_present_and_point_to_impact():
    for p in LABELLED:
        t = _t(p)
        assert LABEL in t, p
        assert "docs/final/PT2_IMPACT.md" in t, p


def test_impact_required_elements():
    t = IMPACT.read_text()
    for needle in [
        "19 of 408", "391 / 10 / 7", "147 / 10 / 3", "R-V22a",
        "from move frame 7", "standing and running", "Guards are unchanged",
        "Parry is kept", "#232", "T44", "f1b3c13", "37.0", "38.5",
        "cluster", "Unchanged aggregate outcomes do NOT show",
    ]:
        assert needle in t, needle


def test_impact_does_not_claim_criteria_hold():
    t = IMPACT.read_text()
    for m in re.finditer(r"criteria (still|therefore|thus) (hold|pass)", t, re.I):
        assert "NOT" in t[max(0, m.start() - 40):m.start()], "unnegated claim"
    assert "No criterion has been re-evaluated" in t


def test_h7_disclosures_7_to_9():
    t = H7.read_text()
    for needle in [
        "\n7. Rule change after development evidence",
        "trained under earlier combat rules", "R-V22a", "f1b3c13",
        "weights, observations and legal action interface are unchanged",
        "environment dynamics", "completed before H7 execution",
        "\n8. Presentation", "\n9. Access", "must descend from f1b3c13",
        "items 1 to 9",
    ]:
        assert needle in t, needle


def test_only_additions_no_deleted_lines_in_labelled_docs():
    # base afddd45 is the scroll tip the brief names; skip when unavailable
    r = subprocess.run(["git", "cat-file", "-e", "afddd45"], cwd=ROOT, capture_output=True)
    if r.returncode:
        import pytest
        pytest.skip("afddd45 not in clone")
    d = subprocess.run(
        ["git", "diff", "--numstat", "afddd45", "HEAD", "--"] + LABELLED,
        cwd=ROOT, capture_output=True, text=True).stdout.split("\n")
    for line in filter(None, d):
        add, dele, path = line.split("\t")
        assert dele == "0", path


def test_scope_no_heldout_or_rule_files_touched():
    r = subprocess.run(["git", "cat-file", "-e", "afddd45"], cwd=ROOT, capture_output=True)
    if r.returncode:
        import pytest
        pytest.skip("afddd45 not in clone")
    names = subprocess.run(["git", "diff", "--name-only", "afddd45", "3d4e86c"],
                           cwd=ROOT, capture_output=True, text=True).stdout.split()
    assert names and all(n.startswith("docs/") for n in names)
    assert not any("heldout" in n for n in names)
