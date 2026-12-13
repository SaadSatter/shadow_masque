"""PT-7 part 1 (#273): pending spk2 counterparts of the two historical weapon-bot competence checks
that moved to old-rules history (tests/conftest.py `PRE_PT7_HISTORY`).

Same test, same statistic, bars unchanged (#270); the bot is `baseline-weapon-spk2`. The bar comes from
the final re-measurement, which has not happened, so each is `xfail(run=False)`: reported as xfailed,
never as a pass. The disguise and baseline-4 ids have no spk2 twin (#273: sword bot only).
"""
from __future__ import annotations

import pytest

SPK2_COUNTERPARTS = (
    "tests/test_t44c1_qa.py::test_stuck_runs_full_duration_no_endless_sweep[V7-7-B-b4]",
    "tests/test_t44c1_qa.py::test_no_start_has_a_new_sustained_sweep_loop[B]",
)


@pytest.mark.xfail(run=False, strict=False,
                   reason="PENDING BAR: baseline-weapon-spk2 counterpart of a historical competence check; "
                          "bars come from the final re-measurement (#270); not yet measured")
@pytest.mark.parametrize("historical_id", SPK2_COUNTERPARTS)
def test_spk2_counterpart_pending_bar(historical_id):
    raise AssertionError("pending: measure " + historical_id + " with baseline-weapon-spk2")


def test_the_pending_ids_are_historical_pre_pt7_ids():
    from tests.conftest import PRE_PT7_HISTORY
    assert set(SPK2_COUNTERPARTS) <= PRE_PT7_HISTORY
