import json
from collections import Counter, defaultdict
S='/private/tmp/claude-501/s/244113509349/scratchpad/'
for name in ('tr3','tr2'):
    rows=[json.loads(l) for l in open(S+name+'.jsonl')]
    print('==',name,len(rows))
    for arm in ('G','S'):
        sel=[r for r in rows if (r['arm']=='G')==(arm=='G')]
        tu=[r for r in sel if r['reason']=='draw:time_up']
        print(arm,'games',len(sel),'timeup',len(tu),'sighted among timeup',sum(1 for r in tu if r['sighted']),
              'hearts_lost mean in timeups %.2f'%(sum(r['hearts_lost'] for r in tu)/max(1,len(tu))))
        c=Counter(r['opp_key'] for r in tu); print(' by opp',dict(c))
    g=[r for r in rows if r['arm']=='G' and r['opp_key'] in('lurk','lurks1','lurk-spk1') or (r['arm']=='G' and 'lurk' in r['opp_key'])]
    print('lurk keys',Counter(r['opp_key'] for r in rows if 'lurk' in r['opp_key']))
    for key in sorted({r['opp_key'] for r in rows if 'lurk' in r['opp_key']}):
        sel=[r for r in rows if r['opp_key']==key]
        for arm in ('G','S'):
            s=[r for r in sel if (r['arm']=='G')==(arm=='G')]
            res=Counter(r['result'] for r in s)
            sg=[r for r in s if r['sighted']]
            fs=[r['first_sight'] for r in sg if r['first_sight'] is not None]
            print(key,arm,len(s),dict(res),'sighted',len(sg),'mean first_sight frame %.0f'%(sum(fs)/max(1,len(fs))),
                  'results when sighted',dict(Counter(r['result'] for r in sg)),'when not sighted',dict(Counter(r['result'] for r in s if not r['sighted'])),
                  'hearts_lost mean %.2f opp_hearts_lost %.2f'%(sum(r['hearts_lost'] for r in s)/len(s),sum(r['opp_hearts_lost'] for r in s)/len(s)))
        # by start pair, greedy
        d=defaultdict(Counter)
        for r in sel:
            if r['arm']=='G': d[(r['start'],r['seat'])][r['result']]+=1
        print(' greedy by (start,seat) draws:',{k:v['draw'] for k,v in sorted(d.items()) if v['draw']})
