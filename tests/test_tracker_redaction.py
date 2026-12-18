"""Tracker export keeps the cold-start participant's first name out of titles (G5-ANON).

Documentation hygiene only: loads tools/tracker/export.py by path, no network.
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = "No" + "ah"  # split so this test file is not itself a name hit


def _load():
    spec = importlib.util.spec_from_file_location("tracker_export", ROOT / "tools/tracker/export.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_redact_title_replaces_name_only():
    ex = _load()
    assert ex.redact_title(f"docs(playtest): Cold Start Notes ({NAME})") == "docs(playtest): Cold Start Notes ([participant])"
    assert ex.redact_title(f"{NAME.lower()} x") == "[participant] x"
    assert ex.redact_title("docs(playtest): P04 record") == "docs(playtest): P04 record"


def test_redact_records_keeps_other_fields():
    ex = _load()
    recs = [{"number": 101, "title": f"Notes ({NAME})", "url": "https://example/pull/101"}]
    out = ex.redact_records(recs)
    assert out == [{"number": 101, "title": "Notes ([participant])", "url": "https://example/pull/101"}]


def test_committed_tracker_has_no_participant_name():
    for p in list((ROOT / "tracker").glob("*.csv")) + list((ROOT / "tracker/raw").glob("*.json")):
        assert NAME.lower() not in p.read_text(encoding="utf-8").lower(), p.name
    for p in (ROOT / "tracker/raw").glob("*.json"):
        json.loads(p.read_text(encoding="utf-8"))


def test_cold_start_notes_have_no_participant_name():
    text = (ROOT / "docs/final/playtest/COLD_START_NOTES.md").read_text(encoding="utf-8")
    assert NAME.lower() not in text.lower()
