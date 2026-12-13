"""G4-RC item 4, in-process interfaces: pygame exit message, versus runner, web bridge label, seat rival. One injected TR-3 failure each."""
import os, sys, io, json, contextlib, tempfile
os.environ.setdefault("SDL_VIDEODRIVER", "dummy"); os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, os.getcwd()); sys.path.insert(0, os.path.dirname(__file__))
import sm_playtest, inject
from agents import modes
print("rival:", sm_playtest.install(), modes.make_controller("ai").name)

# 1. pygame entry point (play.main), the exit message
n = inject.install(); n[0] = 0
import play
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    rc = play.main(["--mode", "ai", "--seed", "4", "--keys", "A:RIGHT,A:RIGHT,A:DRAW", "--screenshot", tempfile.mkdtemp() + "/s.png"])
out = buf.getvalue()
print("1. pygame rc", rc, "| injected calls seen:", n[0])
print("   ", [l for l in out.splitlines() if "fallback" in l])

# 2. seat rival (modes.step_ai_seat, what pygame/web use): log entries vs failed decisions, recovery
import importlib
from agents import modes as M
from pop.versus import arena_episode
from web.fallback_count import count_failed_decisions
n[0] = 0
ep = arena_episode(0); ep.reset(0)
r = M.make_seat_rival("ai"); r.reset(0)
for _ in range(240):
    M.step_ai_seat(ep, r, "B"); ep.tick()
print("2. seat rival: log entries", len(r.fallback_log), [e["reason"] for e in r.fallback_log], "| source labels", {e["source"] for e in r.fallback_log},
      "| count_failed_decisions", count_failed_decisions(r.fallback_log), "| r.fallbacks (web label counter)", r.fallbacks,
      "| recovered: picks after fault", len(r.controller.policy_macro.picks) if hasattr(r.controller, "policy_macro") else "n/a")

# 3. web bridge label (what the page shows), in Python
from web.bridge import make_game
n[0] = 0
g = make_game("human_vs_ai", "A", 4, "ai", False, True)
for _ in range(240):
    g.tick_json()
p = json.loads(g.tick_json())
print("3. web label:", p["rival"])

# 4. versus runner
from pop.versus_runner import VersusLimits, VersusRunner
n[0] = 0
class Idle:
    name = "idle"; kind = "scripted"
    def reset(self, s): pass
    def decide(self, o, l): return "WAIT"
res = VersusRunner(lambda: arena_episode(0), {"A": Idle(), "B": M.make_controller("ai")}, limits=VersusLimits(max_frames=600)).run(0)
fb = [x for x in res["traces"]["B"] if x["source"] == "fallback"]
print("4. versus runner: seats[B].fallbacks =", res["seats"]["B"]["fallbacks"], "| fallback records", len(fb),
      [{k: x.get(k) for k in ("source", "fallback_reason", "input")} for x in fb], "| outcome", res["outcome"].get("reason"),
      "| later decisions from controller:", sum(1 for x in res["traces"]["B"] if x["source"] == "controller"))
