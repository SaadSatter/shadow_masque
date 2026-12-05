import json, collections
P = '/Users/saadsatter/Classes/AI_Pract_Building_Games/princeofpersia_reconstruction/.claude/worktrees/agent-ab7a9ee30928007f8/docs/final/orchestration/reports/tr2r/guard_probe.json'
o = json.load(open(P))
for b in ('greedy-wait', 'greedy-b4'):
    for ck in ('TR1', 'TR2'):
        rs = [r for r in o if r['block'] == b and r['ck'] == ck]
        n = len(rs)
        rv = sum(r['first_sight'] is not None for r in rs)
        gd = sum(r['first_guard'] is not None for r in rs)
        both = sum(r['first_sight'] is not None and r['first_guard'] is not None for r in rs)
        gonly = sum(r['first_sight'] is None and r['first_guard'] is not None for r in rs)
        ronly = sum(r['first_sight'] is not None and r['first_guard'] is None for r in rs)
        neither = sum(r['first_sight'] is None and r['first_guard'] is None for r in rs)
        gfirst = sum(1 for r in rs if r['first_sight'] is not None and r['first_guard'] is not None and r['first_guard'] < r['first_sight'])
        rfirst = sum(1 for r in rs if r['first_sight'] is not None and r['first_guard'] is not None and r['first_guard'] > r['first_sight'])
        print(b, ck, 'n', n, 'rival', rv, 'guard', gd, 'both', both, 'guard-only', gonly, 'rival-only', ronly, 'neither', neither, 'guard-before-rival', gfirst, 'rival-before-guard', rfirst, 'same-decision', both - gfirst - rfirst)
        # no-sight draws: guard seen?
        d = [r for r in rs if r['result'] == 'draw']
        print('   draws', len(d), 'draw w/ guard seen', sum(r['first_guard'] is not None for r in d), 'draw w/ rival seen', sum(r['first_sight'] is not None for r in d))
