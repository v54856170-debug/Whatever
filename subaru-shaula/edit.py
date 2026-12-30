"""Subaru x Shaula, a re-edit of the user's own clip pack (footage: @gullijayo).   python edit.py OUTDIR first last step
60 pictures a second; one camera runs through the whole edit (MOVE). Stills are moved in parts (joints, hair, cloth), clips run in the shots; star signs: M45 = Subaru, Lambda Scorpii = Shaula."""
import sys,os,glob;_d=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[_d,os.path.join(_d,'..','starsign')]
from kit import *;from kit import _gx,_gy;import functools,copy;from look import *;import look
FPS=float(os.environ.get('FPS','60'));END=27.6;N=round(END*FPS);
CUT=[0,1.56,3.81,5.32,7.55,9.08,10.57,12.06,13.56,15.07,16.58,18.05,19.56,21.06,22.56,24.07,25.52,END]
OR,PL,GOLD,RED,NIGHT,BLUE,DK,BR=map(hx,('#f0953c','#2b2140','#ffd27a','#ff2f3e','#05071a','#a9c8ff','#1a1426','#1c0f0a'))
SC=dict(b=(241.36,-19.81),d=(240.08,-22.62),p=(239.71,-26.11),s=(245.30,-25.59),a=(247.35,-26.43),t=(248.97,-28.22),e=(252.54,-34.29),m=(252.97,-38.05),z=(253.65,-42.36),n=(258.04,-43.24),h=(264.33,-43.0),i=(266.90,-40.13),k=(265.62,-39.03),l=(263.40,-37.10),u=(262.69,-37.30));SP=['bdp','dsatemznhikl','lu']
PLE=dict(A=(56.87,24.105),T=(57.29,24.053),O=(57.297,24.137),M=(56.457,24.368),E=(56.582,23.948),G=(56.302,24.467),C=(56.219,24.113),L=(56.20,24.289),S=(56.476,24.555));PP=['TAMGLCEA','MS','TO']
glide=bez(.36,0,.12,1);sweep=bez(.60,0,.18,1)                                 # every move starts slowly and lands softly
def pulse(t,t0,d=.25):
    """a hit: swells for .06 s, then rings out"""
    u=t-t0;return math.exp(-u/d*3) if u>=0 else (lambda x:x*x*(3-2*x))(1+u/.06) if u>-.06 else 0.
def wob(t,*T):
    """the camera after a hit: a spring, not a shake"""
    return sum(math.exp(-(t-a)*6.5)*math.sin((t-a)*24) for a in T if t>a)
def place(D,rot,size,at):
    c0=np.mean(list(D.values()),0);r=math.radians(rot);P={k:np.array([-(x-c0[0])*math.cos(math.radians(c0[1])),-(y-c0[1])]) for k,(x,y) in D.items()};Q={k:np.array([v[0]*math.cos(r)-v[1]*math.sin(r),v[0]*math.sin(r)+v[1]*math.cos(r)]) for k,v in P.items()};A=np.array(list(Q.values()));s=size/np.ptp(A[:,0]);c=(A.max(0)+A.min(0))/2;return {k:(v-c)*s+np.array(at) for k,v in Q.items()}
sky=one(lambda n,s,d:Stars(n,s,d));dust=one(lambda *a:Dust(*a))
def clip(n,x):
    """picture number x of a clip (in-between pictures: as/tw, made with RIFE)"""
    F,T=files(n);x=min(T[-1],max(T[0],x));i=min(len(T)-2,max(0,int(np.searchsorted(T,x,'right'))-1));q=(x-T[i])/(T[i+1]-T[i]);a=jpg(F[i]);return a if q<.02 else a*(1-q)+jpg(F[i+1])*q
files=one(lambda n:(lambda F:(F,[int(f[-10:-4])/1000 for f in F]))(sorted(glob.glob(AS+'tw/'+n+'_*.jpg'))))
@functools.lru_cache(6)
def jpg(f):a=cv2.imread(f);return cv2.resize(a,(round(a.shape[1]*U*1080/a.shape[0]),H),interpolation=cv2.INTER_AREA if U<1 else cv2.INTER_LINEAR).astype(F32)/255
@one
def sha():
    p=Pic('f01',2048);return p,Rig(p).turn([(560,-60),(1500,-60),(1440,620),(1180,760),(900,760),(620,640)],(1130,800),lambda t:1.5*math.sin(t*1.5-.6),80).wave([(1360,460),(1580,540),(1780,800),(2080,1040),(2080,1200),(1840,1200),(1580,900),(1400,720)],(1380,520),38,1.9,2.6,30).wave([(560,240),(770,240),(770,760),(560,760)],(760,200),24,1.6,2.2,26,0.)
@one
def cry():
    p=Pic('f12',2048);m=np.ones(p.al.shape,F32);k=p.k;m[int(900*k):,int(1870*k):]=0;q=p.m[0];p.set((q[...,:3]/np.maximum(p.al[...,None],.02)).clip(0,255)*1.,p.al*m)
    return p,Rig3(p).near('f12',lambda t:(26*math.sin(t*1.2-.6),8*math.sin(t*1.7))).turn([(760,-60),(1660,-60),(1660,460),(1380,640),(1050,640),(780,560)],(1180,680),lambda t:1.2*math.sin(t*1.8)+.25*math.sin(t*27),70).turn([(440,460),(900,460),(900,1010),(1000,1180),(700,1180),(440,960)],(1000,1120),lambda t:4*math.sin(t*1.9+1)+.3*math.sin(t*31),40).wave([(1560,440),(1900,560),(1990,1000),(1800,1000),(1600,700)],(1580,430),40,1.7,2.4,26,0.)
@one
def reach():
    p=Pic('f02',2048,keep=True);k=lambda t:pulse(t,15.43,.5)+pulse(t,15.71,.5);return p,Rig3(p).near('f02',lambda t:(44*math.sin((t-15.8)*1.5),-14*ramp(t,14.9,16.8))).turn([(1090,300),(1340,260),(1680,320),(1760,700),(2060,1060),(2060,1200),(1500,1200),(1180,880),(1060,560)],(1960,1240),lambda t:(2.4*math.sin(t*1.9)+1.5*k(t),1+.10*ramp(t,15.,16.4,soft)+.05*k(t)),70).turn([(560,-60),(1060,-60),(1060,330),(860,420),(560,380)],(880,480),lambda t:1.8*math.sin(t*2.2+2),60)
@one
def pair():
    p=Pic('c04',1440);p.set((p.m[0][...,:3]/np.maximum(p.al[...,None],.02)).clip(0,255),np.clip((p.al-.45)/.4,0,1));p.al=np.clip((p.al-.45)/.4,0,1);a=p.cut([(-20,-20),(690,-20),(690,900),(-20,900)],2);b=p.cut([(690,-20),(1460,-20),(1460,900),(690,900)],2)
    return a,b,Rig(a).turn([(60,120),(560,120),(560,480),(60,480)],(330,560),lambda t:1.6*math.sin(t*1.8),50).wave([(60,300),(200,300),(200,680),(60,680)],(190,260),26,1.6,2.2,24,0.).wave([(180,640),(580,640),(580,900),(180,900)],(380,520),10,1.8,2.2,40,0.),Rig(b).turn([(780,60),(1180,60),(1180,400),(780,440)],(1010,520),lambda t:1.8*math.sin(t*1.7+2),50).wave([(1080,320),(1220,320),(1220,470),(1080,470)],(1080,420),16,1.3,2.,18)
def feather(p,big,at,m=26,like=None):
    """soft edges: a sharp piece that lies on the bigger picture"""
    h,w=p.al.shape;k=big.k;R=big.m[0][round(at[1]*k):round((at[1]+p.h)*k),round(at[0]*k):round((at[0]+p.w)*k),:3];s_=(96,54);d=cv2.GaussianBlur(cv2.resize(R,s_,interpolation=cv2.INTER_AREA).astype(F32)-cv2.resize((like or p).m[0][...,:3],s_,interpolation=cv2.INTER_AREA),(0,0),5);d=cv2.resize(d,(w,h),interpolation=cv2.INTER_CUBIC);g=lambda n:np.clip(np.minimum(np.arange(n),n-1-np.arange(n))/(m*p.k),0,1).astype(F32);a=g(h)[:,None]*g(w)[None];p.al=a*a*(3-2*a);p.set((p.m[0][...,:3]+d).clip(0,255),p.al);return p
