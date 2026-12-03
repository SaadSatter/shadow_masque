"""E1-I-T2 (decision #203, item 2), written before the code: the second-claim authorisation token.

A second claim on one sealed file needs a token that names the exact candidate weights SHA-256 and
the sealed artifact SHA-256, references a recorded decision id, is single use, and is consumed
atomically with the claim line. The original claim and result stay in the ledger. No claim is
authorised now. Synthetic files only: no real H7, ledger or token is opened.
"""

from __future__ import annotations

import json

import pytest

from tests.test_t41_fix2_run_h7 import fake_runner, kwargs
from tools.eval import run_h7 as R

FIRST, SECOND, THIRD = "a" * 64, "b" * 64, "c" * 64


def decisions(tmp_path, ids=(203, 204)):
    f = tmp_path / "DECISIONS-test.md"
    f.write_text("| # | what | words | effect |\n|---|---|---|---|\n"
                 + "".join(f"| {i} | x | y | z |\n" for i in ids))
    return [f]


def first_claim(tmp_path):
    kw = kwargs(tmp_path, policy_key=FIRST)
    R.run_h7(**kw, trial_runner=fake_runner({}))
    return kw


def sealed_sha(tmp_path):
    return json.loads((tmp_path / "H7.manifest.json").read_text())["sha256"]


def token(tmp_path, **over):
    body = {"authorised_by": "Saad Satter", "date": "2026-12-05", "disclosure": "earlier claim disclosed",
            "weights_sha256": SECOND, "sealed_sha256": sealed_sha(tmp_path), "decision_id": 204}
    body.update(over)
    for k in [k for k, v in body.items() if v is None]:
        del body[k]
    p = tmp_path / "tok.json"
    p.write_text(json.dumps(body))
    return p


def second(tmp_path, tok, key=SECOND, out="r2", log=None, **over):
    return R.run_h7(**kwargs(tmp_path, policy_key=key, out_dir=tmp_path / out),
                    second_claim_token_path=tok, decision_files=decisions(tmp_path),
                    trial_runner=fake_runner({}, log), **over)


def test_a_complete_token_allows_one_second_claim_and_records_it(tmp_path):
    first_claim(tmp_path)
    tok = token(tmp_path)
    second(tmp_path, tok)
    lines = [json.loads(x) for x in (tmp_path / "ledger.jsonl").read_text().splitlines()]
    assert len(lines) == 2 and lines[1]["second_claim"] is True
    t = lines[1]["owner_token"]
    assert t["weights_sha256"] == SECOND and t["sealed_sha256"] == sealed_sha(tmp_path)
    assert t["decision_id"] == "204" and len(t["sha256"]) == 64


def test_the_original_claim_and_result_are_preserved(tmp_path):
    first_claim(tmp_path)
    before = (tmp_path / "ledger.jsonl").read_bytes()
    result = (tmp_path / "run" / "h7_results.json").read_bytes()
    second(tmp_path, token(tmp_path))
    assert (tmp_path / "ledger.jsonl").read_bytes().startswith(before)
    assert (tmp_path / "run" / "h7_results.json").read_bytes() == result
    assert (tmp_path / "r2" / "h7_results.json").exists()


@pytest.mark.parametrize("field", ["weights_sha256", "sealed_sha256", "decision_id"])
def test_a_token_missing_a_required_field_is_refused(tmp_path, field):
    first_claim(tmp_path)
    log: list = []
    with pytest.raises(R.H7Error, match="second claim"):
        second(tmp_path, token(tmp_path, **{field: None}), log=log)
    assert log == []
    assert len((tmp_path / "ledger.jsonl").read_text().splitlines()) == 1


@pytest.mark.parametrize("bad", ["short", "G" * 64, "", " ", 5])
def test_a_malformed_hash_is_refused(tmp_path, bad):
    first_claim(tmp_path)
    with pytest.raises(R.H7Error, match="second claim"):
        second(tmp_path, token(tmp_path, weights_sha256=bad))
    with pytest.raises(R.H7Error, match="second claim"):
        second(tmp_path, token(tmp_path, sealed_sha256=bad))


def test_a_token_for_other_weights_is_refused(tmp_path):
    first_claim(tmp_path)
    with pytest.raises(R.H7Error, match="weights"):
        second(tmp_path, token(tmp_path, weights_sha256=THIRD))
    assert len((tmp_path / "ledger.jsonl").read_text().splitlines()) == 1


def test_a_token_for_another_sealed_artifact_is_refused(tmp_path):
    first_claim(tmp_path)
    with pytest.raises(R.H7Error, match="sealed"):
        second(tmp_path, token(tmp_path, sealed_sha256="0" * 64))


def test_upper_case_hashes_in_the_token_are_the_same_hashes(tmp_path):
    first_claim(tmp_path)
    second(tmp_path, token(tmp_path, weights_sha256=SECOND.upper(), sealed_sha256=sealed_sha(tmp_path).upper()))


