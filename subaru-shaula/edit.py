"""Subaru x Shaula, a re-edit of the user's own clip pack (footage: @gullijayo).   python edit.py OUTDIR first last step
Stills are moved in parts (joints, hair, cloth), clips run in the shots; star signs: M45 = Subaru, Lambda Scorpii = Shaula."""
import sys,os,glob;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','starsign'))
from kit import *;from kit import _gx,_gy;import functools
FPS=float(os.environ.get('FPS','30'));END=27.6;N=round(END*FPS);one=functools.lru_cache(None)
CUT=[0,1.56,3.81,5.32,7.55,9.08,10.57,12.06,13.56,15.07,16.58,18.05,19.56,21.06,22.56,24.07,25.52,END]
OR,PL,GOLD,RED,NIGHT,BLUE,DK,BR=map(hx,('#f0953c','#2b2140','#ffd27a','#ff2f3e','#05071a','#a9c8ff','#1a1426','#1c0f0a'))
SC=dict(b=(241.36,-19.81),d=(240.08,-22.62),p=(239.71,-26.11),s=(245.30,-25.59),a=(247.35,-26.43),t=(248.97,-28.22),e=(252.54,-34.29),m=(252.97,-38.05),z=(253.65,-42.36),n=(258.04,-43.24),h=(264.33,-43.0),i=(266.90,-40.13),k=(265.62,-39.03),l=(263.40,-37.10),u=(262.69,-37.30));SP=['bdp','dsatemznhikl','lu']
PLE=dict(A=(56.87,24.105),T=(57.29,24.053),O=(57.297,24.137),M=(56.457,24.368),E=(56.582,23.948),G=(56.302,24.467),C=(56.219,24.113),L=(56.20,24.289),S=(56.476,24.555));PP=['TAMGLCEA','MS','TO']
def place(D,rot,size,at):
    c0=np.mean(list(D.values()),0);r=math.radians(rot);P={k:np.array([-(x-c0[0])*math.cos(math.radians(c0[1])),-(y-c0[1])]) for k,(x,y) in D.items()};Q={k:np.array([v[0]*math.cos(r)-v[1]*math.sin(r),v[0]*math.sin(r)+v[1]*math.cos(r)]) for k,v in P.items()};A=np.array(list(Q.values()));s=size/np.ptp(A[:,0]);c=(A.max(0)+A.min(0))/2;return {k:(v-c)*s+np.array(at) for k,v in Q.items()}
sky=one(lambda n,s,d:Stars(n,s,d));dust=one(lambda *a:Dust(*a))
def clip(n,x):
    """the picture x (0..1) of a clip, neighbours blended"""
    F=files(n);x=min(1,max(0,x))*(len(F)-1);i=int(x);q=x-i;a=jpg(F[i]);return a if q<.02 or i+1>=len(F) else a*(1-q)+jpg(F[i+1])*q
files=one(lambda n:sorted(glob.glob(AS+n+'_*.jpg')))
@functools.lru_cache(6)
def jpg(f):a=cv2.imread(f);return cv2.resize(a,(round(a.shape[1]*U*1080/a.shape[0]),H),interpolation=cv2.INTER_AREA if U<1 else cv2.INTER_LINEAR).astype(F32)/255
# ---------- the puppets
@one
def sha():
    p=Pic('f01',2048);return p,Rig(p).turn([(560,-60),(1500,-60),(1440,620),(1180,760),(900,760),(620,640)],(1130,800),lambda t:1.5*math.sin(t*1.5-.6),80).wave([(1360,460),(1580,540),(1780,800),(2080,1040),(2080,1200),(1840,1200),(1580,900),(1400,720)],(1380,520),38,1.9,2.6,30).wave([(560,240),(770,240),(770,760),(560,760)],(760,200),24,1.6,2.2,26,0.)
@one
def cry():
    p=Pic('f12',2048);m=np.ones(p.al.shape,F32);k=p.k;m[int(900*k):,int(1870*k):]=0;q=p.m[0];p.set((q[...,:3]/np.maximum(p.al[...,None],.02)).clip(0,255)*1.,p.al*m)
    return p,Rig(p).turn([(760,-60),(1660,-60),(1660,460),(1380,640),(1050,640),(780,560)],(1180,680),lambda t:1.2*math.sin(t*1.8)+.25*math.sin(t*27),70).turn([(440,460),(900,460),(900,1010),(1000,1180),(700,1180),(440,960)],(1000,1120),lambda t:4*math.sin(t*1.9+1)+.3*math.sin(t*31),40).wave([(1560,440),(1900,560),(1990,1000),(1800,1000),(1600,700)],(1580,430),40,1.7,2.4,26,0.)
@one
def subaru():
    p=Pic('c02',920);return p,Rig(p).turn([(180,-60),(760,-60),(760,380),(560,470),(340,440),(180,260)],(500,460),lambda t:1.6*math.sin(t*2.1),50).turn([(120,200),(360,180),(380,560),(120,520)],(330,560),lambda t:2.6*math.sin(t*2.4+1),40).wave([(40,660),(300,660),(300,860),(40,860)],(330,740),24,1.3,2.,24)
