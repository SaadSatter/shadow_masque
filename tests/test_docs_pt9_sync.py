"""DOCS-PT9: the help text and the rule map match the final duel mechanics (text only, no engine)."""

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def _rules() -> dict:
    node = shutil.which("node")
    if node is None:
        pytest.skip("node not installed")
    code = "process.stdout.write(JSON.stringify(require(%s).HELP.rules))" % json.dumps(str(ROOT / "web" / "keys.js"))
    out = subprocess.run([node, "-e", code], capture_output=True, text=True, check=True).stdout
    return {r["id"]: r["text"].lower() for r in json.loads(out)}


def test_help_text_states_the_final_mechanics():
    r = _rules()
    assert "careful step is not safe" in r["spikes"] and "immune" in r["guards"]
    assert "2 hearts" in r["guards"] and "12 frames" in r["guards"]
    assert "one time in four" in r["knockdowns"] and "cannot be hurt by a sword" in r["knockdowns"]
    assert "next room" in r["hearts"]
    assert "last open cell" in r["gates"]
    assert "pick up a dropped sword" in r["disguise"]
    assert "one clean hit" not in r["guards"] and "careful step onto spikes is safe" not in r["spikes"]


def test_rule_map_has_concrete_ids_for_pt4_to_pt7():
    text = (ROOT / "docs" / "RULE_SOURCE_MAP.md").read_text()
    for n in range(49, 62):
        assert re.search(r"^\| R-V%d \(was R-V-PT" % n, text, re.M), n
    assert not re.search(r"^\| R-V-PT", text, re.M)
    assert "placeholder id" not in text.split("R-V55")[1][:200]


def test_versus_spec_and_gdd_no_longer_say_one_hit_downs_a_guard():
    spec = (ROOT / "docs" / "final" / "VERSUS_SPEC.md").read_text()
    assert "a guard has **2 hearts**" in spec and "R-V16a" in spec
    gdd = (ROOT / "docs" / "final" / "GDD.md").read_text()
    assert "Update 2026-12-08 (DOCS-PT9" in gdd
    assert (ROOT / "docs" / "final" / "orchestration" / "TECH_DEBT.md").is_file()
