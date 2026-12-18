"""AI3 (Saad, 2026-12-16): three selectable AI difficulty levels under the AI button.

Aggressive = TR-4 Pressure, Average = TR-4 Tactics, Easy = TR-3 (server/ai_trio.py). Offline and
deterministic: no network, no keys, no training, no held-out data. No claim about strength is made
here; the tests check selection, pins, labels, fallbacks, boundaries and that nothing frozen changed.
"""

from __future__ import annotations

import ast
import hashlib
import json
import re
import subprocess
from pathlib import Path

import pytest

from agents import modes
from pop import arena
from pop.versus import VersusEpisode
from pop.versus_runner import VersusLimits, VersusRunner

ROOT = Path(__file__).resolve().parent.parent
IDS = ("ai-aggressive", "ai-average", "ai-easy")
LABELS = {"ai-aggressive": "Aggressive", "ai-average": "Average", "ai-easy": "Easy"}
BASE = "24a0452"

# The pinned files, spelled out here so that a changed pin in the module is caught.
PINS = {
    "tr3-run-1.json": "7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab",
    "tr4-run-1.json": "d46adba18ac7cc4669c66afb0555cd6ff54df9e400ee38920215505f82951f10",
    "tr4-melee.json": "54233901ef08d6abf9954bd75a4b86a516077fd5631a5f54a695a9dec6092bd6",
    "tr4-throw.json": "2e4b569c36beaea49741cb602a2676538bb88e977f85d59f1654ac5189c2a3fe",
    "tr4-pressure.json": "9522cb4ba0eddbab913278efbd7cf187b4b078dc15c8b8177a12e96fd525bd22",
}
USES = {"ai-aggressive": ("tr4-run-1.json", "tr4-pressure.json", "tr4-throw.json"),
        "ai-average": ("tr4-run-1.json", "tr4-melee.json", "tr4-throw.json"),
        "ai-easy": ("tr3-run-1.json",)}


def _runner(ctrls, frames):
    return VersusRunner(lambda: VersusEpisode(arena.situation("A"), arena.STARTS, 0, 3600, arena.GUARD_POSTS),
                        ctrls, limits=VersusLimits(max_frames=frames), copy_mode="json",
                        threaded=False, clock=lambda: 0.0)


# --- the allow-list ---------------------------------------------------------------------------
def test_ids_labels_and_menu_unchanged():
    from server import ai_trio
    assert ai_trio.CHOICES == IDS
    assert {k: ai_trio.PICKER_LABELS[k] for k in IDS} == LABELS
    assert modes.MODE_IDS == ("ai", "baseline", "human")
    assert [m["id"] for m in modes.manifest_modes()] == ["ai", "baseline", "human"]
    for i in IDS:
        assert i not in modes.RIVAL_IDS


def test_server_offers_exactly_these_and_refuses_others():
    from server.modes import AI_CHOICES, ROOM_MODE_IDS, make_match
    assert AI_CHOICES == IDS
    for i in IDS:
        assert i in ROOM_MODE_IDS
        assert make_match(i).rival == i
    for bad in ("ai-hard", "AI-EASY", "ai-", "tr4", "tr4-pressure", "tr3", "ai-easy ", ""):
        assert bad not in ROOM_MODE_IDS
    assert "ai" in ROOM_MODE_IDS                                   # the plain AI mode stays


def test_create_refuses_unlisted_and_accepts_listed():
    from server.app import OnlineServer
    from server.modes import make_match
    srv = OnlineServer(make_match("ai"), match_factory=lambda code, mode=None: make_match(mode or "ai"))
    room, res = srv._create(0.0, "ai-hard")
    assert room is None and res["code"] == "bad_mode"
    room, res = srv._create(0.0, "tr4-pressure")
    assert room is None and res["code"] == "bad_mode"
    for i in IDS:
        room, res = srv._create(0.0, i)
        assert res["ok"] and room.match.rival == i
        room.match.close()