@one
def reach():
    p=Pic('f02',2048,keep=True);k=lambda t:pulse(t,15.43,.5)+pulse(t,15.71,.5);return p,Rig(p).turn([(1090,300),(1340,260),(1680,320),(1760,700),(2060,1060),(2060,1200),(1500,1200),(1180,880),(1060,560)],(1960,1240),lambda t:(2.4*math.sin(t*1.9)+1.5*k(t),1+.10*ramp(t,15.,16.4,soft)+.05*k(t)),70).turn([(560,-60),(1060,-60),(1060,330),(860,420),(560,380)],(880,480),lambda t:1.8*math.sin(t*2.2+2),60)
@one
def pair():
    p=Pic('c04',1440);a=p.cut([(-20,-20),(690,-20),(690,900),(-20,900)],2);b=p.cut([(690,-20),(1460,-20),(1460,900),(690,900)],2)
    return a,b,Rig(a).turn([(60,120),(560,120),(560,480),(60,480)],(330,560),lambda t:1.6*math.sin(t*1.8),50).wave([(60,300),(200,300),(200,680),(60,680)],(190,260),26,1.6,2.2,24,0.).wave([(180,640),(580,640),(580,900),(180,900)],(380,520),10,1.8,2.2,40,0.),Rig(b).turn([(780,60),(1180,60),(1180,400),(780,440)],(1010,520),lambda t:1.8*math.sin(t*1.7+2),50).wave([(1080,320),(1220,320),(1220,470),(1080,470)],(1080,420),16,1.3,2.,18)
@one
def close(n):
    p=Pic(n,1368,keep=True);return p,Rig(p).turn([(780,-60),(1428,-60),(1428,1000),(1180,1060),(900,940),(840,560)],(1300,1240),lambda t:.9*math.sin(t*1.6),90).turn([(-60,-60),(760,-60),(790,560),(700,1000),(300,900),(-60,700)],(200,1240),lambda t:.7*math.sin(t*1.5+2),90).turn([(120,640),(640,640),(760,1200),(120,1200)],(420,1260),lambda t:1.6*math.sin(t*2.1+1),60)
eye=one(lambda:Pic('c10',1152,keep=True))
def warm(o,c,k=.25):return np.dstack([o[...,:3]*(1-k+k*c),o[...,3]])
def s1(t):
    Q=place(SC,-128,1150,(930,540));z=kf(t,(0,.92),(1.05,1.12,soft),(1.60,30,bez(.8,0,.7,.35)));c=kf(t,(0,(930.,540.)),(.25,(930.,540.)),(1.30,tuple(Q['l']),io));P={k:np.clip((v-np.array(c))*z+(960,540),-9000,9000) for k,v in Q.items()};f=flat(NIGHT)+radial((960,560),900,1.6)*hx('#101a3c')*.8;f=screen(f,sky(900,3,(1.,9.)).draw((c[0]*.0006,c[1]*.0006,(z-.9)*.5+t*.12),t,v=ramp(t,-.1,.5)));m=new();sign(m,P,SP,ramp(t,.05,1.08,bez(.5,0,.2,1)),1.8,7);k=ramp(t,.95,1.25,out)
    if k>0:
        p=P['l'];s=min(z,4);ring(m,p,(36+14*k)*s,k,1.5,-60);ring(m,p,(60+28*k)*s,k,1.2,120,.6,24)
        if z<4:poly(m,[(p[0]+66*s,p[1]-60*s),(p[0]+120*s,p[1]-106*s),(p[0]+120*s+300,p[1]-106*s)],k,1.4,.9);word(m,'Shaula',(p[0]+124*s,p[1]-106*s-16),'thin',58,k,.95,4)
    f=glow(f,m,BLUE,12,.95*ramp(t,.02,.2));return screen(f,radial(tuple(P['l']),28*z**1.25,1.2)*hx('#d6e4ff')*ramp(t,.8,1.2)*1.1)
def s2(t):
    p,r=sha();q=kf(t,(1.5,0.),(2.7,1.,bez(.45,0,.12,1)));d=ramp(t,2.4,3.9,lin);f=grad(hx('#2a170e'),hx('#070405'),60);f=screen(f,rays(t*.5,(300,-200),4)*hx('#c88a48')*.30);z=1.62-.64*q+.04*d;f=over(f,lay(p,(960,455),(1210-20*d-120*(1-q),490),z,-1.5*(1-q),r(t)));f=screen(f,dust(260,5,tuple(hx('#ffc98a')),(1.,3.6),(120,-26)).draw(t,.6));k=ramp(t,2.35,3.35,out);m=new()
    if k>0:
        n=int(round(400*ramp(t,2.35,3.1,bez(.3,0,.25,1))));x=110;word(m,f'{n:03d}',(x,560),'thin',230,1,ramp(t,2.35,2.6));word(m,'years',(x+430,560),'pen',150,ramp(t,2.85,3.3,soft));poly(m,[(x,606),(x+640,606)],k,2)
        for i in range(41):
            if i/40<=k:poly(m,[(x+16*i,606),(x+16*i,606+(26 if i%10==0 else 12))],1,1.4,.85)
        word(m,'at the top of the tower',(x+2,672),'serif',34,ramp(t,2.75,3.35,soft),.9,6)
    return glow(f,m,GOLD,8,.35)*.4+ink(f,m,WHT,.97)*.6 if k>0 else f
