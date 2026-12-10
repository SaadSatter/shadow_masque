"""TR-3 action vocabulary: the TR-2 macros plus THROW and KICK (decision #291, CQ-1; task TR3-ACT).

Everything TR-3 adds lives here. TR-2 is untouched: `agents/rl/encoder.py`, `policy.py`, `sampling.py`,
`agents/macros.py` and the trainer are byte-identical (a test pins their SHA-256), so the locked weights
(`254690a8...`) still load through `policy.load_net` and the 8-macro, 251-feature encoder.

Vocabulary. `MACRO_SLOTS_TR3` is the TR-2 nine slots in the same order (RIG_TRAP stays slot 8 and always
masked, #191) followed by `THROW` (9) and `KICK` (10). Appending keeps every TR-2 index.

Legality comes from the engine's legal list for this seat and nothing else:

* THROW: `"THROW"` is in the legal list (the engine lists it only for a standing seat with a drawn
  sword, R-V08) and the observation says the seat is armed. The expansion sends the same `THROW` input a
  human sends; if the nearest live figure in the row is behind the seat it first turns (one `LEFT`/`RIGHT`,
  the same turn STRIKE uses), then throws. Where the blade goes is the engine's business.
* KICK: R-V10 allows a dive kick only in the air frames of a jump, which last about two runner decisions,
  while a macro is chosen every four. So the macro is the whole move: from a standing, idle seat with a live
  figure in its row within `KICK_REACH` columns and no wall between, it sends `JUMP_<toward it>` (a flip,
  R-V22), then sends `KICK` at the first decision whose legal list contains `KICK`. It never sends `KICK`
  unless that decision's legal list has it. A vertical hop has no `KICK` (engine, tested), and the expansion
  never sends a direction during a hop (that would turn it into a flip, R-V22).

Encoder. `EncoderTR3` is the TR-2 encoder's 251 features, unchanged and in the same positions, then two
`last_macro_*` slots for the new macros (and the old `last_macro_none` flag is cleared when the last macro was
a new one), then ten features read only from this seat's own observation and legal list: own flip phase,
flipping, kicking, `KICK` legal, `THROW` legal, and the nearest live figure's same-row flag, signed distance
ahead, kick zone, throw zone and wall-between. The sword held is the existing `me_armed`. Nothing here reads
the other rival's identity, trap ownership, the seed, other rooms or the engine.

Opponent hook. The kicking opponent is built by TR3-KICKBOT (tech lead); this module only names it
(`KICK_OPPONENT_KIND`) and resolves it lazily (`resolve_kick_opponent`). Training-only, never H7.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from agents.macros import MacroController, MacroExecutor, _facing
from agents.rl.encoder import (FEATURE_NAMES, FIG_RANGE, MACRO_SLOTS, N_FEATURES, Encoder, _fields_key,
                               _wall_between, macro_mask)
from agents.rl.policy import MACRO_EVERY, FORMAT, Net, PolicyMacro, WeightsError, file_sha256
from pop.seats import WAIT

NEW_MACROS = ("THROW", "KICK")
MACRO_SLOTS_TR3: tuple[str, ...] = MACRO_SLOTS + NEW_MACROS          # 11 slots
KICK_REACH = 4                    # columns: the sight range, and the flip's landing span (R-V22, RC4-DK)
THROW_MIN, THROW_MAX = 3, 6       # the scripted weapon bot's throw band (agents/weapon_baseline.py)
MAX_DECISIONS_TR3 = {"THROW": 6, "KICK": 8}
_LEAP_EFFECTS = ("flipped", "jumped")

# ------------------------------------------------------------------ features
_EXTRA = ("me_flip_phase", "me_flipping", "me_kicking", "me_kick_legal", "me_throw_legal",
          "tgt_same_row", "tgt_ahead_dist", "tgt_in_kick_zone", "tgt_in_throw_zone", "tgt_wall_between")
FEATURE_NAMES_TR3: list[str] = list(FEATURE_NAMES) + ["last_macro_THROW", "last_macro_KICK"] + list(_EXTRA)
N_FEATURES_TR3 = len(FEATURE_NAMES_TR3)
_NONE_AT = FEATURE_NAMES.index("last_macro_none")


def _live(obs: dict) -> list[dict]:
    return [f for f in obs["figures"] if f["posture"] not in ("downed", "dead")]


def _in_row_reach(obs: dict) -> list[dict]:
    """Live figures in my row within KICK_REACH columns with no wall between, nearest first."""
    me, tiles = obs["me"], obs["tiles"]
    out = [f for f in _live(obs) if f["row"] == me["row"] and 1 <= abs(f["col"] - me["col"]) <= KICK_REACH
           and not _wall_between(tiles, me["row"], me["col"], f["col"])]
    return sorted(out, key=lambda f: (abs(f["col"] - me["col"]), _fields_key(f)))


def _idle(me: dict) -> bool:
    m = me.get("motion")
    return me["posture"] == "standing" and (m is None or m["effect"] == "waited")


class EncoderTR3(Encoder):
    """TR-2 features, unchanged, then the TR-3 additions (module docstring)."""

    def features(self, obs: dict, legal: tuple, status: dict | None = None) -> list[float]:
        x = list(super().features(obs, legal, status))
        last = status["macro"] if status else None
        if last in NEW_MACROS:
            x[_NONE_AT] = 0.0                    # the TR-2 flag means "not one of the TR-2 slots"
        x += [float(last == "THROW"), float(last == "KICK")]
        me, m = obs["me"], obs["me"].get("motion")
        flipping = m is not None and m["effect"] in _LEAP_EFFECTS
        phase = (min(1.0, m["frame"] / max(1, m["frames"])) if flipping else 0.0)
        x += [phase, float(flipping), float(m is not None and m["effect"] == "kicked"),
              float("KICK" in legal), float("THROW" in legal)]
        live = _live(obs)
        t = min(live, key=lambda f: (abs(f["row"] - me["row"]) * 4 + abs(f["col"] - me["col"]),
                                     _fields_key(f)), default=None)
        if t is None:
            return x + [0.0] * 5
        face = 1 if me["facing"] == "right" else -1
        ahead = (t["col"] - me["col"]) * face
        same = t["row"] == me["row"]
        wall = same and t["col"] != me["col"] and _wall_between(obs["tiles"], me["row"], me["col"], t["col"])
        x += [float(same), max(-1.0, min(1.0, ahead / FIG_RANGE)),
              float(same and 1 <= abs(ahead) <= KICK_REACH and not wall),
              float(same and THROW_MIN <= ahead <= THROW_MAX and not wall), float(wall)]
        return x


# ------------------------------------------------------------------ mask
def macro_mask_tr3(obs: dict, legal: tuple) -> list[bool]:
    """The TR-2 mask for slots 0 to 8, then THROW and KICK from the engine's legal list."""
    base = macro_mask(obs, legal)
    if not legal:
        return base + [False, False]
    me = obs["me"]
    throw = "THROW" in legal and bool(me["armed"])
    kick = "KICK" in legal
    if not kick and _idle(me):
        for f in _in_row_reach(obs)[:1]:
            kick = ("JUMP_RIGHT" if f["col"] > me["col"] else "JUMP_LEFT") in legal
    return base + [throw, kick]


