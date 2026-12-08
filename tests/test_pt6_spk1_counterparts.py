"""PT-6-impl-r2 (#271): one spike-aware counterpart per historical competence check, PENDING.

Each counterpart is the same test, same statistic and procedure, run with the `-spk1` bots
(`POP_SPK1_COUNTERPART=1`, see tests/conftest.py). Bars come from the final re-measurement (#270), which
has not happened, so every counterpart is `xfail(run=False)`: it is reported as xfailed, never as a pass.
To measure one now (not a result, no bar is claimed):

    POP_SPK1_COUNTERPART=1 uv run pytest -q -p no:cacheprovider "<historical node id>"
"""
from __future__ import annotations

import pytest

from tests.conftest import PRE_PT6_HISTORY


@pytest.mark.xfail(run=False, strict=False,
                   reason="PENDING BAR: spike-aware (-spk1) counterpart of a historical competence check; "
                          "bars come from the final re-measurement (#270); not yet measured")
@pytest.mark.parametrize("historical_id", sorted(PRE_PT6_HISTORY))
def test_spk1_counterpart_pending_bar(historical_id):
    raise AssertionError("pending: run with POP_SPK1_COUNTERPART=1 on " + historical_id)
