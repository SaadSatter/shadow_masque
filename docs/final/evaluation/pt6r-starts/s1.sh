#!/bin/bash
# stage 1: TR-2 and TR-1, the three conditions, three opponents, 20 sampled seeds, headline rule r1g, step-aware planners
P=/private/tmp/claude-501/s/244113509349/scratchpad
D=$P/pt6r-starts
cd $P/pt6r/src
R="uv run --frozen --all-extras python -I $D/trace.py"
$R $D/tr2_p11lA.json tr2 p11l/A b4,dis,wpn 20 r1g step > $D/tr2_p11lA.log 2>&1 &
$R $D/tr2_p11lB.json tr2 p11l/B b4,dis,wpn 20 r1g step > $D/tr2_p11lB.log 2>&1 &
$R $D/tr2_v75B.json tr2 V7-5/B b4,dis,wpn 20 r1g step > $D/tr2_v75B.log 2>&1 &
$R $D/tr1_p11lA.json tr1 p11l/A b4,dis,wpn 20 r1g step > $D/tr1_p11lA.log 2>&1 &
$R $D/tr1_p11lB.json tr1 p11l/B b4,dis,wpn 20 r1g step > $D/tr1_p11lB.log 2>&1 &
$R $D/tr1_v75B.json tr1 V7-5/B b4,dis,wpn 20 r1g step > $D/tr1_v75B.log 2>&1 &
wait
echo S1DONE