# ------------------------------------------------------------------ executor
class Tr3Executor(MacroExecutor):
    """The stock executor plus THROW and KICK. Every other macro runs the stock code."""

    def _begin_state(self) -> None:
        super()._begin_state()
        self._launched = False
        self._turned = False

    def begin(self, macro: str, suspects=(), **params) -> None:
        if macro not in NEW_MACROS:
            return super().begin(macro, suspects, **params)
        super().begin("WAIT", suspects, **params)        # fresh state, then name the real macro
        self.macro, self.state, self.reason = macro, "running", None

    def _expand(self, ctx) -> str:
        if self.macro not in NEW_MACROS:
            return super()._expand(ctx)
        if ctx.me["posture"] == "falling":
            return WAIT
        if self.n > MAX_DECISIONS_TR3[self.macro]:
            return self._fail("timeout")
        return self._do_throw(ctx) if self.macro == "THROW" else self._do_kick(ctx)

    def _do_throw(self, ctx) -> str:
        me = ctx.me
        if "THROW" not in ctx.legal or not me["armed"]:
            return WAIT if ctx.moving else self._fail("not_legal")
        row = [f for f in _live(ctx.obs) if f["row"] == me["row"] and f["col"] != me["col"]]
        if row and not self._turned and not ctx.moving:
            t = min(row, key=lambda f: (abs(f["col"] - me["col"]), _fields_key(f)))
            want = +1 if t["col"] > me["col"] else -1
            if _facing(me["facing"]) != want:
                self._turned = True
                return "RIGHT" if want > 0 else "LEFT"
        return self._done("THROW")

    def _do_kick(self, ctx) -> str:
        if "KICK" in ctx.legal:
            return self._done("KICK")                    # the engine lists it: mid-flip, R-V10
        if ctx.moving:
            return WAIT                                  # in flight before the kick window, or not idle
        if self._launched:
            return self._fail("no_kick_window")          # landed without a KICK being legal
        near = _in_row_reach(ctx.obs)
        if not near:
            return self._fail("no_target")
        jump = "JUMP_RIGHT" if near[0]["col"] > ctx.me["col"] else "JUMP_LEFT"
        if jump not in ctx.legal:
            return self._fail("no_jump")
        self._launched = True
        return jump


