import json, glob, collections, random, math
D='/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-xp-runs/TR2-cmp/'
def load(d):
    rows=[]
    for p in sorted(glob.glob(D+d+'/*.jsonl')):
        rows+=[json.loads(l) for l in open(p)]
    return rows
T1,T2=load('tr1'),load('tr2')
def blk(rows,b): return [r for r in rows if r['block']==b]
def wil(k,n,z=1.96):
    if n==0: return None
    p=k/n; d=1+z*z/n; c=p+z*z/(2*n); a=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))
    return (round((c-a)/d,4),round((c+a)/d,4))
def wdl(rows):
    c=collections.Counter(r['result'] for r in rows); return (c['win'],c['draw'],c['loss'],c['aborted'],len(rows))
print('counts',len(T1),len(T2))
for nm,rows in(('TR1',T1),('TR2',T2)):
    w=blk(rows,'greedy-wait'); s=sum(r['sighted'] for r in w)
    print(nm,'wait sighted',s,'/',len(w),wil(s,len(w)),'wdl',wdl(w))
    for st in('train','V7'):
        ww=[r for r in w if r['set']==st]; print('  ',st,sum(r['sighted'] for r in ww),len(ww))
def d1(c,k):
    out=collections.defaultdict(list)
    for r in blk(c,'greedy-wait'): out[r['start']].append(r)
    out2=collections.defaultdict(list)
    for r in blk(k,'greedy-wait'): out2[r['start']].append(r)
    res={'train':[0,0,0],'V7':[0,0,0]}
    for s in out:
        un=any(r['result']=='win' and not r['sighted'] for r in out[s]); sa=sum(r['sighted'] for r in out[s]); sb=sum(r['sighted'] for r in out2[s])
        st=out[s][0]['set']
        if sa<2 and not un:
            res[st][0]+=1; res[st][1]+=sb>sa; res[st][2]+=sb<sa
    return res
print('D1 [headroom, improved, worsened]',d1(T1,T2))
for nm,rows in(('TR1',T1),('TR2',T2)):
    pst=collections.defaultdict(int)
    for r in blk(rows,'greedy-wait'): pst[r['start']]+=r['sighted']
    print(nm,'starts by seats sighted (0,1,2)',sorted(collections.Counter(pst.values()).items()))
    w=[r for r in blk(rows,'greedy-wait') if r['result']=='win']
    print(nm,'wait wins',len(w),'with sight',sum(r['sighted'] for r in w),'unaided',sum(not r['sighted'] for r in w))
def init_rows(rows):
    return [r for r in rows if (r['block']=='sampled-collateral') or (r['block']=='sampled-problem' and r['opp']=='b4')]
def initsum(rs):
    c=collections.Counter(r['init'] if r['sighted'] else 'never' for r in rs)
    sighted=sum(v for k,v in c.items() if k!='never')
    return c,sighted
for nm,rows in(('TR1',T1),('TR2',T2)):
    rs=init_rows(rows); c,s=initsum(rs); print(nm,'init',dict(c),'n',len(rs),'sighted',s,'cond share',round(c['learner']/s,4),wil(c['learner'],s),'all-games share',round(c['learner']/len(rs),4),wil(c['learner'],len(rs)),'never',c['never'],'sighted frac',round(s/len(rs),4))
    for b in('sampled-problem','sampled-collateral'):
        r2=[r for r in rs if r['block']==b]; cc,ss=initsum(r2); print('   ',b,dict(cc),ss)
    g=blk(rows,'greedy-b4'); cc,ss=initsum(g); print('   greedy-b4',dict(cc),ss)
random.seed(12345)
def share_by_start(rows):
    d=collections.defaultdict(lambda:[0,0,0])
    for r in init_rows(rows):
        x=d[r['start']]; x[2]+=1
        if r['sighted']: x[1]+=1; x[0]+=(r['init']=='learner')
    return d
a,b=share_by_start(T1),share_by_start(T2)
starts=sorted(a); print('n starts',len(starts))
def stat(st,d):
    L=sum(d[s][0] for s in st); S=sum(d[s][1] for s in st); N=sum(d[s][2] for s in st); return L/S,L/N,S/N
