"""Item 2 and 5: knowledge boundary of the 12 new TR-3 features, the TR-3 masks and the kick bot.

Static: imports of agents/rl/tr3.py and agents/kick_bot.py. Dynamic: every key a seat's code reads from its own
observation during real duels (tracking dicts), compared with the keys the engine documents for a seat
(pop.versus ME_EXTRA_KEYS and the observation's own structure); anything read that the observation does not
contain would raise KeyError, and anything the code reads from `legal` is only membership tests."""
import ast
import copy
import json
import tempfile
from collections import Counter
from pathlib import Path

from agents import kick_bot
from agents.rl import tr3
from evaluation.tr3_act_eval import combos, make, play
from evaluation.tr3_act_phases import _net

ROOT = Path(__file__).resolve().parent.parent
FORBIDDEN = ("pop.versus", "pop.engine", "pop.versus_runner", "pop.arena", "pop.situations", "render", "web", "pygame",
             "server", "tools", "evaluation", "random", "time", "os", "subprocess", "socket", "urllib", "requests")


def imports(path):
    t = ast.parse((ROOT / path).read_text())
    out = []
    for n in ast.walk(t):
        if isinstance(n, ast.Import):
            out += [a.name for a in n.names]
        elif isinstance(n, ast.ImportFrom):
            out.append(n.module or "")
    return sorted(set(out))


class Track(dict):
    def __init__(self, d, path, log):
        super().__init__({k: self._wrap(v, f"{path}.{k}", log) for k, v in d.items()})
        self._p, self._l = path, log

    @staticmethod
    def _wrap(v, path, log):
        if isinstance(v, dict):
            return Track(v, path, log)
        if isinstance(v, list) and v and isinstance(v[0], dict):
            return [Track(x, path + "[]", log) for x in v]
        return v

    def __getitem__(self, k):
        self._l[f"{self._p}.{k}"] += 1
        return super().__getitem__(k)

    def get(self, k, default=None):
        self._l[f"{self._p}.{k}"] += 1
        return super().get(k, default)


def reads():
    log_enc, log_mask, log_bot = Counter(), Counter(), Counter()
    with tempfile.TemporaryDirectory() as d:
        path, sha = _net(d, 1, 3.0)
        ctrl = tr3.make_tr3_rival(path, sha)
        orig = ctrl.decide
        enc = tr3.EncoderTR3(6)
        hidden = {"seed", "state", "other_hearts", "outcome", "minutes_left"}

        def spy(obs, legal):
            if len(obs) and obs:
                enc.update(Track(obs, "obs", log_enc))
                enc.features(Track(obs, "obs", log_enc), legal, None)
                tr3.macro_mask_tr3(Track(obs, "obs", log_mask), legal)
            return orig(obs, legal)
        ctrl.decide = spy
        for (p, seat, first) in combos()[:16]:
            play(ctrl, make("baseline-kick-v1"), p, seat, first, 10_000)
    kb_orig = kick_bot.KickExecutor.step

    def bot_step(self, obs, legal):
        return kb_orig(self, Track(obs, "obs", log_bot), legal)
    kick_bot.KickExecutor.step = bot_step
    try:
        for (p, seat, first) in combos()[:16]:
            play(make("baseline-kick-v1"), make("baseline-weapon-spk4"), p, seat, first, 10_000)
    finally:
        kick_bot.KickExecutor.step = kb_orig
    norm = lambda c: sorted({k.replace("[]", "") for k in c})
    return {"encoder_reads": norm(log_enc), "mask_reads": norm(log_mask), "kick_bot_reads": norm(log_bot)}


def main():
    out = {"imports": {f: imports(f) for f in ("agents/rl/tr3.py", "agents/kick_bot.py")}}
    out["forbidden_import_hits"] = {f: [m for m in v if any(m == b or m.startswith(b + ".") for b in FORBIDDEN)]
                                    for f, v in out["imports"].items()}
    out["reads"] = reads()
    print(json.dumps(out, indent=1))


main()
