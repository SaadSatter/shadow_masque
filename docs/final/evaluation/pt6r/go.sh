#!/bin/bash
P=/private/tmp/claude-501/s/244113509349/scratchpad/pt6r
E=/private/tmp/claude-501/s/244113509349/scratchpad/ev6
cd $P/src
while read m s b; do
  n=${m}_${s}_${b//,/_}
  nohup uv run --frozen --all-extras python -I $P/run.py $E/$n.json $m $s $b > $E/$n.log 2>&1 &
done <<L
none tr2 greedy-b4
r1g tr2 greedy-b4
r1g tr1 greedy-b4
none tr1 greedy-b4
r1g tr2 greedy-lurk
r1g base b4,wait
L
wait
