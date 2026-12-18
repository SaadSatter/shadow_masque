"""PT-7-p1-eval harness checks: development starts only, the diagnostic reverts find their hunks, labels."""

from pathlib import Path

from evaluation import pt7_p1_eval as E

ROOT = Path(__file__).resolve().parents[1]


def test_scripts_name_no_heldout_path():
    for name in ("pt7_p1_eval.py", "pt7_p1_loops.py", "pt7_p1_probe.py"):
        src = (ROOT / "evaluation" / name).read_text()
        assert "evaluation/heldout" not in src.replace("never opens any held-out", "")
        assert "H7_PATH" not in src and "heldout/" not in src


def test_every_revert_hunk_appears_exactly_once_in_the_engine():
    src = (ROOT / "pop" / "versus.py").read_text()
    # SWEEP-FACE (#347, #349): the sweep block now also needs facing_me. The diagnostic hunk text
    # in evaluation/pt7_p1_eval.py is frozen, so compare against the engine minus that one clause.
    src = src.replace('other.armed and facing_me and other.stance == "low") or other._airborne:',
                      'other.armed and other.stance == "low") or other._airborne:')
    # GUARD-DISARM (#351, R-V07): the disarm gate also requires the defender to be a Rival.
    src = src.replace("isinstance(att, Rival) and isinstance(other, Rival) and other.armed and facing_me\n                        and not other.knocked_down and",
                      "isinstance(att, Rival) and other.armed and facing_me and not other.knocked_down\n                        and")
    for key, (old, new) in E._P.items():
        assert src.count(old) == 1, key
        assert old != new


def test_variants_cover_the_three_part1_hunk_groups():
    assert set(E.VARIANTS["all-reverted"]) == set(E._P)
    assert set(E.VARIANTS["no-protection"]) | set(E.VARIANTS["no-roll"]) | set(E.VARIANTS["no-gate"]) == set(E._P)


def test_bot_table_labels_name_and_version():
    tab = E.bot_table()
    assert tab["wpns2"][:2] == ("baseline-weapon-spk2", "spk2")
    assert tab["wpns3"][:2] == ("baseline-weapon-spk3", "spk3")
    assert tab["b4s1"][1] == "spk1"
