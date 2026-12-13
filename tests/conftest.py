"""T28-QA (decision #159): tests that are invalid on the scrolling line by design.

The pinned T22 game/runner parity traces and the shipped-PPO results were recorded on the
one-room arena. On this line the window changes what a seat sees (#110, #157), the scripted
baseline is re-tuned (#156) and the shipped policy is not valid (#111, #156), so these
results cannot hold. They are skipped here, not deleted, with the decision that
invalidates them. Remove an entry when its test is re-pinned on this line (a new trace or a
retrained policy, both needing Saad's approval).
"""

from __future__ import annotations

import os

import pytest

PINNED_T22 = ("legacy SHIPPED_* (ppo-run-1) fixture on the runner side while the game side loads TR-2 "
              "(RIVAL_*); superseded by tests/test_t22_tr2_parity.py (decisions #111, #156, #159, #235)")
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
    "tests/test_eval_T07run1_rerun.py::test_final_check_rerun_matches_summary": SHIPPED_PPO,
}


# PT-6-impl-r2 (#270, precedent #228): 26 competence tests of the HISTORICAL baseline-4, baseline-disguise
# and baseline-weapon. Each test and its bar are unchanged in substance. They are valid only under the
# pre-PT-6 spike rules (the historical bot, byte-unchanged by #268, steps onto spikes that now kill, or is
# pushed onto them). They last held at engine commit 254aab7 (the base of task/PT-6-impl, before
# 66c3624 made any grounded rival on a spike cell die). The spike-aware `-spk1` bots get their own bars
# from the final re-measurement. Keyed by full node id, so a new parametrisation is never skipped silently.
PRE_PT6_ENGINE = "254aab7"
PRE_PT6_HISTORY = frozenset({
    "tests/test_versus_baseline.py::test_baseline_beats_wait_and_random_in_most_duels_on_tuning_starts[WaitController]",
    "tests/test_versus_baseline.py::test_baseline_beats_wait_and_random_in_most_duels_on_tuning_starts[RandomController]",
    "tests/test_versus_baseline.py::test_baseline_beats_wait_and_random_in_most_duels_on_held_out_starts[WaitController]",
    "tests/test_versus_baseline.py::test_baseline_beats_wait_and_random_in_most_duels_on_held_out_starts[RandomController]",
    "tests/test_versus_baseline.py::test_from_the_default_start_the_baseline_reaches_rooms_4_and_5_and_gets_a_uniform",
    "tests/test_versus_baseline.py::test_the_baseline_does_not_die_to_a_lone_guard_from_a_guard_room_start[4]",
    "tests/test_versus_baseline.py::test_the_baseline_does_not_die_to_a_lone_guard_from_a_guard_room_start[5]",
    "tests/test_versus_baseline.py::test_baseline_beats_wait_and_random_on_lower_tuning_starts[WaitController]",
    "tests/test_versus_baseline.py::test_baseline_beats_wait_and_random_on_lower_tuning_starts[RandomController]",
    "tests/test_gate_t05_eval_baseline.py::test_gate_t05_eval_baseline_survives_a_guard_room_start[4]",
    "tests/test_gate_t05_eval_baseline.py::test_gate_t05_eval_baseline_survives_a_guard_room_start[5]",
    "tests/test_gate_t05_fix1_qa_probes.py::test_qa_fix1_independent_random_start_sweep_beats_the_opponent[WaitController]",
    "tests/test_gate_t05_fix1_qa_probes.py::test_qa_fix1_default_start_vs_wait",
    "tests/test_gate_t05_qa_probes.py::test_qa_baseline_never_needs_a_fallback_over_randomised_duels_in_every_room",
    "tests/test_gate_t05_qa_probes.py::test_qa_baseline_is_a_pure_function_of_its_observation_stream_over_a_full_duel[2-WaitController-starts1]",
    "tests/test_gate_t05_qa_probes.py::test_qa_baseline_beats_random_in_most_duels_from_both_seats_and_swapped_starts",
    "tests/test_gate_t05_qa_probes.py::test_qa_baseline_does_not_lose_to_a_wait_controller_by_fighting_a_guard[4-mine0-theirs0-False]",
    "tests/test_gate_t05_qa_probes.py::test_qa_baseline_does_not_lose_to_a_wait_controller_by_fighting_a_guard[14-mine1-theirs1-False]",
    "tests/test_gate_t05_qa_probes.py::test_qa_baseline_does_not_lose_to_a_wait_controller_by_fighting_a_guard[16-mine2-theirs2-False]",
    "tests/test_gate_t05_qa_probes.py::test_qa_baseline_does_not_lose_to_a_wait_controller_by_fighting_a_guard[22-mine3-theirs3-False]",
    "tests/test_t43_qa.py::test_same_seed_twice_is_identical_and_seat_swap_mirrors_outcome[B2-b]",
    "tests/test_t43_qa.py::test_same_seed_twice_is_identical_and_seat_swap_mirrors_outcome[B2-c]",
    "tests/test_t43_qa.py::test_same_seed_twice_is_identical_and_seat_swap_mirrors_outcome[F5-b]",
    "tests/test_t44c1_qa.py::test_stuck_runs_full_duration_no_endless_sweep[V7-5-A-b4]",
    "tests/test_t44c1_recovery.py::test_seat_regains_its_sword_after_a_throw[F5La-A-standin]",
    "tests/test_t44c1_recovery.py::test_seat_regains_its_sword_after_a_throw[V7-5-A-b4]",
})