def test_page_list_matches_python_list_and_ai_opens_the_choice():
    text = (ROOT / "web" / "keys.js").read_text()
    block = text[text.index("const AI_CHOICES"):text.index("function opensAiChoice")]
    assert tuple(re.findall(r'id: "([^"]+)"', block)) == IDS
    assert tuple(re.findall(r'label: "([^"]+)"', block)) == ("Aggressive", "Average", "Easy")
    out = subprocess.run(["node", "-e", """
      const K = require('./web/keys.js');
      console.log(JSON.stringify([K.opensAiChoice('ai'), K.opensAiChoice('baseline'), K.opensAiChoice('human'),
        K.aiChoiceId('ai-easy'), K.aiChoiceId('ai-hard'), K.aiChoiceId('tr4-pressure'), K.aiChoiceId(null),
        K.lobbyView('ai')]));"""], cwd=ROOT, capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    got = json.loads(out.stdout)
    assert got[:7] == [True, False, False, "ai-easy", None, None, None]
    assert got[7]["startsAtOnce"] is True                          # lobbyView unchanged (T25 tests)


def test_online_client_sends_only_a_fixed_id():
    js = (ROOT / "web" / "online.js").read_text()
    assert "SMKeys.opensAiChoice" in js and "SMKeys.aiChoiceId" in js
    assert 'id="ai-pick"' in (ROOT / "web" / "online.html").read_text()


# --- per-room construction ---------------------------------------------------------------------
def test_pins_on_disk_and_in_the_module():
    from server import ai_trio
    for name, digest in PINS.items():
        assert hashlib.sha256((ROOT / "rival_weights" / name).read_bytes()).hexdigest() == digest
    for choice, files in USES.items():
        got = {Path(p).name: s for p, s in ai_trio.WEIGHTS[choice]}
        assert got == {f: PINS[f] for f in files}, choice


@pytest.mark.parametrize("choice", IDS)
def test_match_builds_the_chosen_policy_with_an_honest_label(choice):
    from server.modes import make_match
    m = make_match(choice, seed=0)
    g = m._new_game()
    try:
        assert g.rival_label == f"AI Model ({LABELS[choice]})"
        ctrl = g.rival.inner.controller
        assert ctrl.kind == "policy"
        want = {"ai-aggressive": "sm_pressure.PressurePursuit", "ai-average": "sm_tactics.TacticalPursuit",
                "ai-easy": "agents.rl.tr3.Tr3MacroController"}[choice]
        t = type(ctrl)
        assert f"{t.__module__}.{t.__name__}" == want
        for f in USES[choice]:
            pass
        assert PINS[USES[choice][-2 if choice != "ai-easy" else 0]][:8] in ctrl.name
        assert g.rival.budget_s == 0.04
    finally:
        m.close()


def test_choices_are_per_room_and_do_not_touch_process_globals(monkeypatch):
    """The process pin (sm_playtest / SM_RIVAL) keeps serving the plain AI mode; three rooms of three
    different choices coexist and leave `agents.modes` and `agents.rl.policy` as they were."""
    from agents.rl import policy
    from server.modes import make_match
    monkeypatch.setenv("SM_RIVAL", "tr3")
    before = (modes._rl_rival, policy.RIVAL_WEIGHTS, policy.RIVAL_SHA256)
    ms = [make_match(i, seed=0) for i in IDS]
    games = [m._new_game() for m in ms]
    names = [g.rival.inner.controller.name for g in games]
    assert len(set(names)) == 3
    assert (modes._rl_rival, policy.RIVAL_WEIGHTS, policy.RIVAL_SHA256) == before
    plain = make_match("ai", seed=0)._new_game()                  # plain AI mode: the process pin
    assert plain.rival.inner.controller.name.startswith("ppo-tr3-")
    for m in ms:
        m.close()


def test_tampered_or_missing_weights_are_refused_with_no_fallback(tmp_path, monkeypatch):
    from agents.rl.policy import WeightsError
    from server import ai_trio
    for choice in IDS:
        table = {c: list(v) for c, v in ai_trio.WEIGHTS.items()}
        bad = tmp_path / f"{choice}.json"
        bad.write_bytes(Path(table[choice][0][0]).read_bytes() + b" ")
        table[choice][0] = (bad, table[choice][0][1])
        monkeypatch.setattr(ai_trio, "WEIGHTS", {c: tuple(v) for c, v in table.items()})
        with pytest.raises(WeightsError):
            ai_trio.make_controller(choice)
        table[choice][0] = (tmp_path / "missing.json", table[choice][0][1])
        monkeypatch.setattr(ai_trio, "WEIGHTS", {c: tuple(v) for c, v in table.items()})
        with pytest.raises((WeightsError, OSError)):
            ai_trio.make_controller(choice)
    with pytest.raises(ValueError):
        ai_trio.make_controller("ai-hard")


# --- fallbacks and budget ----------------------------------------------------------------------
class _Boom:
    name, kind = "boom", "policy"

    def reset(self, seed):
        pass

    def decide(self, obs, legal):
        raise RuntimeError("x")

    def policy_errors(self):
        return 0


def test_a_failing_controller_is_a_labelled_fallback_not_a_replacement():
    from server import ai_trio
    rival = ai_trio.wrap(_Boom(), "ai-average")
    out = rival({"me": {}}, ("LEFT",))
    assert out is None
    assert rival.fallbacks >= 1
    assert all(e["source"] == "fallback" for e in rival.fallback_log) and rival.fallback_log


def test_slow_answer_is_replaced_by_wait_and_counted():
    import time
    from server.rival import TimeLimitedRival

    def slow(obs, legal):
        time.sleep(0.2)
        return "LEFT"
    r = TimeLimitedRival(slow, 0.01)
    assert r({}, ["LEFT"]) is None and r.slow == 1
    r.close()


# --- behaviour over a short duel: legal answers, own observation, determinism -------------------
@pytest.mark.parametrize("choice", IDS)
def test_short_duel_is_legal_deterministic_and_has_no_fallback(choice):
    from server import ai_trio
    from agents.versus_baseline import make_baseline
    res = []
    for _ in range(2):
        a = make_baseline()
        res.append(_runner({"A": a, "B": ai_trio.make_controller(choice)}, 240).run(3))
    for r in res:
        for st in r["seats"].values():
            assert st["fallbacks"] == 0 and st["refused"] == 0 and st["errors"] == 0, st
    a, b = res
    assert a["final_snapshot_sha256"] == b["final_snapshot_sha256"]
    assert a["traces"] == b["traces"]


def test_decisions_stay_well_inside_the_budget():
    import time
    from server import ai_trio
    from agents.versus_baseline import make_baseline
    for choice in IDS:
        ctrl = ai_trio.make_controller(choice)
        times = []
        orig = ctrl.decide

        def timed(obs, legal, orig=orig):
            t = time.perf_counter()
            try:
                return orig(obs, legal)
            finally:
                times.append(time.perf_counter() - t)
        ctrl.decide = timed
        _runner({"A": make_baseline(), "B": ctrl}, 240).run(3)
        assert times, choice
        assert sorted(times)[len(times) // 2] < 0.04, choice


# --- nothing frozen changed ---------------------------------------------------------------------
# WEB-PARITY (Saad, 2026-12-16: "Allow the approved edits"): exactly these paths may differ from BASE.
# pop/versus.py: SWEEP-FACE (#347, #350), a low-stance sweep block needs facing.
ALLOWED_EDITS = ("tools/web/build.py", "tests/test_tut1_tutorial.py", "tests/test_ai3_difficulty.py", "pop/versus.py",
                 # the re-pinned manifest and its dated note (#350)
                 "evaluation/results/TR3-CRITERIA/PROTOCOL_MANIFEST.json",
                 "evaluation/results/TR3-CRITERIA/PROTOCOL_MANIFEST.json.sha256",
                 "evaluation/results/TR3-CRITERIA/ENGINE_CHANGE_NOTE.md",
                 # the pin-only test edits approved in #349 and #350
                 "tests/test_TR3_WIRE.py", "tests/test_bl3_baselines.py", "tests/test_eval_pt7_p1_eval.py",
                 "tests/test_t44_qa.py", "tests/test_t44c1_qa.py")


def test_frozen_files_and_existing_tests_are_unchanged():
    ok = subprocess.run(["git", "cat-file", "-e", BASE], cwd=ROOT, capture_output=True).returncode == 0
    if not ok:
        pytest.skip("base commit not available")
    out = subprocess.run(["git", "diff", "--name-only", BASE, "--", "agents", "pop", "rival_weights",
                          "sm_tr4.py", "sm_tactics.py", "sm_pressure.py", "sm_playtest.py",
                          "tools/web/build.py", "evaluation"],
                         cwd=ROOT, capture_output=True, text=True).stdout.split()
    out = [n for n in out if n not in ALLOWED_EDITS]
    assert out == [], out
    out = subprocess.run(["git", "diff", "--name-status", BASE, "--", "tests"],
                         cwd=ROOT, capture_output=True, text=True).stdout.splitlines()
    out = [l for l in out if l.split("\t", 1)[-1] not in ALLOWED_EDITS]
    assert all(l.startswith("A\t") for l in out), out            # tests: additions only


def test_ai_trio_reads_no_engine_state_and_does_not_import_the_engine():
    src = (ROOT / "server" / "ai_trio.py").read_text()
    mods = []
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, ast.Import):
            mods += [a.name for a in n.names]
        elif isinstance(n, ast.ImportFrom):
            mods.append(n.module or "")
    assert not [m for m in mods if m.startswith(("pop.engine", "pop.state", "pygame", "tools"))], mods
    for word in ("GameState", "episode", ".state", "evaluation"):
        assert word not in src.replace("`episode`", ""), word
    assert "--live" not in src and "http" not in src


# --- a room end to end (no network): the rival acts, labels are honest, payloads stay on the seat ----
@pytest.mark.parametrize("choice", IDS)
def test_a_room_plays_labels_honestly_and_sends_only_the_seat_payload(choice):
    from server.modes import make_match
    from server.match import TICK_S
    m = make_match(choice, seed=2)
    assert m.join(None, 0.0)["seat"] == "A" and m.state == "playing"
    now = 0.0
    for _ in range(200):
        now += TICK_S
        m.advance(now)
    states = [x for x in m.drain("A") if x["type"] == "state"]
    assert states and {x["rival"] for x in states} == {f"AI Model ({LABELS[choice]})"}
    assert any(s == "B" for t in m.trace()["ticks"] for s, _ in t)       # the seat B policy acted
    text = json.dumps(states)
    for leak in ("fallback", "ppo-tr", "sha256", "seed", "trap_owner", PINS["tr4-run-1.json"][:8]):
        assert leak not in text, leak
    assert m.trace()["rival"] == choice
    m.close()