class Tr3MacroController(MacroController):
    """`MacroController` that drives a `Tr3Executor`."""

    def __init__(self, *a, **k) -> None:
        super().__init__(*a, **k)
        self.executor = Tr3Executor(k.get("decision_every", 6))


# ------------------------------------------------------------------ policy and loader
def load_net_tr3(path, sha256: str | None) -> Net:
    """Like `policy.load_net`, for the TR-3 vocabulary and encoder. A hash is always required."""
    if not sha256:
        raise WeightsError("an expected SHA-256 is required to load weights")
    got = file_sha256(path)
    if got != str(sha256).lower():
        raise WeightsError(f"weights hash mismatch: file {got}, expected {sha256}")
    data = json.loads(Path(path).read_text())
    if data.get("format") != FORMAT:
        raise WeightsError("unknown weights format")
    sizes = data["sizes"]
    if sizes[0] != N_FEATURES_TR3 or sizes[-1] != len(MACRO_SLOTS_TR3) or data["macros"] != list(MACRO_SLOTS_TR3):
        raise WeightsError("weights do not fit the TR-3 encoder or macro vocabulary")
    layers = [(l["w"], l["b"]) for l in data["layers"]]
    for (w, b), n_in, n_out in zip(layers, sizes, sizes[1:]):
        if len(w) != n_in or any(len(r) != n_out for r in w) or len(b) != n_out:
            raise WeightsError("layer shape does not match sizes")
    return Net(sizes, layers)


class PolicyMacroTR3(PolicyMacro):
    """`PolicyMacro` over the TR-3 encoder, mask and slots; same cadence and target rule."""

    def __init__(self, net: Net, macro_every: int = MACRO_EVERY, decision_every: int = 6,
                 sampler=None) -> None:
        super().__init__(net, macro_every, decision_every, sampler)
        self.encoder = EncoderTR3(decision_every)

    def choose(self, obs: dict, legal: tuple, status: dict):
        from agents.rl.policy import nearest_target
        try:
            self.encoder.update(obs)
            target = nearest_target(obs)
            self._since += 1
            if (status["state"] == "running" and status["macro"] in MACRO_SLOTS_TR3
                    and self._since < self.macro_every):
                return status["macro"], {"suspects": target}
            x = self.encoder.features(obs, legal, status)
            mask = macro_mask_tr3(obs, legal)
            a = self.net.act(x, mask) if self.sampler is None else self.sampler.act(self.net, x, mask)
            self._since = 0
            self.picks.append({"macro": MACRO_SLOTS_TR3[a]})
            return MACRO_SLOTS_TR3[a], {"suspects": target}
        except Exception:                      # a controller error must not stop the seat
            self.errors += 1
            if self.sampler is not None:
                self.sampler.note_fallback("policy_error")
            return "WAIT"


def make_tr3_rival(path, sha256: str, name: str | None = None, decision_every: int = 6,
                   macro_every: int = MACRO_EVERY, sampling=None) -> Tr3MacroController:
    net = load_net_tr3(path, sha256)
    pm = PolicyMacroTR3(net, macro_every, decision_every, sampler=sampling)
    ctrl = Tr3MacroController(pm, name=name or f"ppo-tr3-{sha256[:8]}", kind="policy",
                              decision_every=decision_every, macro_every=1)
    ctrl.policy_macro = pm
    ctrl.policy_errors = lambda: pm.errors
    return ctrl


# ------------------------------------------------------------------ vocabulary descriptors (trainer wiring)
@dataclass(frozen=True)
class Vocab:
    """What a trainer, evaluator or loader needs to switch between the TR-2 and TR-3 vocabularies."""
    name: str
    slots: tuple
    n_features: int
    encoder: Callable
    mask: Callable
    controller: Callable


VOCAB_TR2 = Vocab("tr2-8macro", MACRO_SLOTS, N_FEATURES, Encoder, macro_mask, MacroController)
VOCAB_TR3 = Vocab("tr3-10macro", MACRO_SLOTS_TR3, N_FEATURES_TR3, EncoderTR3, macro_mask_tr3,
                  Tr3MacroController)

