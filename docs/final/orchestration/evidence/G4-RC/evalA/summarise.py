import json,sys,collections
r=json.load(open(sys.argv[1]+'/results.json')); rows=r['rows']
print("run",r['run']['run_id'],"commit",r['run']['commit'],"dirty",r['run']['dirty'],"rows",len(rows))
m=[x['controllers'][ 'A' if x['config']=='MvS' else 'B'] for x in rows]
print("M seat controllers:",collections.Counter((c['name'],c['weights_sha256'][:8]) for c in m))
print("aborted",sum(x['aborted'] for x in rows),"harness_error",sum(x['harness_error'] for x in rows),"error",sum(1 for x in rows if x['error']))
print("success",sum(1 for x in rows if x.get('success')))
print("termination",dict(collections.Counter(x['termination'] for x in rows)))
print("result_subject",dict(collections.Counter(x['outcome']['result_subject'] for x in rows)))
k=[k for k in rows[0] if 'fall' in k or 'policy_err' in k or 'seat' in k]; print("keys",k)
fb=0;pe=0
for x in rows:
    for s,v in (x.get('seats') or {}).items():
        fb+=v.get('fallbacks',0); pe+=(v.get('policy_errors') or 0)
print("fallbacks",fb,"policy_errors",pe)
print("by scenario", {s: dict(collections.Counter(x['termination'] for x in rows if x['scenario']==s)) for s in sorted({x['scenario'] for x in rows})})
