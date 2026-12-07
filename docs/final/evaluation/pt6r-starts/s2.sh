#!/bin/bash
# stage 2: scripted controllers in the same placements, seat/role swapped and mirrored placements, stand-clear probe
P=/private/tmp/claude-501/s/244113509349/scratchpad
D=$P/pt6r-starts
cd $P/pt6r/src
R="uv run --frozen --all-extras python -I $D/trace.py"
C=p11l/A,p11l/B,V7-5/B
# scripted baselines at the subject's placement (r1g, step-aware planners)
$R $D/b4_main.json b4 $C b4,dis,wpn 20 r1g step > $D/b4_main.log 2>&1 &
$R $D/dis_main.json dis $C b4 20 r1g step > $D/dis_main.log 2>&1 &
$R $D/wpn_main.json wpn $C b4 20 r1g step > $D/wpn_main.log 2>&1 &
# role-swapped placements: p11f (TR at (6,2,6), opponent at (1,1,5)), V7-5/A
$R $D/tr2_swap.json tr2 p11f/A,p11f/B,V7-5/A b4,dis,wpn 20 r1g step > $D/tr2_swap.log 2>&1 &
$R $D/b4_swap.json b4 p11f/A,p11f/B,V7-5/A b4,dis,wpn 20 r1g step > $D/b4_swap.log 2>&1 &
# mirrored placements (rooms 1<->3, 4<->5, col c -> 9-c)
$R $D/tr2_mir.json tr2 p11l/A,p11l/B b4,dis,wpn 20 r1g step,gx > $D/tr2_mir.log 2>&1 &
$R $D/b4_mir.json b4 p11l/A,p11l/B b4,dis,wpn 20 r1g step,gx > $D/b4_mir.log 2>&1 &
# V7-5 cells with the arena's default guards, and mirrored
$R $D/tr2_v75a.json tr2 V7-5a/A,V7-5a/B,V7-5am/A,V7-5am/B b4,dis,wpn 20 r1g step > $D/tr2_v75a.log 2>&1 &
$R $D/b4_v75a.json b4 V7-5a/A,V7-5a/B,V7-5am/A,V7-5am/B b4,dis,wpn 20 r1g step > $D/b4_v75a.log 2>&1 &
wait
echo S2DONE
