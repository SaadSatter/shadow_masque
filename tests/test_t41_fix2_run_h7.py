"""T41-fix2 (Gate 2 notes N3 and N4): the post-seal H7 run CLI, `tools/eval/run_h7.py`.

Written before the module. Everything runs on a SYNTHETIC sealed file in a temp directory. Nothing
here reads, generates or seals the real H7 (`evaluation/heldout/H7*` does not exist and no test
may create it), and no policy weights are trained or changed; the shipped weights file is only
read, to check that it is refused.

What the CLI must do: verify the sealed file against the manifest hash before parsing it; refuse a
policy with `encoder_valid = False`; play policy versus baseline-4 and the baseline-4 reference on
the same 16 games in one call; hand the rows to `evaluation.h7_decision.decide` unchanged; write
per-game rows, the decision and the strata; and refuse a second run for the same policy and file.
"""

from __future__ import annotations

import hashlib
import json
import warnings
from pathlib import Path

import pytest

from evaluation import SCHEMA_VERSION, h7_decision, spec, suite
from tools.eval import run_h7 as R

CLEAN = {"commit": "a" * 40, "dirty": False}


# ---- a synthetic sealed file ---------------------------------------------------------------------
def _cells():
    ground = [(r, 2, c) for r in (5, 1) for c in range(10) if spec._floor_ok(r, 2, c)]
    ledge = [(r, row, c) for r in (5, 1) for row in (0, 1) for c in range(10) if spec._floor_ok(r, row, c)]
    return ground, ledge


def synthetic_h7(frames: int = 60, n_ground: int = 3) -> dict:
    ground, ledge = _cells()
    starts = []
    for k in range(8):
        if k < n_ground:
            a, b = (5, 2, (0, 1, 2, 4, 5, 6, 7, 8)[k], 1), (1, 2, (1, 2, 3, 4, 5, 6, 8, 9)[k], -1)
        else:
            a, b = (*ledge[k][:3], 1), (1, 2, 1 + k % 5, -1)
        starts.append({"id": f"h7-{k + 1}", "rivals": {"A": list(a), "B": list(b)},
                       "hearts": {"A": 3, "B": 3}, "disguised": {"A": False, "B": False},
                       "guards": {}})
    return {"schema": SCHEMA_VERSION + "/scenarios", "split": "heldout",
            "scenarios": [{"id": "H7", "name": "H7 (synthetic)", "kind": "fight",
                           "definition": "synthetic test file", "duration_frames": frames,
                           "params": {"win_against": "either"}, "starts": starts}]}


def seal(tmp_path: Path, raw: dict | None = None, name: str = "H7.json"):
    raw = raw if raw is not None else synthetic_h7()
    f = tmp_path / name
    f.write_text(json.dumps(raw, indent=1) + "\n")
    m = tmp_path / "H7.manifest.json"
    m.write_text(json.dumps({"file": name, "sha256": hashlib.sha256(f.read_bytes()).hexdigest()}))
    return f, m


class Stub:
    """A policy-kind seat that always waits, with the attributes the CLI reads."""
    kind = "policy"

    def __init__(self, valid: bool = True, errors: int = 0):
        self.name = "stub"
        self.version = "stub"
        self.weights_sha256 = "s" * 64
        self.errors = errors
        self.policy_macro = type("PM", (), {"net": type("N", (), {"encoder_valid": valid})()})()

    def reset(self, seed):
        pass

    def decide(self, observation, legal):
        return "WAIT"

    def policy_errors(self):
        return self.errors


def kwargs(tmp_path, **over):
    f, m = (over.pop("h7_path"), over.pop("manifest_path")) if "h7_path" in over else seal(tmp_path)
    base = dict(h7_path=f, manifest_path=m, ledger_path=tmp_path / "ledger.jsonl",
                out_dir=tmp_path / "run", policy_key="k" * 64, policy_factory=Stub,
                seed_key=suite.DRY_RUN_KEY, key_id=suite.DRY_RUN_KEY_ID, git=CLEAN)
    base.update(over)
    return base


