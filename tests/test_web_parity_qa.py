"""WEB-PARITY Gate 1 QA probes (independent of the Tech Lead's tests)."""

from __future__ import annotations

import hashlib
import json
import re
import zipfile
from pathlib import Path

import pytest

import sm_playtest as pin
from server import ai_trio, baseline_trio

ROOT = Path(__file__).resolve().parent.parent
PIN_BY_FILE = {"tr4-run-1.json": pin.TR4_SHA256, "tr4-melee.json": pin.TR4_MELEE_SHA256,
               "tr4-pressure.json": pin.TR4_PRESSURE_SHA256, "tr4-throw.json": pin.TR4_THROW_SHA256,
               "tr3-run-1.json": pin.TR3_SHA256}


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    from tools.web import build
    out = tmp_path_factory.mktemp("qa-site")
    return out, build.build(out)


def test_every_picker_weight_in_the_manifest_matches_the_pin_and_the_file_on_disk(built):
    out, m = built
    for choice, files in m["picker"].items():
        for rel in files:
            name = rel.split("/")[-1]
            assert name in PIN_BY_FILE, rel
            if rel in m["lazy_files"]:
                assert hashlib.sha256((out / rel).read_bytes()).hexdigest() == PIN_BY_FILE[name]
                assert m["files"][rel] == PIN_BY_FILE[name]
            else:
                assert rel in zipfile.ZipFile(out / "game.zip").namelist() or name == "tr3-run-1.json"


def test_picker_ids_are_exactly_the_servers_allow_lists(built):
    _, m = built
    assert set(m["picker"]) == set(ai_trio.CHOICES) | set(baseline_trio.CHOICES) | {"tutorial"}


def test_js_labels_are_the_servers_picker_labels():
    js = (ROOT / "web" / "keys.js").read_text()
    for cid, label in ai_trio.PICKER_LABELS.items():
        assert cid in js and label in js
    for cid in baseline_trio.CHOICES:
        assert cid in js


def test_no_page_file_other_than_the_weights_is_large_and_the_lazy_files_are_not_in_the_archive(built):
    out, m = built
    names = zipfile.ZipFile(out / "game.zip").namelist()
    assert not any(n.startswith("server/") or n.startswith("rival_weights/tr4") for n in names)
    assert (out / "game.zip").stat().st_size < 450_000


def test_page_never_prints_fallback_log_into_the_dom():
    for f in ("main.js", "lobby.js"):
        src = (ROOT / "web" / f).read_text()
        assert not re.search(r"(textContent|innerHTML)[^;\n]*fallback", src), f
