"""G4-RC SUPPLEMENTARY run (not the approved Evaluation A command, see the report): the identical command and plan, with the
harness' M seat built by the integrated default rival (sm_playtest.install() then modes.make_controller("ai") = TR-3) instead of
the legacy ppo-run-1 that evaluation/controllers.py:make_shipped_policy loads. Scratch driver, no repository file changed.
Local, $0, no provider call. Regression and integrity evidence, not independent evidence of TR-3's strength."""
import os, sys
sys.path.insert(0, os.getcwd())
import sm_playtest
from agents import modes
from evaluation import controllers as C
print("rival:", sm_playtest.install(), modes.make_controller("ai").name, flush=True)
def tr3_policy():
    c = modes.make_controller("ai")
    c.weights_sha256 = sm_playtest.TR3_SHA256
    c.version = "tr3-run-1"
    return c
C.make_shipped_policy = tr3_policy
sys.argv = ["run_versus_suite.py"] + sys.argv[1:]
from tools.eval import run_versus_suite
sys.exit(run_versus_suite.main())
