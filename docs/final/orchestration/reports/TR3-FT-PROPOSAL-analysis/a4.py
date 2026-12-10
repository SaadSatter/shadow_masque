import json
from collections import Counter
S='/private/tmp/claude-501/s/244113509349/scratchpad/'
rows=[json.loads(l) for l in open(S+'tr3.jsonl')]
att=Counter(); kd=Counter(); gk=Counter(); games=Counter()
for r in rows:
    k=r['kick_learner']; att[r['opp_key']]+=k['kick_attempts']; kd[r['opp_key']]+=k['kick_knockdowns']; gk[r['opp_key']]+=k['kick_guard_knockdowns']
    if k['kick_attempts']: games[r['opp_key']]+=1
print('attempts',dict(att)); print('knockdowns',dict(kd)); print('guard kd',dict(gk)); print('games with attempt',dict(games))
