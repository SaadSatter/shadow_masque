#!/bin/bash
P=/private/tmp/claude-501/s/244113509349/scratchpad
cd $P/pt6r/src
B=greedy-b4,greedy-spec,greedy-lurk,sampled-problem,sampled-collateral
run() { uv run --frozen --all-extras python -I $P/ev6/run_bf.py $P/ev6/bf_$1_$2.json $1 $2 $3 2>&1 | tail -1; }
run r1g tr2 $B &
run r1g tr1 $B &
run r1g base b4,dis,wpn,lurk,wait &
run none tr2 $B &
wait
echo BFDONE