res=[]
for _ in range(10000):
    st=[random.choice(starts) for _ in starts]
    r1,r2=stat(st,a),stat(st,b); res.append((r2[0]-r1[0],r2[1]-r1[1],r2[2]-r1[2],r1[0],r2[0],r1[1],r2[1]))
def pct(i):
    x=sorted(r[i] for r in res); return (round(x[250],4),round(x[9749],4))
print('cluster bootstrap 95pct (starts as unit): cond share TR1',pct(3),'TR2',pct(4),'diff',pct(0),'| all-games TR1',pct(5),'TR2',pct(6),'diff',pct(1),'| sighted-frac diff',pct(2))
print('point', stat(starts,a),stat(starts,b))
print('starts TR2 cond share >=0.385:',sum(1 for s in starts if b[s][1] and b[s][0]/b[s][1]>=0.385),'TR1:',sum(1 for s in starts if a[s][1] and a[s][0]/a[s][1]>=0.385))
print('starts TR2 share greater than TR1:',sum(1 for s in starts if b[s][1] and a[s][1] and b[s][0]/b[s][1]>a[s][0]/a[s][1]),'less',sum(1 for s in starts if b[s][1] and a[s][1] and b[s][0]/b[s][1]<a[s][0]/a[s][1]))
for st in ('train','V7'):
    for nm,rows in(('TR1',T1),('TR2',T2)):
        rs=[r for r in init_rows(rows) if r['set']==st]; c,s=initsum(rs); print(st,nm,dict(c),round(c['learner']/s,3),'all',round(c['learner']/len(rs),3))
print('--- problem starts sampled b4')
for st in ('p04f','p11l','V7-1','V7-5'):
    for nm,rows in(('TR1',T1),('TR2',T2)):
        rs=[r for r in blk(rows,'sampled-problem') if r['start']==st and r['opp']=='b4']; w=wdl(rs); print(st,nm,w,'draw rate',w[1]/w[4],wil(w[1],w[4]))
    for opp in('dis','wpn'):
        print('   ',opp,'TR1',wdl([r for r in blk(T1,'sampled-problem') if r['start']==st and r['opp']==opp]),'TR2',wdl([r for r in blk(T2,'sampled-problem') if r['start']==st and r['opp']==opp]))
print('--- greedy problem starts')
for st in ('p04f','p11l','V7-1','V7-5'):
    for nm,rows in(('TR1',T1),('TR2',T2)):
        print(st,nm,[(r['seat'],r['result'],r['first_sight']) for r in blk(rows,'greedy-b4') if r['start']==st])
print('greedy b4 TR1',wdl(blk(T1,'greedy-b4')),'TR2',wdl(blk(T2,'greedy-b4')))
print('greedy spec TR1',wdl(blk(T1,'greedy-spec')),'TR2',wdl(blk(T2,'greedy-spec')))
for nm,rows in(('TR1',T1),('TR2',T2)):
    print(nm,'greedy draws',sorted((r['start'],r['seat'],r['sighted']) for r in blk(rows,'greedy-b4') if r['result']=='draw'),'losses',[(r['start'],r['seat'],r['set']) for r in blk(rows,'greedy-b4') if r['result']=='loss'])
    print(nm,'greedy spec nonwins',[(r['start'],r['seat'],r['opp'],r['result']) for r in blk(rows,'greedy-spec') if r['result']!='win'])
for nm,rows in(('TR1',T1),('TR2',T2)):
    rs=init_rows(rows); print(nm,'sampled b4 total',wdl(rs),'draws never sighted',sum(1 for r in rs if r['result']=='draw' and not r['sighted']))
for nm,rows in(('TR1',T1),('TR2',T2)):
    print(nm,'greedy losses train',sum(1 for r in blk(rows,'greedy-b4') if r['result']=='loss' and r['set']=='train'),'V7',sum(1 for r in blk(rows,'greedy-b4') if r['result']=='loss' and r['set']=='V7'))
