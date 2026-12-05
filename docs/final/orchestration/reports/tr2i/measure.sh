#!/bin/sh
cd /Users/saadsatter/Classes/AI_Pract_Building_Games/princeofpersia_reconstruction/.claude/worktrees/agent-a9f985cab419da0c3
SCR=/private/tmp/claude-501/-Users-saadsatter-Classes-AI-Pract-Building-Games-princeofpersia-reconstruction/cb3e2471-03af-4c1e-a5de-658b7376571d/scratchpad
W=/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-run-03ead03/tools/rl/logs/scroll-run-2/weights.json
S=a6fac3c8596ffc8031bcb8a313953685cbcd9d5bba3fe4b438e8f2ee4b89eb45
OUT=$SCR/tr1final
rm -rf $OUT $SCR/final_times.txt
git rev-parse HEAD > $SCR/final_head.txt
git status --short >> $SCR/final_head.txt
uptime > $SCR/f_load_start
date +%s > $SCR/f_start
for spec in "greedy-b4" "greedy-wait" "greedy-lurk" "greedy-spec" "sampled-problem --reps 20" "sampled-collateral --reps 4" "sampled-lurk --reps 2"; do
  blk=$(echo $spec | cut -d' ' -f1)
  t0=$(date +%s)
  uv run --frozen --all-extras python -m evaluation.tr2_eval run --block $spec --weights $W --sha $S --out $OUT > $SCR/flog_$blk.txt 2>&1
  t1=$(date +%s)
  echo "$blk $((t1-t0)) s" >> $SCR/final_times.txt
done
date +%s > $SCR/f_end
uptime > $SCR/f_load_end