LB=one(lambda:[(r.uniform(-140,1920),r.uniform(-60,1080),r.choice([60,90,130,190,250]),r.uniform(0,6.3),r.uniform(.6,1.)) for r in [np.random.default_rng(8)] for _ in range(120)])
def s3(t):
    p=max(pulse(t,c,.25) for c in(3.81,4.18,4.55,4.80));l=ramp(t,3.72,4.,out);f=boxes(LB(),t)*hx('#c4cbd8')*.45*l*np.clip(np.abs(_gx()-960)/700,0,1)[...,None]*(1+p*.6);a=clip('sil',kf(t,(3.81,0.),(5.25,1.,lin)));w=a.shape[1];x0=(W-w)//2;e=np.clip(np.minimum(np.arange(w),w-1-np.arange(w))/(150*U),0,1).astype(F32);e=(e*e*(3-2*e))[None,:,None];b=np.zeros_like(f);b[:,x0:x0+w]=a*e;f=screen(f*(1-.0),b*(1+.5*p));f=cam(f,1.02+.05*p+.05*ramp(t,3.8,5.3,lin),(960,520),1.6*p*(-1)**int(t*2.7));m=new()
    for j in range(3):ring(m,(960,520),470+120*j+260*(1-p),1,1.3,j*70+t*20,.4,(0,36,0)[j])
    f=glow(f,m*np.clip((R_-430)/120,0,1),WHT,8,.6);f=cap(f,t,3.95,4.9,'in every life',(80,930),WHT,140,g=.6);return f+ramp(t,5.05,5.28,inn)*2.2
def s4(t):
    c=(960,520);f=cam(clip('con',kf(t,(5.30,.0),(6.80,1.,lin))),1.05+.05*ramp(t,5.3,6.8,lin),(960,540));R=kf(t,(6.72,0.),(7.10,1500.,out));m=new();k=ramp(t,5.5,6.3,out)
    if R>0:
        e=np.clip((R-np.hypot(_gx()-c[0],_gy()-c[1]))*U+.5,0,1)[...,None];g=grad(hx('#fff6e6'),hx('#ffc873'),60);n=new();ring(n,c,410,1,2,t*14,.8);ring(n,c,452,1,1.4,-t*22,.6,40);ring(n,c,610,1,1.2,200,.3);g=ink(g,n,hx('#a8602a'),.8);A,B,ra,rb=pair();h=kf(t,(6.72,1.),(7.05,0.,glide));u=ramp(t,7.,7.6,lin);al=lay(B,(1040,880),(1330+260*h-26*u,1130),1.36,2*h,rb(t));be=lay(A,(340,880),(560-260*h+26*u,1140),1.42,-2*h,ra(t));sh=gb(np.roll(np.maximum(al[...,3],be[...,3]),round(16*U),0),22)[...,None]*.22;g=g*(1-sh)+hx('#6a3a20')*sh;g=over(over(g,al),be);f=f*(1-e)+g*e;w=new();ring(w,c,R+4,1,9);f=f+gb(w,3)[...,None]*WHT*.9
    return cap(f,t,5.75,7.45,'there you are',(1840,1010),DK if t>6.2 else WHT,140,anchor='r',g=0)
def pan_bg(k,t,c1,c2,cx):
    n=new();[star4(n,(cx+dx,dy),r,1.,t*.6+i) for i,(dx,dy,r) in enumerate(((-330,240,90),(330,180,60),(300,820,110)))];return ink(flat(hx(c1))+pat(k,t,hx(c2)-hx(c1))*.7,gb(n,1.5),WHT,.7)
