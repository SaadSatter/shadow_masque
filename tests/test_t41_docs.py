"""T41: the pre-seal fixes from the Gate 2 review of T28-prep (F2) and the documents that carry
decisions #181 to #183."""

from __future__ import annotations

from pathlib import Path

from evaluation import suite

ROOT = Path(__file__).resolve().parent.parent
FINAL = (ROOT / "docs/final/orchestration/proposals/T28-prep-final.md").read_text()
RETRAIN = (ROOT / "docs/final/orchestration/proposals/T28-retrain.md").read_text()
POLICY = (ROOT / "docs/final/RL_POLICY.md").read_text()


def test_the_run_manifest_names_the_168_sight_reading_of_d1_not_the_59_room_reading():
    text = suite.DECISIONS_IN_FORCE["D1_on_screen"]
    assert "4 columns and 1 row" in text and "room" not in text


def test_seat_b_ledge_mirrors_are_documented_as_a_screening_limitation():
    for doc in (FINAL, RETRAIN):
        assert "no seat-B ledge mirrors" in doc
    assert "screening limitation" in FINAL.lower()


def test_final_proposal_defines_cap_floor_and_success_separately():
    for needle in ("Wall-clock cap: 5,100 s", "Minimum useful progress", "Successful completion",
                   "A normal end before the cap is not a", "stop_reason"):
        assert needle in FINAL, needle
    assert "failure if the floor is met" in FINAL


def test_final_proposal_no_longer_asks_for_the_encoder_diff_and_policy_doc_describes_it():
    assert "done in T41" in FINAL
    for needle in ("view_left", "view_top", "INVALID_FOR_ENCODER", "encoder_valid", "stop_reason"):
        assert needle in POLICY, needle


def test_retrain_criterion_3_points_at_the_frozen_rule():
    section7 = RETRAIN.split("## 7. Acceptance criteria")[1].split("## 8.")[0]
    assert "frozen rule is PROTOCOL.md 3.3" in section7
    assert "wins minus losses not below baseline-4" not in section7
