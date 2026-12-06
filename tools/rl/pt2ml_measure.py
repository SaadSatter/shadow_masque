"""Scratch: count TR-2 lunge/flip events per game. Run with cwd = a worktree (pop/ at the commit under test)."""
import json, os, sys
sys.path.insert(0, os.getcwd())
from collections import Counter
from pop.versus import Duel, Rival
from evaluation import tr2_eval as T

STATE = {"cnt": Counter(), "role": {}, "was_air": {}, "seen": set()}
orig = Duel._contacts


def patched(self):
    cnt, role = STATE["cnt"], STATE["role"]
    for seat in self.rivals:
        ab = self.airborne_jump(seat)
        if ab and not STATE["was_air"].get(seat):
            cnt["jumps_" + role[seat]] += 1
        STATE["was_air"][seat] = ab
    hp0 = {s: r.kid.hp for s, r in self.rivals.items()}
    opp = []
    for att in self.rivals.values():
        a = att.attack
        if a is None or a["resolved"] or a["kind"] != "lunge" or a["phase"] != "active":
            continue
        target = self.geom.offset(a.get("land", att.kid.cell), 0, att.kid.facing)
        other = self._body_at(target, att)
        if isinstance(other, Rival) and self.airborne_jump(other.seat):
            opp.append((att.seat, other.seat, self._move_frame[other.seat], id(a)))
    orig(self)
    for att_s, oth_s, mf, aid in opp:
        band = "mf_lt7" if mf < 7 else "mf_ge7"
        who = role[oth_s]  # role of the flier
        cnt[f"lunge_frames_at_flier_{who}_{band}"] += 1
        if (aid, band) not in STATE["seen"]:
            STATE["seen"].add((aid, band))
            cnt[f"lunge_events_at_flier_{who}_{band}"] += 1
        if self.rivals[oth_s].kid.hp < hp0[oth_s]:
            cnt[f"hit_on_flier_{who}_{band}"] += 1


Duel._contacts = patched


def run(games, net, sha):
    out = []
    for g in games:
        seat = g.cond.seat
        other = "B" if seat == "A" else "A"
        STATE.update(cnt=Counter(), role={seat: "learner", other: "opp"}, was_air={}, seen=set())
        row = T.play_game(g, net, sha)
        out.append({"gid": row["gid"], "block": g.block, "result": row["result"], "reason": row["reason"],
                    "frames": row["frames"], "hash": row["state_hash"], "hearts_lost": row["hearts_lost"],
                    "opp_hearts_lost": row["opp_hearts_lost"], "ev": dict(STATE["cnt"])})
    return out


if __name__ == "__main__":
    net, sha = T.load_checkpoint("agents/rl/weights/ppo-scroll-run-3.json",
                                 "254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab")
    games = []
    for b in sys.argv[2].split(","):
        name, _, reps = b.partition(":")
        games += T.plan_block(name, int(reps) if reps else None)
    res = run(games, net, sha)
    json.dump(res, open(sys.argv[1], "w"))
    print(len(res), "games")
