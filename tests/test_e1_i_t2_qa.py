"""E1-I-T2 Gate 1 (QA) probes for the strict second-claim token. Synthetic tmp files only."""

from __future__ import annotations

import json
import os

import pytest

from tests.test_e1_i_t2 import FIRST, SECOND, THIRD, decisions, first_claim, second, token
from tests.test_t41_fix2_run_h7 import fake_runner, kwargs
from tools.eval import run_h7 as R


def ledger(tmp_path):
    return (tmp_path / "ledger.jsonl").read_text().splitlines()


def test_consumed_token_renamed_back_is_refused(tmp_path):
    first_claim(tmp_path)
    tok = token(tmp_path)
    second(tmp_path, tok)
    (consumed,) = list(tmp_path.glob("tok.json.consumed-*"))
    os.replace(consumed, tok)                                    # put it back under the live name
    with pytest.raises(R.H7Error, match="already run"):          # same weights: refused before the token
        second(tmp_path, tok, out="r3")
    assert len(ledger(tmp_path)) == 2


def test_token_for_one_candidate_cannot_authorise_a_third_candidate(tmp_path):
    first_claim(tmp_path)
    tok = token(tmp_path)
    log: list = []
    with pytest.raises(R.H7Error, match="second claim"):
        second(tmp_path, tok, key=THIRD, log=log)
    assert log == [] and tok.exists() and len(ledger(tmp_path)) == 1


def test_a_reused_token_is_refused_as_used(tmp_path):
    first_claim(tmp_path)
    tok = token(tmp_path)
    body = tok.read_text()
    second(tmp_path, tok)
    tok.write_text(body)                                         # byte-identical copy, same digest
    with pytest.raises(R.H7Error):
        second(tmp_path, tok, key=SECOND, out="r3")
    assert len(ledger(tmp_path)) == 2


def test_original_claim_line_is_byte_identical_after_a_second_claim(tmp_path):
    first_claim(tmp_path)
    before = ledger(tmp_path)[0]
    second(tmp_path, token(tmp_path))
    assert ledger(tmp_path)[0] == before


def test_the_second_claim_line_carries_the_token_digest_and_ids(tmp_path):
    first_claim(tmp_path)
    second(tmp_path, token(tmp_path))
    row = json.loads(ledger(tmp_path)[1])
    assert len(row["owner_token"]["sha256"]) == 64 and row["owner_token"]["decision_id"] == "204"
    assert row["owner_token"]["weights_sha256"] == SECOND


@pytest.mark.parametrize("over", [{"decision_id": True}, {"decision_id": -1}, {"decision_id": 205},
                                  {"decision_id": "²"}, {"decision_id": ""}, {"weights_sha256": 5},
                                  {"sealed_sha256": "Z" * 64}, {"authorised_by": " "}])
def test_malformed_or_unrecorded_fields_are_refused_and_nothing_is_consumed(tmp_path, over):
    first_claim(tmp_path)
    tok = token(tmp_path, **over)
    log: list = []
    with pytest.raises(R.H7Error, match="second claim"):
        second(tmp_path, tok, log=log)
    assert log == [] and tok.exists() and len(ledger(tmp_path)) == 1
    assert not list(tmp_path.glob("tok.json.consumed-*"))


@pytest.mark.parametrize("content", ["[]", "null", "5", "\x00", "{"])
def test_non_object_token_content_is_refused(tmp_path, content):
    first_claim(tmp_path)
    tok = tmp_path / "tok.json"
    tok.write_text(content)
    with pytest.raises(R.H7Error, match="second claim"):
        second(tmp_path, tok)
    assert tok.exists() and len(ledger(tmp_path)) == 1


def test_a_directory_as_token_is_refused_not_a_crash(tmp_path):
    first_claim(tmp_path)
    d = tmp_path / "tokdir"
    d.mkdir()
    with pytest.raises(R.H7Error, match="second claim"):
        second(tmp_path, d)


def test_a_dirty_tree_refusal_leaves_the_token_in_place(tmp_path):
    first_claim(tmp_path)
    tok = token(tmp_path)
    with pytest.raises(R.H7Error, match="clean tree"):
        R.run_h7(**kwargs(tmp_path, policy_key=SECOND, out_dir=tmp_path / "r2",
                          git={"commit": "abc", "dirty": True}),
                 second_claim_token_path=tok, decision_files=decisions(tmp_path),
                 trial_runner=fake_runner({}))
    assert tok.exists() and len(ledger(tmp_path)) == 1


def test_a_failed_claim_write_puts_the_token_back(tmp_path, monkeypatch):
    first_claim(tmp_path)
    tok = token(tmp_path)

    def boom(*a, **k):
        raise OSError("disk")
    monkeypatch.setattr(R, "_append", boom)
    with pytest.raises(OSError):
        second(tmp_path, tok)
    assert tok.exists() and len(ledger(tmp_path)) == 1


def test_symlinked_token_cannot_be_replayed_via_its_target(tmp_path):
    first_claim(tmp_path)
    real = token(tmp_path)
    link = tmp_path / "link.json"
    link.symlink_to(real)
    second(tmp_path, link)
    with pytest.raises(R.H7Error):                               # the target still exists: reuse is refused
        second(tmp_path, real, out="r3")
    assert len(ledger(tmp_path)) == 2


def test_the_default_token_path_does_not_exist_and_no_cli_flag_names_a_token():
    assert not R.DEFAULT_OWNER_TOKEN.exists()
    assert not hasattr(R, "read_owner_token")
    assert "token" not in R.build_parser().format_help().lower()
