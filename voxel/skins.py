"""Two original skins in the 64x64 layout, with a raised second layer. python3 skins.py outdir"""
import sys,random,os
from PIL import Image
hx=lambda s:tuple(int(s[i:i+2],16) for i in(1,3,5))+(255,)
ORG={'head':((0,0),(32,0),8,8,8),'body':((16,16),(16,32),8,12,4),'armR':((40,16),(40,32),4,12,4),'armL':((32,48),(48,48),4,12,4),'legR':((0,16),(0,32),4,12,4),'legL':((16,48),(0,48),4,12,4)}
class Skin:
    def __init__(s,seed):s.im=Image.new('RGBA',(64,64),(0,0,0,0));s.p=s.im.load();s.r=random.Random(seed)
    def at(s,part,face,layer):
        (o,v,w,h,d)=ORG[part];x,y=v if layer else o
        return{'top':(x+d,y,w,d),'bottom':(x+d+w,y,w,d),'right':(x,y+d,d,h),'front':(x+d,y+d,w,h),'left':(x+d+w,y+d,d,h),'back':(x+2*d+w,y+d,w,h)}[face]
    def fill(s,part,ramp,rows=None,faces=('top','bottom','right','front','left','back'),layer=0,bias=0,cols=None):
        n=len(ramp)
        for f in faces:
            x,y,w,h=s.at(part,f,layer);cap=f in('top','bottom')
            for i in range(w):
                streak=s.r.choice((-.35,0,0,.3))
                for j in range(h):
                    if not cap and rows and not rows[0]<=j<rows[1]:continue
                    if cols and not cols[0]<=i<cols[1]:continue
                    a,b=(rows or(0,h));t=.72-.5*((j-a)/max(1,b-a-1)) if not cap else(.85 if f=='top' else .1)
                    t+=-.14*(i in(0,w-1))+{'right':-.04,'left':-.04,'back':-.08}.get(f,0)+streak*.3+s.r.choice((-.1,0,0,.1))+bias
                    s.p[x+i,y+j]=hx(ramp[max(0,min(n-1,int(t*n)))])
    def px(s,part,face,pts,col,layer=0):
        x,y,w,h=s.at(part,face,layer)
        for i,j in pts:s.p[x+i,y+j]=hx(col if isinstance(col,str) else s.r.choice(col))
def rect(a,b,c,d):return[(i,j) for i in range(a,c) for j in range(b,d)]
SIDES=('right','front','left','back')
def fringe(k,ramp,cut,side,back):
    """raised hair: per-column lengths on front, sides and back"""
    n=len(ramp)
    for f,L in(('front',cut),('right',side),('left',side[::-1]),('back',back)):
        for i,l in enumerate(L):
            for j in range(l):
                t=.86-.55*j/max(1,l)+k.r.choice((-.14,0,.1))-(.22 if j==l-1 else 0);k.px('head',f,[(i,j)],ramp[max(0,min(n-1,int(t*n)))],1)
