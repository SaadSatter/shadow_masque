"""T28-fix3-eval: t19_compare with the baseline's own SIGHT constants patched 5 -> 4 in memory
(no production file edited). Usage: PYTHONPATH=. python evaluation/t28fix3/sight4_compare.py mirror|base_rand SEEDS"""
import runpy
import sys

import agents.macros as mc
import agents.versus_baseline as vb

vb.SIGHT = 4
mc.SIGHT = 4
sys.argv = ["t19_compare.py", sys.argv[1], sys.argv[2], "vary"]
runpy.run_path("evaluation/t19_compare.py", run_name="__main__")
