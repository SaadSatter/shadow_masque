"""T41-fix3: QA-F1 (the H7 ledger files never make the tree dirty) and the seal converter.

Written before the code. Synthetic data in temp directories only: nothing here generates, writes
or seals the real H7 or batch (b), and `real_generate` is never called.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from evaluation import spec, suite
from evaluation.t28prepdist import reach_counts as RC
from tools.eval import h7_rule as H
from tools.eval import run_h7 as R


# ---- QA-F1 ------------------------------------------------------------------------------------
def test_h7_ledger_files_are_listed_like_the_h6_ones():
    assert "evaluation/heldout/h7_ledger.jsonl" in suite.LEDGER_FILES
    assert "evaluation/heldout/h7_ledger.refusals.jsonl" in suite.LEDGER_FILES
    assert "evaluation/heldout/ledger.jsonl" in suite.LEDGER_FILES      # H6 unchanged


def test_untracked_h7_ledger_alone_is_not_dirty():
    z = "?? evaluation/heldout/h7_ledger.jsonl\0?? evaluation/heldout/h7_ledger.refusals.jsonl\0"
    assert suite._dirty(z) is False
    assert suite._dirty(z + "?? evaluation/heldout/other.jsonl\0") is True


# ---- a synthetic generate() output ----------------------------------------------------------
def synthetic_generate() -> dict:
    """Hand-built in the shape `generate` returns; NOT the rule's output on real inputs."""
    floor = RC.floor
    cells = sorted(floor)
    spans = H.post_candidates(floor, set())
    out = {}
    i = 0
    for tag in ("h7", "v7"):
        starts = []
        for k in range(1, 9):
            a = cells[i]
            b = next(c for c in cells[i + 1:] if abs(c[0] - a[0]) >= 9)
            i += 2
            g = [s for s in spans
                 if all(abs(c[1] - s[0]) > 1 or H.gap_to_span(c[0], s[1], s[2]) >= 5 for c in (a, b))
                 and not any(s[1] <= c[0] <= s[2] and c[1] == s[0] for c in (a, b))]
            g1 = g[(k * 7) % len(g)]
            g2 = next(s for s in g if max(s[1], g1[1]) - min(s[2], g1[2]) >= 9)
            starts.append({"id": f"{tag}{k}", "cells": (a, b), "posts": (g1, g2),
                           "facing": tuple(+1 if c[0] < 15 else -1 for c in (a, b)),
                           "guard_facing": (+1 if k % 2 else -1, -1)})
        out[tag] = starts
    return out