g1=collections.defaultdict(list)
for r in sorted(blk(T1,'greedy-b4'),key=lambda r:r['seat']): g1[r['start']].append(r['result'])
succ={s for s,v in g1.items() if v==['win','win']}
print('success starts',len(succ))
def dl(rows,st):
    rs=[r for r in blk(rows,'sampled-collateral') if r['start']==st]; return sum(r['result']!='win' for r in rs),len(rs)
fails=[]
for st in sorted(succ):
    a_,n=dl(T1,st); b_,n2=dl(T2,st)
    if b_/n2-a_/n>=0.1-1e-9: fails.append((st,a_,b_,n))
print('failing',fails)
print('success starts not in collateral',[s for s in succ if not [r for r in blk(T1,'sampled-collateral') if r['start']==s]])
print('collateral TR1',wdl(blk(T1,'sampled-collateral')),'TR2',wdl(blk(T2,'sampled-collateral')))
def paired(blks):
    a={r['gid']:r for r in T1 if r['block'] in blks and r['result']=='win'}; b={r['gid']:r for r in T2 if r['block'] in blks and r['result']=='win'}
    return [(a[g],b[g]) for g in a if g in b]
for nm,bl in(('greedy',['greedy-b4']),('sampled',['sampled-collateral','sampled-problem'])):
    P=paired(bl)
    if nm=='sampled': P=[(x,y) for x,y in P if x['opp']=='b4']
    n=len(P); m1=sum(x['hearts_lost'] for x,y in P)/n; m2=sum(y['hearts_lost'] for x,y in P)/n
    s1=sum(x['hearts_lost']>=2 for x,y in P)/n; s2=sum(y['hearts_lost']>=2 for x,y in P)/n
    f1=sum(x['frames'] for x,y in P)/n; f2=sum(y['frames'] for x,y in P)/n
    print(nm,'paired n',n,'hearts',round(m1,4),round(m2,4),'share>=2',round(s1,4),round(s2,4),wil(round(s1*n),n),wil(round(s2*n),n),'frames',round(f1,1),round(f2,1),'ratio',round(f2/f1,3))
    bys=collections.defaultdict(list)
    for x,y in P: bys[x['start']].append((x,y))
    sts=sorted(bys); res=[]
    for _ in range(5000):
        ch=[random.choice(sts) for _ in sts]; pp=[p for s in ch for p in bys[s]]
        res.append((sum(y['hearts_lost']-x['hearts_lost'] for x,y in pp)/len(pp), sum((y['hearts_lost']>=2)-(x['hearts_lost']>=2) for x,y in pp)/len(pp), sum(y['frames'] for x,y in pp)/sum(x['frames'] for x,y in pp)))
    for i,nmm in enumerate(('hearts diff','share diff','length ratio')):
        xs=sorted(r[i] for r in res); print('   cluster 95pct',nmm,round(xs[125],4),round(xs[4874],4))
print('lurker TR2 greedy',wdl(blk(T2,'greedy-lurk')),'sampled',wdl(blk(T2,'sampled-lurk')),'TR1 greedy',wdl(blk(T1,'greedy-lurk')),'sampled',wdl(blk(T1,'sampled-lurk')))
r1=load('tr1-repro'); r1o=blk(T1,'greedy-b4'); print('repro diff',sum(1 for x,y in zip(sorted(r1,key=lambda r:r['gid']),sorted(r1o,key=lambda r:r['gid'])) if x['state_hash']!=y['state_hash']))
d2=load('tr2-det'); print('det diff',sum(1 for x,y in zip(sorted(d2,key=lambda r:r['gid']),sorted(blk(T2,'greedy-b4'),key=lambda r:r['gid'])) if x['state_hash']!=y['state_hash']))
print('policy errors/fallbacks/aborts TR2',sum(r['policy_errors'] for r in T2),sum(r['fallbacks']['A']+r['fallbacks']['B'] for r in T2),sum(r['result']=='aborted' for r in T2),'TR1',sum(r['policy_errors'] for r in T1),sum(r['fallbacks']['A']+r['fallbacks']['B'] for r in T1))
