#!/bin/bash
# stage 3: stand-clear probe (planner refuses to stand on or land on a cell next to a spike) for the subject only
P=/private/tmp/claude-501/s/244113509349/scratchpad
D=$P/pt6r-starts
cd $P/pt6r/src
R="uv run --frozen --all-extras python -I $D/trace.py"
C=p11l/A,p11l/B,V7-5/B
$R $D/clr_tr2.json tr2 $C b4,dis,wpn 20 r1g step,clear > $D/clr_tr2.log 2>&1 &
$R $D/clr_tr1.json tr1 $C b4,dis,wpn 20 r1g step,clear > $D/clr_tr1.log 2>&1 &
$R $D/clr_b4.json b4 $C b4,dis,wpn 20 r1g step,clear > $D/clr_b4.log 2>&1 &
$R $D/clr_tr2_ctl.json tr2 p11f/A,p11f/B,V7-5/A,p04f/A,V7-1/A b4,dis,wpn 20 r1g step,clear > $D/clr_tr2_ctl.log 2>&1 &
wait
echo S3DONE