# ---- a fake trial runner: scripted results per (start, config) ---------------------------------
def fake_runner(results: dict, log: list | None = None, errors: int = 0, abort=None, ledger=None):
    """`results[(start_id, config)] = ('win'|'draw'|'loss')` seen from seat A of that config."""
    flip = {"win": "loss", "loss": "win", "draw": "draw"}

    def run(trial, out_dir, **kw):
        if ledger is not None:
            log.append(("ledger_lines_at_first_game", len(Path(ledger).read_text().splitlines())
                        if Path(ledger).exists() else 0))
        if log is not None:
            log.append((trial.start_id, trial.config))
        if abort is not None and abort(trial):
            raise RuntimeError("simulated crash")
        a = results.get((trial.start_id, trial.config), "draw")
        row = {"row_id": trial.row_id, "start_id": trial.start_id, "config": trial.config,
               "aborted": False, "abort_reason": None,
               "outcome": {"result_A": a, "result_B": flip[a]},
               "seats": {"A": {"policy_errors": errors if trial.config == "MvS" else None},
                         "B": {"policy_errors": errors if trial.config == "SvM" else None}}}
        return row
    return run


def all_results(policy_wl: tuple[int, int], ref="draw"):
    """Policy: `wins` games won then `losses` lost, the rest drawn, spread over 16 games. The
    reference plays the same 16 games and draws them all unless told otherwise."""
    wins, losses = policy_wl
    out, i = {}, 0
    for k in range(1, 9):
        for seat in "AB":
            res = "win" if i < wins else "loss" if i < wins + losses else "draw"
            i += 1
            cfg = "MvS" if seat == "A" else "SvM"
            out[(f"h7-{k}", cfg)] = res if seat == "A" else {"win": "loss", "loss": "win", "draw": "draw"}[res]
    return out


# ---- verification of the sealed file --------------------------------------------------------------
def test_a_file_that_does_not_match_the_manifest_is_refused_before_any_game(tmp_path):
    kw = kwargs(tmp_path)
    kw["h7_path"].write_text(kw["h7_path"].read_text() + " ")          # one byte after the seal
    log: list = []
    with pytest.raises(R.H7Error, match="hash"):
        R.run_h7(**kw, trial_runner=fake_runner({}, log))
    assert log == [] and not kw["ledger_path"].exists()


def test_a_missing_manifest_or_file_is_refused(tmp_path):
    kw = kwargs(tmp_path)
    kw["manifest_path"].unlink()
    with pytest.raises(R.H7Error):
        R.run_h7(**kw, trial_runner=fake_runner({}))
    kw = kwargs(tmp_path / "x") if (tmp_path / "x").mkdir() is None else None
    kw["h7_path"].unlink()
    with pytest.raises(R.H7Error):
        R.run_h7(**kw, trial_runner=fake_runner({}))


def test_the_file_must_be_eight_free_starts(tmp_path):
    raw = synthetic_h7()
    raw["scenarios"][0]["starts"].pop()                                   # 7 starts
    f, m = seal(tmp_path, raw)
    with pytest.raises(R.H7Error, match="8"):
        R.run_h7(**kwargs(tmp_path, h7_path=f, manifest_path=m), trial_runner=fake_runner({}))
    raw = synthetic_h7()
    raw["scenarios"][0]["starts"][0]["other_controller"] = "wait"         # a forced stand-in
    f, m = seal(tmp_path / "b" if (tmp_path / "b").mkdir() is None else tmp_path, raw)
    with pytest.raises(R.H7Error, match="other_controller"):
        R.run_h7(**kwargs(tmp_path, h7_path=f, manifest_path=m), trial_runner=fake_runner({}))


# ---- the policy ------------------------------------------------------------------------------------
def test_a_policy_with_an_invalid_encoder_is_refused_and_does_not_use_the_claim(tmp_path):
    kw = kwargs(tmp_path, policy_factory=lambda: Stub(valid=False))
    log: list = []
    with pytest.raises(R.H7Error, match="encoder"):
        R.run_h7(**kw, trial_runner=fake_runner({}, log))
    assert log == [] and not kw["ledger_path"].exists()


def test_the_shipped_old_weights_are_refused_by_the_loader():
    from agents.rl.policy import SHIPPED_SHA256, SHIPPED_WEIGHTS
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        with pytest.raises(R.H7Error, match="encoder"):
            R.load_policy(SHIPPED_WEIGHTS, SHIPPED_SHA256)


def test_a_policy_that_is_not_a_policy_seat_is_refused(tmp_path):
    class NotPolicy(Stub):
        kind = "scripted"
    with pytest.raises(R.H7Error):
        R.run_h7(**kwargs(tmp_path, policy_factory=NotPolicy), trial_runner=fake_runner({}))


