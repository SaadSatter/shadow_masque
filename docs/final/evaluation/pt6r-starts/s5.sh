#!/bin/bash
# stage 5: factorial for the scripted baseline-4 (rule: none|r1g) x (step-aware planner: no|yes), same placements, vs baseline-4
P=/private/tmp/claude-501/s/244113509349/scratchpad
D=$P/pt6r-starts
cd $P/pt6r/src
R="uv run --frozen --all-extras python -I $D/trace.py"
C=p11l/A,p11l/B,p11f/A,p11f/B,V7-5/A,V7-5/B
$R $D/f_b4_none_step.json b4 $C b4 2 none step > $D/f1.log 2>&1 &
$R $D/f_b4_r1g_nostep.json b4 $C b4 2 r1g - > $D/f2.log 2>&1 &
$R $D/f_b4_r1g_step.json b4 $C b4 2 r1g step > $D/f3.log 2>&1 &
$R $D/f_tr2_r1g_nostep.json tr2 p11l/A,p11l/B,V7-5/B b4,dis,wpn 20 r1g - > $D/f4.log 2>&1 &
$R $D/f_tr2_none_step.json tr2 p11l/A,p11l/B,V7-5/B b4,dis,wpn 20 none step > $D/f5.log 2>&1 &
wait
echo S5DONE