# PT-7-p1-impl (#270, #271 pattern; decisions #248, #250, #251, #264, #273): 4 competence tests of the
# HISTORICAL bots that held at be6afaf (the PT-6 merge) and miss their bar under the PT-7 part 1 rules
# (protected downed body, 25 percent disarm roll). Each test and bar is unchanged in substance. They
# are skipped, never edited. A protected-body-aware sword bot, `baseline-weapon-spk2`, exists for the
# two weapon-bot ids (pending counterparts in test_pt7_p1_spk2_counterparts.py); the disguise bot and
# baseline-4 keep their names and sources (#273 "Sword bot only"), so their two ids have no spk2 twin.
PRE_PT7_ENGINE = "be6afaf"
PRE_PT7_HISTORY = frozenset({
    "tests/test_t43_baseline_disguise.py::test_d1_takes_a_uniform_early_in_every_start",
    "tests/test_t43_baseline_disguise.py::test_duels_it_keeps_the_uniform_on_longer_than_baseline4_and_takes_it_as_often",
    "tests/test_t44c1_qa.py::test_stuck_runs_full_duration_no_endless_sweep[V7-7-B-b4]",
    "tests/test_t44c1_qa.py::test_no_start_has_a_new_sustained_sweep_loop[B]",
})


def pre_pt7_reason(nodeid: str) -> str:
    """Why this id cannot hold under the PT-7 part 1 rules: one line per id."""
    if "t44c1" in nodeid:
        return ("the historical weapon bot sweeps a protected (knocked-down) body, which now does nothing, "
                "so at V7-7 it repeats the sweep far beyond the bound (457 against 150 measured in the "
                "PT-7-p1-prep scratch run); the correction is the new bot baseline-weapon-spk2 (#266 D1b)")
    return ("the comparison is against the historical baseline-4, whose fixed-seed games changed under "
            "protected knockdowns and the disarm roll (D1: it no longer takes a uniform in time; V7: the "
            "two bots tie on disguised share); the disguise bot's own bar compared to it no longer holds")


