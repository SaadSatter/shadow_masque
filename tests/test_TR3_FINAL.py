"""TR3-FINAL (#293): the final manifest pins the RC4 control, C7 wording, the ungated kicker cell. No games, no training."""
import copy
import hashlib
import json
import re
from pathlib import Path

import pytest

from evaluation import tr3_criteria as C
from evaluation import tr3_thresholds as TH

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "evaluation/results/TR3-CRITERIA"
RC4 = RES / "tr2_control_rc4.jsonl"
RC4_SHA = "846b67a4945d6def8ea5b1ccbccfb2b57a41c9a2e60efb02e79e0ece8c61f3cb"
MAN = RES / "PROTOCOL_MANIFEST.json"


def _manifest():
    return json.loads(MAN.read_text())


def test_the_manifest_pins_the_rc4_control_and_its_identity():
    assert hashlib.sha256(RC4.read_bytes()).hexdigest() == RC4_SHA
    c = _manifest()["control"]
    assert c["results_file"] == "evaluation/results/TR3-CRITERIA/tr2_control_rc4.jsonl"
    assert c["results_sha256"] == RC4_SHA and c["rows"] == 7744
    assert c["engine_commit"] == "888172a" == _manifest()["engine_commit"]
    assert c["policy_label"] == "tr2-control-rc4" and c["vocab"] == "tr2"
    assert c["weights_sha256"].startswith("254690a8") and c["weights_sha256"] == C.TR2_SHA
    assert c["evaluation_config"]["greedy_seed"] == 10000 and c["evaluation_config"]["conditions"] == 64
    assert c["protocol_sha256"] == C.protocol_sha() == _manifest()["protocol_sha256"]


def test_no_provisional_or_stale_marker_survives_in_the_manifest():
    text = MAN.read_text()
    assert "provisional" not in text.lower() and "STALE" not in text and "CODE FREEZE ONLY" not in text
    assert "tr2_control.jsonl" not in text            # the stale 25f7f06 file is not referenced
    assert _manifest()["status"].startswith("FINAL")


def test_the_committed_manifest_is_the_regeneration_of_the_committed_tree():
    text = json.dumps(TH.manifest(RC4), indent=1, sort_keys=True) + "\n"
    assert text == MAN.read_text(), "regenerate: python -m evaluation.tr3_thresholds manifest CONTROL OUT"
    assert (RES / "PROTOCOL_MANIFEST.json.sha256").read_text().split()[0] == hashlib.sha256(text.encode()).hexdigest()


def test_the_nine_thresholds_are_the_frozen_values():
    t = _manifest()["thresholds_frozen"]
    assert (t["c1_min_wins"], t["c2_min_wins"], t["c3_max_spike_deaths"], t["c4_min_wins_spk4"], t["c4_min_wins_spk2"],
            t["c5_max_time_up"], t["c6_max_losses"], t["c9_max_loops_greedy"], t["c9_max_loops_sampled"]) == \
        (148, 205, 64, 20, 18, 71, 148, 12, 124)
    assert t == TH.derive(C.load([RC4]))


def test_verify_control_refuses_a_row_of_another_identity():
    rows = C.load([RC4])
    TH.verify_control(rows, C.MEASURED_NOW)
    for field, val in (("engine", "25f7f06"), ("weights_sha256", "0" * 64), ("policy_label", "x"), ("vocab", "tr3")):
        bad = copy.deepcopy(rows)
        bad[5][field] = val
        with pytest.raises(ValueError, match=field):
            TH.verify_control(bad, C.MEASURED_NOW)
    with pytest.raises(ValueError, match="gids"):
        TH.verify_control(rows[:-1], C.MEASURED_NOW)


def _row(u, empty, eps):
    return {"update": u, "snapshot_pool_size": 0 if empty else 1, "opponent_sampled": {"baseline-4-spk1": eps},
            "opponent_substituted": {}, "opponent_redistributed": eps if empty else 0, "opponent_invalid_fallback": 0}


