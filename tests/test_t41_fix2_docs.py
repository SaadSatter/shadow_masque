"""T41-fix2 (Gate 2 notes N1 and N3): the 4-win minimum is a parsed `H7_*` constant of PROTOCOL.md
3.3, and the claim wording is the approved one. Written before the doc edits.

`tests/test_t41_h7_decision.py` (existing, not edited here) parses the block with a strict
`NAME = number` regex and so cannot list the new line; the new line carries a trailing note so
that test keeps seeing exactly its five. This file parses all six and cross-checks the prose.
"""

from __future__ import annotations

import re
from pathlib import Path

from evaluation import h7_decision as D

ROOT = Path(__file__).resolve().parent.parent
PROTOCOL_PATH = ROOT / "docs/final/evaluation/PROTOCOL.md"
FINAL_PATH = ROOT / "docs/final/orchestration/proposals/T28-prep-final.md"

CLAIM = "not collapsing relative to baseline-4 on 8 unseen start configurations of the known map"
FORBIDDEN = ("beats", "navigates", "reads the screen")

MODULE = {"H7_N_STARTS": D.N_STARTS, "H7_N_GAMES": D.N_GAMES,
          "H7_FAIL_UPPER_BELOW": D.FAIL_UPPER_BELOW,
          "H7_ACCEPT_LOWER_AT_LEAST": D.ACCEPT_LOWER_AT_LEAST,
          "H7_ACCEPT_MIN_WINS": D.ACCEPT_MIN_WINS,
          "H7_STRATUM_MIN_STARTS": D.STRATUM_MIN_STARTS}


def section(text: str) -> str:
    return text[text.index("### 3.3"):text.index("## 4. Freeze rule")]


def parsed_constants(text: str) -> dict[str, float]:
    block = re.search(r"```\n(H7_N_STARTS.*?)```", section(text), re.S).group(1)
    return {k: float(v) for k, v in
            re.findall(r"^(H7_[A-Z_]+) = ([0-9.]+)(?:[ \t].*)?$", block, re.M)}


def drift(text: str) -> list[str]:
    """What disagrees between the document and the module (empty when they agree)."""
    out = []
    consts = parsed_constants(text)
    if set(consts) != set(MODULE):
        out.append(f"constants {sorted(consts)} != {sorted(MODULE)}")
    for k, v in MODULE.items():
        if consts.get(k) != float(v):
            out.append(f"{k}: document {consts.get(k)} module {v}")
    # The prose states the minimum as well; it must say the same number as the block.
    said = {int(n) for n in re.findall(r"\*\*at least (\d+) wins\*\*", section(text))}
    if said != {D.ACCEPT_MIN_WINS}:
        out.append(f"prose minimum wins {said} != {D.ACCEPT_MIN_WINS}")
    return out


def test_the_block_lists_the_win_minimum_and_every_constant_equals_the_module():
    text = PROTOCOL_PATH.read_text()
    assert parsed_constants(text)["H7_ACCEPT_MIN_WINS"] == 4.0
    assert drift(text) == []


def test_a_prose_only_change_to_the_four_is_caught():
    text = PROTOCOL_PATH.read_text()
    mutated = text.replace("**at least 4 wins**", "**at least 3 wins**")
    assert mutated != text
    assert any("prose minimum" in d for d in drift(mutated))


def test_a_block_only_change_to_the_four_is_caught():
    text = PROTOCOL_PATH.read_text()
    mutated = re.sub(r"(H7_ACCEPT_MIN_WINS = )4", r"\g<1>5", text)
    assert mutated != text
    assert any("H7_ACCEPT_MIN_WINS" in d for d in drift(mutated))


def test_dropping_the_line_from_the_block_is_caught():
    text = PROTOCOL_PATH.read_text()
    mutated = re.sub(r"^H7_ACCEPT_MIN_WINS = .*\n", "", text, flags=re.M)
    assert mutated != text
    assert drift(mutated)


def _paragraphs(text: str):
    return [p for p in re.split(r"\n\s*\n", text)]


def test_the_approved_claim_wording_is_in_both_documents():
    for path in (PROTOCOL_PATH, FINAL_PATH):
        assert CLAIM in " ".join(path.read_text().split()), path.name


def test_the_forbidden_claims_appear_only_as_prohibitions():
    for path in (PROTOCOL_PATH, FINAL_PATH):
        for para in _paragraphs(path.read_text()):
            flat = " ".join(para.split()).lower()
            for word in FORBIDDEN:
                if word in flat:
                    assert "never" in flat, (path.name, word)
    # the prohibition itself is written down in both
    for path in (PROTOCOL_PATH, FINAL_PATH):
        flat = " ".join(path.read_text().split()).lower()
        assert all(w in flat for w in FORBIDDEN), path.name
