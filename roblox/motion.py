"""The move itself, for a plain Roblox R6 rig. Space is Roblox's own: x right, y up, the rig faces -z, 1 unit = 1 stud.
frame(t) -> {part: 4x4 world matrix}. A pose LANDS on its key; before it the body dips the other way, after it it swings a little past and settles (a damped spring), and moves add up, so nothing starts or stops dead.
Legs and arms are solid. A planted foot never slides: the leg hangs between foot and hip, and when the body sinks the top of the leg goes up into the torso, the usual R6 way."""
import numpy as np
from functools import lru_cache
FPS=24;DUR=9.5;PARTS=['Torso','Head','Right Arm','Left Arm','Right Leg','Left Leg'];SIZE={'Torso':(2,2,1),'Head':(2,1,1),'Right Arm':(1,2,1),'Left Arm':(1,2,1),'Right Leg':(1,2,1),'Left Leg':(1,2,1)}
rad=np.radians;cl=lambda v,a=0.,b=1.:min(b,max(a,v));ss=lambda p:(lambda p:p*p*p*(p*(6*p-15)+10))(cl(p));sm=lambda a,b,v:ss((v-a)/(b-a));lerp=lambda a,b,p:a+(b-a)*p
def R(ax,deg):
    c,s=np.cos(rad(deg)),np.sin(rad(deg));return np.array({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[ax],float)
V=lambda*a:np.array(a,float)
# ---------- timing: response of a spring to one smooth push. d push length, a wind-up length, w wind-up size, per ring period, z damping (times in seconds)
ST={'hit':(.17,.17,.10,.30,.62),'snap':(.13,.13,.12,.24,.60),'calm':(.34,.12,.04,.40,.72),'slow':(.60,.0,.0,.46,.82),'flow':(.36,.20,.08,.48,.56),'load':(.34,.0,.0,.34,.80),'spin':(.50,.0,.0,.36,.80),'round':(.66,.0,.0,.42,.84),'swing':(.30,.0,.0,.36,.72),'land':(.30,0,0,.42,.66),'soft':(.42,0,0,.36,.9)}
HS=1/600
@lru_cache(None)
def table(st):
    d,a,w,per,z=ST[st];om=2*np.pi/per;x0=-a-.02;n=int((d+a+2.4)/HS);Y=np.zeros(n);y=v=0.;hit=None
    for i in range(n):
        x=x0+i*HS;u=(x+a*.7)/a if a else -1;g=ss(x/d)-(w*16*u*u*(1-u)**2 if 0<u<1 else 0);v+=(om*om*(g-y)-2*z*om*v)*HS;y+=v*HS;Y[i]=y
        if hit is None and y>.94:hit=x
    return Y,x0-hit
def resp(st,x):
    Y,x0=table(st);q=(x-x0)/HS;return 0. if q<=0 else 1. if q>=len(Y)-1 else Y[int(q)]
REST=dict(px=0,pz=0,drop=0,yaw=0,lean=0,roll=0,hy=0,hn=0,hr=0,lk=1,Rf=2,Ro=3,Rt=0,Rs=0,Lf=2,Lo=3,Lt=0,Ls=0,Kf=0,Ko=0,Jf=0,Jo=0)
LAG=dict(px=-.03,pz=-.03,drop=-.02,yaw=0,lean=.0,roll=.01,hy=.05,hn=.05,hr=.06,Rf=.02,Ro=.03,Rt=.03,Rs=.02,Lf=.03,Lo=.04,Lt=.04,Ls=.02,Kf=0,Ko=0,Jf=.02,Jo=.02,lk=0)
GUARD=dict(Rf=88,Ro=-16,Rt=0,Rs=-.12,Lf=98,Lo=-12,Lt=0,Ls=.12)
K=[(1.12,dict(pz=-.05,drop=.30,yaw=-28,lean=7,hn=4,**GUARD),'flow'),
 # jab
 (1.86,dict(yaw=-52,pz=-.42,lean=11,Lf=93,Lo=-4,Ls=.62,Rf=100,Ro=-22,Rs=-.2),'hit'),
 (2.16,dict(yaw=-24,Ls=.0,Lf=100,Lo=-14),'calm'),
 # cross
 (2.52,dict(yaw=44,pz=-.72,lean=15,drop=.36,roll=3,Rf=92,Ro=-6,Rs=.72,Lf=112,Lo=-18,Ls=-.2),'hit'),
 # sink, then uppercut
 (3.02,dict(yaw=54,pz=-.62,lean=24,drop=.62,roll=8,Rf=96,Ro=-18,Rs=-.1,Lf=6,Lo=22,Ls=0,hn=-10),'load'),
 (3.36,dict(yaw=-34,pz=-.82,lean=-9,drop=.10,roll=-5,Lf=158,Lo=-10,Ls=.35,Rf=70,Ro=-6,hn=-6),'hit'),
 # wind up, spin once round to the left with the right leg out
 (3.98,dict(yaw=-66,pz=-.92,px=-.12,lean=12,drop=.42,roll=0,Lf=74,Lo=-26,Ls=0,Rf=52,Ro=30,Rs=0,hn=2),'load'),
 (4.52,dict(px=-.45,pz=-1.05,drop=.06,lean=4,roll=30,Ko=94,Kf=8,Lf=70,Lo=34,Rf=82,Ro=-22,hr=-14),'hit'),(4.50,dict(yaw=96),'spin'),
 (5.20,dict(yaw=328),'round'),(4.40,dict(lk=0),'soft'),(5.06,dict(Ko=16,Kf=0,roll=6,Lf=66,Lo=30,Rf=40,Ro=26,hr=-3),'flow'),
 (5.34,dict(px=.0,pz=-.62,drop=.44,lean=15,roll=0,Ko=0,Kf=0,hr=0,**GUARD),'calm'),(5.42,dict(lk=1),'soft'),
 # crouch and swing, backflip
 (5.98,dict(yaw=360,px=0,pz=-.45,drop=.86,lean=44,Rf=-52,Ro=12,Rs=0,Lf=-52,Lo=12,Ls=0,hn=-22),'load'),
 (6.24,dict(drop=-.02,lean=-14,pz=-.30,hn=-14),'snap'),(6.27,dict(Rf=172,Ro=8,Lf=172,Lo=8),'swing'),
 (6.60,dict(lean=0,Rf=62,Ro=16,Lf=62,Lo=16,Kf=88,Jf=88,Ko=6,Jo=6,hn=24,pz=.05),'calm'),
 (6.98,dict(Kf=14,Jf=20,Ko=20,Jo=20,Rf=40,Ro=60,Lf=70,Lo=30,lean=14,hn=4),'calm'),
 # lands low, one hand on the floor, the other thrown back
 (7.24,dict(drop=1.16,lean=46,roll=12,yaw=346,pz=.30,px=.0,Lf=46,Lo=6,Ls=.42,Rf=-66,Ro=38,hn=-26),'land'),
 # gets up, lets go
 (8.36,dict(drop=.0,lean=-2,roll=0,yaw=360,pz=.0,px=0,Rf=0,Ro=6,Rs=0,Lf=4,Lo=5,Ls=0,hn=6),'slow'),
 (8.95,dict(lean=0,Rf=2,Ro=3,Lf=2,Lo=3,hn=0),'calm')]
M={k:[] for k in REST};cur=dict(REST)
for t,ch,st in K:
    for k,v in ch.items():
        if abs(v-cur[k])>1e-9:M[k].append((t+LAG[k],v-cur[k],st));cur[k]=v
val=lambda k,t:REST[k]+sum(D*resp(st,t-a) for a,D,st in M[k] if t-a>-1.2)
# ---------- feet on the ground: (from, to, x, z, turn, how high the step is)
FEET={'R':((.5,0,0),[(.62,.95,.62,.70,-46,.16),(2.18,2.46,.62,.34,-6,.10),(3.6,3.9,.62,.30,-40,.06),(4.35,4.95,.62,.10,-36,0),(5.46,5.74,.56,-.40,-6,.14),(6.30,6.90,1.12,-.62,-24,0),(8.22,8.60,.5,0,0,.18)]),
      'L':((-.5,0,0),[(.36,.66,-.56,-.62,6,.18),(1.56,1.82,-.56,-1.12,4,.16),(3.55,3.85,-.5,-1.12,-16,.05),(4.06,4.62,-.5,-1.06,92,0),(4.62,5.26,-.5,-1.06,334,0),(5.36,5.62,-.56,-.42,366,.14),(6.30,6.90,-1.05,1.05,392,0),(7.98,8.36,-.5,0,360,.2)])}
def foot(s,t):
    (x,z,a),st=FEET[s];y=0.
    for t0,t1,X,Z,A,h in st:
        p=cl((t-t0)/(t1-t0))
        if p<=0:break
        e=ss(p);x,z,a=lerp(x,X,e),lerp(z,Z,e),lerp(a,A,e);y=h*np.sin(np.pi*ss(p))**1.0 if p<1 else 0.
    return x,y,z,a
T0,T1,HJ=6.22,6.98,2.55    # take-off, landing, height of the jump
KICK=(4.08,4.30,4.84,5.16) # right leg leaves the floor .. is back
def slerpR(A,B,w):
    D=A.T@B;c=cl((np.trace(D)-1)/2,-1,1);th=np.arccos(c)
    if th<1e-6 or w<=0:return A if w<1 else B
    if w>=1:return B
    ax=V(D[2,1]-D[1,2],D[0,2]-D[2,0],D[1,0]-D[0,1]);n=np.linalg.norm(ax)
    if n<1e-9:return B
    ax/=n;k=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);q=th*w;return A@(np.eye(3)+np.sin(q)*k+(1-np.cos(q))*k@k)