def s5(t,base=None):
    w=2300;x0=kf(t,(7.42,w),(7.78,-w*.12,glide));x1=kf(t,(8.14,w),(8.46,980.,glide),(8.62,960.),(8.94,470.,glide),(9.02,470.),(9.16,-900.,inn));x2=kf(t,(8.6,w),(8.94,900.,glide),(8.98,885.),(9.12,-900.,bez(.7,0,.5,1)));f=base if base is not None else flat(PL);X=_gx()+.17*(_gy()-540);E=lambda x:np.clip((X-x)*U*.98+.5,0,1)[...,None]
    def pan(f,x,xr,bg,o,ed=9):e=E(x);e=e*(1-E(xr)) if xr<w else e;s=E(x-ed)*(1-E(x));sh=np.clip(1-(x-X)/90,0,1)[...,None]*(X<x)[...,None]*.45;f=f*(1-sh);f=f*(1-e)+over(bg,o)*e;return f*(1-s)+s
    if x0<w-60 and x1>-300:p,r=subaru();cx=(max(x0,0)+min(x1,1920))/2 if x1<1920 else 960;q=x0+w*.12;f=pan(f,x0,x1,pan_bg(0,t,'#c8862e','#e6a94a',cx),lay(p,(455,420),(cx+q*.35,520),1.42+.06*ramp(t,7.6,9.,lin),kf(t,(7.45,8.),(7.8,-2.,glide),(9.,1.)),r(t)))
    if x1<w-60:p,r=cry();cx=(x1+min(x2,1920))/2;q=max(0,x1-980);f=pan(f,x1,x2,pan_bg(1,t,'#1f3f4c','#2f5c6b',cx),lay(p,(1100,330),(cx+q*.35,520),1.30,kf(t,(8.18,-8.),(8.46,1.5,glide),(9.,-1.)),r(t)))
    if x2<w-60:p,r=sha();u=ramp(t,8.90,9.14,bez(.75,0,.8,.6));cx=(max(x2,0)+1920)/2;q=max(0,x2-900);px=(960*(1-u)+1085*u,455*(1-u)+440*u);f=pan(f,x2,w*9,pan_bg(2,t,'#4a2440','#6d3a5c',cx),lay(p,px,((cx+q*.35)*(1-u)+960*u,520),1.35*(1+3.2*u),-6*u,r(t)))
    return f
def s6(t):
    p=eye();u=ramp(t,10.2,10.6,bez(.7,0,.9,.55));z=kf(t,(9.,4.2),(9.62,1.86,glide),(10.3,2.10,lin))*(1+u*12);c=kf(t,(9.,(588.,506.)),(9.62,(576.,470.),glide),(10.25,(582.,484.),lin),(10.5,(592.,500.)));f=lay(p,c,(960,540),z,kf(t,(9.,-8.),(9.7,-1.2,out),(10.6,1.5)))[...,:3];e=(960+(588-c[0])*z,540+(506-c[1])*z);g=radial(e,150*z,3.);l=f.mean(2,keepdims=True);f=f*(1+g*(.12+.6*pulse(t,10.08,.4)));f=screen(f,sky(420,9,(1.,5.)).draw((0,0,t*1.3),t)*g*np.clip(1-l*2.2,0,1)*1.8);f=screen(f,radial((200,120),1000,1.3)*hx('#ffb35c')*.14);m=new();k=ramp(t,9.45,10.05,out)
    if u<.25:ring(m,e,186*z*(1.25-.25*k),k,1.8,-t*40,.8);ring(m,e,214*z*(1.3-.3*k),k,1.5,t*30,.6,48);f=glow(f,m*(1-u*4),hx('#d8ffe0'),9,.8)
    return cap(f*(1-u**3),t,9.55,10.35,'look at me',(90,1000),DK,150)
INK=one(lambda:np.random.default_rng(12).uniform(0,1,(26,5)))
def s7(t):
    p,r=cry();q=ramp(t,10.45,11.2,out);z=1.36-.12*q+.05*ramp(t,11,12.2,lin);f=flat(hx('#fbfaf9'))-(noise(21,520,t*.4)[...,None]**2)*.16;m=new()
    for x,y,s,a,b in INK():
        k=ramp(t,10.55+a*.8,10.75+a*.8,out)
        if k>0:cv2.circle(m,(int((60+x*1000)*U*16),int((40+y*1000)*U*16)),int((2+26*s**5)*k*U*16),float(.12+.5*b*b),-1,cv2.LINE_AA,4)
    f=ink(f,m,hx('#20262b'));o=lay(p,(1000,470),(1150-50*(1-q)+2*math.sin(t*29),500),z,-1.5*(1-q),r(t));l=(o[...,:3]@np.array([.11,.59,.30],F32))[...,None];v=1-ramp(t,10.9,11.5);f=over(f,np.dstack([o[...,:3]*(1-v)+l*v,o[...,3]]));return cap(f,t,10.95,11.95,'please remember',(60,250),hx('#20262b'),140)
def s8(t):
    x=kf(t,(12.06,0.),(12.5,.34,soft),(13.6,1.,lin));f=cam(clip('cry',x),1.03+.07*ramp(t,12.,13.6,lin),(960,470),.8*math.sin(t*1.4));g=np.exp(-np.abs(_gx()-1090-(_gy()-420)*.02)/70)[...,None];f=screen(f,g*hx('#cfe8ff')*(.12+.30*pulse(t,12.81,.5)));m=new();ring(m,(1090,420),150+900*ramp(t,12.81,13.6,out),1,4*(1-ramp(t,12.81,13.6))+.8,0,1-ramp(t,12.81,13.6));f=glow(f,m,WHT,12,1.) if t>12.81 else f;f=f+dust(160,8,tuple(hx('#dfeeff')),(1.4,5.),(-20,-70)).draw(t,.35);return cap(f,t,12.5,13.45,'I do',(1560,1000),WHT,170,g=.7)
