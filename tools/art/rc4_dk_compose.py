"""RC4-DK art: compose the 4-frame dive-kick strip (#290-RC4.3).

Input: the 80x80 frames sheet of PixelLab animation group
bb761570-8f5d-4e1f-879e-6fd21c98dc33 (2x2 cells of 40x40), saved as dl/frames.png
in the working directory. Output: dive_kick.png (192x48). Run from that directory
with pygame installed. Saad accepted the result on 2026-12-12.
"""
import os,sys;os.environ["SDL_VIDEODRIVER"]="dummy"
import pygame
pygame.init()
sh=pygame.image.load("dl/frames.png")
def cell(i):
    s=pygame.Surface((40,40),pygame.SRCALPHA);s.blit(sh,(0,0),((i%2)*40,(i//2)*40,40,40));return s
def sub(s,r):
    o=pygame.Surface((40,40),pygame.SRCALPHA);o.blit(s,(r[0],r[1]),r);return o
def clear(s,r):
    s.fill((0,0,0,0),r)
F3=cell(2);F4=cell(3)
# F4: remove sword (diagonal line lower-left, x<=19, rows 25-31 local)
for y in range(25,33):
    for x in range(0,20): F4.set_at((x,y),(0,0,0,0))
# kick leg of F3: local rows 21..29, x 19..32 (right of hip x~19)
leg=sub(F3,(19,21,15,13))
body=F3.copy();clear(body,(19,23,16,12));clear(body,(23,21,10,2))
# F2: leg shrunk to 60% from hip (19,21)
l2=pygame.transform.scale(leg.subsurface((19,21,15,13)),(11,10))
F2=body.copy();F2.blit(l2,(19,21))
F2=pygame.transform.rotate(F2,-12)
# F1: tuck = body (also clear back-leg end) + F4 bent legs under hip
F1=body.copy();clear(F1,(6,17,6,7))
legs4=F4.subsurface((16,26,12,8)).copy()
F1.blit(legs4,(14,20))
F1=pygame.transform.rotate(F1,-28)
def despeck(f):
    w,h=f.get_size();k=[(x,y) for y in range(h) for x in range(w) if f.get_at((x,y))[3] and sum(1 for dx in(-1,0,1) for dy in(-1,0,1) if (dx or dy) and 0<=x+dx<w and 0<=y+dy<h and f.get_at((x+dx,y+dy))[3])<2]
    for q in k: f.set_at(q,(0,0,0,0))
    return f
frames=[despeck(f) for f in (F1,F2,F3,F4)]
# pad to 48x48: align each frame's lowest opaque row to y=37 (F1,F2 airborne: keep relative), centre bbox x to 23
strip=pygame.Surface((192,48),pygame.SRCALPHA)
for i,f in enumerate(frames):
    b=f.get_bounding_rect()
    cx=b.centerx; bottom=b.bottom
    dx=23-cx; dy=38-bottom
    if b.height>37: dy=48-bottom-1
    strip.blit(f,(i*48+dx,dy))
pygame.image.save(strip,"dive_kick.png")
big=pygame.transform.scale(strip,(192*6,48*6));pygame.image.save(big,"preview6x.png")
print(strip.get_size())