wrap=lambda a:(a+180)%360-180
def mat(Q,p):m=np.eye(4);m[:3,:3]=Q;m[:3,3]=p;return m
def frame(t):
    v={k:val(k,t) for k in REST};air=sm(T0-.02,T0+.05,t)*(1-sm(T1-.05,T1+.02,t));u=cl((t-T0)/(T1-T0));jump=4*HJ*u*(1-u)
    # breathing: quick and springy in the stance, slow when relaxed, silent in the air
    fight=sm(.9,1.4,t)*(1-sm(7.1,8.0,t));b=np.sin(2*np.pi*t/(DUR/8.))*(1-fight)*.6+np.sin(2*np.pi*t/.75)*fight;br=np.sin(2*np.pi*t/(DUR/4.))*(1-air)
    calm=(1-air)*(1-sm(3.8,4.0,t)+sm(5.2,5.4,t));drop=v['drop']+.035*b*calm+.012*br
    flip=360*(lambda p:p*p*(3-2*p)*.55+p*.45)(cl((t-T0-.03)/(T1-T0-.05)))
    QT=R('y',v['yaw'])@R('x',flip)@R('x',-v['lean']-1.2*br)@R('z',v['roll']);P=V(v['px'],3-drop+jump,v['pz'])
    G={'R':foot('R',t),'L':foot('L',t)};W={'R':max(air,sm(KICK[0],KICK[1],t)*(1-sm(KICK[2],KICK[3],t))),'L':air};hipl={'R':V(.5,-1,0),'L':V(-.5,-1,0)}
    # the hips can never be further from a planted foot than a leg is long
    for s in'RL':
        if W[s]>.5:continue
        h=P+QT@hipl[s];dx,dz=h[0]-G[s][0],h[2]-G[s][2];mx=G[s][1]+np.sqrt(max(.2,4-min(1.9,np.hypot(dx,dz))**2));over=h[1]-mx
        if over>0:P=P-V(0,over*(1-2*W[s]),0)
    out={'Torso':mat(QT,P)}
    look=-.8*wrap(v['yaw'])*v['lk'] if v['lk']>.001 else 0
    QH=QT@R('y',cl(look,-70,70)+v['hy']+2*np.sin(2*np.pi*t/DUR*2)*(1-fight))@R('x',-(v['hn']-.55*v['lean']*v['lk']*(1-air)+1.5*br))@R('z',v['hr']-.5*v['roll']*v['lk']);nk=P+QT@V(0,1,0);out['Head']=mat(QH,nk+QH@V(0,.5,0))
    for s,n,c in((1,'Right Arm','R'),(-1,'Left Arm','L')):
        f=v[c+'f']+2.2*b*fight*calm+1.2*br;o=v[c+'o']+1.0*br;QA=QT@R('x',f)@R('z',s*o)@R('y',v[c+'t']);sh=P+QT@V(s*1.5,.5,0)+QA@V(0,-v[c+'s'],0);out[n]=mat(QA,sh+QA@V(0,-.5,0))
    for c,n,a,o in(('R','Right Leg','Kf','Ko'),('L','Left Leg','Jf','Jo')):
        s=1 if c=='R' else -1;hip=P+QT@hipl[c];x,y,z,tn=G[c];F=V(x,y,z);yy=hip-F;yy/=np.linalg.norm(yy);zz=R('y',tn)@V(0,0,1);xx=np.cross(yy,zz);xx/=np.linalg.norm(xx);zz=np.cross(xx,yy);Qg=np.stack([xx,yy,zz],1)
        Qf=QT@R('x',v[a])@R('z',s*v[o]);w=W[c];Q=slerpR(Qg,Qf,w);F=lerp(F,hip+Qf@V(0,-2,0),w);C=F+Q@V(0,1,0)
        low=min((C+Q@V(i*.5,-1,k*.5))[1] for i in(-1,1) for k in(-1,1))
        if low<0:C=C-V(0,low,0)      # a tilted block stands on its edge, not in the floor
        out[n]=mat(Q,C)
    # hands stay out of the floor too
    for n in('Right Arm','Left Arm'):
        m=out[n];low=min((m[:3,3]+m[:3,:3]@V(i*.5,-1,k*.5))[1] for i in(-1,1) for k in(-1,1))
        if low<0:m[1,3]-=low
    return out
