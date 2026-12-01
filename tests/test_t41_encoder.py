"""T41 (decision #179): the PPO encoder on the scrolling line.

SIGHT 4, FIG_RANGE 4, tracks in world coordinates, `view_left` / `view_top` replacing
`rooms_seen` / `in_room`, 251 features, action interface unchanged. Position information comes
only from `obs["view"]`, the seat's own observation. Written before the encoder change.
"""

from __future__ import annotations

import ast
import copy
import inspect
import json
import warnings

import pytest

from agents.rl import encoder as enc
from agents.rl import policy as pol
from agents.rl.encoder import FEATURE_NAMES, N_FEATURES, Encoder
from pop.versus import arena_episode


def _obs():
    ep = arena_episode()
    return ep.observe("A"), tuple(ep.legal_actions("A"))


def _guard(row=1, col=6, **kw):
    f = {"kind": "guard", "row": row, "col": col, "facing": "left", "posture": "standing",
         "stance": None, "armed": False, "motion": None}
    f.update(kw)
    return f


def _idx(name):
    return FEATURE_NAMES.index(name)


# ---- constants and names -----------------------------------------------------------------
def test_constants_and_feature_layout():
    assert enc.SIGHT == 4 and enc.FIG_RANGE == 4
    assert (enc.WORLD_COLS, enc.WORLD_ROWS) == (30, 6)
    assert N_FEATURES == 251 == len(FEATURE_NAMES)
    assert "view_left" in FEATURE_NAMES and "view_top" in FEATURE_NAMES
    assert "rooms_seen" not in FEATURE_NAMES and "in_room" not in FEATURE_NAMES
    assert FEATURE_NAMES[-2:] == ["view_left", "view_top"]      # the same two slots as before


def test_action_interface_is_unchanged():
    assert len(enc.MACRO_SLOTS) == 9 and enc.MACRO_SLOTS[-1] == "RIG_TRAP"


# ---- a real read of obs["view"] ------------------------------------------------------------
@pytest.mark.parametrize("left,top", [(0, 0), (7, 1), (20, 3), (29, 5)])
def test_view_features_are_the_window_origin_over_the_world_size(left, top):
    obs, legal = _obs()
    obs["view"] = {"left": left, "top": top}
    x = Encoder().encode(obs, legal)
    assert x[_idx("view_left")] == pytest.approx(left / 29)
    assert x[_idx("view_top")] == pytest.approx(top / 5)


def test_changing_only_the_view_changes_only_the_two_view_features():
    obs, legal = _obs()
    a, b = copy.deepcopy(obs), copy.deepcopy(obs)
    a["view"], b["view"] = {"left": 2, "top": 1}, {"left": 9, "top": 4}
    xa, xb = Encoder().encode(a, legal), Encoder().encode(b, legal)
    diff = [FEATURE_NAMES[i] for i in range(N_FEATURES) if xa[i] != xb[i]]
    assert diff == ["view_left", "view_top"]


def test_the_encoder_does_read_view_and_only_as_obs_view():
    tree = ast.parse(inspect.getsource(enc))
    reads = [n for n in ast.walk(tree) if isinstance(n, ast.Constant) and n.value == "view"]
    assert reads, "the encoder must read obs['view'] (decision #179)"
    for n in reads:
        parent = next(p for p in ast.walk(tree) for c in ast.iter_child_nodes(p) if c is n)
        assert isinstance(parent, ast.Subscript) and parent.value.id == "obs"


def test_room_label_is_no_longer_read():
    obs, legal = _obs()
    other = copy.deepcopy(obs)
    other["room"] = "room-somewhere-else"
    assert Encoder().encode(obs, legal) == Encoder().encode(other, legal)


# ---- the output is a function of the seat's observation history only ------------------------
ALLOWED_TOP = {"tiles", "edges", "me", "figures", "swords", "suspicion", "view"}


class _Spy(dict):
    def __init__(self, data, log, path=""):
        super().__init__({k: self._w(v, log, f"{path}/{k}") for k, v in data.items()})
        self.log, self.path = log, path

    @staticmethod
    def _w(v, log, path):
        if isinstance(v, dict):
            return _Spy(v, log, path)
        if isinstance(v, list):
            return [_Spy._w(x, log, path + "[]") for x in v]
        return v

    def __getitem__(self, k):
        self.log.add(f"{self.path}/{k}")
        return super().__getitem__(k)

    def get(self, k, default=None):
        self.log.add(f"{self.path}/{k}")
        return super().get(k, default)


def _history():
    ep = arena_episode()
    out = []
    for f in range(90):
        if f % 6 == 0:
            out.append((ep.observe("A"), tuple(ep.legal_actions("A"))))
        ep.tick()
    return out


def test_encoder_reads_only_whitelisted_observation_keys_including_view_left_and_top():
    log: set[str] = set()
    obs, legal = _obs()
    obs["figures"] = [_guard()]
    Encoder().encode(_Spy(obs, log), legal)
    top = {p.split("/")[1].replace("[]", "") for p in log if p.count("/") >= 1}
    assert top <= ALLOWED_TOP, top - ALLOWED_TOP
    assert "/view/left" in log and "/view/top" in log
    assert {p for p in log if p.startswith("/view")} <= {"/view", "/view/left", "/view/top"}