def s9(t):
    a=kf(t,(13.46,1.),(13.86,0.,glide));dr=(t-13.8)*26;inv=1. if 14.32<t<14.70 else 0.;X=_gx()+.42*(_gy()-540);e=np.clip((X-960)*U*.92+.5,0,1)[...,None];z=1.+.05*ramp(t,13.8,15.1,lin);q=ramp(t,13.8,14.7,out)
    def half(g,cx,cy,c1,c2,bg,D,L,rot,at,sz,P):
        p,r=g();o=duo_(lay(p,P[0],(cx,cy),P[1]*z,0,r(t)),*((c1,c2) if not inv else (c2,c1)),1.,.8);n=new();Q=place(D,rot,sz,at);sign(n,Q,L,q,2.2,8,.85);return over(ink(bg if not inv else flat(c2),n,WHT if not inv else c1),o)
    L=half(subaru,500-dr,500+1200*a,hx('#0f2a24'),hx('#e2f7ea'),grad(hx('#4c9c7c'),hx('#17453a'),110),PLE,PP,14,(330,250-1200*a),430,((455,420),1.36));R=half(sha,1400+dr,560-1200*a,hx('#35120a'),hx('#ffe6bf'),grad(hx('#f0a04c'),hx('#a03c18'),110),SC,SP,-150,(1610,330+1200*a),520,((960,455),1.2));f=L*(1-e)+R*e;l=new();poly(l,[(960+560*.42,-20),(960-560*.42,1100)],ramp(t,13.5,13.9,out),7);f=ink(f,l,WHT);w=new();k=ramp(t,14.,14.5,soft);word(w,'Subaru',(60,960),'thin',118,k,1,6);word(w,'M45   the Pleiades',(66,1020),'serif',34,k,.9,5);word(w,'Shaula',(1860,960),'thin',118,k,1,6,'r');word(w,'Lambda Sco   the sting',(1854,1020),'serif',34,k,.9,5,'r');f=f*(1-np.clip(gb(w,18)[...,None]*2.6,0,1)*.62*(1-inv));return ink(f,w,DK if inv else WHT)
def s10(t):
    p,r=reach();h=pulse(t,15.43,.3)+pulse(t,15.71,.34)+.6*pulse(t,15.07,.3);j=6*h;z=1.42+.10*ramp(t,15.,16.7,lin)+.05*h;f=lay(p,(1290,430),(960+j*math.sin(t*83),540+j*math.sin(t*97)),z,.8*math.sin(t*1.3),r(t))[...,:3];f=screen(f,rays(t*1.2,(1330,420))*hx('#ffdf9a')*(.10+.4*h));V=np.zeros((H,W,1),F32);m=new()
    for t0,y in((15.43,620),(15.71,470)):
        u=pulse(t,t0,.32);k=ramp(t,t0,t0+.7,out)
        if u>.02:V+=(np.exp(-np.abs(_gy()-y)/(6+60*u))*u*1.1)[...,None]
        if 0<k<1:ring(m,(1250,560),120+900*k,1,7*(1-k)+1,0,1-k)
    f=glow(f,m,GOLD,12,1.1) if m.max()>0 else f;f=screen(f+V*hx('#fff0cc'),dust(420,17,tuple(hx('#ffd98a')),(1.2,6.),(-620,-120)).draw(t,.55));return cap(f,t,15.5,16.5,'take my hand',(1850,170),WHT,150,anchor='r',g=.6)
def s11(t):
    p,r=close('c07');q=ramp(t,16.4,18.3,soft);f=lay(p,(690+20*q,420),(960,540),1.58-.10*q,-1.5+1.5*q,r(t))[...,:3];f=np.clip(f*np.array([.82,.95,1.08],F32),0,1);f=screen(f,radial((980,420),420,1.3)*hx('#ffd9a0')*(.20+.06*math.sin(t*2)));f=screen(f,radial((1750,40),1200,1.35)*hx('#ff9c48')*.36);f=screen(f,dust(240,14,tuple(hx('#ffd9a0')),(1.6,6.),(-46,-30)).draw(t,.7));return cap(f,t,16.85,17.98,'stay a while',(1840,1000),WHT,150,anchor='r',g=.7)
def s12(t):
    p,r=close('c09');v=ramp(t,18.4,19.45,io);h=pulse(t,18.82,.3)+pulse(t,19.19,.3);j=7*v;f=lay(p,(690,420),(960+j*math.sin(t*71),540+j*math.sin(t*89)),1.50+.16*v,1.5*v,r(t))[...,:3];l=(f@np.array([.11,.59,.30],F32))[...,None];l=l*l*(3-2*l);f=f*(1-v)+(l*hx('#ff4a52')+(1-l)*hx('#1c0208'))*v;Q=place(SC,-118,1500,(960,560));m=new();sign(m,Q,SP,ramp(t,18.45,19.45,io),2.6,10);f=glow(f,m,RED,16,1.15,.7);f=f*(1-.4*v*np.clip(R_/1000,0,1)[...,None])
    if h>.12:g=np.random.default_rng(int(t*30));f=f.copy();[f.__setitem__(slice(y,y+n),np.roll(f[y:y+n],int(d*U*h),1)) for y,n,d in zip(g.integers(0,H-40,9),g.integers(6,round(70*U)+8,9),g.integers(-150,150,9))]
    return cap(f,t,18.3,19.3,'not yet',(90,980),WHT,170,g=.7)
