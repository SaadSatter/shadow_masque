"""TR3-ACT-eval item 1: early / middle / late flip-cancellation kicks, and why the kick bot never pressed in the
middle in duels. Offline engine probes; no training. Run: python -m evaluation.tr3_act_phases <grid|left>."""
from __future__ import annotations

import json
import sys
from collections import Counter

from agents import kick_bot
from evaluation.tr3_act_eval import LEGACY, combos, make, play
from pop import arena
from pop.versus import VersusEpisode

LEAP = ("flipped", "jumped")


def third(frame, frames):
    f = frame / frames
    return "early" if f <= 1 / 3 else ("mid" if f <= 2 / 3 else "late")


def grid():
    """Engine, no controller: press KICK at every move frame of a standing flip (JUMP_RIGHT) and a running flip
    (RUN_JUMP_RIGHT), only when the engine lists KICK, with a rival `body` cells ahead of the take-off cell.
    Per press frame: was KICK legal, and which rival distances were knocked down."""
    out = {}
    for prefix, frames in (("JUMP_RIGHT", 12), ("RUN_JUMP_RIGHT", 8)):
        rows = []
        for press in range(1, frames + 1):
            hits, legal_flag, reached = [], False, False
            for body in range(1, 7):
                ep = VersusEpisode(arena.situation("A"), {"A": (2, 0, 1, +1), "B": (2, 0, 1 + body, -1)},
                                   0, guard_posts={})
                ep.step("A", prefix)
                found = False
                for _ in range(60):
                    m = ep._duel.motion("A")
                    if m and m["effect"] in LEAP and m["frame"] == press:
                        found = True
                        break
                    ep.tick()
                if not found:
                    continue
                reached = True
                if "KICK" not in ep.legal_actions("A"):
                    continue
                legal_flag = True
                ep.step("A", "KICK")
                downed = False
                for _ in range(14):
                    ep.tick()
                    downed = downed or bool(ep._duel.rivals["B"].knocked_down)
                if downed:
                    hits.append(body)
            rows.append({"press_frame": press, "phase": third(press, frames), "reached": reached,
                         "kick_legal": legal_flag, "bodies_hit": hits})
        out[prefix] = rows
    return out


def left_histogram(seeds=3):
    """Real duels: at every call of the bot's flip planner, the frames left in the current move (`left`) and
    the phases plan_flips offered; plus the presses taken. The bot's decisions are unchanged (a spy only)."""
    left_hist, offered, taken = Counter(), Counter(), Counter()
    orig = kick_bot.plan_flips
    calls = []

    def spy(dist, left, every=6):
        r = orig(dist, left, every)
        calls.append((dist, left, [p for _, p in r]))
        return r
    kick_bot.plan_flips = spy
    try:
        for opp in ("tr2", "spk4", "b4", "dis", "lurk"):
            for seed in range(10_000, 10_000 + seeds):
                for (p, seat, first) in combos():
                    kb = make("baseline-kick-v1")
                    play(kb, make(LEGACY[opp]), p, seat, first, seed)
                    for k in kb.executor.kick_log:
                        taken[f"{k['phase']}|frames={k['frames']}"] += 1
    finally:
        kick_bot.plan_flips = orig
    for dist, left, ph in calls:
        left_hist[left] += 1
        for q in ph:
            offered[q] += 1
    return {"planner_calls": len(calls), "left_histogram": dict(sorted(left_hist.items())),
            "phases_offered_by_planner_in_duels": dict(offered), "presses_taken": dict(taken)}


def bot_asked_at(prefix, frames):
    """The kick bot, asked (by hand, at any frame, not on the 6-frame cadence) what it does at each legal press
    frame of a flip it is in, with a standing rival 2..4 cells ahead. Isolates the bot's press rule from the
    cadence: does it press, and does the engine knock the rival down? The flip is started by a plain input."""
    rows = []
    for d in (2, 3, 4):
        for press in range(1, frames + 1):
            ep = VersusEpisode(arena.situation("A"), {"A": (2, 0, 1, +1), "B": (2, 0, 1 + d, -1)}, 0, guard_posts={})
            kb = make("baseline-kick-v1")
            kb.reset(0)
            ep.reset(0) if False else None
            ep.step("A", prefix)
            found = False
            for _ in range(60):
                m = ep._duel.motion("A")
                if m and m["effect"] in LEAP and m["frame"] == press:
                    found = True
                    break
                ep.tick()
            if not found or "KICK" not in ep.legal_actions("A"):
                continue
            obs, legal = ep.observe("A"), tuple(ep.legal_actions("A"))
            act = kb.decide(obs, legal)
            downed = False
            if act == "KICK":
                ep.step("A", "KICK")
                for _ in range(14):
                    ep.tick()
                    downed = downed or bool(ep._duel.rivals["B"].knocked_down)
            rows.append({"flip": prefix, "press_frame": press, "phase": third(press, frames), "dist_from_bot": d,
                         "action": act, "legal": act == "WAIT" or act in legal, "knocked_down": downed})
    return rows


