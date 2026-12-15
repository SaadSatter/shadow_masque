import sys
sys.path.insert(0, '.')
sys.path.insert(0, 'docs/final/orchestration/proposals/d1c')
from thr import run
for fn, sid, seat in [('tuning', 'B2-a', 'A'), ('tuning', 'D1-c', 'A'), ('tuning_ledge', 'F5La', 'A'),
                      ('tuning_ledge', 'F5Lb', 'A'), ('validation_b', 'V7-4', 'A'), ('validation_b', 'V7-5', 'A'),
                      ('validation_b', 'V7-1', 'B')]:
    out, th, ev = run(fn, sid, seat, 'b4')
    print(sid, seat, out, 'throws', th)
    for e in ev[:4]:
        print('   ', e)
