"""PT-6-impl-r2 (#268, #270): the 26 historical-bot skips, the versus prompt path, scripted registration."""
from __future__ import annotations

import ast
import re
from pathlib import Path

import pytest

import evaluation.controllers as C
from tests import conftest as CF

ROOT = Path(__file__).resolve().parent.parent


def test_the_pre_pt6_history_list_is_exactly_26_ids_and_each_exists():
    assert len(CF.PRE_PT6_HISTORY) == 26
    for nid in CF.PRE_PT6_HISTORY:
        path, _, name = nid.partition("::")
        src = (ROOT / path).read_text()
        assert re.search(rf"def {re.escape(name.split('[')[0])}\(", src), nid


@pytest.mark.parametrize("name", C.SPIKE_AWARE)
def test_make_scripted_resolves_the_spike_aware_names(name, monkeypatch):
    import agents.spike_aware as SA
    calls = []
    real = SA.FACTORIES[name]
    monkeypatch.setitem(SA.FACTORIES, name, lambda: (calls.append(name), real())[1])
    ctrl = C.make_scripted(name)
    assert calls == [name] and ctrl.name == name                   # built by the spike-aware factory
    assert C.make_scripted(name) is not ctrl                       # fresh per trial


def test_spike_aware_names_are_not_historical_and_specialists_are_unchanged():
    assert C.SPECIALISTS == ("baseline-disguise", "baseline-weapon")
    assert not set(C.SPIKE_AWARE) & set(C.SPECIALISTS)
    with pytest.raises(ValueError):
        C.check_dev_opponent("baseline-4-spk1")


@pytest.mark.parametrize("name", ["baseline-4-spk2", "baseline-4", "nope", "", "baseline-weapon-spk"])
def test_unknown_scripted_names_raise(name):
    with pytest.raises(ValueError):
        C.make_scripted(name)


def test_historical_names_still_resolve_to_historical_bots():
    assert C.make_scripted("versus-baseline").name == "versus-baseline"
    for n in C.SPECIALISTS:
        assert C.make_scripted(n).name == n


def test_make_player_defaults_to_the_frozen_prompt_and_passes_versus_through(monkeypatch):
    import agents.providers as P
    import evaluate
    monkeypatch.setattr(P, "make_provider", lambda *a, **k: object())
    from agents.model_player import build_system_prompt
    assert evaluate.make_player("model-history", "x", None).system == build_system_prompt()
    assert evaluate.make_player("model-history", "x", None, rules="versus").system == build_system_prompt("versus")


def test_start_watch_forwards_rules(monkeypatch):
    import queue

    import evaluate
    import play
    seen = {}

    def fake(kind, provider, model, rules="midterm"):
        seen["rules"] = rules
        raise RuntimeError("stop")
    monkeypatch.setattr(evaluate, "make_player", fake)
    with pytest.raises(RuntimeError):
        play.start_watch("model-history", "S1", 0, "x", None, queue.Queue(), rules="versus")
    assert seen["rules"] == "versus"


def _model_player_calls(path: Path):
    tree = ast.parse(path.read_text())
    for n in ast.walk(tree):
        if isinstance(n, ast.Call):
            f = n.func
            nm = f.id if isinstance(f, ast.Name) else getattr(f, "attr", "")
            if nm in ("ModelPlayer", "make_player"):
                yield path.name, n


def test_no_versus_module_builds_the_llm_player_without_the_versus_prompt():
    """Every versus-game path (pop/, web/, server, evaluation/, agents/modes.py, tools/) either never
    builds the LLM player or passes rules="versus". The midterm callers (evaluate.py, audit.py, and play.py's
    single-player --watch) keep the frozen default."""
    offenders = []
    files = [p for d in ("pop", "web", "evaluation", "agents", "tools", "server") if (ROOT / d).is_dir()
             for p in (ROOT / d).rglob("*.py")]
    for p in files:
        if p.name in ("model_player.py",):
            continue
        for name, call in _model_player_calls(p):
            kws = {k.arg: k.value for k in call.keywords}
            v = kws.get("rules")
            if not (isinstance(v, ast.Constant) and v.value == "versus"):
                offenders.append(f"{p.relative_to(ROOT)}:{call.lineno}")
    assert offenders == [], offenders


def test_resolved_bot_identity_is_written_into_the_artifact_row():
    for n in C.SPIKE_AWARE:
        d = C.describe(C.make_scripted(n))
        assert d["name"] == n and d["version"] == "spk1" and d["bot_module"] == "agents.spike_aware"
    d = C.describe(C.make_scripted("versus-baseline"))
    assert d["name"] == "versus-baseline" and d["version"].startswith("source:")
    assert d["bot_module"] is None                                  # historical: identified by source hash


def test_every_history_id_has_a_reason_and_the_reproduction_tool_names_the_commit():
    for nid in CF.PRE_PT6_HISTORY:
        assert len(CF.pre_pt6_reason(nid)) > 40
    assert CF.PRE_PT6_ENGINE == "254aab7"
    assert (ROOT / "tests" / "run_pre_pt6_history.py").is_file()