# ---- the run ----------------------------------------------------------------------------------------
def test_sixteen_policy_games_and_the_same_sixteen_for_the_reference_in_one_call(tmp_path):
    log: list = []
    rep = R.run_h7(**kwargs(tmp_path), trial_runner=fake_runner(all_results((8, 8)), log))
    games = [x for x in log if x[0] != "ledger_lines_at_first_game"]
    assert len(games) == 32
    assert sorted(c for _, c in games).count("MvS") == 8 and sorted(c for _, c in games).count("SvM") == 8
    assert [c for _, c in games].count("SvS") == 16
    assert {s for s, _ in games} == {f"h7-{k}" for k in range(1, 9)}
    assert len(rep["policy_games"]) == 16 and len(rep["reference_games"]) == 16
    assert {(g["start"], g["subject_seat"]) for g in rep["policy_games"]} == \
           {(g["start"], g["subject_seat"]) for g in rep["reference_games"]}


def test_the_decision_is_decide_called_unchanged_on_those_rows(tmp_path, monkeypatch):
    seen = {}
    real = h7_decision.decide

    def spy(policy_games, reference_games, strata=None):
        seen["args"] = (policy_games, reference_games, strata)
        return real(policy_games, reference_games, strata)
    monkeypatch.setattr(h7_decision, "decide", spy)
    rep = R.run_h7(**kwargs(tmp_path), trial_runner=fake_runner(all_results((8, 8))))
    pol, ref, strata = seen["args"]
    assert pol == rep["policy_games"] and ref == rep["reference_games"]
    assert strata is not None and set(strata.values()) <= {"ground", "ledge"}
    assert rep["decision"] == real(pol, ref, strata)


def test_the_cli_does_not_reimplement_the_rule():
    src = Path(R.__file__).read_text()
    for needle in ("wilson", "ACCEPT_MIN_WINS", "FAIL_UPPER_BELOW", "real_generate"):
        assert needle not in src, needle


@pytest.mark.parametrize("wl,expected", [((8, 8), "ACCEPT"), ((3, 13), "FAIL"), ((0, 0), "INCONCLUSIVE"),
                                         ((7, 9), "INCONCLUSIVE")])
def test_outcomes_follow_the_rule(tmp_path, wl, expected):
    rep = R.run_h7(**kwargs(tmp_path), trial_runner=fake_runner(all_results(wl)))
    assert rep["decision"]["outcome"] == expected


def test_a_policy_error_fails_the_run(tmp_path):
    rep = R.run_h7(**kwargs(tmp_path), trial_runner=fake_runner(all_results((8, 8)), errors=1))
    assert rep["decision"]["outcome"] == "FAIL" and "policy_error" in rep["decision"]["reasons"]


def test_a_crashed_game_is_an_aborted_row_and_fails_the_run(tmp_path):
    rep = R.run_h7(**kwargs(tmp_path), trial_runner=fake_runner(
        all_results((8, 8)), abort=lambda t: t.start_id == "h7-2" and t.config == "SvM"))
    assert rep["decision"]["outcome"] == "FAIL"
    assert [g["result"] for g in rep["policy_games"]].count("aborted") == 1


def test_strata_follow_the_four_start_rule(tmp_path):
    rep = R.run_h7(**kwargs(tmp_path), trial_runner=fake_runner(all_results((8, 8))))
    strata = rep["decision"]["strata"]
    assert strata["ground"]["starts"] == 3 and strata["ground"]["claim"] == "insufficient sample, no claim"
    assert strata["ledge"]["starts"] == 5 and strata["ledge"]["claim"] == "reported"
    # with 4 ground starts the stratum is reported
    f, m = seal(tmp_path / "g" if (tmp_path / "g").mkdir() is None else tmp_path, synthetic_h7(n_ground=4))
    rep = R.run_h7(**kwargs(tmp_path / "g", h7_path=f, manifest_path=m),
                   trial_runner=fake_runner(all_results((8, 8))))
    assert rep["decision"]["strata"]["ground"]["claim"] == "reported"