def over4(b,o,v=1.):o=o*v;return b*(1-o[...,3:])+o
@one
def weyes():
    L=lids('weye');o=copy.copy(L[0]);return [feather(p,faces()[2][0],(985,372),like=o) for p in L]
def weye(t=0.):return weyes()[int(round(shut(t,(9.74,),.09,.04,.24)*5))],wrig()
@one
def wrig():p=weyes()[0];return Rig(p).turn([(196,84),(248,84),(248,170),(196,170)],(219,128),lambda t:(0,1+.10*math.sin(t*3.1)-.22*pulse(t,10.08,.5)),12).move([(150,90),(196,90),(196,134),(150,134)],lambda t:(1.1*math.sin(t*5),.8*math.sin(t*6.3+1)),8).move([(258,92),(296,92),(296,122),(258,122)],lambda t:(-1.*math.sin(t*5+1),.8*math.sin(t*6.3)),8)
reye=one(lambda:feather(Pic('reye',490,keep=True),hurt()[2],(800,300)))
def warm(o,c,k=.25):return np.dstack([o[...,:3]*(1-k+k*c),o[...,3]])
def s1(t):
    Q=place(SC,-128,1150,(930,540));z=kf(t,(0,.92),(1.05,1.12,soft),(1.60,30,bez(.8,0,.7,.35)));c=kf(t,(0,(930.,540.)),(.25,(930.,540.)),(1.30,tuple(Q['l']),io));P={k:np.clip((v-np.array(c))*z+(960,540),-9000,9000) for k,v in Q.items()};f=flat(NIGHT)+radial((960,560),900,1.6)*hx('#101a3c')*.8;f=screen(f,sky(900,3,(1.,9.)).draw((c[0]*.0006,c[1]*.0006,(z-.9)*.5+t*.12),t,v=ramp(t,-.1,.5)));m=new();sign(m,P,SP,ramp(t,.05,1.08,bez(.5,0,.2,1)),1.8,7);k=ramp(t,.95,1.25,out)
    if k>0:
        p=P['l'];s=min(z,4);ring(m,p,(36+14*k)*s,k,1.5,-60);ring(m,p,(60+28*k)*s,k,1.2,120,.6,24)
        if z<4:poly(m,[(p[0]+66*s,p[1]-60*s),(p[0]+120*s,p[1]-106*s),(p[0]+120*s+300,p[1]-106*s)],k,1.4,.9);word(m,'Shaula',(p[0]+124*s,p[1]-106*s-16),'thin',58,k,.95,4)
    n=new();[ring(n,(960-(c[0]-930)*.4,-1500-(c[1]-540)*.4),1560+230*i,1,1.2,t*3,.9,(0,120)[i%2]) for i in range(6)];v=ramp(t,.0,.6)*(1-ramp(t,1.2,1.45));f=ink(f,n,BLUE,.16*v);n=new();corners(n,t,.05);k=ramp(t,.55,1.05,out);word(n,'RA 17h 33m 37s',(110,960),'serif',34,k,.9,5);word(n,'DEC  37d 06m S',(110,1004),'serif',34,k,.9,5);word(n,'SCORPIUS',(1810,1004),'serif',34,k,.9,12,'r');f=ink(f,n,hx('#dfe8ff'),.75*v);f=glow(f,m,BLUE,12,.95*ramp(t,.02,.2));return screen(f,radial(tuple(P['l']),28*z**1.25,1.2)*hx('#d6e4ff')*ramp(t,.8,1.2)*1.1)
LB=one(lambda:[(r.uniform(-140,1920),r.uniform(-60,1080),r.choice([60,90,130,190,250]),r.uniform(0,6.3),r.uniform(.6,1.)) for r in [np.random.default_rng(8)] for _ in range(120)])
def s3(t):
    p=max(pulse(t,c,.25) for c in(3.81,4.18,4.55,4.80));l=ramp(t,3.72,4.,out);f=boxes(LB(),t)*hx('#c4cbd8')*.95*l*np.clip((np.abs(_gx()-960)-290)/240,0,1)[...,None]*(1+p*.6)+rays(t,(960,480))*hx('#c8d6ee')*.55*l*np.clip((np.abs(_gx()-960)-250)/200,0,1)[...,None]*(1+p);a=clip('sil',kf(t,(3.70,0.),(4.08,3.,lin),(4.26,4.2,io),(4.46,14.6,lin),(4.66,17.4,io),(4.76,24.4,lin),(4.96,26.,io)));w=a.shape[1];x0=(W-w)//2;e=np.clip(np.minimum(np.arange(w),w-1-np.arange(w))/(150*U),0,1).astype(F32);e=(e*e*(3-2*e))[None,:,None];b=np.zeros_like(f);b[:,x0:x0+w]=a*e;f=screen(f*(1-.0),b*(1+.5*p));f=cam(f,1.02+.05*p+.16*ramp(t,3.7,5.4,lin),(960,520),1.5*math.sin(t*2.6));m=new()
    for j in range(3):ring(m,(960,520),470+120*j+260*(1-p),1,1.3,j*70+t*20,.4,(0,36,0)[j])
    f=glow(f,m*np.clip((R_-430)/120,0,1),WHT,8,.6);f=cap(f,t,3.95,4.9,'in every life',(80,930),WHT,140,g=.6);return f+ramp(t,5.02,5.34,inn)*1.6
def pan_bg(k,t,c1,c2,cx):
    n=new();[star4(n,(cx+dx,dy),r,1.,t*.6+i) for i,(dx,dy,r) in enumerate(((-330,240,90),(330,180,60),(300,820,110)))];return ink(flat(hx(c1))+pat(k,t,hx(c2)-hx(c1))*.7,gb(n,1.5),WHT,.7)
def s6(t):
    u,px,z,ro=eyecam(t);C,rc=faces()[2];o=lay(C,px,(960,540),z,ro,rc(t));w,rw=weye(t);f=over4(o,lay(w,(px[0]-985,px[1]-372),(960,540),z,ro,rw(t)))[...,:3];c,s_=math.cos(math.radians(ro))*z,math.sin(math.radians(ro))*z;P=lambda x,y:(960+c*(x-px[0])-s_*(y-px[1]),540+s_*(x-px[0])+c*(y-px[1]));e=P(1209,499);k=ramp(t,9.36,10.0,glide);v=1-ramp(t,10.12,10.36);m=new();g=radial(e,62*z,4.);h=pulse(t,10.08,.45)
    L=f.mean(2,keepdims=True);b=pair()[1];o=lay(b,(1010,430),(e[0]+3*z*math.sin(t*1.3),e[1]+4*z),.150*z,ro*.6,pair()[3](t));q=np.clip(o[...,3:],0,1)*radial(e,60*z,7.)*np.clip((.92-L)*6,0,1)*ramp(t,9.36,9.9)*max(0,1-3*shut(t,(9.74,),.09,.04,.24))*(1-ramp(t,10.32,10.46));q=gb(q[...,0],1.6)[...,None];f=f*(1-q*.80)+hx('#06200e')*q*.80;f=screen(f,np.clip(gb(q[...,0],5)[...,None]-q,0,1)*hx('#e8ffb0')*.8)
    f=f*(1+g*(.10+.35*h));f=screen(f,sky(420,9,(1.,5.)).draw((0,0,t*1.1),t)*g*1.5*v);f=screen(f,radial((200,120),1000,1.3)*hx('#ffb35c')*.16)
    if v>0:
        ring(m,e,74*z*(1.3-.3*k),k,2.,-t*40,.9);ring(m,e,86*z*(1.36-.36*k),k,1.5,t*30,.7,48);ring(m,e,98*z*(1.5-.5*k),k,1.2,-t*18,.5)
        for x,y,a in((1161,484,0.),(1260,480,1.4)):q=P(x,y);star4(m,q,(44+16*math.sin(t*4+a))*k,.9)
        f=glow(f,m*v,hx('#f2ffe0'),9,.8)
    q=ramp(t,10.30,10.58,inn);f=f*(1-q)+hx('#fbfaf5')*q;return cap(f,t,9.55,10.35,'look at me',(90,1000),DK,150)