def test_c7_wording_matches_what_mix_check_compares():
    t = TH.derive(C.load([RC4]))["c7"]
    assert "16 then 0" not in t and "episodes of the update" in t
    assert "15/11/15/14/20/25" in t and "20/14.7/20/18.7/26.7/0" in t
    # behaviour unchanged: redistributed == episodes of a pool-empty update, 0 otherwise, at any episode count
    assert not [p for p in TH.mix_check([_row(1, True, 16), _row(2, True, 24)])["problems"] if "redistributed" in p]
    bad = _row(1, True, 24)
    bad["opponent_redistributed"] = 16
    assert any("redistributed" in p for p in TH.mix_check([bad])["problems"])


def test_the_kicker_is_a_reported_ungated_twelfth_cell_in_the_manifest():
    m = _manifest()
    k = m["reported_cells"]["kick"]
    assert k["gated"] is False and k["threshold"] is None and k["games"] == 704 and k["decision"] == "#293.1"
    assert "kick" not in m["opponents"] and m["game_counts"]["cells"] == 11
    assert m["game_counts"]["reported_ungated_cells"] == 1
    assert not any("kick" in name for name in m["thresholds_frozen"])
    assert k["tr2_reference"]["results_sha256"] and k["tr2_reference"]["rows"] == 704
    g = k["tr2_reference"]["summary"]["greedy"]
    assert (g["games"], g["wins"]) == (64, 36)
    s = k["tr2_reference"]["summary"]["all"]["kicker_seat"]
    assert (s["kick_knockdowns"], s["knockdowns_victim_armed"], s["hearts_lost_30f"], s["hearts_lost_60f"],
            s["disarms_by_kick"], s["kick_attempts"]) == (157, 114, 41, 125, 14, 656)


def test_kick_report_has_every_required_field_for_both_seats():
    rep = TH.kick_report(C.load([ROOT / TH.KICK_CONTROL]))
    for arm in ("greedy", "sampled", "all"):
        assert {"win_rate", "wilson95"} <= set(rep[arm])
        for seat in ("kicker_seat", "policy_seat"):
            assert set(rep[arm][seat]) == set(TH.KICK_FIELDS)
    assert rep["all"]["games"] == 704


def test_the_kicker_stays_out_of_the_gated_protocol():
    assert "kick" not in C.MEASURED_NOW and "kick" not in TH.IN_KEYS and "kick" not in TH.OUT_KEYS
    assert C.OPPONENTS["kick"][2] == "train-only"


def test_a_malformed_results_line_raises_and_cannot_modify_existing_results(tmp_path):
    """KNOWN LIMITATION (#293.5): a truncated or corrupt JSON line in an existing output file makes `run`/`control`
    raise JSONDecodeError (no `refused:` message, no exit-2 path). The guard reads before anything is opened for
    writing, so the file stays byte-identical and no game is played."""
    good = json.dumps({"gid": "x", "engine": C.FINAL_ENGINE, "weights_sha256": C.TR2_SHA, "policy_label": "L"}) + "\n"
    f = tmp_path / "r.jsonl"
    f.write_text(good + '{"gid": "y", "engi')
    before = f.read_bytes()
    with pytest.raises(json.JSONDecodeError):
        C.run(C.TR2_WEIGHTS, C.TR2_SHA, "L", f, ["b4"], 1.0, "tr2", 0)
    assert f.read_bytes() == before
    with pytest.raises(json.JSONDecodeError):
        C.main(["control", "--out", str(f), "--max-games", "0"])
    assert f.read_bytes() == before


def test_the_final_report_command_is_the_unchanged_d6_command():
    rep = ROOT / "docs/final/orchestration/reports/TR3-FINAL-ml.md"
    old = ROOT / "docs/final/orchestration/reports/TR3-WIRE-ml.md"
    if not rep.exists():
        pytest.skip("report not written yet")
    pat = r"```sh\n(uv run [^`]*?python -m tools\.rl\.train_tr3[^`]*?)```"
    a, b = re.search(pat, rep.read_text()), re.search(pat, old.read_text())
    assert a and b and a.group(1) == b.group(1)
