import sys; sys.path.insert(0,'.')
import sm_playtest
from server import modes as sm
print("install ->", sm_playtest.install())
rooms=[sm.make_match("ai", seed=s) for s in (1,2,3)]
def nm(m):
    r=m.game.rival; c=getattr(r,'controller',None) or getattr(getattr(r,'inner',None),'controller',None)
    return getattr(c,'name',None) or repr(r)[:60]
print("three simultaneous AI rooms:", [nm(m) for m in rooms])
import os; os.environ["SM_RIVAL"]="tr2"
print("env flipped, no install, new room:", nm(sm.make_match("ai", seed=4)))
sm_playtest.install()
print("after a second install() in same process, NEW room:", nm(sm.make_match("ai", seed=5)), "| old rooms still:", [nm(m) for m in rooms])