@pytest.mark.parametrize("decision", [999, "", "abc", None])
def test_an_unrecorded_decision_id_is_refused(tmp_path, decision):
    first_claim(tmp_path)
    with pytest.raises(R.H7Error, match="decision"):
        second(tmp_path, token(tmp_path, decision_id=decision))
    assert len((tmp_path / "ledger.jsonl").read_text().splitlines()) == 1


def test_the_decision_id_may_be_written_with_a_hash_sign(tmp_path):
    first_claim(tmp_path)
    second(tmp_path, token(tmp_path, decision_id="#204"))


def test_a_reused_token_is_refused(tmp_path):
    first_claim(tmp_path)
    tok = token(tmp_path)
    saved = tok.read_bytes()
    second(tmp_path, tok)
    tok.write_bytes(saved)                    # the same bytes put back
    log: list = []
    with pytest.raises(R.H7Error, match="already used"):
        second(tmp_path, tok, key=THIRD, out="r3", log=log)
    assert log == []
    assert len((tmp_path / "ledger.jsonl").read_text().splitlines()) == 2


def test_a_copy_of_a_used_token_under_another_name_is_refused(tmp_path):
    first_claim(tmp_path)
    tok = token(tmp_path)
    saved = tok.read_bytes()
    second(tmp_path, tok)
    other = tmp_path / "other_tok.json"
    other.write_bytes(saved)                                   # same digest, other name
    with pytest.raises(R.H7Error, match="already used"):
        second(tmp_path, other, key=THIRD, out="r3")


def test_the_token_file_is_consumed_with_the_claim_line(tmp_path):
    first_claim(tmp_path)
    tok = token(tmp_path)
    second(tmp_path, tok)
    assert not tok.exists()                                   # taken out of use
    line = json.loads((tmp_path / "ledger.jsonl").read_text().splitlines()[1])
    assert line["owner_token"]["sha256"] and line["status"] == "claimed"


def test_a_refused_second_claim_does_not_consume_the_token(tmp_path):
    first_claim(tmp_path)
    tok = token(tmp_path, weights_sha256=THIRD)
    with pytest.raises(R.H7Error):
        second(tmp_path, tok)
    assert tok.exists()


def test_a_failed_ledger_write_gives_the_token_back(tmp_path, monkeypatch):
    first_claim(tmp_path)
    tok = token(tmp_path)
    saved = tok.read_bytes()

    def boom(path, row):
        raise OSError("disk full")
    monkeypatch.setattr(R, "_append", boom)
    with pytest.raises(OSError):
        second(tmp_path, tok)
    assert tok.read_bytes() == saved


def test_the_same_weights_are_still_told_already_run_with_a_token(tmp_path):
    first_claim(tmp_path)
    with pytest.raises(R.H7Error, match="already run"):
        second(tmp_path, token(tmp_path, weights_sha256=FIRST), key=FIRST)


def test_no_token_means_no_second_claim(tmp_path):
    first_claim(tmp_path)
    with pytest.raises(R.H7Error, match="second claim"):
        second(tmp_path, tmp_path / "nope.json")


def test_the_old_three_field_token_no_longer_authorises(tmp_path):
    first_claim(tmp_path)
    old = tmp_path / "old.json"
    old.write_text(json.dumps({"authorised_by": "Saad Satter", "date": "2026-12-05", "disclosure": "x"}))
    with pytest.raises(R.H7Error, match="second claim"):
        second(tmp_path, old)


def test_the_second_claim_is_also_written_to_the_guard_ledger(tmp_path):
    first_claim(tmp_path)
    guard = tmp_path / "guard.jsonl"
    second(tmp_path, token(tmp_path), guard_ledger_path=guard)
    assert json.loads(guard.read_text().splitlines()[0])["owner_token"]["weights_sha256"] == SECOND


def test_a_token_used_in_the_guard_ledger_is_refused_elsewhere(tmp_path):
    first_claim(tmp_path)
    tok = token(tmp_path)
    saved = tok.read_bytes()
    guard = tmp_path / "guard.jsonl"
    second(tmp_path, tok, guard_ledger_path=guard)
    tok.write_bytes(saved)
    fresh = kwargs(tmp_path, policy_key=SECOND, out_dir=tmp_path / "r4", ledger_path=tmp_path / "fresh.jsonl")
    with pytest.raises(R.H7Error):
        R.run_h7(**fresh, second_claim_token_path=tok, decision_files=decisions(tmp_path),
                 guard_ledger_path=guard, trial_runner=fake_runner({}))


def test_the_refusal_message_names_what_the_token_must_carry(tmp_path):
    first_claim(tmp_path)
    with pytest.raises(R.H7Error) as exc:
        second(tmp_path, tmp_path / "nope.json")
    msg = str(exc.value)
    assert "weights SHA-256" in msg and "sealed" in msg and "decision" in msg and "single-use" in msg


def test_the_default_decision_lookup_reads_the_repository_records():
    """Decision rows in docs/final/orchestration/DECISIONS-*.md (not H7 or the ledger); 151 exists
    on this base."""
    assert R.decision_recorded("151") is True
    assert R.decision_recorded("99999") is False