# ------------------------------------------------------------------ the kicking opponent (training only)
KICK_OPPONENT_KIND = "baseline-kick-v1"          # agents/kick_bot.py NAME (TR3-KICKBOT, cea972c)
KICK_OPPONENT_FACTORY = "agents.kick_bot.make_kick_bot"
KICK_OPPONENT_SHARE = 20.0
KICK_OPPONENT_PROPOSED_SHARE = KICK_OPPONENT_SHARE      # name kept from the TR3-ACT report
SNAPSHOT_SHARE = 25.0
# #292.2 (Saad, 2026-12-09): kicker 20, snapshot 25, the four scripted shares reduced proportionally so that
# the four sum to 55. Exact scale 55/75 of 20/15/20/20 = 14.667 / 11 / 14.667 / 14.667; integers by the
# largest-remainder rule (floors 14/11/14/14 = 53, remainders .667/0/.667/.667, the two extra points go to the
# first two tied remainders in listing order): 15 / 11 / 15 / 14, sum 55. (The TR3-ACT proposal rounded to
# 15/10/15/15; disguise at 10 was 0.33 lower than the exact scale 11.) Training only; never H7.
D6_SCRIPTED_MIX = {"baseline-4-spk1": 20, "baseline-disguise-spk1": 15, "baseline-weapon-spk4": 20,
                   "baseline-lurk-spk1": 20}
TR3_MIX = {"baseline-4-spk1": 15.0, "baseline-disguise-spk1": 11.0, "baseline-weapon-spk4": 15.0,
           "baseline-lurk-spk1": 14.0, KICK_OPPONENT_KIND: KICK_OPPONENT_SHARE, "snapshot": SNAPSHOT_SHARE}
TR3_MIX_PROPOSAL = TR3_MIX                       # old name, now the approved mix


def mix_before_first_snapshot(mix: dict | None = None) -> dict:
    """The pre-snapshot rule unchanged (decision #203/#284, tools/rl/train.py NO_SNAPSHOT_RULE): the snapshot
    share is not redistributed in the config; while the pool is empty a `snapshot` draw is replaced by a draw
    among the other kinds in proportion to their weights. This returns those proportions (percent), so the
    early-update kicker share is 20/75 = 26.67 percent. A helper for the trainer wiring and tests only."""
    mix = dict(TR3_MIX if mix is None else mix)
    rest = {k: v for k, v in mix.items() if k != "snapshot"}
    total = sum(rest.values())
    return {k: 100.0 * v / total for k, v in rest.items()}


class KickOpponentMissing(RuntimeError):
    pass


def resolve_kick_opponent():
    """The kicking bot's factory (agents.kick_bot.make_kick_bot, a MacroController). Plain lazy import (no
    dynamic import: test_pt3_c1_qa). Never a silent stand-in."""
    try:
        from agents.kick_bot import make_kick_bot
    except ImportError as e:
        raise KickOpponentMissing(f"{KICK_OPPONENT_KIND} not available ({KICK_OPPONENT_FACTORY})") from e
    return make_kick_bot


# ------------------------------------------------------------------ kick metrics (evaluation only, not reward)
KICK_DAMAGE_WINDOW = 60      # frames after a kick knockdown in which the victim's hearts lost are counted (secondary)
KICK_DAMAGE_WINDOW_NEAR = 30  # the direct follow-up number (TR3-ACT-eval N3, Gate 2 recommendation; TR3-WIRE item 3)


