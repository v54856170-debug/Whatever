"""Original 'Blank' skin in the standard 64x64 layout (wide arms). python3 skin.py out.png"""
import sys,random
from PIL import Image
im=Image.new('RGBA',(64,64),(0,0,0,0));P=im.load();R=random.Random(11)
def face(x,y,w,h,base,top=0,grad=16,edge=9):
    for j in range(h):
        for i in range(w):
            v=base-grad*(j+top)/12-(edge if i in(0,w-1) else 0)+R.choice((-15,-9,-4,0,0,3,7,11))
            P[x+i,y+j]=tuple(int(max(0,min(255,v+o))) for o in(1,0,-3))+(255,)
def part(x,y,w,h,d,base):                      # top, bottom, then right/front/left/back
    face(x+d,y,w,d,base+5,grad=0,edge=3);face(x+d+w,y,w,d,base-38,grad=0,edge=3)
    for ox,ww,sh in((0,d,-9),(d,w,0),(d+w,d,-9),(2*d+w,w,-5)):face(x+ox,y+d,ww,h,base+sh)
part(0,0,8,8,8,240);part(16,16,8,12,4,234)
for x,y in((40,16),(32,48)):part(x,y,4,12,4,236)   # arms
for x,y in((0,16),(16,48)):part(x,y,4,12,4,230)    # legs
def row(x,y,w,c):
    for i in range(w):n=R.choice((-10,-3,0,8));P[x+i,y]=(c+n,c+n,c+n+2,255)
for x,y in((40,16),(32,48)):
    for j in(13,14,15):row(x,y+j,16,196 if j==13 else 208)     # hands
for x,y in((0,16),(16,48)):
    for j in(14,15):row(x,y+j,16,178 if j==14 else 190)        # feet
row(16,20,24,214);row(16,31,24,204)                            # collar and waist
for x in(10,13):                                               # eyes
    P[x,11]=(43,38,54,255);P[x,12]=(30,27,38,255);P[x,13]=(214,212,212,255)
im.save(sys.argv[1])
