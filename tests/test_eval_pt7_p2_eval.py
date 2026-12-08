"""PT-7-p2-eval harness checks: development starts only, the diagnostic reverts find their hunks, labels."""

import subprocess
from pathlib import Path

import pytest

from evaluation import pt7_p2_eval as E

ROOT = Path(__file__).resolve().parents[1]


def test_scripts_name_no_heldout_path():
    for name in ("pt7_p2_eval.py", "pt7_p2_probe.py"):
        src = (ROOT / "evaluation" / name).read_text()
        assert "evaluation/heldout" not in src.replace("never opens any held-out", "")
        assert "H7_PATH" not in src and "heldout/" not in src


def test_every_revert_hunk_appears_exactly_once_in_its_engine_file():
    for key, hunks in E._H.items():
        for f, old, new in hunks:
            assert (ROOT / f).read_text().count(old) == 1, (key, f)
            assert old != new


def test_variant_names_and_labels():
    assert set(E.VARIANTS) == {"none", "base", "no-hearts", "no-turn", "no-push", "no-stagger", "no-walkback",
                               "all-reverted"}
    tab = E.bot_table()
    assert tab["wpns4"][:2] == ("baseline-weapon-spk4", "spk4")
    assert tab["wpns3"][:2] == ("baseline-weapon-spk3", "spk3")
    assert tab["b4s1"][1] == "spk1"


def test_the_installed_engine_is_untouched_when_the_module_is_only_imported():
    # importing the harness (argv[1] != "run") installs no variant: the candidate files keep their guard hearts
    import pop.guards as G
    assert hasattr(G, "GUARD_HEARTS")


def test_the_engine_files_are_not_edited_by_the_variants():
    out = subprocess.run(["git", "status", "--porcelain", "--", "pop"], cwd=ROOT, capture_output=True, text=True)
    assert out.stdout.strip() == ""
