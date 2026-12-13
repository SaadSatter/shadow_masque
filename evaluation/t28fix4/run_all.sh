#!/bin/sh
# Runs the 6 comparisons in parallel, from the project root.
for v in shipped m0 s5; do
  for k in mirror base_rand; do
    PYTHONPATH=. uv run --frozen --all-extras python evaluation/t28fix4/variant_compare.py $v $k 10 > evaluation/t28fix4/fix4_${v}_${k}.json &
  done
done
wait
