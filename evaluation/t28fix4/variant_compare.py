"""T28-fix4 Gate 2: t19_compare with the baseline's sight constants patched IN MEMORY (no production file edited).
Usage: PYTHONPATH=. python evaluation/t28fix4/variant_compare.py VARIANT mirror|base_rand SEEDS
VARIANT: shipped (tree as is: SIGHT 4, AVOID_MARGIN 1), m0 (SIGHT 4, margin 0), s5 (SIGHT 5, margin 0 = old avoid 5).
Tuning starts only, seat-swapped, 'vary' seeds. Writes JSON to stdout. Not a strength claim."""
import runpy
import sys

import agents.macros as mc
import agents.versus_baseline as vb

variant = sys.argv[1]
if variant == "m0":
    mc.SIGHT = vb.SIGHT = 4
    mc.AVOID_MARGIN = 0
elif variant == "s5":
    mc.SIGHT = vb.SIGHT = 5
    mc.AVOID_MARGIN = 0
elif variant != "shipped":
    raise SystemExit("variant?")
sys.argv = ["t19_compare.py", sys.argv[2], sys.argv[3], "vary"]
runpy.run_path("evaluation/t19_compare.py", run_name="__main__")
