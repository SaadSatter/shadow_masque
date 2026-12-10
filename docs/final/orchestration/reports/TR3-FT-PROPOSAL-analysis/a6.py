import json
R='/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-tr3-run/tools/rl/logs/tr3-run-1/'
r=[json.loads(l) for l in open(R+'log.jsonl')]
print('block  n  W  D  L  nosight_tu  tu_after_sight  search_share climb_share blend_share')
for lo in range(1,1723,172):
    hi=lo+171
    n=w=d=l=ns=ta=0; m={'SEARCH':0,'CLIMB':0,'BLEND':0}
    for x in r:
        if lo<=x['update']<=hi:
            v=x['diag']['stochastic_train']['by_opponent'].get('baseline-lurk-spk1')
            if not v: continue
            k=v['n']; n+=k; w+=v['wins']; d+=v['draws']; l+=v['losses']; ns+=v['no_rival_sight_time_up']; ta+=v['time_up_after_sight']
            for a in m: m[a]+=v['macro_share'].get(a,0)*k
    if n: print(lo,hi,n,'%.2f %.2f %.2f'%(w/n,d/n,l/n),ns,ta,*['%.2f'%(m[a]/n) for a in m])
# value loss over first updates
print([ (x['update'],x['value_loss']) for x in r[:60:6]])
# per-update eval vs baseline cost: look at elapsed of updates with broad eval
b=[x['update'] for x in r if 'broad_greedy_eval' in x['diag']]
print(len(b),b[:3])