INK=one(lambda:np.random.default_rng(12).uniform(0,1,(26,5)))
def s7(t):
    p,r=cry();q=ramp(t,10.5,11.6,out);z=1.34-.12*q+.15*ramp(t,10.6,12.5,lin);f=flat(hx('#fbfaf9'))-(noise(21,520,t*.4)[...,None]**2)*.16;m=new()
    for x,y,s,a,b in INK():
        k=ramp(t,10.55+a*.8,10.75+a*.8,out)
        if k>0:cv2.circle(m,(int((60+x*1000)*U*16),int((40+y*1000)*U*16)),int((2+26*s**5)*k*U*16),float(.12+.5*b*b),-1,cv2.LINE_AA,4)
    f=ink(f,m,hx('#20262b'));o=lay(p,(1000,470),(1150-50*(1-q),500),z,-1.5*(1-q),r(t));l=(o[...,:3]@np.array([.11,.59,.30],F32))[...,None];v=1-ramp(t,10.9,11.5);f=over(f,np.dstack([o[...,:3]*(1-v)+l*v,o[...,3]]));return cap(f,t,10.95,11.95,'please remember',(60,250),hx('#20262b'),140)
def s10(t):
    p,r=reach();h=pulse(t,15.43,.3)+pulse(t,15.71,.34)+.6*pulse(t,15.07,.3);j=6*h;z=1.40+.20*ramp(t,14.8,17.,lin)+.05*h;f=lay(p,(1290,430),(960+16*wob(t,15.43,15.71),540+22*wob(t,15.40,15.68)),z,.8*math.sin(t*1.3)+.5*wob(t,15.43,15.71),r(t))[...,:3];f=focus(f,lay(deep('f02',2048),(1290,430),(960,540),z,0,r(t))[...,2],.78,.9,8);f=screen(f,rays(t*1.2,(1330,420))*hx('#ffdf9a')*(.10+.4*h));V=np.zeros((H,W,1),F32);m=new()
    for t0,y in((15.43,620),(15.71,470)):
        u=pulse(t,t0,.32);k=ramp(t,t0,t0+.7,out)
        if u>.02:V+=(np.exp(-np.abs(_gy()-y)/(6+60*u))*u*1.1)[...,None]
        if 0<k<1:ring(m,(1250,560),120+900*k,1,7*(1-k)+1,0,1-k)
    f=glow(f,m,GOLD,12,1.1) if m.max()>0 else f;f=screen(f+V*hx('#fff0cc'),dust(420,17,tuple(hx('#ffd98a')),(1.2,6.),(-620,-120)).draw(t,.55));return cap(f,t,15.5,16.5,'take my hand',(1850,170),WHT,150,anchor='r',g=.6)
NV=one(lambda:(lambda r:(r.uniform(0,6.2832,7000),r.power(1.6,7000),r.uniform(0,1,(7000,2))))(np.random.default_rng(4)))
def s13(t):
    a,r,R=NV();x=ramp(t,19.50,20.32,bez(.45,.12,.9,.55));y=ramp(t,20.32,21.2,bez(.05,.75,.2,1));c=(960,520);h=pulse(t,20.32,.35)+.7*pulse(t,20.69,.3);f=flat(NIGHT)+radial(c,900,1.5)*hx('#4a1018')*.7;b=np.zeros((H,W,3),F32);e=t<20.32;rad=(120+780*r)*(1-x)+6 if e else 1500*y*(.15+.85*r)*(.6+.4*R[:,0]);A=a+5*(1.2-r)*(x if e else 1)+(0 if e else .35*y*(R[:,1]-.5));X,Y=(c[0]+np.cos(A)*rad)*U,(c[1]+np.sin(A)*rad*.92)*U;k=(X>1)&(Y>1)&(X<W-2)&(Y<H-2);C=(RED if e else GOLD)*(1-R[:,1:2])+(OR if e else BLUE)*R[:,1:2];splat(b,X[k],Y[k],(C*(.5+.5*R[:,:1]))[k].astype(F32)*max(U*U,.3)*(1.2-.5*y));f=screen(f,np.minimum(1.3,b*1.4+gb(b,2.4)*8+gb(b,10)*26));m=new()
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
@one
def tower():
    g=Pic('keyb',2000);b=plate('keyb',2000);r=Rig(g).wave([(-40,685),(190,745),(420,655),(600,595),(680,685),(560,785),(400,835),(160,915),(-40,915)],(640,685),34,1.9,3.2,20,math.pi/2).wave([(-40,1035),(240,975),(470,865),(560,975),(470,1185),(250,1425),(60,1425),(-40,1305)],(570,945),30,1.7,3.,26,1.2).turn([(520,625),(840,625),(850,915),(560,915)],(690,905),lambda t:1.6*math.sin(t*1.5-.6),40);return b,g,r
def s2(t):
    b,g,r=tower();q=kf(t,(1.5,0.),(2.75,1.,bez(.45,0,.12,1)));d=ramp(t,2.4,3.9,lin);z=1.62-.30*q+.05*d;c=(1230-340*q,480+285*q-10*d);ph=1.5*ramp(t,2.20,3.42,bez(.45,.05,.45,1));n=.5-.5*math.cos(2*math.pi*ph);du=abs(math.sin(2*math.pi*ph));tint=(1-n)*WHT+n*hx('#22306e')*.80;tint=tint*(1-.45*du)+.45*du*hx('#ff9a58');f=lay(b,c,(960,540),z)[...,:3]*tint;s=(960+(1500-c[0])*z,540+(420-c[1])*z);f=screen(f,radial(s,560,1.1)*hx('#fff3d6')*(.22+.35*(1-q))*(1-n));f=screen(f,radial((960+1250*math.cos(math.pi*(2*ph+.25)),760-760*math.sin(math.pi*(2*ph+.25))),330,1.2)*hx('#ffd9a0')*min(1,ph*8)*(1-n*.9)*.9);f=screen(f,np.exp(-((_gy()-1080)/420)**2)[...,None]*hx('#ff7a3c')*du*.55)
    if n>.02:f=screen(f,sky(1500,31,(1.,9.)).draw((0,0,.4),t,v=1.5*n**1.5,roll=ph*1.1)*np.clip(1.25-_gy()/1300,0,1)[...,None])
    fg=fig(g,'keyb',(c[0]+(1-q)*60,c[1]-(1-q)*120),(960-6*math.sin(t*.9),540),z*1.03,0,r(t),-60-70*math.sin(2*math.pi*ph),rim=hx('#ffe2b0')*(1-n)+hx('#9fc0ff')*n,k=.25+.2*n,w=9);fg=np.dstack([fg[...,:3]*(tint*.75+.25),fg[...,3]]);f=over(f,fg);f=f+dust(260,5,tuple(hx('#ffe6b0')),(1.,3.),(260,-26)).draw(t,.5);k=ramp(t,2.35,3.35,out);m=new()
    if k>0:
        x=1090;word(m,f'{int(round(400*ramp(t,2.35,3.1,bez(.3,0,.25,1)))):03d}',(x,470),'thin',250,1,ramp(t,2.35,2.6));word(m,'years',(x+480,470),'pen',160,ramp(t,2.85,3.3,soft));poly(m,[(x,520),(x+700,520)],k,2)
        for i in range(41):
            if i/40<=k:poly(m,[(x+17.5*i,520),(x+17.5*i,520+(26 if i%10==0 else 12))],1,1.4,.85)
        word(m,'at the edge of the world',(x+2,588),'serif',36,ramp(t,2.75,3.35,soft),.95,7);f=f*(1-np.clip(gb(m,26)[...,None]*3,0,1)*.45)
    return ink(f,m,WHT,1.)
