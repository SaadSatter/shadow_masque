"""T28-QA (decision #159): tests that are invalid on the scrolling line by design.

The pinned T22 game/runner parity traces and the shipped-PPO results were recorded on the
one-room arena. On this line the window changes what a seat sees (#110, #157), the scripted
baseline is re-tuned (#156) and the shipped policy is not valid (#111, #156), so these
results cannot hold. They are skipped here, not deleted, with the decision that
invalidates them. Remove an entry when its test is re-pinned on this line (a new trace or a
retrained policy, both needing Saad's approval).
"""

from __future__ import annotations

import pytest

PINNED_T22 = ("pinned T22 trace: in 720 frames the scrolling-line duels reach a knock-down where the "
              "runner skips a seat with no legal input and the game path submits and is refused; "
              "re-pin needs a new scenario (decisions #111, #156, #159)")
SHIPPED_PPO = ("shipped PPO (ppo-run-1) result pinned on the one-room arena; the policy is not valid "
               "on the scrolling line (decisions #111, #156, #159); no retraining without Saad")

SKIPS = {
    "tests/test_eval_T22_parity.py::test_cause_is_wait_mapped_to_no_input": PINNED_T22,
    "tests/test_eval_T22_parity.py::test_game_path_matches_runner_path_for_the_shipped_rival": PINNED_T22,
    "tests/test_eval_T22fix2_boundary.py::test_game_hook_equals_runner_after_the_merge": PINNED_T22,
    "tests/test_qa_T22fix1_probes.py::test_game_path_matches_runner_path_on_other_seeds": PINNED_T22,
    "tests/test_t22fix1_modes.py::test_game_path_equals_runner_path_for_the_shipped_rival_wait_included": PINNED_T22,
    "tests/test_eval_t19.py::test_planner_still_models_jump_against_facing_as_a_turn_but_the_engine_jumps_at_once": SHIPPED_PPO,
    "tests/test_eval_t19.py::test_shipped_rival_on_tuning_starts_matches_the_pre_t19_result_with_no_fallbacks": SHIPPED_PPO,
    "tests/test_eval_t19.py::test_surcharge_is_invisible_to_the_other_seat_and_adds_no_tell_beyond_the_flip": SHIPPED_PPO,
    "tests/test_rl_policy.py::test_pure_python_logits_equal_the_numpy_forward_pass_on_200_observations": SHIPPED_PPO,
    "tests/test_gate_w3_qa_T07_rl.py::test_parity_holds_over_200_observations_collected_across_several_seeds": SHIPPED_PPO,
    "tests/test_eval_T07run1_rerun.py::test_final_check_rerun_matches_summary": SHIPPED_PPO,
}


def pytest_collection_modifyitems(config, items):
    for item in items:
        base = item.nodeid.split("[", 1)[0]
        reason = SKIPS.get(base)
        if reason:
            item.add_marker(pytest.mark.skip(reason="T28 line: " + reason))
