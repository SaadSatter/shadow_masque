"""INT-P2 QA: observation surface unchanged vs 8babd41; guard hearts stay private."""
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
BASE = "8babd41"


@pytest.mark.parametrize("rel", ["pop/observation.py", "pop/interface.py"])
def test_observation_and_interface_sources_identical_to_8babd41(rel):
    r = subprocess.run(["git", "diff", "--quiet", BASE, "HEAD", "--", rel], cwd=ROOT)
    if r.returncode not in (0, 1):
        pytest.skip("base commit not available")
    assert r.returncode == 0, rel


def test_guard_snapshot_has_no_private_or_heart_keys():
    from pop.guards import Guard
    import inspect
    src = inspect.getsource(Guard.snapshot)
    assert 'startswith("_")' in src
    assert not [f for f in Guard.__dataclass_fields__ if "heart" in f and not f.startswith("_")]