@one
def leaves(k):return Leaves(*((30,3,('#ffb24c','#e8743a'),(420,150),(6,30)),(46,8,('#ffd9e6','#fff4f0'),(300,170),(6,34)))[k-1])
@one
def duo():
    p=Pic('duo',1920);hand=[(962,600),(985,520),(1003,476),(1030,484),(1052,540),(1052,620),(1012,712),(972,800),(1240,1090),(850,1090),(778,930),(790,850),(815,770),(850,735),(900,708),(945,650)];L=[(-60,-60),(1050,-60),(1064,200),(1078,330),(1082,430),(1074,560),(1062,640),(1012,712),(972,800),(1030,880),(1030,1140),(-60,1140)]
    sh=p.cut(L,1.2);q=p.m[0].copy();M=(mask(p,[hand],1,1.)*255).astype(np.uint8);hm=mask(p,[hand],1.2,1.);LM=mask(p,[L],1.2,1.);c=cv2.inpaint(cv2.resize(q[...,:3],None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),cv2.dilate(cv2.resize(M,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),np.ones((5,5),np.uint8)),5,cv2.INPAINT_TELEA);c=cv2.resize(c,(q.shape[1],q.shape[0]),interpolation=cv2.INTER_CUBIC);h=cv2.GaussianBlur(hm,(0,0),3)[...,None];sh.set(np.where(LM[...,None]>.01,(q[...,:3]*(1-h)+c*h)/np.maximum(p.al[...,None],.02),0).clip(0,255),p.al*LM)
    su=object.__new__(Pic);su.w,su.h,su.k=p.w,p.h,p.k;su.set((q[...,:3]/np.maximum(p.al[...,None],.02)).clip(0,255),p.al*np.maximum(1-LM,hm));push=lambda t:kf(t,(6.76,0.),(6.98,1.,bez(.4,0,.2,1)),(7.30,.55),(7.8,.75))
    rs=Rig(sh).turn([(330,-60),(1100,-60),(1110,560),(1060,800),(700,880),(430,760),(380,400)],(560,900),lambda t:-3.4*push(t)+.5*math.sin(t*2.1),70).wave([(-60,60),(420,40),(430,300),(300,560),(-60,560)],(440,170),30,1.7,2.6,40,math.pi/2).wave([(470,420),(640,300),(640,700),(610,1000),(560,1090),(450,1090)],(560,380),17,1.5,2.4,18,0.).wave([(290,420),(400,300),(400,860),(300,860)],(400,330),16,1.4,2.2,16,0.)
    ru=Rig(su).turn([(1080,-60),(1900,-60),(1900,560),(1720,700),(1400,790),(1150,690),(1070,500)],(1400,820),lambda t:2.6*push(t)+.6*math.sin(t*1.7+1),60).turn([(760,470),(1060,440),(1070,720),(1260,1100),(760,1100)],(1300,1180),lambda t:-1.6*push(t),40).wave([(1640,440),(1960,440),(1960,820),(1640,760)],(1640,720),16,1.6,2.,24);return sh,su,rs,ru
def s4(t):
    c=(960,520);R=kf(t,(6.60,0.),(7.18,1500.,sweep));f=cam(clip('con',kf(t,(5.26,0.),(7.12,35.,lin))),1.04+.12*ramp(t,5.2,7.2,lin),(960,540)) if R<1480 else flat(OR)
    if R>0:
        e=np.clip((R-np.hypot(_gx()-c[0],_gy()-c[1]))*U+.5,0,1)[...,None];g=grad(hx('#ffc873'),hx('#8e3b1a'),62);g=bokeh(g,t,5,34,hx('#ffe6b0'),.42);n=new();word(n,'シャウラ',(960+60*(7.2-t),730),'jp',470,1,.16,10,'m');ring(n,c,452,1,1.4,-t*22,.35,40);g=ink(g,n,WHT);sh,su,rs,ru=duo();h=kf(t,(6.62,1.),(7.18,0.,sweep));z=1.02+.09*ramp(t,6.7,7.9,lin)+.05*h;o=fig(su,'duo',(960,560),(960+420*h,560),z,3*h,ru(t),-70,rim=hx('#fff0c0'),dark=hx('#7a3a3a'),k=.42);s=fig(sh,'duo',(960,560),(960-420*h,560),z,-3*h,rs(t),-70,rim=hx('#fff0c0'),dark=hx('#7a3a3a'),k=.34);al=np.maximum(o[...,3],s[...,3]);d=gb(np.roll(al,(round(16*U),round(10*U)),(0,1)),22)[...,None]*.3;g=g*(1-d)+hx('#5a2a10')*d;g=over(over(g,s),o);g=screen(g,radial((1500,-60),1200,1.3)*hx('#ffb45c')*.34);g=leaves(1).draw(g,t);f=f*(1-e)+g*e;w=new();ring(w,c,R+4,1,9);f=f+gb(w,3)[...,None]*WHT*.9;p=pulse(t,6.94,.34)
        if p>.02:
            n=new()
            for i in range(9):x=math.radians(-195+i*24);r0,r1=70+190*(1-p),110+250*(1-p);poly(n,[(1000+math.cos(x)*r0,360+math.sin(x)*r0),(1000+math.cos(x)*r1,360+math.sin(x)*r1)],1,5,p)
            f=ink(f,n,WHT)
    return cap(f,t,5.62,6.78,'there you are',(1840,1000),DK if t>6. else WHT,150,anchor='r')
@one
def faces():
    A,B,C=Pic('point',1920),Pic('sun',1920),Pic('wink',1920)
    return (A,Rig(A).turn([(470,-60),(1090,-60),(1090,560),(960,640),(700,640),(480,520)],(860,680),lambda t:kf(t,(7.45,9.),(7.80,-2.4,glide),(9.2,1.5)),50).turn([(1180,480),(1600,480),(1600,960),(1420,1200),(1180,1200)],(1330,1150),lambda t:kf(t,(7.45,44.),(7.74,-7.,glide),(7.92,2.,io),(8.05,0.)),24).wave([(400,120),(560,60),(540,560),(420,560)],(540,120),20,1.3,2.,20)),(B,Rig(B).turn([(740,-60),(1760,-60),(1760,640),(1560,860),(960,860),(780,640)],(1240,960),lambda t:kf(t,(8.18,9.),(8.45,-3.,glide),(9.2,1.)) if t<10 else 1.5*math.sin(t*1.8),70).wave([(1440,740),(1800,740),(1800,1080),(1460,1000)],(1430,900),18,1.2,2.,24)),(C,Rig(C).turn([(180,-60),(1640,-60),(1640,1000),(900,1120),(300,1000)],(900,1250),lambda t:kf(t,(8.5,-8.),(9.0,2.,glide),(9.3,0.)),70).wave([(220,0),(560,0),(500,1090),(260,1090)],(420,0),20,1.3,2.,20,0.))
def eyecam(t):
    """the dive: from her face into the eye, then slowly nearer, then through the pupil"""
    u=ramp(t,8.80,9.34,bez(.62,0,.22,1));d=ramp(t,9.1,10.5,lin);e=ramp(t,10.08,10.60,bez(.75,0,.9,.6));z=1.02*math.exp(math.log(5.1)*u+.16*d+2.7*e);return u,(960*(1-u)+(1208-1.*d)*u,600*(1-u)+(497+3*d+1.5*e)*u),z,-9*u+7*d+10*e
def panels(t):
    """left edges of the three panels"""
    w=2300;x0=kf(t,(7.32,w),(7.88,-w*.12,sweep));x1=kf(t,(7.94,w),(8.50,985.,sweep)) if t<8.5 else kf(t,(8.50,985.),(9.06,440.,sweep),(9.32,-900.,inn));x2=min(kf(t,(8.46,w),(9.00,900.,sweep)),kf(t,(8.84,2400.),(9.24,-900.,bez(.5,0,.6,1))));return x0,x1,x2
def s5(t,base=None):
    (A,ra),(B,rb),(C,rc)=faces();w=2300;x0,x1,x2=panels(t);base=None if base is None else cam(base,1.,(960,540),0,((x0-w)*.28 if x0<w else 0,0));f=base if base is not None else flat(PL);X=_gx()+.17*(_gy()-540);E=lambda x:np.clip((X-x)*U*.98+.5,0,1)[...,None];A=B=None
    def pan(f,x,xr,bg,o,ed=9):e=E(x);e=e*(1-E(xr)) if xr<w else e;s=E(x-ed)*(1-E(x));sh=np.clip(1-(x-X)/90,0,1)[...,None]*(X<x)[...,None]*.45;f=f*(1-sh);f=f*(1-e)+over(bg,o)*e;return f*(1-s)+s
    def bg(k,c1,c2,cx,s,l,at):
        def d():n=new();word(n,s,(cx,850),'jp',760,1,.16,0,'m');f=grad(hx(c1),hx(c2),55);f=screen(f,rays(t*.7,(cx+at,-80),k+3)*hx(l)*.34);f=screen(f,radial((cx+at,60),820,1.2)*hx(l)*.42);f=screen(f,sky(260,40+k,(1.,6.)).draw((t*.05,0,0),t)*.8);return ink(f,n,WHT)
        return held('bg%d'%k,cx,d)
    if x0<w-60 and x1>-300:cx=(max(x0,0)+min(x1,1920))/2 if x1<1920 else 960;q=x0+w*.12;f=pan(f,x0,x1,bg(0,'#d9762c','#2c1024',cx-190,'星','#ffd08a',-300),held('A',cx+q*.35,lambda:fig(eyes('point',t,7.80),'point',(880,400),(cx+q*.35,520),1.56+.10*ramp(t,7.4,9.2,lin),0,ra(t),-150,rim=hx('#ffe0a0'),dark=hx('#5a2a4a'),k=.42)))
    if x1<w-60:cx=(x1+min(x2,1920))/2;q=max(0,x1-980);f=pan(f,x1,x2,bg(1,'#2c86ac','#081630',cx-60,'昴','#b8ecff',380),held('B',cx+q*.35,lambda:fig(eyes('sun',t,8.40),'sun',(1240,440),(cx+q*.35,428),1.08+.05*ramp(t,8.,9.2,lin),0,rb(t),-35,rim=hx('#c8f2ff'),dark=hx('#8a4f72'),k=.44)))
    if x2<w-60:u,px,z,ro=eyecam(t);cx=(max(x2,0)+1920)/2;q=max(0,x2-900);at=((cx+q*.35)*(1-u)+960*u,604*(1-u)+540*u);dr=lambda:fig(C,'wink',px,at,z,ro,rc(t),-140,rim=hx('#f0ffd0'),dark=hx('#3c4a5a'),k=.36*(1-u),r=.9*(1-u)) if u<.98 else lay(C,px,at,z,ro,rc(t));o=held('C',at[0],dr) if u<=0 else dr();o=o if u<.25 else over4(o,lay(weye()[0],(px[0]-985,px[1]-372),at,z,ro,weye()[1](t)),min(1,(u-.25)*4));f=pan(f,x2,w*9,bg(2,'#4c9a58','#0a201c',cx-300,'蠍','#d8ffc0',-260),o)
    return f