class KickMeter:
    """Counts, per seat, kicks started, kicks that knocked a rival down, kicks that downed a guard, disarms
    (a drawn sword lost by a rival: by a kick, or otherwise) and hearts the victim loses within
    KICK_DAMAGE_WINDOW frames after a kick knockdown. Kept entirely outside the reward (#292.3): the trainer's
    reward never reads it. It reads the authoritative Duel, so it is an evaluator/logger tool, never given to
    a seat. Call `update(duel)` once per tick (MeteredEpisode does).

    What the heart counts mean (TR3-WIRE, Gate 2 N3): `hearts_lost_30f` and `hearts_lost_60f` are the hearts the
    VICTIM lost within 30 and 60 frames of a kick knockdown, from any cause, not damage the kicker is shown to
    have caused (the meter records no source). `damage_after_kick` is the same quantity as `hearts_lost_60f`, kept
    under its old name. `knockdowns_victim_armed` counts rival knockdowns in which the victim held a drawn sword
    on the tick before, so disarm opportunities are countable (the disarm itself is `disarms_by_kick`)."""

    FIELDS = ("kick_attempts", "kick_knockdowns", "kick_guard_knockdowns", "disarms_by_kick",
              "disarms_other", "damage_after_kick", "hearts_lost_30f", "hearts_lost_60f",
              "knockdowns_victim_armed")

    def __init__(self) -> None:
        self.counts = {s: dict.fromkeys(self.FIELDS, 0) for s in ("A", "B")}
        self._prev = None
        self._hp_last: dict = {}
        self._watch: list[tuple[str, int, int, str]] = []  # (victim seat, expires at frame, hp at knockdown, attacker)

    def update(self, duel) -> None:
        cur = {}
        for s, r in duel.rivals.items():
            cur[s] = {"kick": bool(r.attack and r.attack.get("kind") == "kick"), "down": r.knocked_down,
                      "sword": r.sword, "hp": r.kid.hp}
        gcur = {n: (g.knocked_down) for n, g in duel.guards.items()}
        if self._prev is not None:
            p, gp = self._prev
            for s in cur:
                o = "B" if s == "A" else "A"
                kicking = cur[s]["kick"] or p[s]["kick"]
                if cur[s]["kick"] and not p[s]["kick"]:
                    self.counts[s]["kick_attempts"] += 1
                if kicking and cur[o]["down"] and not p[o]["down"]:
                    self.counts[s]["kick_knockdowns"] += 1
                    self._watch.append((o, duel.frames + KICK_DAMAGE_WINDOW, cur[o]["hp"], s))
                    if p[o]["sword"] == "drawn":
                        self.counts[s]["knockdowns_victim_armed"] += 1
                if kicking and any(v and not gp.get(n) for n, v in gcur.items()):
                    self.counts[s]["kick_guard_knockdowns"] += 1
            keep = []
            for victim, until, hp0, attacker in self._watch:
                lost = max(0, self._hp_last.get(victim, hp0) - cur[victim]["hp"])
                if lost:
                    self.counts[attacker]["damage_after_kick"] += lost
                    self.counts[attacker]["hearts_lost_60f"] += lost
                    if duel.frames <= until - KICK_DAMAGE_WINDOW + KICK_DAMAGE_WINDOW_NEAR:
                        self.counts[attacker]["hearts_lost_30f"] += lost
                if duel.frames < until and cur[victim]["hp"] > 0:
                    keep.append((victim, until, cur[victim]["hp"], attacker))
            self._watch = keep
        self._hp_last = {s: cur[s]["hp"] for s in cur}
        self._prev = (cur, gcur)

    def new_episode(self) -> None:
        """Counts accumulate over episodes; the per-tick comparison state does not."""
        self._prev, self._hp_last, self._watch = None, {}, []

    def on_drop(self, duel, victim) -> None:
        """Called by metered_episode_factory whenever the engine knocks a rival's sword away (Duel.drop_sword:
        the disarm contact R-V07 or a kick's 25 percent roll R-V10). Attributed to the other seat."""
        attacker = "B" if victim.seat == "A" else "A"
        a = duel.rivals[attacker].attack
        field = "disarms_by_kick" if a and a.get("kind") == "kick" else "disarms_other"
        self.counts[attacker][field] += 1

    def totals(self) -> dict:
        return {f: sum(self.counts[s][f] for s in self.counts) for f in self.FIELDS}


def metered_episode_factory(base_factory, meter: "KickMeter"):
    """Wrap a VersusEpisode factory so each tick feeds `meter`. Evaluation and logging only."""
    def make():
        ep = base_factory()
        inner = ep.tick
        meter.new_episode()
        hooked = []                                  # the Duel(s) already patched (VersusEpisode.reset builds a new one)

        def hook(duel):
            if any(duel is h for h in hooked):
                return
            hooked.append(duel)
            drop = duel.drop_sword

            def drop_sword(r, behind):
                meter.on_drop(duel, r)
                return drop(r, behind)
            duel.drop_sword = drop_sword

        hook(ep._duel)

        def tick():
            hook(ep._duel)                           # a runner's ep.reset(seed) replaces the Duel: re-hook before stepping
            inner()
            meter.update(ep._duel)
        ep.tick = tick
        return ep
    return make


# ------------------------------------------------------------------ the playtest rival (P02-TR3-BUILD, #300)
# TR-3 (tr3-run-1, last weights, greedy) is selected for the external playtest by a documented exception.
# It is opt-in: `agents.modes` uses it only when `SM_RIVAL=tr3` or the build carries `agents/rl/rival.json`.
# The default rival stays TR-2 (`policy.RIVAL_*`), byte-identical.
TR3_WEIGHTS = Path(__file__).resolve().parent / "weights" / "tr3-run-1.json"
TR3_SHA256 = "7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab"