NV=one(lambda:(lambda r:(r.uniform(0,6.2832,7000),r.power(1.6,7000),r.uniform(0,1,(7000,2))))(np.random.default_rng(4)))
def s13(t):
    a,r,R=NV();x=ramp(t,19.56,20.32,inn);y=ramp(t,20.32,21.2,bez(.05,.75,.2,1));c=(960,520);h=pulse(t,20.32,.35)+.7*pulse(t,20.69,.3);f=flat(NIGHT)+radial(c,900,1.5)*hx('#4a1018')*.7;b=np.zeros((H,W,3),F32);e=t<20.32;rad=(120+780*r)*(1-x)+6 if e else 1500*y*(.15+.85*r)*(.6+.4*R[:,0]);A=a+5*(1.2-r)*(x if e else 1)+(0 if e else .35*y*(R[:,1]-.5));X,Y=(c[0]+np.cos(A)*rad)*U,(c[1]+np.sin(A)*rad*.92)*U;k=(X>1)&(Y>1)&(X<W-2)&(Y<H-2);C=(RED if e else GOLD)*(1-R[:,1:2])+(OR if e else BLUE)*R[:,1:2];splat(b,X[k],Y[k],(C*(.5+.5*R[:,:1]))[k].astype(F32)*max(U*U,.3)*(1.2-.5*y));f=screen(f,np.minimum(1.3,b*1.4+gb(b,2.4)*8+gb(b,10)*26));m=new()
    for t0 in(20.32,20.42,20.69):
        k=ramp(t,t0,t0+.7,out)
        if 0<k<1:ring(m,c,60+1150*k,1,9*(1-k)+1,0,1-k)
    if e:[ring(m,c,(520-150*i)*(1-x)+14,1,2,t*200*(-1)**i,.8,(0,30,0)[i]) for i in range(3)]
    f=glow(f,m,hx('#ffb890'),14,1.2);f=screen(f,radial(c,40+700*h,1.2)*hx('#fff0d8')*(.5+h))
    if t>20.34:
        A_,B_,ra,rb=pair();s=out(min(1,(t-20.32)/.8))
        for q,pv,x_,rg in((A_,(340,880),470,ra),(B_,(1040,880),1450,rb)):o=tone(lay(q,pv,(x_+(20 if x_<960 else -20)*s,1130),1.36,0,rg(t*1.4)),hx('#0c0408'),1.);rim=np.clip(gb(o[...,3],5)*(1-o[...,3])*2,0,1)[...,None];f=over(screen(f,rim*GOLD*.5),o)
    return zoomblur(f,c,.10*min(1,h))
def streaks(t,c1,c2,seed=6):
    f=grad(hx(c1),hx(c2),60);r=np.random.default_rng(seed);m=new()
    for i in range(70):y,l,s,o=r.uniform(-300,1380),r.uniform(160,760),r.uniform(2600,5200),r.uniform(0,3200);x=2600-(t*s+o)%3400;poly(m,[(x,y-.22*x+210),(x+l,y-.22*(x+l)+210)],1,r.choice([2,3,6]),r.uniform(.2,.8))
    return screen(f,(m+gb(m,6)*.8)[...,None]*WHT*.6)
def s14(t):
    T=[21.06,21.44,21.82,22.19];k=max([0]+[i for i,x in enumerate(T) if t>=x]);u=t-T[k];z=1+.22*math.exp(-u*11)+.14*u;x=120*math.exp(-u*10)*(-1)**k
    if k==0:p,r=subaru();f=over(streaks(t,'#7a4a12','#f0b24c'),lay(p,(455,420),(960+x,520),1.46*z,-4+3*u,r(t*1.6)))
    elif k==1:f=lay(eye(),(588,490),(960+x,540),1.9*z,3-6*u)[...,:3]
    elif k==2:p,r=cry();f=over(streaks(t,'#0c2630','#4d8b9c',9),lay(p,(1000,470),(1020+x,520),1.24*z,3-3*u,r(t*1.6)))
    else:p,r=sha();f=over(streaks(t,'#2a0f1c','#a04a4c',12),lay(p,(960,455),(960+x,520),1.4*z,-3+3*u,r(t*1.6)))
    m=new();[poly(m,[(960+sx*860,540+sy*(440-0)),(960+sx*860,540+sy*340)],1,3) or poly(m,[(960+sx*860,540+sy*440),(960+sx*740,540+sy*440)],1,3) for sx in(-1,1) for sy in(-1,1)];return ink(f,m,WHT,.8)