TR=[[(596,470),(612,540),(606,640),(612,740),(640,850)],[(1352,470),(1342,560),(1350,660),(1345,760),(1310,870)],[(800,500),(860,545),(930,600),(968,640),(970,690)],[(1120,500),(1070,560),(1010,610),(975,645),(970,690)]]
@one
def tears():p=Pic('tears',1920);return p,plate('tears',1920,18,8),Rig3(p).near('tears',lambda t:(30*math.sin((t-12.4)*1.6),10*math.sin(t*1.3))).turn([(560,-20),(1390,-20),(1390,400),(560,400)],(975,900),lambda t:.5*math.sin(t*2.),60).move([(800,820),(1140,820),(1140,960),(800,960)],lambda t:(0,3.5*math.sin(t*11)*math.exp(-abs(math.sin(t*1.5))*1.2)),26).move([(600,360),(800,360),(800,500),(590,500)],lambda t:(2.2*math.sin(t*8),0),14).move([(1100,360),(1330,360),(1340,500),(1100,500)],lambda t:(2.2*math.sin(t*8+.4),0),14).wave([(220,0),(560,0),(500,420),(280,560)],(560,100),14,1.6,2.,30).wave([(1380,0),(1680,0),(1660,480),(1420,420)],(1400,100),14,1.7,2.,30)
def s8(t):
    if t<12.81:
        p,b,r=tears();z=1.10+.13*ramp(t,11.7,13.,lin);f=lay(b,(960+60*math.sin(t*.7),540),(960,540),z*1.12,2*math.sin(t*.6),blur=6)[...,:3];f=screen(f,rays(t*.8,(960,-120))*hx('#8fd8ff')*.35);y=500+8*math.sin(t*1.4);f=over(f*np.array([1.02,.86,.80],F32),fig(eyes('tears',t,12.42),'tears',(968,500),(960,y),z,.6*math.sin(t*1.1),r(t),-90,rim=hx('#cdf2ff'),dark=hx('#4a4490'),k=.40,w=18));m=new();g=new()
        for i,P in enumerate(TR):
            Q=np.array([(960+(a-968)*z,y+(b_-500)*z) for a,b_ in P]);L=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]
            for s in(0.,.62):e=((t-12.+i*.21+s*1.15)%1.15)/1.15;e=e**1.5;poly(m,Q,e,5.5,.85,max(0,e-.2));a,b_=[np.interp(e*L[-1],L,Q[:,j]) for j in(0,1)];cv2.circle(g,(int(a*U*16),int(b_*U*16)),int(5*U*16),1.,-1,cv2.LINE_AA,4)
        f=screen(f,np.minimum(1,gb(m,1.2)*.7+gb(g,1.)+gb(g,9)*2.)[...,None]*hx('#eaf6ff'))
    else:
        u=t-12.81;f=cam(clip('cry',12.+28*ramp(t,12.70,14.0,lin)),1.05+.13*u,(1000,470),1.2-1.6*u);k=ramp(t,12.81,13.5,out);m=new();ring(m,(1090,420),150+900*k,1,4*(1-k)+.8,0,1-k);f=glow(f,m,WHT,12,1.);f=screen(f,np.exp(-np.abs(_gx()-1090)/70)[...,None]*hx('#cfe8ff')*(.10+.35*pulse(t,12.81,.4)))
    f=f+dust(160,8,tuple(hx('#dfeeff')),(1.4,5.),(-20,-70)).draw(t,.35);return cap(f,t,12.86,13.62,'I remember',(1840,1000),WHT,160,anchor='r',g=.75)
def halves(t):return 1300*(kf(t,(13.30,1.),(13.98,0.,sweep))-kf(t,(14.80,0.),(15.46,1.,sweep)))
def s9(t,base=None):
    sl=halves(t);dr=(t-13.8)*44;X=_gx()+.42*(_gy()-540);e=np.clip((X-960)*U*.92+.5,0,1)[...,None];z=1.+.10*ramp(t,13.6,15.4,lin);r1=faces()[1][1];p1=eyes('sun',t,14.06);p2,r2=sha();x=_gx()-.42*(_gy()-540);b=[-500+3000*ramp(t,a,a+.62,io) for a in(14.10,14.52)];band=(np.clip((b[0]-x)/40,0,1)*np.clip((x-b[1])/40,0,1))[...,None] if b[0]>-499 and b[1]<2499 else None
    def half(p,r,cx,cy,c1,c2,bg,P,ch,hx_,s):
      def draw():
        q_=cx<960;o=fig(p,'sun' if q_ else 'f01',P[0],(cx,cy),P[1]*z,0,r(t),-150 if q_ else -35,rim=WHT*1.1,dark=hx('#30305a'),k=.55,w=16);n=new();word(n,ch,(hx_+(t-13.8)*60,800),'jp',760,1,.14,0,'m');g=over(ink(bg,n,WHT),duo_(o,c1,c2,1.,.8))
        if band is not None:g=g*(1-band)+over(ink(flat(c2),n,c1),duo_(o,c2,c1,1.,.8))*band
        return g
      g=held('half%d'%(cx<960),0,draw)
      if abs(s)<.5:return g,np.ones((H,W,1),F32),None
      M=np.float32([[1,0,-.42*s*U],[0,1,s*U]]);g=cv2.warpAffine(g,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);y=_gy()+.30*(_gx()-(480 if cx<960 else 1440));d=(y-s) if s>0 else (1080+s-y);return g,np.clip(d*U+.5,0,1)[...,None],np.clip(1-np.abs(d-5)/5,0,1)[...,None]
    s1_=sl*1.;L,ml,el=half(p1,r1,540-dr,432,hx('#0b2536'),hx('#e2f3fb'),grad(hx('#3f9cc4'),hx('#123f5a'),110),((1240,440),1.08),'昴',300,s1_*1.12);R,mr,er=half(p2,r2,1410+dr,470,hx('#35120a'),hx('#ffe6bf'),grad(hx('#f0a04c'),hx('#a03c18'),110),((960,455),1.08),'蠍',1560,-s1_*1.12)
    f=base if base is not None else flat(DK);A=ml*(1-e)+mr*e;f=f*(1-A)+(L*(1-e)+R*e)*A
    if el is not None:f=f*(1-el*(1-e)-er*e)+WHT*(el*(1-e)+er*e)
    q=np.clip(1-np.abs(X-960)/5,0,1)[...,None]*np.maximum(ml,mr);f=f*(1-q)+WHT*q;w=new();k=ramp(t,13.86,14.5,glide);v=1-ramp(t,14.82,15.0);dx=60*(1-k);word(w,'Subaru',(60-dx,960),'thin',118,k,v,6);word(w,'M45   03h 47m   24d 07m N',(66-dx,1020),'serif',32,k,.95*v,4);word(w,'Shaula',(1860+dx,960),'thin',118,k,v,6,'r');word(w,'Lambda Sco   17h 33m   37d 06m S',(1854+dx,1020),'serif',32,k,.95*v,4,'r')
    if v>0 and k>0:
        g=np.clip(gb(w,18)[...,None]*2.6,0,1)*.7;c=WHT
        if band is not None:g=g*(1-band);c=WHT*(1-band)+DK*band
        f=f*(1-g);f=ink(f,w,c)
    return f