def marlo():
    k=Skin(5);HA=['#13212c','#1b3140','#264657','#345e70','#4d8291'];SK=['#84492f','#9c5d3b','#b57349','#c98a5a','#d89c6b'];CO=['#8a5312','#b07118','#d08f24','#e8ae3d','#f6cb66'];TR=['#212b33','#2c3942','#394953','#485b65'];BO=['#702416','#94341d','#b84728','#d5633a','#e88655'];CR=['#cfc3a8','#e4dac2','#f4edda'];HP=['#a8301f','#d24a2e','#ee6c48']
    k.fill('head',SK);k.fill('head',HA,faces=('top','back'));k.fill('head',HA,(0,6),('right','left'));k.fill('head',HA,(0,2),('front',));k.px('head','front',[(0,2),(0,3),(7,2),(7,3),(5,2),(6,2)],HA[1])
    for a,b in((1,2),(6,5)):k.px('head','front',[(a,4)],'#6b3a28');k.px('head','front',[(a,5)],'#efe6da');k.px('head','front',[(b,4)],'#2a1a16');k.px('head','front',[(b,5)],'#4f8f6a')
    k.px('head','front',[(3,7),(4,7)],SK[0]);k.px('head','front',[(1,6),(6,6)],'#c9714f')
    fringe(k,HA,[4,3,3,2,2,3,3,4],[7,7,6,5,4,4,4,4],[7,6,7,7,6,7,6,7])
    k.fill('head',HA,faces=('top',),layer=1,bias=.05)
    for f in('right','left'):                                        # headphones
        k.px('head',f,rect(2,3,6,7),HP[1],1);k.px('head',f,rect(3,4,5,6),CR[2],1);k.px('head',f,[(3,0),(4,0),(3,1),(4,1),(3,2),(4,2)],HP[0],1);k.px('head',f,[(2,3),(3,3)],HP[2],1)
    k.px('head','top',rect(0,3,8,5),HP,1)
    k.fill('body',CO);k.fill('body',TR,(10,12),SIDES);k.px('body','front',rect(3,0,5,1),SK[1]);k.px('body','front',rect(3,1,5,10),CO[1]);k.px('body','front',[(3,2),(3,5),(3,8)],CR[2])
    for f in SIDES:
        w=k.at('body',f,1)[2];k.px('body',f,rect(0,6,w,7),CR,1);k.px('body',f,rect(0,9,w,10),CO[1:3],1)
    k.px('body','front',[(1,0),(2,0),(5,0),(6,0),(2,1),(5,1)],CO[4],1);k.px('body','back',rect(1,0,7,3),CO[2:4],1);k.px('body','back',rect(2,3,6,4),CO[1],1)
    k.px('body','front',rect(0,7,3,9)+rect(5,7,8,9),CO[3],1);k.px('body','front',rect(0,7,3,8)+rect(5,7,8,8),CO[4],1);k.px('body','front',rect(5,2,7,4),HP,1)
    for a in('armR','armL'):
        k.fill(a,CO);k.fill(a,SK,(9,12),SIDES);k.fill(a,SK,faces=('bottom',),bias=.3)
        for f in SIDES:k.px(a,f,rect(0,7,4,8),CR,1);k.px(a,f,rect(0,8,4,9),CO[1:4],1)
        k.px(a,'top',rect(0,0,4,4),CO[3:],1);
        for f in SIDES:k.px(a,f,rect(0,0,4,1),CO[3:],1)
    k.px('armR','right',rect(1,3,3,5),HP,1);k.px('armL','left',[(1,3),(2,4),(1,4)],CR,1)
    for l in('legR','legL'):
        k.fill(l,TR,(0,9));k.fill(l,BO,(9,12),SIDES);k.fill(l,CR,(11,12),SIDES,bias=.2);k.px(l,'bottom',rect(0,0,4,4),'#4a4038')
        for f in SIDES:k.px(l,f,rect(0,8,4,9),BO[2:],1)
        k.px(l,'front',rect(1,9,3,11),CR[1:],1)
    k.px('legR','front',rect(0,4,3,6),CO[1:4],1);k.px('legL','left',rect(1,2,4,5),TR[2:],1);k.px('legR','right',rect(0,2,3,5),TR[2:],1)
    return k.im
def blank():
    k=Skin(9);W=['#d2d3da','#e0e1e6','#ebecef','#f5f5f7','#ffffff'];G=['#a9abb7','#b9bbc6','#c9cbd4']
    for p in ORG:k.fill(p,W,bias=.12)
    for a in(2,5):k.px('head','front',[(a,4)],'#2b2836');k.px('head','front',[(a,5)],'#3d394c')
    fringe(k,W,[3,2,2,1,1,2,2,3],[6,5,4,4,3,3,3,3],[6,6,5,6,6,5,6,6]);k.fill('head',W,faces=('top',),layer=1,bias=.15)
    k.px('body','front',[(1,0),(2,0),(5,0),(6,0)],W[4],1);k.px('body','front',[(2,1),(2,2),(5,1),(5,2),(5,3)],G[1],1);k.px('body','front',rect(1,7,7,10),W[2:],1);k.px('body','front',rect(1,7,7,8),W[4],1);k.px('body','back',rect(1,0,7,3),W[2:],1)
    for f in SIDES:k.px('body',f,rect(0,11,k.at('body',f,1)[2],12),G,1)
    for a in('armR','armL'):
        for f in SIDES:k.px(a,f,rect(0,8,4,9),G,1)
    for l in('legR','legL'):
        k.fill(l,G,(11,12),SIDES)
        for f in SIDES:k.px(l,f,rect(0,8,4,9),W[2:],1)
        k.px(l,'front',rect(1,9,3,11),G[1:],1)
    return k.im
marlo().save(os.path.join(sys.argv[1],'marlo-skin.png'));blank().save(os.path.join(sys.argv[1],'blank-skin-v2.png'))
