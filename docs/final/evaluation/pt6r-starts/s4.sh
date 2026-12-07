#!/bin/bash
# stage 4: historical engine (mode none, unchanged baselines) in the same placements, TR-2 and scripted b4
P=/private/tmp/claude-501/s/244113509349/scratchpad
D=$P/pt6r-starts
cd $P/pt6r/src
R="uv run --frozen --all-extras python -I $D/trace.py"
C=p11l/A,p11l/B,p11f/A,p11f/B,V7-5/A,V7-5/B
$R $D/h_tr2.json tr2 $C b4,dis,wpn 20 none - > $D/h_tr2.log 2>&1 &
$R $D/h_tr1.json tr1 $C b4,dis,wpn 20 none - > $D/h_tr1.log 2>&1 &
$R $D/h_b4.json b4 $C b4,dis,wpn 20 none - > $D/h_b4.log 2>&1 &
wait
echo S4DONE