@one
def hug():p=Pic('hug',1920,keep=True);return p,Rig3(p).near('hug',lambda t:(34*math.sin((t-17.2)*1.3),10*math.sin(t))).turn([(60,60),(820,60),(820,480),(520,820),(260,800),(60,560)],(760,640),lambda t:1.5*math.sin((t-16.6)*2.1),90).wave([(60,240),(230,200),(250,900),(120,900)],(260,180),20,1.9,2.4,26,0.).wave([(700,300),(860,300),(900,900),(760,900)],(740,240),13,1.8,2.4,22,0.)
def s11(t):
    p,r=hug();q=ramp(t,16.4,18.3,soft);f=lit(lay(p,(478+20*q,455-10*q),(960,540),2.5-.30*q,-4+4*q,r(t)),lay(deep('hug',1920),(478+20*q,455-10*q),(960,540),2.5-.30*q,-4+4*q,r(t)),-150+120*q,rim=hx('#ffcf90'),dark=hx('#4a2030'),k=.5,r=0.)[...,:3];f=np.clip(f*np.array([.78,.94,1.12],F32)*1.12+.02,0,1);f=screen(f,radial((1650,60),1250,1.35)*hx('#ff9c48')*(.42+.05*math.sin(t*2)));f=screen(f,dust(240,14,tuple(hx('#ffd9a0')),(1.6,6.),(-46,-30)).draw(t,.75));return cap(f,t,16.85,17.98,'stay a little longer',(1850,1000),WHT,150,anchor='r',g=.6)
@one
def hurt():
    p=Pic('arm',1920,keep=True);e=Pic('ineye',1920,keep=True);k=lambda t:pulse(t,18.82,.5)+pulse(t,19.19,.5)
    return p,Rig3(p).near('arm',lambda t:(40*math.sin((t-18.4)*1.8),0)).wave([(40,560),(300,500),(560,700),(560,1100),(100,1000)],(330,380),26,1.5,2.6,40,.3).wave([(700,360),(830,360),(1000,1090),(780,1090)],(740,300),14,1.4,2.2,24,0.).turn([(60,-60),(900,-60),(900,900),(100,900)],(900,300),lambda t:kf(t,(18.,2.2),(18.8,-1.,out))+.2*math.sin(t*37),90),e,Rig(e).turn([(960,390),(1130,390),(1150,570),(970,580)],(1050,490),lambda t:(0,1+.45*k(t)+.10*math.sin(t*23)),26).turn([(860,300),(1220,300),(1240,690),(880,690)],(1050,500),lambda t:(0,1-.10*k(t)),40),place(SC,-118,1500,(960,560))
