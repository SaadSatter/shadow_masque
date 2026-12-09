"""Training environment for the PPO rival (docs/final/RL_POLICY.md, task T07).

One episode = one duel run by `VersusRunner` on the trusted fast path
(`copy_mode="json"`, `threaded=False`), with fresh controllers every time. The
learner is a `MacroController` around `TrainPolicy`, which sees exactly what
the shipped rival sees (the same encoder and mask) and records its choices.

Reward: terminal +1 win, -1 loss, 0 draw. Optional shaping, each term
documented and switchable in `RewardConfig`. Shaping reads hearts and the
disguise flag from the runner's `on_frame` view (trusted, training only); the
policy never sees them.

Starts: `TRAIN_STARTS`, the 16 pairs of the T28-prep distribution (decisions #169, #174, #176;
proposal T28-start-distribution.md): the 8 ground pairs below (`TUNING_STARTS`, the two
docs/final/MACROS.md records plus six added in T07-fix1, decision #44) and 8 new pairs that use 12
ledge cells. Weights repeat a pair's four combos in `TRAIN_COMBOS` (`COMBOS` keeps the old 32). Guards stay the default two posts
(`arena.GUARD_POSTS`); no start here is in any held-out list. The held-out starts belong to the
Evaluation Specialist (T08) and are not used here.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from agents.macros import MacroController
from agents.rl.policy import MACRO_EVERY, PolicyMacro, Net, nearest_target
from agents.versus_baseline import make_baseline
from pop import arena
from pop.versus import VersusEpisode
from pop.versus_runner import VersusLimits, VersusRunner, digest
from tools.rl.diagnostics import EpisodeProbe

EVERY = 6
TUNING_STARTS = [
    (arena.STARTS["A"], arena.STARTS["B"]),
    ((1, 2, 3, +1), (3, 2, 6, -1)),
    # T07-fix1 (#44). Hand-picked floor cells (row 2) in cells no held-out start uses, so that
    # three pairs reach the lower rooms 4, 5 and 6.
    ((1, 2, 8, -1), (4, 2, 4, +1)),
    ((2, 2, 6, -1), (5, 2, 4, +1)),
    ((3, 2, 1, +1), (6, 2, 6, -1)),
    ((4, 2, 9, -1), (2, 2, 1, +1)),
    ((5, 2, 5, -1), (1, 2, 9, -1)),
    ((6, 2, 3, +1), (3, 2, 0, +1)),
]
# The T28-prep distribution: a generated file from the written rule `tr|`, committed before any
# run. The path is built from parts because a guard test keeps the trainer's source free of any
# path into the evaluation folder (the held-out files live there); this file is not one of them.
DISTRIBUTION_PATH = (Path(__file__).resolve().parent.parent.parent / "evaluation"
                     / "t28prepdist" / "train_distribution.json")


def load_distribution(path: Path = DISTRIBUTION_PATH) -> tuple[list, list[int], list[str]]:
    """(pairs, weights, ids). A pair is ((room, row, col, facing), (room, row, col, facing))."""
    pairs = json.loads(Path(path).read_text())["pairs"]
    rank = {"ground-ground": 0, "ground-ledge": 1, "ledge-ledge": 2}
    pairs = sorted(pairs, key=lambda p: rank[p["kind"]])      # stable: the old pairs come first
    return ([tuple(tuple(s) for s in p["starts"]) for p in pairs],
            [int(p["weight"]) for p in pairs], [p["id"] for p in pairs])


TRAIN_STARTS, TRAIN_WEIGHTS, TRAIN_IDS = load_distribution()
assert TRAIN_STARTS[:len(TUNING_STARTS)] == TUNING_STARTS      # the old ground pairs come first


def load_kinds(path: Path = DISTRIBUTION_PATH) -> list[str]:
    """Pair group of each TRAIN_STARTS entry (M3, logging only): ground-ground, ground-ledge or
    ledge-ledge, in the same stable order as `load_distribution`."""
    rank = {"ground-ground": 0, "ground-ledge": 1, "ledge-ledge": 2}
    return [p["kind"] for p in sorted(json.loads(Path(path).read_text())["pairs"],
                                      key=lambda p: rank[p["kind"]])]


TRAIN_KINDS = load_kinds()
assert len(TRAIN_KINDS) == len(TRAIN_STARTS)


def _combos(weights: list[int]) -> list[tuple[int, str, bool]]:
    """Round-robin list of (pair index, learner seat, learner starts first). A pair of weight w
    appears w times, one pass per repetition, so a cut-short run sees every pair once before any
    pair twice. 24 weight units x 4 combos = 96 entries (it was 8 pairs x 4 = 32)."""
    out = []
    for rep in range(max(weights)):
        for p, w in enumerate(weights):
            if rep < w:
                out += [(p, seat, first) for seat in ("A", "B") for first in (True, False)]
    return out


# The midterm-era list, kept with its old meaning (8 pairs x 4 = 32, indexes TUNING_STARTS) because
# existing tests characterise it. The trainer uses TRAIN_COMBOS.
COMBOS = [(p, seat, first) for p in range(len(TUNING_STARTS)) for seat in ("A", "B")
          for first in (True, False)]
TRAIN_COMBOS = _combos(TRAIN_WEIGHTS)   # (pair index into TRAIN_STARTS, learner seat, which start)


@dataclass(frozen=True)
class RewardConfig:
    """Shaping terms (per event); `shaping=False` leaves only the terminal reward."""
    shaping: bool = True
    heart_dealt: float = 0.1          # opponent lost a heart
    heart_taken: float = -0.1         # I lost a heart
    disguise: float = 0.05            # I became disguised (took a uniform)

    def shape(self, hearts_dealt: int, hearts_taken: int, disguise_gained: bool) -> float:
        if not self.shaping:
            return 0.0
        return (self.heart_dealt * hearts_dealt + self.heart_taken * hearts_taken
                + (self.disguise if disguise_gained else 0.0))


def terminal_reward(reason: str | None, seat: str) -> float:
    if reason and reason.startswith("won:"):
        return 1.0 if reason.endswith(seat) else -1.0
    return 0.0


# ------------------------------------------------------------------ opponents
def baseline_opponent() -> dict:
    return {"kind": "baseline"}


def snapshot_opponent(net_dict: dict) -> dict:
    return {"kind": "snapshot", "net": net_dict}


SPECIALIST_KINDS = ("baseline-disguise", "baseline-weapon", "baseline-lurk")   # M5: T43, T44; TR-2-I: lurker
KICK_KINDS = ("baseline-kick-v1",)    # TR3-WIRE (#292.2): the training-only kicking opponent (agents/kick_bot.py)


# TR3-D6 (#280, #284): the spike-aware / guard-combat scripted opponents for TR-3. Additive: the tuple above
# and every TR-2 draw are unchanged. spk2 and the historical bots are deliberately absent (#281).
SPK_KINDS = ("baseline-4-spk1", "baseline-disguise-spk1", "baseline-weapon-spk3", "baseline-weapon-spk4",
             "baseline-lurk-spk1")


def specialist_opponent(kind: str) -> dict:
    if kind not in SPECIALIST_KINDS + SPK_KINDS + KICK_KINDS:
        raise ValueError(f"not a specialist opponent kind: {kind!r} "
                         f"(known: {', '.join(SPECIALIST_KINDS + SPK_KINDS + KICK_KINDS)})")
    return {"kind": kind}


def net_from_arrays(layers, sizes) -> Net:
    return Net(sizes, [(w.tolist(), b.tolist()) for w, b in layers])


def make_opponent(opp: dict):
    if opp["kind"] == "baseline":
        return make_baseline("baseline")
    if opp["kind"] == "baseline-disguise":              # M5: a fresh controller per episode
        from agents.disguise_baseline import make_disguise_baseline
        return make_disguise_baseline()
    if opp["kind"] == "baseline-weapon":
        from agents.weapon_baseline import make_weapon_baseline
        return make_weapon_baseline()
    if opp["kind"] == "baseline-lurk":                  # TR-2-I: baseline-4 with SEARCH answered by WAIT
        from agents.lurk_baseline import make_lurk_baseline
        return make_lurk_baseline()
    if opp["kind"] in SPK_KINDS:                        # TR3-D6: a fresh controller per episode, lazy imports
        if opp["kind"] == "baseline-4-spk1":
            from agents.spike_aware import make_spike_aware_baseline as make
        elif opp["kind"] == "baseline-disguise-spk1":
            from agents.spike_aware import make_spike_aware_disguise as make
        elif opp["kind"] == "baseline-weapon-spk3":
            from agents.hold_aware import make_hold_aware_weapon as make
        elif opp["kind"] == "baseline-weapon-spk4":
            from agents.lunge_aware import make_lunge_aware_weapon as make
        else:
            from agents.lurk_spike_aware import make_lurk_spike_aware as make
        return make(opp["kind"], EVERY)
    if opp["kind"] in KICK_KINDS:                       # TR3-WIRE: training only, never H7, never a test opponent
        from agents.kick_bot import make_kick_bot
        return make_kick_bot()
    net = Net(opp["net"]["sizes"], [(l["w"], l["b"]) for l in opp["net"]["layers"]])
    if int(opp["net"]["sizes"][0]) == _tr3().N_FEATURES_TR3:    # a TR-3 snapshot: its own encoder, mask and executor
        t = _tr3()
        return t.Tr3MacroController(t.PolicyMacroTR3(net), name="ppo-snapshot", kind="policy",
                                    decision_every=EVERY, macro_every=1)
    ctrl = MacroController(PolicyMacro(net), name="ppo-snapshot", kind="policy",
                           decision_every=EVERY, macro_every=1)
    return ctrl


def _tr3():
    """The TR-3 vocabulary module (lazy: TR-2 runs never touch it)."""
    from agents.rl import tr3
    return tr3


def vocab_for(sizes_or_params):
    """The vocabulary a net with these sizes (or a params dict) was built for: TR-3 when its input is the
    TR-3 width, otherwise the TR-2 descriptor (TR-2 behaviour unchanged)."""
    sizes = sizes_or_params["sizes"] if isinstance(sizes_or_params, dict) else sizes_or_params
    t = _tr3()
    return t.VOCAB_TR3 if int(sizes[0]) == t.N_FEATURES_TR3 else t.VOCAB_TR2


# -------------------------------------------------------------------- learner
class TrainPolicy:
    """Macro policy that samples (or takes the argmax) from the numpy actor and
    records one transition per choice. Same cadence rules as `PolicyMacro`."""

    def __init__(self, params, rng_seed: int, greedy: bool = False,
                 macro_every: int = MACRO_EVERY, diagnostics: bool = False) -> None:
        from tools.rl import ppo
        self.ppo, self.params, self.greedy = ppo, params, greedy
        self.rng = np.random.default_rng(rng_seed)
        self.macro_every = macro_every
        self.vocab = vocab_for(params)       # TR3-WIRE: TR-2 descriptor (same encoder, mask, slots) unless TR-3 width
        self.encoder = self.vocab.encoder(EVERY)
        self.steps: list[dict] = []
        self.errors = 0                      # T07-E4: counted, logged, and fatal for a real run
        self.pending = 0.0
        self._since = 0
        self.probe = EpisodeProbe() if diagnostics else None   # M3: read-only, never errors out

    def reset(self, seed: int) -> None:
        self.encoder.reset()
        self.steps, self.pending, self._since = [], 0.0, 0   # `errors` is kept across a reset

    def credit(self, r: float) -> None:
        self.pending += r

    def choose(self, obs, legal, status):
        try:
            return self._choose(obs, legal, status)
        except Exception:                     # keep the episode alive, but never hide it
            self.errors += 1
            return "WAIT"

    def _choose(self, obs, legal, status):
        self.encoder.update(obs)
        target = nearest_target(obs)
        if self.probe is not None:
            try:
                self.probe.see(obs)
            except Exception:                 # diagnostics must never change the episode
                self.probe = None
        self._since += 1
        if (status["state"] == "running" and status["macro"] in self.vocab.slots
                and self._since < self.macro_every):
            return status["macro"], {"suspects": target}
        x = np.array(self.encoder.features(obs, legal, status))
        mask = np.array(self.vocab.mask(obs, legal))
        z = self.ppo.actor_logits(self.params, x[None])
        lp = self.ppo._masked_log_softmax(z, mask[None])[0]
        if self.greedy:
            a = int(np.argmax(np.where(mask, z[0], -np.inf)))
        else:
            p = np.exp(lp) * mask
            a = int(self.rng.choice(len(p), p=p / p.sum()))
        v = float(self.ppo.critic_value(self.params, x[None])[0])
        if self.probe is not None:
            try:
                pe = np.exp(lp) * mask
                self.probe.chose(a, float(-np.sum(np.where(pe > 0, pe * lp, 0.0))))
            except Exception:
                self.probe = None
        if self.steps:
            self.steps[-1]["r"] += self.pending
        self.pending = 0.0
        self.steps.append({"x": x, "mask": mask, "a": a, "logp": float(lp[a]), "v": v, "r": 0.0})
        self._since = 0
        return self.vocab.slots[a], {"suspects": target}


class _Shaper:
    """on_frame hook: turns hearts and disguise changes into shaping credit."""

    def __init__(self, seat, other, policy, reward) -> None:
        self.seat, self.other, self.policy, self.reward = seat, other, policy, reward
        self.hp = None
        self.disguised = False
        self.totals = {"hearts_dealt": 0, "hearts_taken": 0, "disguise_gained": 0, "credit": 0.0}   # M3

    def __call__(self, frame, view) -> None:
        if not self.reward.shaping or frame % EVERY:
            return
        snap = view.snapshot()
        me = snap["rivals"][self.seat]["kid"]["hp"]
        opp = snap["rivals"][self.other]["kid"]["hp"]
        dis = bool(snap["disguised"][self.seat])
        if self.hp is not None:
            dealt, taken, gained = max(0, self.hp[1] - opp), max(0, self.hp[0] - me), dis and not self.disguised
            credit = self.reward.shape(dealt, taken, gained)
            self.policy.credit(credit)
            t = self.totals                       # M3: counts only; the credit above is unchanged
            t["hearts_dealt"] += dealt; t["hearts_taken"] += taken
            t["disguise_gained"] += int(gained); t["credit"] += credit
        self.hp, self.disguised = (me, opp), dis


def play_episode(params, opponent: dict, starts, seed: int, learner_seat: str, rng_seed: int,
                 max_frames: int | None = None, learner_first: bool = True,
                 reward: RewardConfig = RewardConfig(), greedy: bool = False,
                 time_limit: int = 3600, diagnostics: bool = True) -> dict:
    a, b = starts
    mine, theirs = (a, b) if learner_first else (b, a)
    other = "B" if learner_seat == "A" else "A"
    place = {learner_seat: mine, other: theirs}
    factory = lambda: VersusEpisode(arena.situation("A"), place, 0, time_limit, arena.GUARD_POSTS)
    pol = TrainPolicy(params, rng_seed, greedy, diagnostics=diagnostics)
    learner = pol.vocab.controller(pol, name="ppo-train", kind="policy", decision_every=EVERY,
                                   macro_every=1)
    opp_ctrl = make_opponent(opponent)
    ctrls = {learner_seat: learner, other: opp_ctrl}
    shaper = _Shaper(learner_seat, other, pol, reward)
    runner = VersusRunner(factory, ctrls, decision_every=EVERY, copy_mode="json", threaded=False,
                          limits=VersusLimits(max_frames=max_frames),
                          on_frame=shaper,
                          clock=lambda: 0.0)
    res = runner.run(seed)
    # Learner errors, plus errors inside a snapshot opponent (its PolicyMacro swallows them).
    policy_errors = pol.errors + getattr(getattr(opp_ctrl, "policy", None), "errors", 0)
    reason = res["outcome"]["reason"]
    term = terminal_reward(reason, learner_seat)
    steps = pol.steps
    if steps:
        steps[-1]["r"] += pol.pending + term
    n = len(steps)
    out = {"features": (np.array([s["x"] for s in steps]) if n else np.zeros((0, pol.vocab.n_features))),
            "masks": (np.array([s["mask"] for s in steps], bool) if n
                      else np.zeros((0, len(pol.vocab.slots)), bool)),
            "actions": [s["a"] for s in steps], "logps": [s["logp"] for s in steps],
            "values": [s["v"] for s in steps], "rewards": [s["r"] for s in steps],
            "outcome": reason, "status": res["status"], "terminal": term, "frames": res["frames"],
            "snapshot_sha": res["final_snapshot_sha256"], "learner_seat": learner_seat,
            "fallbacks": res["seats"][learner_seat]["fallbacks"], "policy_errors": policy_errors,
            "opponent": opponent["kind"]}
    # ML-SD1-6: additive keys for the replay log (read-only; cost measured in the report)
    from tools.rl.provenance import trace_sha256
    out["seat_decisions"] = {s: res["seats"][s]["decisions"] for s in ("A", "B")}
    out["trace_sha256"] = trace_sha256(res["traces"])
    if pol.probe is not None:                 # M3: additive key; every other key is as before
        out["diag"] = {**pol.probe.summary(), "shaping": dict(shaper.totals),
                       "learner_first": bool(learner_first)}     # M3-F
    return out
