"""E1-I (decision #202), written before the code: the run_h7 one-claim guard (D6), BL-4
(specialists registered for dev and validation, refused for H7) and the 'symmetry reference' wording.

Everything runs on a synthetic sealed file in tmp_path. No real H7 or ledger is opened.
"""

from __future__ import annotations

import json

import pytest

from evaluation import controllers
from tests.test_t41_fix2_run_h7 import fake_runner, kwargs, seal
from tools.eval import run_h7 as R

TOKEN = {"authorised_by": "Saad Satter", "date": "2026-12-04",
         "disclosure": "earlier claim for key k... was INCONCLUSIVE; disclosed with this claim",
         "weights_sha256": "b" * 64, "decision_id": 151}     # E1-I-T2 (#203): strict token; sealed hash added per file


def strict_token(tmp_path, path, **over):
    sealed = json.loads((tmp_path / "H7.manifest.json").read_text())["sha256"]
    path.write_text(json.dumps({**TOKEN, "sealed_sha256": sealed, **over}))
    return path


def first_claim(tmp_path, key="k" * 64):
    kw = kwargs(tmp_path, policy_key=key)
    R.run_h7(**kw, trial_runner=fake_runner({}))
    return kw


# ---- D6: one H7 claim per sealed file ------------------------------------------------------------
def test_a_second_claim_with_another_weights_hash_is_refused(tmp_path):
    first_claim(tmp_path)
    log: list = []
    with pytest.raises(R.H7Error, match="second claim"):
        R.run_h7(**kwargs(tmp_path, policy_key="b" * 64, out_dir=tmp_path / "r2"),
                 trial_runner=fake_runner({}, log))
    assert log == []
    assert len((tmp_path / "ledger.jsonl").read_text().splitlines()) == 1     # no new claim line


def test_the_refusal_requires_disclosure_of_the_earlier_result(tmp_path):
    first_claim(tmp_path)
    with pytest.raises(R.H7Error) as exc:
        R.run_h7(**kwargs(tmp_path, policy_key="b" * 64, out_dir=tmp_path / "r2"),
                 trial_runner=fake_runner({}))
    msg = str(exc.value)
    assert "disclose" in msg and "earlier result" in msg and "k" * 16 in msg


def test_the_refusal_is_recorded_beside_the_ledger(tmp_path):
    first_claim(tmp_path)
    with pytest.raises(R.H7Error):
        R.run_h7(**kwargs(tmp_path, policy_key="b" * 64, out_dir=tmp_path / "r2"),
                 trial_runner=fake_runner({}))
    assert "second claim" in (tmp_path / "ledger.refusals.jsonl").read_text()


def test_the_same_key_is_still_told_already_run_even_with_a_token(tmp_path):
    first_claim(tmp_path)
    tok = tmp_path / "token.json"
    strict_token(tmp_path, tok)
    with pytest.raises(R.H7Error, match="already run"):
        R.run_h7(**kwargs(tmp_path, out_dir=tmp_path / "r2"), second_claim_token_path=tok,
                 trial_runner=fake_runner({}))


def test_an_owner_token_allows_a_second_claim_and_the_ledger_says_so(tmp_path):
    first_claim(tmp_path)
    tok = tmp_path / "token.json"
    strict_token(tmp_path, tok)
    R.run_h7(**kwargs(tmp_path, policy_key="b" * 64, out_dir=tmp_path / "r2"), second_claim_token_path=tok,
             trial_runner=fake_runner({}))
    lines = [json.loads(x) for x in (tmp_path / "ledger.jsonl").read_text().splitlines()]
    assert len(lines) == 2 and lines[1]["second_claim"] is True
    assert lines[1]["earlier_runs"] == [lines[0]["run_id"]]
    assert lines[1]["owner_token"]["authorised_by"] == "Saad Satter"


@pytest.mark.parametrize("content", ["", "not json", "[]", json.dumps({"authorised_by": "x"}),
                                     json.dumps({**TOKEN, "disclosure": " "}),
                                     json.dumps({**TOKEN, "date": ""})])
def test_an_empty_or_incomplete_token_does_not_count(tmp_path, content):
    first_claim(tmp_path)
    tok = tmp_path / "token.json"
    tok.write_text(content)
    with pytest.raises(R.H7Error, match="second claim"):
        R.run_h7(**kwargs(tmp_path, policy_key="b" * 64, out_dir=tmp_path / "r2"),
                 second_claim_token_path=tok, trial_runner=fake_runner({}))


def test_a_missing_token_file_does_not_count(tmp_path):
    first_claim(tmp_path)
    with pytest.raises(R.H7Error, match="second claim"):
        R.run_h7(**kwargs(tmp_path, policy_key="b" * 64, out_dir=tmp_path / "r2"),
                 second_claim_token_path=tmp_path / "nope.json", trial_runner=fake_runner({}))