def s12(t):
    p,r,e,re,Q=hurt()
    if t<18.82:q=ramp(t,17.95,18.7,out);v=ramp(t,18.4,18.82,inn);j=5*v;f=lay(p,(700,520),(900+j*math.sin(t*23),540+j*math.sin(t*29)),1.34+.10*ramp(t,17.8,19.,lin)+.10*v,-1.5*(1-q),r(t))[...,:3]*np.array([1.,.86,.84],F32);l=(f@np.array([.11,.59,.30],F32))[...,None];f=f*(1-v*.8)+(l*hx('#ff5a5a')+(1-l)*hx('#1c0208'))*v*.8;return cap(f,t,18.12,18.8,'run away',(90,1000),WHT,160,g=.8)
    u=t-18.82;h=pulse(t,18.82,.3)+pulse(t,19.19,.3);j=9*h;v=ramp(t,19.0,19.5,io);z=1.80*math.exp(.22*u+1.5*ramp(t,19.22,19.62,bez(.7,0,.85,.6)));at=(960+10*wob(t,18.82,19.19),520+12*wob(t,18.80,19.17));o=lay(e,(1050,500),at,z,-4+9*u,re(t));f=over4(o,lay(reye(),(250,200),at,z,-4+9*u,re(t)[37:,100:]))[...,:3];f=f*(1-.6*v)+f*hx('#ff4a4a')*v*.75;f=screen(f,radial((960,520),110*z*(.7+.5*h),1.3)*RED*(.35+.5*h));m=new();sign(m,Q,SP,ramp(t,18.9,19.45,io),2.6,10);f=glow(f,m,RED,16,1.15,.7);f=f*(1-.4*v*np.clip(R_/1000,0,1)[...,None])
    if h>.03:                                                                  # a ripple instead of a glitch
        x,y=_gx()-960,_gy()-520;d=np.hypot(x,y)+1;w=h*15*np.sin(d/46-t*34)*np.exp(-d/900);f=np.dstack([cv2.remap(f[...,c],((x*(1+q*h)+x/d*w+960)*U).astype(F32),((y*(1+q*h)+y/d*w+520)*U).astype(F32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT) for c,q in((0,-.010),(1,0.),(2,.010))])
    return f
@one
def fight():
    p=Pic('scorp',1920,keep=True);w=Pic('whip',1920);return p,Rig3(p).near('scorp',lambda t:(0,-34*ramp(t,21.,21.9,soft))).turn([(840,40),(1080,40),(1070,430),(850,430)],(958,440),lambda t:kf(t,(21.0,-26.),(21.36,5.,glide),(21.56,-3.),(21.9,3.)),40).turn([(830,40),(1090,40),(1080,740),(840,740)],(958,735),lambda t:kf(t,(21.0,-20.),(21.36,4.,glide),(21.56,-2.),(21.9,2.)),50).turn([(120,740),(700,740),(700,1100),(120,1100)],(740,960),lambda t:kf(t,(21.0,-14.),(21.34,3.,glide),(21.9,0.)),50).turn([(1220,740),(1800,740),(1800,1100),(1220,1100)],(1180,960),lambda t:kf(t,(21.0,14.),(21.34,-3.,glide),(21.9,0.)),50),w,plate('whip',1920,16,8),Rig(w).turn([(180,-60),(1780,-60),(1780,740),(180,740)],(960,1200),lambda t:kf(t,(21.7,5.),(22.05,-1.,glide),(22.6,.6)),70).turn([(-60,420),(340,420),(340,1120),(-60,1120)],(0,1000),lambda t:kf(t,(21.7,14.),(22.0,-2.,glide),(22.6,0.)),40).move([(700,860),(1180,860),(1180,1120),(700,1120)],lambda t:(0,-10+10*math.sin(t*13)),40).wave([(200,60),(500,60),(460,420),(200,420)],(520,200),20,.8,2.4,30).wave([(1440,60),(1780,60),(1780,420),(1460,420)],(1440,200),20,.8,2.4,30)
def s14(t):
    p,R,w,wb,Q=fight();d=dust(420,17,tuple(hx('#ffd98a')),(1.2,6.),(900,-60))
    if t<21.82:
        q=ramp(t,20.98,21.40,glide);z=1.62-.46*q+.10*ramp(t,21.0,22.,lin);h=pulse(t,21.44,.3);y=560+16*wob(t,21.42)+120*(1-q);f=lay(p,(958,600),(960,y),z,0,R(t))[...,:3];l=f@np.array([.11,.59,.30],F32);f=(f*.55+l[...,None]*.25)*hx('#ff8a6a')*(.62+.38*np.clip(_gy()/900,0,1))[...,None]*1.12;f=focus(f,lay(deep('scorp',1920),(958,600),(960,y),z,0,R(t))[...,2],kf(t,(21.05,.98),(21.40,.62,io)),1.,10);f=screen(f,np.exp(-((_gy()-(y-60*z))/170)**2)[...,None]*hx('#ff5a30')*.34);g=np.zeros((H,W,1),F32)
        for a,b in((900,900),(916,925),(930,968),(1016,900),(1002,925),(990,968)):g+=radial((960+(a-958)*z,y+(b-600)*z),26+50*h,1.2)*(.7+h)
        f=screen(f,g*RED);u=pulse(t,21.44,.45)
        if t>21.42:tip=(970,y+(130-600)*z);f=f+(np.exp(-np.abs(_gx()-tip[0])/(4+46*u))*(_gy()<tip[1]+30)*u*1.5)[...,None]*hx('#ffe2ea')+radial(tip,120+260*u,1.2)*u*WHT
        return impact(screen(f,d.draw(t,.5)),t,21.43,(970,y+(130-600)*z))
    q=ramp(t,21.76,22.12,glide);z=1.26-.20*q+.12*ramp(t,21.7,22.8,lin);f=lay(wb,(960,540),(960+70*(1-q),540),z*1.14,blur=6)[...,:3]*hx('#c0503a')*.62;sl=np.clip((np.sin((_gy()+_gx()*.10)/9+t*40)-.86)*9,0,1)[...,None];f=screen(f,sl*.35*WHT);f=over(f,fig(w,'whip',(960,560),(960-240*(1-q),560),z*1.02,-3*(1-q),Q(t),-150+20*math.sin(t*3),rim=hx('#ffb070'),dark=hx('#4a1a3a'),k=.55,w=18,r=1.1));m=new();k=ramp(t,21.95,22.4,io);Y=560+240*z*1.02
    if 0<k<1:poly(m,[(960-650*z,Y),(960+760*z,Y-8)],min(1,k*1.1),6,1.,max(0,k*1.1-.16));f=glow(f,m,hx('#ffe6a8'),12,1.4)
    return screen(f,d.draw(t,.4))
@one
def smile():p=Pic('fade',1920,keep=True);return p,Rig3(p).near('fade',lambda t:(36*math.sin((t-23.2)*1.5),8*math.sin(t*1.2))).turn([(620,-60),(1300,-60),(1260,520),(1000,620),(760,540)],(990,760),lambda t:2.2*math.sin((t-22.5)*2.6),90).wave([(560,200),(740,200),(740,560),(560,560)],(720,60),22,1.7,2.4,34,0.).wave([(1240,0),(1620,0),(1620,560),(1300,560)],(1220,60),30,1.8,2.6,50,.3)
def s15(t):
    p,r=smile();q=ramp(t,22.4,24.2,lin);f=lay(p,(985,330),(1090,500),1.86+.12*q,-2.5+3*q,r(t))[...,:3];f=np.clip(f,0,1)**1.45*np.array([.93,.93,.98],F32);f=screen(f,radial((300,200),1000,1.3)*hx('#ffd0a0')*.22+radial((1750,900),900,1.4)*hx('#ff9fc0')*.16);R=np.random.default_rng(5);m=new()
    for i in range(20):
        x,y,a=R.uniform(60,1860),R.uniform(60,1020),R.uniform(22.6,24.);v=max(0,1-abs(t-a)/.3)
        if v>0:star4(m,(x,y),(30+44*R.uniform())*v,v)
    f=glow(f,m,hx('#fff2d0'),8,1.);f=leaves(2).draw(f,t,.9);f=screen(f,dust(300,21,tuple(hx('#fff0d0')),(1.4,5.),(150,-60)).draw(t,.5));return cap(cap(f,t,22.95,23.9,'thank you,',(64,210),hx('#6a2a44'),150),t,23.2,23.95,'master',(120,350),hx('#6a2a44'),150)
@one
def bow():p=Pic('bow',1920);return p,Rig(p).turn([(440,100),(860,100),(860,520),(620,560),(440,480)],(640,640),lambda t:1.5*math.sin(t*1.7),60).wave([(340,320),(520,320),(520,560),(340,560)],(520,450),16,1.4,2.,22).turn([(1100,140),(1560,140),(1540,560),(1240,600),(1100,520)],(1330,660),lambda t:1.5*math.sin(t*1.6+2),60).wave([(1440,220),(1720,220),(1720,1100),(1560,1100),(1460,560)],(1450,240),30,1.8,2.6,36,0.)
@one
def night_bow():
    """the two of them, taken out of the white light"""
    p=Pic('bow',1920);c=(p.m[0][...,:3]/np.maximum(p.al[...,None],.02)).clip(0,255)/255;l=c.mean(2,keepdims=True);c=(l+(c-l)*1.7).clip(0,1)**2.1*np.array([.80,.80,.92],F32)*1.05;al=np.clip((p.al-.35)/.5,0,1);p.al=al;p.set(c*255,al);return p
@one
def hands():p=Pic('hands',1920,keep=True);return p,Rig3(p).near('hands',lambda t:(30*math.sin((t-26)*1.6),12*math.sin(t*1.4))).turn([(880,-60),(1060,-60),(1050,290),(900,290)],(978,300),lambda t:7*math.sin((t-25.5)*3.4),30).turn([(480,540),(760,540),(760,920),(480,920)],(770,600),lambda t:5*math.sin((t-25.5)*4+1),34).turn([(1210,540),(1490,540),(1490,920),(1210,920)],(1200,600),lambda t:-5*math.sin((t-25.5)*4+1.6),34)
def s17(t):
    h=pulse(t,25.52,.6);x=ramp(t,26.10,26.74,io);f=None
    if x<1:p,r=hands();q=ramp(t,25.46,26.7,out);f=lay(p,(985,540),(960,530),1.62-.26*q,3-3*q,r(t))[...,:3]*np.array([1.05,.98,1.1],F32);f=screen(f,radial((960,540),620,1.4)*hx('#ff6a3c')*(.14+.6*h));f=f*np.clip(1.25-R_/1150,.15,1)[...,None];m=new();[ring(m,(960,530),60+1150*k,1,5*(1-k)+.8,0,1-k) for k in [ramp(t,25.52+j*.07,26.5+j*.1,out) for j in range(3)] if 0<k<1];f=glow(f,m,GOLD,12,1.2) if m.max()>0 else f
    if x>0:
        q=ramp(t,26.2,27.6,out);g=night(t,.12+(t-25.4)*.05);g=signs(g,t,place(PLE,14,300,(330,190-10*q)),place(SC,-128,520,(1540,210-10*q)),1.,1.);g=screen(g,radial((960,470),330,1.3)*GOLD*.34);p,r=bow();o=fig(night_bow(),'bow',(930,430),(960,665-10*q),1.50+.06*q,0,r(t),-90,rim=hx('#ffdf9c'),dark=hx('#2c2a66'),k=.5,w=10,r=1.2);rim=np.clip(gb(o[...,3],7)*(1-o[...,3])*2,0,1)[...,None];g=over(screen(g,rim*hx('#ffd9b0')*.5),o)
        f=g if f is None else f*(1-x)+g*x+math.sin(x*math.pi)*.10
    f=screen(f,dust(260,33,tuple(hx('#ffe0a0')),(1.4,5.),(24,-46)).draw(t,.6));f=cap(f,t,25.95,27.9,'found you',(960,860),WHT,200,anchor='m',g=.9);w=new();word(w,'Re:ZERO official art, Shinichirou Otsuka   footage @gullijayo',(960,1046),'serif',30,1,1.*ramp(t,26.4,26.7),2,'m');f=f*(1-np.clip((_gy()-930)/110,0,1)[...,None]*.8*ramp(t,26.3,26.7));return ink(f,w,WHT)*(1-ramp(t,27.1,27.57))
SHOT=[s1,s2,s3,s4,s5,s6,s7,s8,s9,s10,s11,s12,s13,s14,s15,s16,s17]
CREAM=hx('#fbfaf5')
def bleed(c,d0,d1,p0,p1,seed,col=BLK):
    """ink runs over the old shot, the new one bleeds through right away"""
    def f(t,a,b):
        if t<c:m=blot(t,p0,1560*ramp(t,c-d0,c,bez(.45,0,.8,.7))-40,seed,60);return a*(1-m)+col*m
        m=blot(t,p1,240+1500*ramp(t,c,c+d1,bez(.30,.25,.5,1)),seed+1,110)*ramp(t,c-.02,c+.12,soft);return col*(1-m)+b*m
    return (c-d0,c+d1,f,'cut')
def fade(c,d0,d1,k=.10):return (c-d0,c+d1,lambda t,a,b:(lambda q:a*(1-q)+b*q+k*math.sin(q*math.pi))(ramp(t,c-d0,c+d1,io)),'mix')
TRANS={1:flash(1.56,.14,.60,hx('#eaf2ff')),2:dim(3.81,.32,.0),3:flash(5.32,.10,.50,WHT,1.),6:bleed(10.57,.0,.80,None,(1180,430),5,CREAM),7:bleed(12.06,.32,.62,(1190,480),(1000,430),11),10:fade(16.58,.26,.34,.16),11:fade(18.05,.05,.07,0),12:fade(19.56,.10,.16,.12),14:flash(22.56,.16,.80,hx('#fffaf0'),.96),16:flash(25.52,.03,.60,hx('#fff2e2'),1.1)}
# time, seconds before / after, zoom before / after, way (x, y), turn: the old shot speeds up, the new one brakes, both at the same speed at the cut
MOVE=[(1.56,.01,.90,1,1.25,0,0,0),(3.81,.36,.60,1.45,.80,0,0,0),(5.32,.24,.50,2.1,.90,0,0,3),(10.57,.01,.90,1,.93,0,0,0),(12.06,.36,.60,1.22,.93,0,0,0),(12.81,.21,.36,1,1,1920,0,3),(18.05,.21,.36,1,1,-1920,0,-3),(18.82,.20,.42,2.4,.70,0,0,4),(21.06,.21,.38,1,1,0,1080,2),(21.82,.18,.32,1,1,1920,0,-4),(22.56,.22,.80,1.3,.94,0,0,0),(25.52,.01,.95,1,1.5,0,0,-3)]
def pose(t):
    """size, place and turn of the camera: a slow drift that never stops, plus the moves"""
    e=1-ramp(t,26.2,27.);z=1.022+.010*math.sin(t*.8);x,y,r=9*math.sin(t*.9+1)*e,6*math.sin(t*1.15)*e,.32*math.sin(t*.63)*e
    for c,a,b,zo,zi,dx,dy,ro in MOVE:
        if c-a<t<c:p=((t-c+a)/a)**3;z*=zo**p;x-=dx*p;y-=dy*p;r+=ro*p
        elif c<=t<c+b:p=(1-(t-c)/b)**5;z*=zi**p;x+=dx*p;y+=dy*p;r-=ro*p
    c,s=z*math.cos(math.radians(r)),z*math.sin(math.radians(r));return np.array([[c,-s,(960+x-c*960+s*540)*U],[s,c,(540+y-s*960-c*540)*U]])
def shoot(f,t):
    """the camera with a real shutter: as many exposures as the speed needs"""
    A,B=pose(t-.45/FPS),pose(t+.45/FPS);K=np.array([[0,0,1],[W,0,1],[0,H,1],[W,H,1],[W/2,H/2,1]]).T;d=float(np.abs(A@K-B@K).max());n=int(np.clip(math.ceil(d/(5*U+1)),1,44));o=0
    for j in range(n):o=o+cv2.warpAffine(f,pose(t+((j+.5)/n-.5)*.9/FPS),(W,H),flags=cv2.INTER_CUBIC if n==1 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    return np.maximum(o/n,0)
LOOK=[(0.,'#0a1238','#e8f0ff',.35,.10,1.),(1.6,'#101a48','#fff0d8',.40,.14,1.04),(3.81,'#070a18','#eef2ff',.4,.12,1.),(5.4,'#101c30','#fff2e4',.35,.14,1.05),(6.95,'#3a1420','#ffe8c0',.5,.14,1.05),(7.8,'#1c1440','#fff0d8',.45,.18,1.06),(9.3,'#10281c','#fffbe8',.35,.14,1.06),(10.7,'#141a30','#fffdf8',.25,.10,1.),(12.2,'#141444','#e4f2ff',.45,.16,1.),(13.0,'#0c1a34','#fff2e6',.4,.14,.96),(13.9,'#141030','#fff4e4',.35,.16,1.05),(15.2,'#301018','#ffeec4',.35,.12,1.05),(16.8,'#2c0e20','#ffe2b8',.45,.16,1.),(18.2,'#1a0c2a','#ffe8dc',.4,.18,.96),(19.6,'#14061a','#fff0e4',.35,.12,1.05),(21.2,'#1e0818','#ffdcb0',.4,.18,1.04),(22.0,'#240a20','#ffe6c8',.45,.20,1.06),(22.8,'#301830','#fff4ee',.35,.12,1.05),(24.3,'#080c2c','#f0f4ff',.35,.12,1.),(25.5,'#1c0614','#ffe4c0',.4,.18,1.05),(26.6,'#080c30','#fff0d0',.4,.16,1.05)]
def tone_at(t):
    """the colours of the moment; they flow into each other"""
    P=[(a,hx(b),hx(c),d,e,g) for a,b,c,d,e,g in LOOK];i=max(k for k,q in enumerate(P) if q[0]<=t+1e-9);A=P[i]
    if i+1<len(P) and t>P[i+1][0]-.2:q=ramp(t,P[i+1][0]-.2,P[i+1][0]);B=P[i+1];return [x*(1-q)+y*q for x,y in zip(A[1:],B[1:])]
    return A[1:]
def leak(f,t):
    """light that runs over the lens with a move"""
    for i,(c,a,b,zo,zi,dx,dy,ro) in enumerate(MOVE):
        if a>.1 and c-a<t<c+b:
            v=((t-c+a)/a)**2 if t<c else (1-(t-c)/b)**2;x=960-(1 if dx>=0 else -1)*(1300*(t-c)/b)
            if v>.01:f=screen(f,radial((x,240 if i%2 else 820),620,1.3)*hx(('#ff9a4c','#7fb0ff','#ff7fa0')[i%3])*.42*v)
    return f
FAST=[(1.08,1.22,6),(1.22,1.56,32),(1.56,1.60,3),(1.6,2.3,2),(6.66,7.1,5),(20.2,20.8,2),(21.1,21.5,3)]
def busy(t):
    """how many exposures a picture needs: one for every 7 pixels of way"""
    a,b=t-.4/FPS,t+.4/FPS;d=0
    if 7.3<t<9.36:d=max(abs(min(2300,max(-300,p))-min(2300,max(-300,q))) for p,q in zip(panels(a),panels(b)))
    if 8.7<t<10.62:d=max(d,1000*abs(math.log(eyecam(b)[2]/eyecam(a)[2])))
    if 13.3<t<15.48:d=abs(halves(a)-halves(b))*1.2
    if 19.2<t<19.64:d=1000*1.5*abs(ramp(a,19.22,19.62,bez(.7,0,.85,.6))-ramp(b,19.22,19.62,bez(.7,0,.85,.6)))
    return int(np.clip(math.ceil(d/7),1,26))
def raw(t):
    k=max(i for i in range(17) if CUT[i]<=t+1e-9)
    if 23.62<=t<24.55:a,b=s15(t),s16(t);q=ramp(t,23.62,24.52,soft);n=noise(77,150,t*.8,4)[...,None];x=(_gx()/1920*.62)[...,None]+n*.75;e=q*1.75-.12;m=np.clip((e-x)/.10,0,1);g=np.clip(1-np.abs(e-x)/.055,0,1)*(1-ramp(t,24.3,24.5));return a*(1-m)+b*m+g*OR*.9
    if 7.32<=t<7.9:return s5(t,held('base',0,lambda:s4(t)))
    if 13.30<=t<14.0:return s9(t,held('base',0,lambda:s8(t)))
    if 14.80<=t<15.48:return s9(t,held('base',0,lambda:s10(t)))
    if 9.08<=t<9.36:return s5(t)
    for i in(k,k+1):
        T=TRANS.get(i)
        if T and T[0]<=t<T[1]:
            if T[3]=='cut':g=SHOT[k](t);return T[2](t,g,g)
            return T[2](t,SHOT[i-1](t),SHOT[i](t))
    return SHOT[k](t)
def frame(i):
    t=i/FPS;look._C.clear();n=max([busy(t)]+[k for a,b,k in FAST if a<=t<b]);n=min(n,2) if U<.6 and not os.environ.get('FINE') else n;f=raw(t) if n==1 else sum(raw(min(END-1e-3,max(0,t+((j+.5)/n-.5)*.8/FPS))) for j in range(n))/n
    h=sum(pulse(t,c,.25)*v for c,v in((6.94,.6),(10.08,.9),(15.43,1.4),(15.71,1.4),(18.82,.8),(19.19,.8),(20.32,1.8),(20.70,1.2),(21.44,.8),(21.82,.8),(22.19,.8),(25.52,1.6)));w=lambda a,b:ramp(t,a-.12,a+.12)*(1-ramp(t,b-.12,b+.12));br=max(w(5.8,7.6),w(9.1,12.),w(22.5,23.9));return finish(haze(grade(leak(shoot(np.clip(f,0,1.6),t),t),*tone_at(t)),.15-.06*br),i,.22-.10*br,.90+.03*br,.6+4*h,.85-.45*br,.012)
if __name__=='__main__':
    o=sys.argv[1];a,b,s=[int(x) for x in sys.argv[2:5]];os.makedirs(o,exist_ok=True)
    for i in range(a,min(b,N-1)+1,s):
        p=f'{o}/{i:05d}.png'
        if not os.path.exists(p):cv2.imwrite(p,(frame(i)*255+.5).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])