def pre_pt6_reason(nodeid: str) -> str:
    """Why this id cannot hold under the revised spike rules (#271): one line per id."""
    if "survives_a_guard_room_start[5]" in nodeid or "lone_guard_from_a_guard_room_start[5]" in nodeid:
        return ("the fixture start (room 5, row 2, col 3) is a spike cell: the rival is now placed on it "
                "and dies on frame 1 (R-V-PT6a); spawn on spikes is also rejected for new starts")
    if "t43_qa" in nodeid:
        return ("the seat-swap assertion can only map A to B, so it holds only when the subject wins; the "
                "historical disguise bot now dies on a careful step onto spikes, so the subject loses "
                "(won:B) and its swapped twin wins (won:A), which is the correct mirror")
    if "t44c1" in nodeid:
        return ("the historical weapon bot steps onto spikes that now kill and dies before it has been "
                "armed 30 frames, so the armed-duration bound is not reached")
    return ("the historical baseline-4 / disguise bot, byte-unchanged by #268, takes a careful step onto "
            "spikes, or is pushed onto them by a hit (#264.1), and any grounded rival on a spike cell now "
            "dies; its win/no-fallback/no-death bar therefore no longer holds")


_SPK1_MODE = os.environ.get("POP_SPK1_COUNTERPART") == "1"   # run the same test with the -spk1 bots


def _pre_pt7_marker(nodeid: str):
    if nodeid in PRE_PT7_HISTORY:
        return pytest.mark.skip(reason="valid only under the pre-PT-7 swordplay rules (historical bot, #270, "
                                       f"#271 pattern); last held at engine {PRE_PT7_ENGINE}; "
                                       f"{pre_pt7_reason(nodeid)}")
    return None


def _pre_pt6_marker(nodeid: str):
    if nodeid in PRE_PT6_HISTORY and not _SPK1_MODE:
        return pytest.mark.skip(reason="valid only under the pre-PT-6 spike rules (historical bot, #270, "
                                       f"precedent #228); last held at engine {PRE_PT6_ENGINE}; "
                                       f"{pre_pt6_reason(nodeid)}")
    return None


@pytest.fixture(autouse=True)
def _spk1_counterpart(request, monkeypatch):
    """With POP_SPK1_COUNTERPART=1 the 26 historical tests run unchanged except that the bot factories
    named in their module are the spike-aware ones (same procedure and statistic; used by the pending
    counterparts in test_pt6_spk1_counterparts.py)."""
    if not (_SPK1_MODE and request.node.nodeid in PRE_PT6_HISTORY):
        return
    from agents import spike_aware as SA
    mod = request.module
    for attr, key in (("make_baseline", SA.BASELINE_4), ("make_disguise_baseline", SA.DISGUISE),
                      ("make_weapon_baseline", SA.WEAPON)):
        if hasattr(mod, attr):
            monkeypatch.setattr(mod, attr, _named(SA.FACTORIES[key]))


def _named(factory):
    def make(name=None, *a, **k):
        ctrl = factory()
        if name:
            ctrl.name = name
        return ctrl
    return make


def pytest_collection_modifyitems(config, items):
    for item in items:
        base = item.nodeid.split("[", 1)[0]
        reason = SKIPS.get(base)
        if reason:
            item.add_marker(pytest.mark.skip(reason="T28 line: " + reason))
        marker = _pre_pt6_marker(item.nodeid)
        if marker:
            item.add_marker(marker)
        marker = _pre_pt7_marker(item.nodeid)
        if marker:
            item.add_marker(marker)


@pytest.fixture
def rival_pins(monkeypatch):
    """TR3-DEFAULT (#306): `sm_playtest.install()` (run by `play.main`, `server.__main__.main` and `import web`)
    rebinds three names for the process; this restores them after the test."""
    from agents import modes
    from agents.rl import policy
    for obj, name in ((policy, "RIVAL_WEIGHTS"), (policy, "RIVAL_SHA256"), (modes, "_rl_rival")):
        monkeypatch.setattr(obj, name, getattr(obj, name))


@pytest.fixture
def tr2_rival(rival_pins, monkeypatch):
    """Select TR-2 for one test (`SM_RIVAL=tr2`)."""
    import sm_playtest
    monkeypatch.setenv("SM_RIVAL", "tr2")
    sm_playtest.install()