def test_the_files_written_hold_rows_the_decision_and_the_strata(tmp_path):
    kw = kwargs(tmp_path)
    R.run_h7(**kw, trial_runner=fake_runner(all_results((8, 8))))
    out = json.loads((kw["out_dir"] / "h7_results.json").read_text())
    assert len(out["policy_games"]) == 16 and len(out["reference_games"]) == 16
    assert out["decision"]["outcome"] in ("FAIL", "ACCEPT", "INCONCLUSIVE")
    assert {"wins", "draws", "losses"} <= set(out["decision"]) and "strata" in out["decision"]
    assert out["header"]["h7_sha256"] == json.loads(kw["manifest_path"].read_text())["sha256"]
    assert out["header"]["policy_key"] == "k" * 64 and out["header"]["commit"] == CLEAN["commit"]


# ---- the ledger ---------------------------------------------------------------------------------------
def test_the_claim_is_written_before_the_first_game(tmp_path):
    log: list = []
    kw = kwargs(tmp_path)
    R.run_h7(**kw, trial_runner=fake_runner({}, log, ledger=kw["ledger_path"]))
    assert log[0] == ("ledger_lines_at_first_game", 1)


def test_a_second_run_for_the_same_policy_and_file_is_refused(tmp_path):
    kw = kwargs(tmp_path)
    R.run_h7(**kw, trial_runner=fake_runner(all_results((8, 8))))
    log: list = []
    with pytest.raises(R.H7Error, match="already"):
        R.run_h7(**kwargs(tmp_path, out_dir=tmp_path / "run2"), trial_runner=fake_runner({}, log))
    assert log == [] and len(kw["ledger_path"].read_text().splitlines()) == 1


def test_an_aborted_run_still_used_its_claim(tmp_path):
    kw = kwargs(tmp_path)

    def boom(trial, out_dir, **k):
        raise KeyboardInterrupt
    with pytest.raises(KeyboardInterrupt):
        R.run_h7(**kw, trial_runner=boom)
    with pytest.raises(R.H7Error, match="already"):
        R.run_h7(**kwargs(tmp_path), trial_runner=fake_runner({}))


def test_the_ledger_is_checked_before_the_tree_so_the_refusal_says_why(tmp_path):
    kw = kwargs(tmp_path)
    R.run_h7(**kw, trial_runner=fake_runner({}))
    with pytest.raises(R.H7Error, match="already"):
        R.run_h7(**kwargs(tmp_path, git={"commit": "a" * 40, "dirty": True}),
                 trial_runner=fake_runner({}))


def test_a_different_policy_is_refused_after_the_sealed_evaluation_is_consumed(tmp_path):
    """Decision #203 (E1-I-T2): the first claim consumes the sealed evaluation (D6); a different
    policy is refused and writes no second claim line."""
    R.run_h7(**kwargs(tmp_path), trial_runner=fake_runner({}))
    log: list = []
    with pytest.raises(R.H7Error, match="second claim"):
        R.run_h7(**kwargs(tmp_path, policy_key="z" * 64, out_dir=tmp_path / "run2"),
                 trial_runner=fake_runner({}, log))
    assert log == []
    assert len((tmp_path / "ledger.jsonl").read_text().splitlines()) == 1


def test_a_dirty_or_unknown_tree_is_refused_and_recorded_without_using_the_claim(tmp_path):
    for git in ({"commit": "a" * 40, "dirty": True}, {"commit": "unknown", "dirty": None}):
        kw = kwargs(tmp_path, git=git)
        with pytest.raises(R.H7Error):
            R.run_h7(**kw, trial_runner=fake_runner({}))
        assert not kw["ledger_path"].exists()
    assert len((tmp_path / "ledger.refusals.jsonl").read_text().splitlines()) == 2


# ---- the real engine on the synthetic file --------------------------------------------------------
def test_real_games_on_the_synthetic_file_run_to_a_decision(tmp_path):
    """32 real 60-frame duels (a stub policy that waits, against the real baseline-4)."""
    rep = R.run_h7(**kwargs(tmp_path))
    assert len(rep["policy_games"]) == 16
    assert all(g["result"] != "aborted" for g in rep["policy_games"] + rep["reference_games"])
    assert rep["decision"]["outcome"] in ("FAIL", "ACCEPT", "INCONCLUSIVE")
    assert rep["decision"]["n_games"] == 16


def test_main_refuses_without_weights_and_never_defaults_to_the_old_ones(tmp_path):
    with pytest.raises(SystemExit):
        R.main([])                                    # --weights and --sha256 are required