def s15(t):
    p,r=sha();q=ramp(t,22.4,24.2,lin);f=grad(hx('#ffe9c4'),hx('#f2a878'),60);f=screen(f,radial((420,140),1000,1.3)*hx('#fff0c8')*.6);R=np.random.default_rng(5);m=new()
    for i in range(18):
        x,y,a=R.uniform(60,1860),R.uniform(60,1020),R.uniform(22.6,24.);v=max(0,1-abs(t-a)/.3)
        if v>0:star4(m,(x,y),(30+44*R.uniform())*v,v)
    f=ink(f,gb(m,1.2),WHT);o=lay(p,(960,455),(1130,500),1.50-.12*ramp(t,22.4,23.2,out)-.03*q,-2+3*q,r(t));l=o[...,:3];al=o[...,3:];o=np.dstack([np.minimum(al,(l**.72)*np.array([.95,1.05,1.12],F32)*1.15+al*hx('#3a1a14')*.35),o[...,3]]);f=over(f,o);f=screen(f,dust(300,21,tuple(hx('#fff0d0')),(1.4,5.),(150,-60)).draw(t,.5));return cap(f,t,22.95,23.95,'I will find you',(80,300),hx('#5a2418'),150)
@one
def a16():
    im=s15(24.0);l=cv2.resize(1-im.mean(2).clip(0,1),(480,270),interpolation=cv2.INTER_AREA).clip(.02,1)**1.6;r=np.random.default_rng(2);n=5600;k=r.choice(l.size,n,p=(l/l.sum()).ravel());S0=np.stack([k%480*4+r.uniform(0,4,n),k//480*4+r.uniform(0,4,n)],1);Q1,Q2=place(PLE,14,470,(430,430)),place(SC,-128,900,(1290,560))
    def lines(Q,L,m):G=[(Q[a],Q[b]) for s in L for a,b in zip(s,s[1:])];w=np.array([np.hypot(*(b-a)) for a,b in G]);i=r.choice(len(G),m,p=w/w.sum());u=r.uniform(0,1,m)[:,None];return np.array([G[j][0] for j in i])*(1-u)+np.array([G[j][1] for j in i])*u+r.normal(0,1.6,(m,2))
    T=np.vstack([lines(Q1,PP,n//3),lines(Q2,SP,n-n//3)]);S0=S0[np.argsort(S0[:,0]+r.normal(0,260,n))];return S0,T,np.stack([r.uniform(.35,.75,n),r.uniform(.65,.92,n),np.ones(n)],1).astype(F32),r.uniform(0,1,(n,5)),Q1,Q2
def signs(f,t,Q1,Q2,g,k):
    m=new();sign(m,Q1,PP,g,1.5,7,.85);sign(m,Q2,SP,g,1.5,7,.85);f=glow(f,m,BLUE,10,.9*g) if g>0 else f
    if k>0:n=new();A,B=Q1['A'],Q2['l'];poly(n,[(A[0]*(1-u)+B[0]*u,A[1]*(1-u)+B[1]*u-150*math.sin(u*math.pi)) for u in np.linspace(0,1,50)],k,2.4);f=glow(f,n,GOLD,14,1.2)
    return f
def night(t,z,v=1.):return screen(grad(hx('#070b26'),hx('#241c44'),90),sky(900,3,(1.,9.)).draw((0,0,z),t,v=v))
def s16(t):
    S0,T,C,R,Q1,Q2=a16();n=ramp(t,23.75,24.75,io);f=night(t,(t-24)*.1,n)*n;q=np.clip((t-23.7-R[:,0]*.45)/(.8+.25*R[:,1]),0,1);q=q*q*q*(q*(q*6-15)+10);w=np.sin(q*math.pi);X=(S0[:,0]*(1-q)+T[:,0]*q+w*(150+190*R[:,2])*np.cos(R[:,3]*6.3+q*3.4)+w*100)*U;Y=(S0[:,1]*(1-q)+T[:,1]*q+w*(110+150*R[:,2])*np.sin(R[:,3]*6.3+q*3.4)-w*90)*U;b=np.zeros((H,W,3),F32);k=(X>1)&(Y>1)&(X<W-2)&(Y<H-2);v=(np.clip((t-23.7)*4,0,1)*(1.1-.62*q)*(.5+.5*R[:,4]))[:,None];mix=(q**3)[:,None];splat(b,X[k],Y[k],((C*(1-mix)+BLUE*mix)*v)[k].astype(F32)*max(U*U,.3)*1.3);f=screen(f,np.minimum(1.2,b*1.5+gb(b,2.2)*6+gb(b,9)*20));return signs(f,t,Q1,Q2,ramp(t,24.75,25.15,out),ramp(t,25.05,25.5,bez(.6,0,.2,1)))
def s17(t):
    q=ramp(t,25.46,27.4,out);h=pulse(t,25.52,.6);f=night(t,.12+(t-25.4)*.05);f=signs(f,t,place(PLE,14,330,(420,230-10*q)),place(SC,-128,560,(1440,250-10*q)),1.,1.);f=screen(f,radial((960,470),260+500*h,1.3)*GOLD*(.30+.9*h));A,B,ra,rb=pair();T_=np.array([.92,.80,.74],F32)
    for p,pv,x,r in((B,(1040,880),1255-24*q,rb),(A,(340,880),690+24*q,ra)):o=warm(lay(p,pv,(x,1150),1.12,0,r(t)),T_,.6);rim=np.clip(gb(o[...,3],6)*(1-o[...,3])*2,0,1)[...,None];f=over(screen(f,rim*GOLD*.35),o)
    m=new()
    for j in range(3):
        k=ramp(t,25.52+j*.07,26.6+j*.1,out)
        if 0<k<1:ring(m,(960,470),60+1150*k,1,5*(1-k)+.8,0,1-k)
    f=glow(f,m,GOLD,12,1.2) if m.max()>0 else f;f=screen(f,dust(260,33,tuple(hx('#ffe0a0')),(1.4,5.),(24,-46)).draw(t,.6));f=cap(f,t,25.9,27.9,'found you',(960,1000),WHT,190,anchor='m',g=.75);w=new();word(w,'footage  @gullijayo',(1870,1050),'serif',30,1,.75*ramp(t,25.9,26.3),2,'r');return ink(f,w,WHT)*(1-ramp(t,26.95,27.55))
SHOT=[s1,s2,s3,s4,s5,s6,s7,s8,s9,s10,s11,s12,s13,s14,s15,s16,s17]
TRANS={1:flash(1.56,.10,.34,hx('#fff0dc')),2:dim(3.81,.26,.0),3:flash(5.32,.05,.26),5:flash(9.08,.05,.12,hx('#d8f0c0'),.5),6:inkblot(10.57,.02,.40,(960,540),(1180,430),5),7:inkblot(12.06,.30,.42,(1190,480),(1000,430),11),8:flash(13.56,.05,.22),9:disc(15.07,.06,.34,(1200,480),GOLD),10:flash(16.58,.14,.55,hx('#fff0e0'),.92),11:melt(18.05,.16,.18,.35),12:flash(19.56,.05,.18,RED,.85),13:flash(21.06,.05,.14,hx('#ffe6c0'),.85),14:flash(22.56,.10,.50,hx('#fffaf0'),1.),16:flash(25.52,.0,.42,hx('#fff2e2'),1.15)}
FAST=[(1.28,1.60,5),(1.6,2.3,3),(6.72,7.0,5),(7.42,7.62,20),(7.62,7.8,6),(8.14,8.32,14),(8.32,8.46,5),(8.6,8.78,14),(8.78,8.95,6),(8.95,9.2,20),(9.2,9.62,4),(10.2,10.6,8),(13.56,13.75,14),(13.75,13.86,5),(20.2,20.8,3),(21.06,21.2,6),(21.44,21.56,6),(21.82,21.94,6),(22.19,22.31,6)]
def raw(t):
    k=max(i for i in range(17) if CUT[i]<=t+1e-9)
    if 23.62<=t<24.55:a,b=s15(t),s16(t);q=ramp(t,23.62,24.52,soft);n=noise(77,150,t*.8,4)[...,None];x=(_gx()/1920*.62)[...,None]+n*.75;e=q*1.75-.12;m=np.clip((e-x)/.10,0,1);g=np.clip(1-np.abs(e-x)/.055,0,1)*(1-ramp(t,24.3,24.5));return a*(1-m)+b*m+g*OR*.9
    if 7.42<=t<7.8:return s5(t,s4(t))
    for i in(k,k+1):
        T=TRANS.get(i)
        if T and T[0]<=t<T[1]:
            if T[3]=='cut':g=SHOT[k](t);return T[2](t,g,g)
            return T[2](t,SHOT[i-1](t),SHOT[i](t))
    return SHOT[k](t)
def frame(i):
    t=i/FPS;n=max([1]+[k for a,b,k in FAST if a<=t<b]);n=min(n,2) if U<.6 else n;f=raw(t) if n==1 else sum(raw(min(END-1e-3,max(0,t+((j+.5)/n-.5)*.5/FPS))) for j in range(n))/n;h=sum(pulse(t,c,.22)*v for c,v in((6.78,.6),(10.08,.9),(15.43,1.4),(15.71,1.4),(18.82,.8),(19.19,.8),(20.32,1.8),(20.70,1.2),(21.44,.8),(21.82,.8),(22.19,.8),(25.52,1.6)));br=5.8<t<7.6 or 9.1<t<12 or 22.5<t<23.9;return finish(f,i,.12 if br else .22,.93 if br else .90,.6+4*h,.4 if br else .85,.018)
if __name__=='__main__':
    o=sys.argv[1];a,b,s=[int(x) for x in sys.argv[2:5]];os.makedirs(o,exist_ok=True)
    for i in range(a,min(b,N-1)+1,s):
        p=f'{o}/{i:05d}.png'
        if not os.path.exists(p):cv2.imwrite(p,(frame(i)*255+.5).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])
