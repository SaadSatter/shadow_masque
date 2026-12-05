import json, collections
R='/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-run-88e9978/tools/rl/logs/scroll-run-3/'
rows=[json.loads(l) for l in open(R+'log.jsonl')]
K=['baseline','baseline-disguise','baseline-weapon','baseline-lurk','snapshot']
tot=collections.Counter(); smp=collections.Counter(); sub=collections.Counter()
for r in rows:
    for k,v in r['opponent_mix'].items(): tot[k]+=v
    for k,v in r['opponent_sampled'].items(): smp[k]+=v
    for k,v in r['opponent_substituted'].items(): sub[k]+=v
N=sum(tot.values()); print('episodes',N, 'played',{k:(tot[k],round(100*tot[k]/N,1)) for k in K}, 'drawn',{k:(smp[k],round(100*smp[k]/N,1)) for k in K}, 'subst',dict(sub))
first=min(r['update'] for r in rows if r['snapshot_pool_size']>0); print('first update with pool>0',first, 'subst updates', [r['update'] for r in rows if r['opponent_substituted'].get('snapshot',0)>0][-1])
# per opponent W/D/L
po={k:collections.Counter() for k in K}
for r in rows:
    for k,v in r['diag']['stochastic_train']['by_opponent'].items():
        for f in('n','wins','draws','losses','no_rival_sight_time_up','time_up_after_sight','stalemates','aborts'): po[k][f]+=v[f]
print('per-opponent',{k:dict(v) for k,v in po.items()})
al=collections.Counter()
for r in rows:
    v=r['diag']['stochastic_train']['all']
    for f in('n','wins','draws','losses','aborts','no_rival_sight_time_up','time_up_after_sight'): al[f]+=v[f]
print('all',dict(al))
def win(lo,hi):
    return [r for r in rows if lo<=r['update']<=hi]
def summ(rs):
    o={}
    b=collections.Counter(); a=collections.Counter(); sp=collections.Counter()
    ent=sum(r['entropy'] for r in rs)/len(rs)
    ms=collections.Counter(); nn=0
    for r in rs:
        d=r['diag']['stochastic_train']
        for f in('n','wins','draws','losses'):
            a[f]+=d['all'][f]
        bb=d['by_opponent'].get('baseline')
        if bb:
            for f in('n','wins','draws','losses'): b[f]+=bb[f]
        s=d['by_opponent'].get('snapshot')
        if s:
            for f in('n','wins','draws','losses','no_rival_sight_time_up','time_up_after_sight'): sp[f]+=s[f]
        n=d['all']['n']; nn+=n
        for k,v in d['all']['macro_share'].items(): ms[k]+=v*n
    return dict(ent=round(ent,3),b4=dict(b),b4win=round(b['wins']/b['n'],3) if b['n'] else None,all=dict(a),snap=dict(sp),
        snapdraw=round(sp['draws']/sp['n'],3) if sp['n'] else None, macro={k:round(v/nn,3) for k,v in ms.items()})
edges=[(1,25)]+[(s,s+249) for s in range(26,3019,250)]
edges=[(1,250)]+[(s,min(s+249,3018)) for s in range(251,3019,250)]
for lo,hi in edges:
    print(lo,hi,json.dumps(summ(win(lo,hi))))
print('first20',json.dumps(summ(win(1,20)))); print('last20',json.dumps(summ(win(2999,3018))))
# broad greedy
print('broad greedy')
for r in rows:
    if r['update']%25==0:
        b=r['diag']['broad_greedy_eval']['all']
        print(r['update'],b['wins'],b['draws'],b['losses'],b['n'],end=' | ')
print()
# tuning eval per update windows
for lo,hi in edges:
    rs=win(lo,hi); w=sum(r['eval_vs_baseline_tuning']['wins'] for r in rs); n=sum(r['eval_vs_baseline_tuning']['n'] for r in rs)
    d=sum(r['eval_vs_baseline_tuning']['draws'] for r in rs); l=sum(r['eval_vs_baseline_tuning']['losses'] for r in rs)
    print('tuning',lo,hi,w,d,l,n)
print('policy_errors',sum(r['policy_errors']+r['eval_policy_errors'] for r in rows),'fallbacks',sum(r['fallbacks'] for r in rows))
print('lastupd elapsed',rows[-1]['elapsed_s'])
# slowest
