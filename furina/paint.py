"""Paints the pictures for the set, pixel by pixel like textures of the game: python paint.py  -> tex/*.png
The crystals of the doors and of the star are kites: a point, a direction, a length and a width, one half light and one half dark."""
import numpy as np,cv2,os,math
HERE=os.path.dirname(os.path.abspath(__file__));os.makedirs(HERE+'/tex',exist_ok=True);rng=np.random.default_rng(3)
hx=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],float)
def save(n,a,al=None):
    a=np.clip(a,0,255).round().astype(np.uint8)[...,::-1];cv2.imwrite(f'{HERE}/tex/{n}.png',a if al is None else np.dstack([a,np.clip(al*255,0,255).astype(np.uint8)]))
def grain(a,k,s=1):n=rng.random((a.shape[0]//s+1,a.shape[1]//s+1));n=np.kron(n,np.ones((s,s)))[:a.shape[0],:a.shape[1],None];return a*(1+k*(n-.5)*2)
def field(w,h):y,x=np.mgrid[0:h,0:w];return x+.5,y+.5
def kite(a,cx,cy,ang,L,W,c1,c2,at=.36,start=0.,edge=None,ew=1.,mask=None):
    """a kite from (cx,cy) in direction ang (degrees, 0 = right, 90 = up)"""
    x,y=field(a.shape[1],a.shape[0]);q=math.radians(ang);u=(x-cx)*math.cos(q)-(y-cy)*math.sin(q)-start;v=(x-cx)*math.sin(q)+(y-cy)*math.cos(q);t=u/L;w=np.where(t<at,t/at,(1-t)/(1-at))*W/2;m=(t>0)&(t<1)&(np.abs(v)<w)
    if edge is not None:
        n=(t>-ew/L)&(t<1+ew/L*1.6)&(np.abs(v)<w+ew);a[n]=edge
        if mask is not None:mask[n]=1
    s=(1-.22*t)[...,None];a[:]=np.where(m[...,None],np.where((v<0)[...,None],hx(c1),hx(c2))*s,a)
    if mask is not None:mask[m]=1
def bricks(w,h,bw,bh,c,k=.10,line=.72,shift=.5):
    a=np.zeros((h,w,3))+hx(c)
    for j in range(0,h,bh):
        o=int(bw*shift)*((j//bh)%2)
        for i in range(-bw,w+bw,bw):
            x0,x1=max(0,i+o),min(w,i+o+bw)
            if x1<=x0:continue
            b=hx(c)*(1+k*(rng.random()-.5)*2);a[j:j+bh,x0:x1]=b;a[j,x0:x1]=b*1.13;a[j:j+bh,x0]=b*1.08;a[min(h-1,j+bh-1),x0:x1]=b*line;a[j:j+bh,x1-1]=b*line
    return grain(a,.045)
def door():
    """one leaf of the gate (the left one): 64 wide, 168 high; dark metal below, glass crystals above"""
    W,H=64,168;a=np.zeros((H,W,3))+hx('#2d5a66');glow=np.zeros((H,W));x,y=field(W,H);G=104                                       # rows of glass
    a[:G]=(hx('#7fdcea')*(1-y[:G,:,None]/G*.30)*(1+.05*(((x[:G]+y[:G])%2)-.5))[...,None]);glow[:G]=1
    E_=hx('#1d4a5c');K=lambda *q,**k:kite(a[:G],*q,edge=E_,ew=1.0,**k)
    for cy,n in((36,0),(-22,0)):                                             # two flowers of crystals, their middle is where the leaves meet
        for q,L,w in((180,46,17),(150,52,18),(210,52,18),(122,44,17),(238,44,17),(96,40,13),(264,40,13)):K(64,cy,q,L,w,'#4fb4d8','#2b7fb4',at=.62,start=5)
        for q,L,w in((165,34,9),(195,34,9),(137,34,9),(223,34,9),(110,30,8),(250,30,8)):K(64,cy,q,L,w,'#d8fbff','#8fe6f2',at=.6,start=6)
        K(64,cy,180,12,9,'#ffffff','#bff4ff',at=.5)
    for i,L in((6,30),(16,22),(26,26),(37,18),(48,25),(58,33)):K(i,G,90,L,11,'#a6eef6','#5cc4dc',at=.35)
    lead=((x[:G]-6)<1.2)|((x[:G]>58.8)&(x[:G]<60));a[:G][lead]=E_
    for j in range(6,G,14):a[j:j+3,4:8]=hx('#39606c')
    frame=(x<4)|(x>61)|(y<2);a[frame]=hx('#35616c');glow[frame]=0;a[(x<1)|(x>63)]=hx('#1c3a46')
    a[G:G+3]=hx('#5d8d92');glow[G:]=0;a[G+3]=hx('#1c3a46')
    for r0,r1 in((108,136),(140,166)):                                       # two panels with scrolls
        a[r0:r1,5:60]=hx('#284f5b');a[r0,5:60]=hx('#1a3641');a[r1-1,5:60]=hx('#4d7c84');a[r0:r1,5]=hx('#1a3641');a[r0:r1,59]=hx('#4d7c84')
    c=hx('#6b999a');d=hx('#1b3944')
    for cx,cy,r in((44,124,9),(20,127,6),(33,119,4)):
        q=np.hypot(x-cx,y-cy);an=np.arctan2(y-cy,x-cx);sp=(q-(an+math.pi)/(2*math.pi)*3.)%3.;m=(q<r)&(sp<1.5);a[m]=c;m2=(q<r)&(sp>=1.5);a[m2]=d
    for i in range(8,58,6):a[151:154,i:i+3]=c;a[154:156,i+2:i+4]=d
    a[146,8:57]=c;a[160,8:57]=c
    save('door',grain(a,.03),None);save('door_glow',a*glow[...,None])
def floor():
    """the floor of the hall from above, 1 pixel = 1 unit: x -240..240, y from 300 (first row, at the gate) to -100"""
    W,H=480,400;a=bricks(W,H,32,32,'#2b4f86',k=.06,line=.80,shift=0);x,y=field(W,H);X=x-240;Y=300-y
    line=hx('#6d9bd0');dark=hx('#1d3766')
    far=Y>78;a[far]*=.86
    for y0,t in((76,3),(292,4)):m=np.abs(Y-y0)<t/2+.5;a[m]=line*.9;a[(np.abs(Y-y0-t/2-1.3)<.8)]=dark
    q=np.abs(X-3)/30+np.abs(Y-32)/31                                         # the inlaid diamond
    for lo,hi,c in((0,.30,'#5a83bd'),(.30,.36,'#a9cdf0'),(.36,.62,'#3b629f'),(.62,.68,'#86b0de'),(.68,.94,'#315690'),(.94,1.0,'#8db6e4')):a[(q>=lo)&(q<hi)]=hx(c)
    for g in(-1,1):                                                          # long lines that run to the gate
        m=np.abs(X-g*(34+np.abs(Y)*.10))<.9;a[m]=line*.85
        m=np.abs(X-g*74)<1.6;a[m]=line*.8
    r=np.hypot(X*.42,Y+70);m=(r>58)&(r<69);a[m]=hx('#8fc0ea');a[(r>=67.6)&(r<69)]=hx('#d6efff');a[(r>58)&(r<59.6)]=hx('#4a78b4');a[(r>62)&(r<63)]=hx('#6fa3d6');a[r<=58]=hx('#253f8c')*(1+.05*((X[r<=58]//4+Y[r<=58]//4)%2))[:,None]
    save('floor',grain(a,.05))
def walls():
    save('wall',bricks(64,64,32,16,'#2a4c72',k=.09,line=.76));save('dark',bricks(32,32,16,16,'#22405f',k=.07,line=.78,shift=0));save('quartz',grain(bricks(32,32,32,16,'#a9d6f0',k=.05,line=.84),.03))
    a=np.zeros((64,32,3))+hx('#3c6a90');x,y=field(32,64);a*=(1+.17*np.cos(x/32*2*math.pi*4))[...,None];a[:3]=hx('#86b8d6');a[-3:]=hx('#86b8d6');save('pillar',grain(a,.05))
    a=np.zeros((64,32,3))+hx('#325a80');kite(a,16,60,90,54,18,'#7fb8d8','#4a86ae',at=.4,edge=hx('#1e3a56'));kite(a,16,50,90,34,9,'#d4f2ff','#8ccbe6',at=.4,edge=hx('#2a4c6c'));a[:2]=a[-2:]=hx('#7aa9c8');a[:,:2]=a[:,-2:]=hx('#5688aa');save('relief',grain(a,.04))
    # sky and sea behind the gate
    W,H=240,160;x,y=field(W,H);a=np.zeros((H,W,3));t=np.clip(y/118,0,1)[...,None];a[:]=hx('#ffffff')*(1-t**3)+hx('#c8f6ff')*t**3
    for i in range(0,W,6):                                                   # far towers of a city, almost white
        h=int(8+20*rng.random()*(1 if 30<i<205 else .4));a[118-h:118,i:i+int(3+4*rng.random())]=hx('#d9f7ff')*(1-.05*rng.random())
    for bx,by,bw in((40,46,30),(96,30,40),(158,52,34),(196,36,26)):a[by:by+5,bx:bx+bw]=255;a[by-4:by,bx+6:bx+bw-8]=255;a[by+5:by+7,bx+3:bx+bw-3]=hx('#e4fbff')
    s=y>=118;v=np.clip((y-118)/42,0,1);a[s]=(hx('#a8ecfa')*(1-v[...,None])+hx('#5fc3e6')*v[...,None])[s]
    n=np.kron(rng.random((40,30)),np.ones((1,8)))
    for j in range(42):
        w=3+j//6
        for i in range(0,W,w*3):
            k=int(i+rng.integers(0,w*3))
            if rng.random()<.55:a[118+j,k:k+w*2]=hx('#eaffff')
    save('sky',a)
    a=np.zeros((32,64,3));x,y=field(64,32);al=np.zeros((32,64));save('blank',a[:2,:2]+128)
def cloth():
    """the curtain in front, on the right: falls in folds, a ribbon with a bow and stars"""
    W,H=26,108;x,y=field(W,H);cols=['#5b86d0','#cfe6fb','#e6f3ff','#a9cdf2','#5b86d0','#3c62b4','#a9cdf2','#e6f3ff','#cfe6fb','#5b86d0','#2b479a','#5b86d0','#a9cdf2','#e6f3ff','#a9cdf2','#5b86d0','#2b479a','#3c62b4','#8fb6e6','#e6f3ff','#cfe6fb','#5b86d0','#3c62b4','#a9cdf2','#cfe6fb','#5b86d0']
    a=np.array([hx(cols[i]) for i in range(W)])[None].repeat(H,0)*(1.0-.22*np.abs(y/H-.45))[...,None]
    N,n,w=hx('#22388c'),hx('#182766'),hx('#e4f2ff');a[20:24]=N;a[19]=a[24]=w                                                                   # the cord at the top
    for g in(-1,1):                                                          # tails and loops of the bow
        for j in range(30,66):i=int(12.5+g*(1.5+(j-30)*.16));a[j,i-2:i+3]=N if j%7 else n;a[j,i-3]=a[j,i+3]=w
        for k in range(2,11):h=1+k*.62;m=(np.abs(x-(12.5+g*k)-.5)<.6)&(np.abs(y-29)<h);a[m]=N;a[m&(np.abs(y-29)>h-1.1)]=w;a[m&(np.abs(y-29)<h*.35)]=n
    a[26:33,11:15]=n;a[27:32,12:14]=hx('#8fe6ff');a[28:30,12:14]=255
    for cx,cy in((5,74),(20,80),(12,92)):kite(a,cx+.5,cy+7,90,14,7,'#ffffff','#a8d4ff',at=.5,edge=hx('#2b479a'),ew=.8)
    a[-5:]=w;a[-7:-5]=N;save('cloth',grain(a,.03))
def star():
    """the wall of the close shot with the great star; 2 pixels = 1 unit, 640 x 480, the star in the middle of the lower half"""
    W,H=640,480;CX,CY=320,250;a=bricks(W,H,64,32,'#1f3a55',k=.07,line=.82);x,y=field(W,H);r=np.hypot((x-CX)/1.25,y-CY)
    for g in(-1,1):                                                          # leaning beams
        for o,w,c in((0,26,'#2c4c62'),(0,20,'#3b6276'),(0,3,'#223f54')):
            d=np.abs((x-CX)*g*.81-(y-CY)*.59-167)
            a[d<w/2]=hx(c)
            if w==26:a[(d<w/2)&(d>w/2-2)]=hx('#5f8ea0')
        e=(x-CX)*g*.59+(y-CY)*.81;d=np.abs((x-CX)*g*.81-(y-CY)*.59-167);m=(d<10)&((e%44)<3);a[m]=hx('#557f92')
    a*=(.95+1.0*np.exp(-(r/170)**2))[...,None];a+=(hx('#2f86b4')*.50)*np.exp(-(r/150)**2)[...,None]
    B,g1,I1,I2=hx('#33528f'),hx('#b9a566'),'#8fc6ea','#5b9bd2'
    def frame(q,L,w,at=.42,s=8):
        kite(a,CX,CY,q,L,w,'#7c9ed6','#4f72b4',at=at,start=s,edge=hx('#26406f'),ew=1.5)
        kite(a,CX,CY,q,L*.87,w*.80,'#2f4d8e','#26407a',at=at,start=s+L*.06);kite(a,CX,CY,q,L*.80,w*.72,'#c9b676','#a08d52',at=at,start=s+L*.09);kite(a,CX,CY,q,L*.75,w*.66,'#a9dcf6','#7dbce6',at=at,start=s+L*.115)
        kite(a,CX,CY,q,L*.52,w*.42,'#4f97de','#2a63b4',at=.5,start=s+L*.23,edge=hx('#dff6ff'),ew=.9)
    for q in(45,135,225,315):frame(q,124,74,at=.55)
    for q in(22,68,112,158,202,248,292,338):kite(a,CX,CY,q,112,24,'#d6f6ff','#79c6ec',at=.62,start=6,edge=hx('#2f64a0'),ew=1.2)
    for q in(33,57,123,147,213,237,303,327):kite(a,CX,CY,q,88,15,'#f4ffff','#9fe0f8',at=.62,start=6,edge=hx('#3f7ab4'),ew=1.)
    for q in(90,270):frame(q,176,84,at=.40)
    for q in(0,180):frame(q,176,84,at=.40)
    for q in range(0,360,45):kite(a,CX,CY,q,40,16,'#ffffff','#b7ecff',at=.5,edge=hx('#4d8cc4'),ew=1.)
    save('star',grain(a,.035))
if __name__=='__main__':door();floor();walls();cloth();star()