def test_output_is_a_function_of_the_observation_history_only():
    """A stripped observation (only the whitelisted keys) gives the same vectors as the full one
    over a whole history, and two fresh encoders agree: nothing else (engine, state, seed, the
    other seat) can reach the output."""
    hist = _history()
    full, strip, again = Encoder(), Encoder(), Encoder()
    for obs, legal in hist:
        stripped = {k: copy.deepcopy(v) for k, v in obs.items() if k in ALLOWED_TOP}
        x = full.encode(obs, legal)
        assert x == strip.encode(stripped, legal) == again.encode(copy.deepcopy(obs), legal)


def test_output_does_not_depend_on_the_engine_seed_or_the_other_seat():
    seqs = []
    for seed in (0, 5):
        ep = arena_episode(seed)
        e, xs = Encoder(), []
        for f in range(60):
            if f % 6 == 0:
                xs.append(e.encode(ep.observe("A"), tuple(ep.legal_actions("A"))))
            ep.tick()
        seqs.append(xs)
    assert seqs[0] == seqs[1]


def test_encoder_module_has_no_engine_import_and_no_time_or_random():
    tree = ast.parse(inspect.getsource(enc))
    mods = {a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    mods |= {(n.module or "").split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
    assert mods <= {"__future__", "dataclasses", "agents"}


# ---- tracks in world coordinates -------------------------------------------------------------
def _scrolled(obs, left, wcol, row=1, **kw):
    o = copy.deepcopy(obs)
    o["view"] = {"left": left, "top": 1}
    o["figures"] = [_guard(row=row, col=wcol - left, **kw)]
    return o


def test_a_scroll_does_not_break_the_still_counter():
    """The same guard at world column 12 seen from window left 5, 5, 6, 6, 7 (its window column
    moves 7, 7, 6, 6, 5) stays one track, so `still` keeps growing instead of resetting."""
    obs, legal = _obs()
    e, still = Encoder(), []
    for left in (5, 5, 6, 6, 7):
        e.encode(_scrolled(obs, left, 12), legal)
        still.append(e.tracks[0].still)
    step = e.decision_every
    assert still == [step * k for k in range(1, 6)]
    assert len(e.tracks) == 1 and e.tracks[0].wcol == 12


def test_the_same_window_column_after_a_big_scroll_is_a_new_track():
    obs, legal = _obs()
    e = Encoder()
    e.encode(_scrolled(obs, 5, 12), legal)
    e.encode(_scrolled(obs, 5, 12), legal)
    assert e.tracks[0].still == 2 * e.decision_every
    e.encode(_scrolled(obs, 9, 16), legal)           # window col 7 again, world col 16
    assert e.tracks[0].wcol == 16 and e.tracks[0].still == e.decision_every


def test_window_scroll_moves_the_feature_dx_only_by_the_real_gap():
    obs, legal = _obs()
    a = _scrolled(obs, 5, 12)
    a["me"]["col"] = 4                                    # me at world 9, guard at 12 -> dx 3
    b = copy.deepcopy(a)
    b["view"] = {"left": 6, "top": 1}
    b["me"]["col"], b["figures"][0]["col"] = 3, 6         # the same world cells, window moved by one
    xa, xb = Encoder().encode(a, legal), Encoder().encode(b, legal)
    k = _idx("fig0_dx")
    assert xa[k] == xb[k] == pytest.approx(3 / enc.FIG_RANGE)


def test_figure_dx_is_scaled_by_the_four_column_range():
    obs, legal = _obs()
    for dx in (-4, -1, 0, 2, 4):
        o = _scrolled(obs, 5, 12)
        o["me"]["col"] = 4
        o["figures"][0]["col"] = 4 + dx
        x = Encoder().encode(o, legal)
        assert x[_idx("fig0_dx")] == pytest.approx(dx / enc.FIG_RANGE)


def test_guard_sight_in_the_noreact_counter_is_four_columns():
    obs, legal = _obs()
    seen = {}
    for gc in (6, 7):                                     # me at column 2, guard faces left
        o = copy.deepcopy(obs)
        o["me"].update(row=1, col=2, disguised=False)
        o["figures"] = [_guard(row=1, col=gc)]
        o["tiles"] = ["." * 10] * 3
        e = Encoder()
        e.encode(o, legal)
        seen[gc] = e.tracks[0].noreact
    assert seen[6] > 0          # distance 4 is seen (sight 4)
    assert seen[7] == 0         # distance 5 is not


# ---- the shipped weights on this line -----------------------------------------------------------
def test_shipped_weights_are_marked_invalid_for_the_new_encoder_and_warn_on_load():
    assert pol.SHIPPED_SHA256 in pol.INVALID_FOR_ENCODER
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        net = pol.load_net(pol.SHIPPED_WEIGHTS, pol.SHIPPED_SHA256)
    assert net.encoder_valid is False
    assert any("not valid" in str(x.message) and issubclass(x.category, UserWarning) for x in w)


def test_a_file_not_in_the_invalid_list_loads_silently_and_valid(tmp_path):
    data = json.loads(pol.SHIPPED_WEIGHTS.read_text())
    p = tmp_path / "w.json"
    p.write_text(json.dumps(data, indent=1))              # different bytes, different hash
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        net = pol.load_net(p, pol.file_sha256(p))
    assert net.encoder_valid is True and not w
