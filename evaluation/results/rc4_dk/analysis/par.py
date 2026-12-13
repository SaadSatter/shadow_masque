import json
from collections import Counter
b = json.load(open('evaluation/results/rc4_dk/p_base.json')); r = json.load(open('evaluation/results/rc4_dk/p_branch.json'))
print(b['pop'], r['pop'], b['n'], r['n'])
B = {x['id']: x for x in b['rows']}
div = [x for x in r['rows'] if B[x['id']]['decision_chain'] != x['decision_chain'] or B[x['id']]['final_state'] != x['final_state']]
print('games', len(r['rows']), 'identical chain+final', len(r['rows']) - len(div), 'diverged', len(div))
print('KICK inputs base/branch', sum(x['kick_inputs'] for x in b['rows']), sum(x['kick_inputs'] for x in r['rows']))
print('jump inputs base/branch', sum(x['jump_inputs'] for x in b['rows']), sum(x['jump_inputs'] for x in r['rows']))
print('fallbacks', sum(sum(x['fallbacks'].values()) for x in r['rows']), 'aborted', sum(1 for x in r['rows'] if x['runner_terminal']))
res = Counter((x['id'].split('/')[2], 'win' if x['reason'] and x['reason'].startswith('won') else x['reason']) for x in r['rows'])
print(res)
for x in div[:5]: print(x['id'], B[x['id']]['reason'], x['reason'])
inp = Counter()
for x in r['rows']:
    for k, v in x['inputs'].items(): inp[(x['id'].split('/')[2].split('-v-')[0], k)] += v
print(sorted(k for k in inp if 'JUMP' in str(k[1])))
print({k: v for k, v in inp.items() if 'JUMP' in str(k[1])})
# outcomes per pairing: win/draw/loss for focal seat
out = Counter()
for x in r['rows']:
    pair = x['id'].split('/')[2]; seat = x['id'].split('/')[1]
    reason = x['reason']
    res = 'draw' if not reason or not reason.startswith('won') else ('win' if reason.endswith(seat) else 'loss')
    out[(pair, res)] += 1
for k in sorted(out): print(k, out[k])
