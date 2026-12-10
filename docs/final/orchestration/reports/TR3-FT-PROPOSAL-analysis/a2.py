import json
from collections import defaultdict
R='/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-tr3-run/tools/rl/logs/tr3-run-1/'
r=[json.loads(l) for l in open(R+'log.jsonl')]
def agg(rows, lo, hi):
    A=defaultdict(lambda: defaultdict(float))
    for x in rows:
        if not (lo<=x['update']<=hi): continue
        for k,v in x['diag']['stochastic_train']['by_opponent'].items():
            n=v['n']; a=A[k]
            a['n']+=n
            for f in ('wins','draws','losses','no_rival_sight_time_up','time_up_after_sight','own_hp_lost_total'):
                a[f]+=v.get(f,0)
            a['frames']+=v['mean_frames']*n
            a['inview']+=(v['mean_rival_in_view_share'] or 0)*n
            for kk,vv in (v.get('shaping_totals') or {}).items(): a['sh_'+kk]+=vv
            for m,s in v['macro_share'].items(): a['m_'+m]+=s*n
    return A
for lo,hi in ((1,172),(1200,1722)):
  print('updates',lo,hi)
  for k,a in sorted(agg(r,lo,hi).items()):
    n=a['n']
    print(k,int(n),'W%.2f D%.2f L%.2f'%(a['wins']/n,a['draws']/n,a['losses']/n),'nosight_tu',int(a['no_rival_sight_time_up']),'tu_after_sight',int(a['time_up_after_sight']),'frames%.0f'%(a['frames']/n),'inview%.2f'%(a['inview']/n),
      'hp_lost/g %.2f'%(a['own_hp_lost_total']/n),'dealt/g %.2f taken/g %.2f credit/g %.3f'%(a['sh_hearts_dealt']/n,a['sh_hearts_taken']/n,a['sh_credit']/n),
      {m[2:]:round(v/n,2) for m,v in a.items() if m.startswith('m_')})