def bot_phase_table():
    return {"JUMP_RIGHT": bot_asked_at("JUMP_RIGHT", 12), "RUN_JUMP_RIGHT": bot_asked_at("RUN_JUMP_RIGHT", 8)}


def _net(tmp, seed, kick_bias):
    import hashlib
    import random
    from agents.rl import tr3
    rng = random.Random(seed)
    n_in, n_out, h = tr3.N_FEATURES_TR3, len(tr3.MACRO_SLOTS_TR3), 8
    data = {"format": "sm-ppo-mlp-1", "sizes": [n_in, h, n_out], "macros": list(tr3.MACRO_SLOTS_TR3),
            "layers": [{"w": [[rng.uniform(-1, 1) for _ in range(h)] for _ in range(n_in)],
                        "b": [rng.uniform(-1, 1) for _ in range(h)]},
                       {"w": [[rng.uniform(-2, 2) for _ in range(n_out)] for _ in range(h)],
                        "b": [rng.uniform(-1, 1) + (kick_bias if tr3.MACRO_SLOTS_TR3[i] == "KICK" else 0.0)
                              for i in range(n_out)]}]}
    path = f"{tmp}/n{seed}.json"
    open(path, "w").write(json.dumps(data))
    return path, hashlib.sha256(open(path, "rb").read()).hexdigest()


def tr3_seat_phases(tmp, nets=4, opps=("kick", "spk4", "tr2")):
    """A TR-3 seat (random nets with a KICK bias, never trained) in real duels: the phase of each KICK it sends
    (motion effect, frame of frames), every action checked against the engine legal list, plus the meter."""
    from agents.rl import tr3
    from agents.rl.tr3 import KickMeter
    names = {"kick": "baseline-kick-v1", "spk4": "baseline-weapon-spk4", "tr2": "ai"}
    rec = {"presses": Counter(), "n_kick_sent": 0, "illegal": 0, "kick_without_legal": 0, "games": 0,
           "policy_errors": 0, "substituted": 0, "frames": Counter(), "meter": Counter(), "throws": 0}
    for seed in range(nets):
        path, sha = _net(tmp, seed, 3.0)
        for o in opps:
            for (p, seat, first) in combos():
                ctrl = tr3.make_tr3_rival(path, sha)
                orig = ctrl.decide

                def spy(obs, legal, orig=orig):
                    act = orig(obs, legal)
                    if act != "WAIT" and act not in legal:
                        rec["illegal"] += 1
                    if act == "KICK":
                        m = obs["me"].get("motion") or {}
                        rec["n_kick_sent"] += 1
                        rec["kick_without_legal"] += "KICK" not in legal
                        if m.get("frames"):
                            rec["presses"][f"{m['effect']}|{third(m['frame'], m['frames'])}"] += 1
                            rec["frames"][f"{m['effect']}|{m['frame']}/{m['frames']}"] += 1
                    rec["throws"] += act == "THROW"
                    return act
                ctrl.decide = spy
                meter = KickMeter()
                play(ctrl, make(names[o]), p, seat, first, 10_000 + seed, meter=meter)
                rec["games"] += 1
                rec["policy_errors"] += ctrl.policy_errors()
                rec["substituted"] += ctrl.executor.substituted
                for k, v in meter.counts[seat].items():
                    rec["meter"][k] += v
    return {k: (dict(v) if isinstance(v, Counter) else v) for k, v in rec.items()}


if __name__ == "__main__":
    if sys.argv[1] == "tr3seat":
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            json.dump(tr3_seat_phases(d), sys.stdout, indent=1)
        sys.exit(0)
    json.dump({"grid": grid, "left": left_histogram, "bot": bot_phase_table}[sys.argv[1]](), sys.stdout, indent=1)