def test_a_claim_on_a_different_sealed_file_is_not_a_second_claim(tmp_path):
    first_claim(tmp_path)
    other = tmp_path / "other"
    other.mkdir()
    kw = kwargs(other, policy_key="b" * 64, ledger_path=tmp_path / "ledger.jsonl")
    kw["out_dir"] = tmp_path / "r3"
    raw = json.loads(kw["h7_path"].read_text())
    raw["scenarios"][0]["duration_frames"] = 61            # a different sealed file, a different SHA
    f, m = seal(other, raw)
    kw.update(h7_path=f, manifest_path=m)
    R.run_h7(**kw, trial_runner=fake_runner({}))
    assert len((tmp_path / "ledger.jsonl").read_text().splitlines()) == 2


def test_the_default_token_path_is_outside_the_evaluator_dirs():
    # an untracked file under evaluation/ or tools/eval/ would make the tree dirty (decision #64)
    rel = R.DEFAULT_OWNER_TOKEN.relative_to(R.ROOT).as_posix()
    assert not rel.startswith(("evaluation/", "tools/eval/"))


# ---- BL-4 ----------------------------------------------------------------------------------------
@pytest.mark.parametrize("name", ["baseline-disguise", "baseline-weapon"])
def test_the_specialists_are_registered_as_scripted_controllers(name):
    c = controllers.build("scripted", name=name)
    assert c.kind == "scripted" and c.name == name
    d = controllers.describe(c)
    assert d["provider"] == "N/A" and d["version"].startswith("source:")
    assert controllers.build("scripted", name=name) is not c           # fresh per trial


def test_the_default_scripted_controller_is_unchanged():
    assert controllers.build("scripted").name == "versus-baseline"
    assert controllers.make_scripted("versus-baseline").name == "versus-baseline"


def test_the_specialists_are_labelled_dev_and_validation_only():
    assert set(controllers.SPECIALISTS) == {"baseline-disguise", "baseline-weapon"}
    for n in controllers.SPECIALISTS:
        assert controllers.check_dev_opponent(n) == n
    with pytest.raises(ValueError):
        controllers.check_dev_opponent("baseline-unknown")


@pytest.mark.parametrize("name", ["baseline-disguise", "baseline-weapon", "baseline-4+noise"])
def test_h7_refuses_the_specialists_and_noise(tmp_path, name):
    with pytest.raises(controllers.H7OpponentError):
        controllers.check_h7_opponent(name)
    log: list = []
    kw = kwargs(tmp_path)
    with pytest.raises(R.H7Error, match="baseline-4 only"):
        R.run_h7(**kw, opponent=name, trial_runner=fake_runner({}, log))
    assert log == [] and not kw["ledger_path"].exists()       # refused before the claim


def test_h7_accepts_baseline_4_by_default(tmp_path):
    assert controllers.check_h7_opponent("versus-baseline") == "versus-baseline"
    R.run_h7(**kwargs(tmp_path), trial_runner=fake_runner({}))


# ---- symmetry reference --------------------------------------------------------------------------
def test_the_report_calls_the_reference_a_symmetry_reference(tmp_path):
    rep = R.run_h7(**kwargs(tmp_path), trial_runner=fake_runner({}))
    note = rep["symmetry_reference"]
    assert "symmetry reference" in note["label"] and "matched reference" not in json.dumps(note)
    assert "one game" in note["text"] and rep["header"]["reference_label"] == "symmetry reference"


def test_the_decision_is_unchanged_by_the_new_wording(tmp_path):
    from evaluation import h7_decision
    rep = R.run_h7(**kwargs(tmp_path), trial_runner=fake_runner({}))
    again = h7_decision.decide(rep["policy_games"], rep["reference_games"], rep["strata"])
    assert {k: rep["decision"][k] for k in again} == again


def test_the_report_carries_the_supplement_after_the_decision(tmp_path):
    rep = R.run_h7(**kwargs(tmp_path), trial_runner=fake_runner({}))
    sup = rep["supplement"]
    assert sup["decider"] == "sealed Wilson interval on score/16 (unchanged)"
    assert sup["start_level"]["n_starts"] == 8
    assert "approximate sensitivity summary" in sup["cluster_wilson"]["label"]
    saved = json.loads((tmp_path / "run" / "h7_results.json").read_text())
    assert "supplement" in saved


def test_the_printed_line_uses_the_new_wording():
    import inspect
    src = inspect.getsource(R.main)
    assert "symmetry reference wins-minus-losses" in src and "matched reference" not in src