# ---- the converter -----------------------------------------------------------------------------
def test_h7_file_is_what_the_cli_expects(tmp_path):
    raw = H.to_scenario_file(synthetic_generate()["h7"], "h7")
    p = tmp_path / "H7.json"
    p.write_text(json.dumps(raw, indent=1) + "\n")
    m = tmp_path / "H7.manifest.json"
    m.write_text(json.dumps({"file": "H7.json", "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}))
    sha, pairs = R.verify_sealed(p, m)             # parses as split heldout, 8 starts, no forced seat
    assert len(pairs) == 8 and sha
    assert raw["split"] == "heldout"
    assert all("other_controller" not in s for s in raw["scenarios"][0]["starts"])
    assert all(st.other_controller is None for _, st in pairs)
    assert {sc.kind for sc, _ in pairs} == {"duel"} and pairs[0][0].duration_frames == 3600


def test_start_content_matches_the_generate_output():
    gen = synthetic_generate()["h7"]
    sc = spec.parse_scenarios(H.to_scenario_file(gen, "h7"), "heldout")["H7"]
    assert [s.id for s in sc.starts] == [f"H7-{k}" for k in range(1, 9)]
    for g, st in zip(gen, sc.starts):
        for seat, c, f in zip("AB", g["cells"], g["facing"]):
            assert st.rivals[seat] == (*RC.floor[c], f)
        assert st.hearts == {"A": 3, "B": 3} and st.disguised == {"A": False, "B": False}
        assert list(st.guards) == [f"{g['id']}-g1", f"{g['id']}-g2"]
        for (name, (room, row, (c0, c1), face)), p, gf in zip(st.guards.items(), g["posts"],
                                                              g["guard_facing"]):
            r0, w0, k0 = RC.floor[(p[1], p[0])]
            r1, w1, k1 = RC.floor[(p[2], p[0])]
            assert (room, row, c0, c1, face) == (r0, w0, k0, k1, gf) and r0 == r1


def test_stratum_rule_reads_the_written_file():
    gen = synthetic_generate()["h7"]
    sc = spec.parse_scenarios(H.to_scenario_file(gen, "h7"), "heldout")["H7"]
    seen = set()
    for g, st in zip(gen, sc.starts):
        ground = all(RC.floor[c][1] == 2 for c in g["cells"])
        assert R.stratum_of(st) == ("ground" if ground else "ledge")
        seen.add(R.stratum_of(st))
    assert seen


def test_batch_b_is_a_separate_file_with_its_own_tag():
    gen = synthetic_generate()
    b = H.to_scenario_file(gen["v7"], "v7")
    assert b["scenarios"][0]["id"] == "V7" and b["split"] == "tuning"
    assert [s["id"] for s in b["scenarios"][0]["starts"]] == [f"V7-{k}" for k in range(1, 9)]
    spec.parse_scenarios(b)
    assert H.to_scenario_file(gen["h7"], "h7") != b


def test_write_sealed_writes_files_manifest_and_hash(tmp_path):
    paths = H.write_sealed(synthetic_generate(), h7_path=tmp_path / "H7.json",
                           manifest_path=tmp_path / "H7.manifest.json",
                           batch_b_path=tmp_path / "V7.json")
    h7, man = tmp_path / "H7.json", tmp_path / "H7.manifest.json"
    assert set(map(Path, paths)) == {h7, man, tmp_path / "V7.json"}
    assert json.loads(man.read_text()) == {"file": "H7.json",
                                           "sha256": hashlib.sha256(h7.read_bytes()).hexdigest()}
    R.verify_sealed(h7, man)
    assert not (tmp_path / "V7.manifest.json").exists()
    assert json.loads((tmp_path / "V7.json").read_text())["scenarios"][0]["id"] == "V7"


def test_write_sealed_is_deterministic(tmp_path):
    for d in ("a", "b"):
        (tmp_path / d).mkdir()
        H.write_sealed(synthetic_generate(), h7_path=tmp_path / d / "H7.json",
                       manifest_path=tmp_path / d / "m.json", batch_b_path=tmp_path / d / "V7.json")
    assert (tmp_path / "a/H7.json").read_bytes() == (tmp_path / "b/H7.json").read_bytes()


def test_write_sealed_never_overwrites_a_sealed_file(tmp_path):
    kw = dict(h7_path=tmp_path / "H7.json", manifest_path=tmp_path / "H7.manifest.json",
              batch_b_path=tmp_path / "V7.json")
    H.write_sealed(synthetic_generate(), **kw)
    before = (tmp_path / "H7.json").read_bytes()
    with pytest.raises(H.RuleError):
        H.write_sealed(synthetic_generate(), **kw)
    assert (tmp_path / "H7.json").read_bytes() == before


def test_a_partial_obstruction_writes_nothing(tmp_path):
    (tmp_path / "V7.json").write_text("x")                  # batch (b) path already taken
    with pytest.raises(H.RuleError):
        H.write_sealed(synthetic_generate(), h7_path=tmp_path / "H7.json",
                       manifest_path=tmp_path / "H7.manifest.json", batch_b_path=tmp_path / "V7.json")
    assert not (tmp_path / "H7.json").exists() and not (tmp_path / "H7.manifest.json").exists()


def test_wrong_start_count_is_refused():
    with pytest.raises(H.RuleError):
        H.to_scenario_file(synthetic_generate()["h7"][:7], "h7")


def test_default_paths_are_the_ones_the_cli_reads():
    assert H.DEFAULT_H7 == R.DEFAULT_H7 and H.DEFAULT_MANIFEST == R.DEFAULT_MANIFEST
    assert H.DEFAULT_BATCH_B.name != R.DEFAULT_H7.name
    # sealed by T42: both files exist and the manifest hash matches the H7 bytes
    import hashlib, json
    assert R.DEFAULT_H7.exists() and H.DEFAULT_BATCH_B.exists()
    man = json.loads(R.DEFAULT_MANIFEST.read_text())
    assert hashlib.sha256(R.DEFAULT_H7.read_bytes()).hexdigest() == man["sha256"]


def test_cli_flag_exists_but_tests_never_call_real_generate(monkeypatch):
    def boom():
        raise AssertionError("real_generate must not run in tests")
    monkeypatch.setattr(H, "real_generate", boom)
    assert H.build_parser().parse_args(["--write-sealed"]).write_sealed is True
    assert H.build_parser().parse_args([]).write_sealed is False
