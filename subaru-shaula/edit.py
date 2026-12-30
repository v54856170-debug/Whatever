"""Subaru x Shaula, a re-edit of the user's own clip pack (footage: @gullijayo), told along the song.   python edit.py OUTDIR first last step
60 pictures a second. Every scene belongs to one line of the song (LINES, measured on the voice) and shows what that line means for Shaula, who waited 400 years for her master.
Calm on purpose: long scenes, soft dissolves, one slowly drifting camera. Star signs: M45 = Subaru, Lambda Scorpii = Shaula."""
import sys,os,glob;_d=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[_d,os.path.join(_d,'..','starsign')]
from kit import *;from kit import _gx,_gy;import functools,copy;from look import *
FPS=float(os.environ.get('FPS','60'));END=27.6;N=round(END*FPS)
# the scenes; each one is there when its line begins
CUT=[0,1.56,3.74,5.14,6.46,9.44,11.02,12.34,13.96,16.94,19.52,21.04,22.50,24.45,END]
OR,PL,GOLD,RED,NIGHT,BLUE,DK,BR=map(hx,('#f0953c','#2b2140','#ffd27a','#ff2f3e','#05071a','#a9c8ff','#1a1426','#1c0f0a'))
SC=dict(b=(241.36,-19.81),d=(240.08,-22.62),p=(239.71,-26.11),s=(245.30,-25.59),a=(247.35,-26.43),t=(248.97,-28.22),e=(252.54,-34.29),m=(252.97,-38.05),z=(253.65,-42.36),n=(258.04,-43.24),h=(264.33,-43.0),i=(266.90,-40.13),k=(265.62,-39.03),l=(263.40,-37.10),u=(262.69,-37.30));SP=['bdp','dsatemznhikl','lu']
PLE=dict(A=(56.87,24.105),T=(57.29,24.053),O=(57.297,24.137),M=(56.457,24.368),E=(56.582,23.948),G=(56.302,24.467),C=(56.219,24.113),L=(56.20,24.289),S=(56.476,24.555));PP=['TAMGLCEA','MS','TO']
glide=bez(.36,0,.12,1);sweep=bez(.60,0,.18,1)                                 # every move starts slowly and lands softly
def pulse(t,t0,d=.25):
    """a hit: swells for .06 s, then rings out"""
    u=t-t0;return math.exp(-u/d*3) if u>=0 else (lambda x:x*x*(3-2*x))(1+u/.06) if u>-.06 else 0.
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
def tell(f,t,a,e,b,s,at,c=WHT,size=150,anchor='l',g=.6):
    """handwriting that follows the voice: begins with the first word, ends with the last one, then fades"""
    a-=.10
    if not a<=t<=b:return f
    m=word(new(),s,at,'pen',size,ramp(t,a,e,bez(.30,.30,.60,1)),.94*(1-ramp(t,b-.4,b)),anchor=anchor,edge=.30);m=cv2.dilate(m,np.ones((2,2),np.uint8)) if U>.7 else m
    return ink(f*(1-np.clip(gb(m,14)[...,None]*2.2,0,1)*g) if g else f,m,c)
@one
def art(k):return {'point':lambda:Pic('point',1920),'wink':lambda:Pic('wink',1920)}[k]()
# ---------- 0: before the voice: her star
def s_map(t):
    Q=place(SC,-128,1150,(930,540));a=np.array((930.,540.));z=kf(t,(0,.90),(2.1,1.34,soft));c=a+(Q['l']-a)*.62*ramp(t,.1,2.1,soft);P={k:(v-c)*z+(960,540) for k,v in Q.items()};f=flat(NIGHT)+radial((960,560),900,1.6)*hx('#101a3c')*.8;f=screen(f,sky(900,3,(1.,9.)).draw((c[0]*.0006,c[1]*.0006,t*.10),t*.6,v=ramp(t,-.1,.6)));n=new();[ring(n,(960-(c[0]-930)*.4,-1500-(c[1]-540)*.4),1560+230*i,1,1.2,t*2,.9,(0,120)[i%2]) for i in range(6)];f=ink(f,n,BLUE,.15*ramp(t,.0,.7));m=new();sign(m,P,SP,ramp(t,.05,1.20,bez(.4,0,.3,1)),1.8,7);k=ramp(t,.95,1.6,glide);p=P['l']
    ring(m,p,34+22*k,k,1.5,-60,.9);ring(m,p,58+34*k,k,1.2,120,.55,24);f=glow(f,m,BLUE,12,.95*ramp(t,.02,.3));n=new();word(n,'Shaula',(p[0]+96,p[1]-40),'thin',58,ramp(t,.9,1.5,soft),.95,4);corners(n,t,.1);word(n,'SCORPIUS',(1810,1004),'serif',34,ramp(t,.5,1.2,soft),.8,12,'r');f=ink(f,n,hx('#dfe8ff'),.85);return screen(f,radial(tuple(p),60+30*k,1.2)*hx('#d6e4ff')*(.25+.75*k))
# ---------- 1: she holds on to him
@one
def hug():p=Pic('hug',1920,keep=True);return p,Rig3(p).near('hug',lambda t:(26*math.sin((t-2.4)*.9),8*math.sin(t*.8))).turn([(60,60),(820,60),(820,480),(520,820),(260,800),(60,560)],(760,640),lambda t:1.5*math.sin((t-1.4)*1.35),90).wave([(60,240),(230,200),(250,900),(120,900)],(260,180),18,2.8,2.4,26,0.).wave([(700,300),(860,300),(900,900),(760,900)],(740,240),12,2.7,2.4,22,0.)
def s_hold(t):
    p,r=hug();q=ramp(t,1.3,4.2,soft);c=(490+118*q,450-66*q);z=2.34-.70*q;ro=-3.5+3.5*q;D=r(t);f=lit(lay(p,c,(960,540),z,ro,D),lay(deep('hug',1920),c,(960,540),z,ro,D),-150+110*q,rim=hx('#ffcf90'),dark=hx('#4a2030'),k=.5,r=0.)[...,:3];f=np.clip(f*np.array([.80,.94,1.10],F32)*1.10+.02,0,1);f=screen(f,radial((1650,60),1250,1.35)*hx('#ff9c48')*(.36+.05*math.sin(t*1.4)+.16*pulse(t,3.14,1.2)));return screen(f,dust(220,14,tuple(hx('#ffd9a0')),(1.6,6.),(-30,-20)).draw(t,.7))
# ---------- 2: him, nobody else
@one
def aim():
    A=art('point');return A,Rig(A).turn([(470,-60),(1090,-60),(1090,560),(960,640),(700,640),(480,520)],(860,680),lambda t:kf(t,(3.5,6.),(4.35,-1.6,glide),(5.6,1.2)),50).turn([(1180,480),(1600,480),(1600,960),(1420,1200),(1180,1200)],(1330,1150),lambda t:kf(t,(3.55,40.),(4.36,-3.,glide),(4.9,1.,io),(5.6,0.)),24).wave([(400,120),(560,60),(540,560),(420,560)],(540,120),18,2.2,2.,20)
def s_you(t):
    A,ra=aim();n=new();word(n,'星',(760+(t-4.4)*26,850),'jp',760,1,.15,0,'m');f=grad(hx('#d9762c'),hx('#2c1024'),55);f=screen(f,rays(t*.45,(660,-80),3)*hx('#ffd08a')*.32);f=screen(f,radial((660,60),820,1.2)*hx('#ffd08a')*.42);f=bokeh(f,t*.6,9,26,hx('#ffd9a0'),.26);f=ink(f,n,WHT);q=ramp(t,3.4,5.6,lin);f=over(f,fig(eyes('point',t,4.66),'point',(880,400),(960+14*q,520),1.50+.13*q,0,ra(t),-150,rim=hx('#ffe0a0'),dark=hx('#5a2a4a'),k=.42));return screen(f,dust(160,22,tuple(hx('#ffe0a8')),(1.6,5.),(40,-24)).draw(t,.5))
# ---------- 3: her master, side by side
@one
def leaves(k):return Leaves(*((30,3,('#ffb24c','#e8743a'),(420,150),(6,30)),(46,8,('#ffd9e6','#fff4f0'),(300,170),(6,34)))[k-1])
@one
def duo():
    p=Pic('duo',1920);hand=[(962,600),(985,520),(1003,476),(1030,484),(1052,540),(1052,620),(1012,712),(972,800),(1240,1090),(850,1090),(778,930),(790,850),(815,770),(850,735),(900,708),(945,650)];L=[(-60,-60),(1050,-60),(1064,200),(1078,330),(1082,430),(1074,560),(1062,640),(1012,712),(972,800),(1030,880),(1030,1140),(-60,1140)]
    sh=p.cut(L,1.2);q=p.m[0].copy();M=(mask(p,[hand],1,1.)*255).astype(np.uint8);hm=mask(p,[hand],1.2,1.);LM=mask(p,[L],1.2,1.);c=cv2.inpaint(cv2.resize(q[...,:3],None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),cv2.dilate(cv2.resize(M,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),np.ones((5,5),np.uint8)),5,cv2.INPAINT_TELEA);c=cv2.resize(c,(q.shape[1],q.shape[0]),interpolation=cv2.INTER_CUBIC);h=cv2.GaussianBlur(hm,(0,0),3)[...,None];sh.set(np.where(LM[...,None]>.01,(q[...,:3]*(1-h)+c*h)/np.maximum(p.al[...,None],.02),0).clip(0,255),p.al*LM)
    su=object.__new__(Pic);su.w,su.h,su.k=p.w,p.h,p.k;su.set((q[...,:3]/np.maximum(p.al[...,None],.02)).clip(0,255),p.al*np.maximum(1-LM,hm));push=lambda t:kf(t,(5.30,0.),(5.72,.8,io),(6.2,.5),(7.0,.6))
    rs=Rig(sh).turn([(330,-60),(1100,-60),(1110,560),(1060,800),(700,880),(430,760),(380,400)],(560,900),lambda t:-3.4*push(t)+.5*math.sin(t*1.3),70).wave([(-60,60),(420,40),(430,300),(300,560),(-60,560)],(440,170),30,2.6,2.6,40,math.pi/2).wave([(470,420),(640,300),(640,700),(610,1000),(560,1090),(450,1090)],(560,380),17,1.5,2.4,18,0.).wave([(290,420),(400,300),(400,860),(300,860)],(400,330),16,1.4,2.2,16,0.)
    ru=Rig(su).turn([(1080,-60),(1900,-60),(1900,560),(1720,700),(1400,790),(1150,690),(1070,500)],(1400,820),lambda t:2.6*push(t)+.6*math.sin(t*1.7+1),60).turn([(760,470),(1060,440),(1070,720),(1260,1100),(760,1100)],(1300,1180),lambda t:-1.6*push(t),40).wave([(1640,440),(1960,440),(1960,820),(1640,760)],(1640,720),16,1.6,2.,24);return sh,su,rs,ru
def s_mine(t):
    c=(960,520);g=grad(hx('#ffc873'),hx('#8e3b1a'),62);g=bokeh(g,t*.6,5,34,hx('#ffe6b0'),.42);n=new();word(n,'シャウラ',(960+36*(6.-t),730),'jp',470,1,.15,10,'m');ring(n,c,452,1,1.4,-t*12,.35,40);g=ink(g,n,WHT);sh,su,rs,ru=duo();h=kf(t,(4.96,1.),(5.86,0.,glide));z=1.02+.07*ramp(t,4.9,6.9,lin)+.03*h;o=fig(su,'duo',(960,560),(960+30*h,560),z,.4*h,ru(t),-70,rim=hx('#fff0c0'),dark=hx('#7a3a3a'),k=.42);s=fig(sh,'duo',(960,560),(960-30*h,560),z,-.4*h,rs(t),-70,rim=hx('#fff0c0'),dark=hx('#7a3a3a'),k=.34);al=np.maximum(o[...,3],s[...,3]);d=gb(np.roll(al,(round(16*U),round(10*U)),(0,1)),22)[...,None]*.3;g=g*(1-d)+hx('#5a2a10')*d;g=over(over(g,s),o);g=screen(g,radial((1500,-60),1200,1.3)*hx('#ffb45c')*.34);return leaves(1).draw(g,t*.6)
def iris(c,a,b,at):
    """the new scene opens like a sun"""
    def f(t,x,y):
        r=1520*ramp(t,a,b,bez(.5,0,.3,1));d=np.hypot(_gx()-at[0],_gy()-at[1]);e=np.clip((r-d)/70+.5,0,1)[...,None];e=e*e*(3-2*e);return x*(1-e)+y*e+np.exp(-((d-r)/46)**2)[...,None]*GOLD*.38*math.sin(math.pi*ramp(t,a,b,lin))
    return (a,b,f,'mix')
# ---------- 4: first her heart goes over to him, then all of her
H1,H2=(440,872),(1460,846)                                                     # where the two hearts are
def two(t):A_,B_,ra,rb=pair();s=ramp(t,6.2,9.6,soft);return lay(A_,(340,880),(480+16*s,1130),1.36,0,ra(t*.8)),lay(B_,(1040,880),(1440-16*s,1130),1.36,0,rb(t*.8))
@one
def soul():
    a=two(8.1)[0][...,3];a=cv2.resize(a,(480,270),interpolation=cv2.INTER_AREA);a=np.clip(a,0,1)**2;r=np.random.default_rng(6);n=9000;k=r.choice(a.size,n,p=(a/a.sum()).ravel());return np.stack([k%480*4+r.uniform(0,4,n),k//480*4+r.uniform(0,4,n)],1),r.uniform(0,1,(n,6)),r.normal(0,1,(n,2))
def heart(m,at,s,v=1.):x=np.linspace(0,2*math.pi,60);return poly(m,np.stack([at[0]+s*np.sin(x)**3,at[1]-s/16*(13*np.cos(x)-5*np.cos(2*x)-2*np.cos(3*x)-np.cos(4*x))],1),1,2.4,v)
def s_give(t):
    A,B=two(t);beat=sum(math.exp(-((t-a)/.10)**2)*b for a,b in((6.60,.6),(6.82,.4),(7.28,.7),(7.46,1.),(8.06,.9),(8.30,.4),(8.90,.7)));w=ramp(t,7.95,9.3,soft);f=grad(hx('#0a0d2a'),hx('#3a1526'),80);f=screen(f,sky(700,12,(1.,8.)).draw((0,0,t*.05),t*.6)*.8);f=screen(f,radial((960,640),900,1.5)*hx('#ff8a5a')*(.16+.10*w));f=screen(f,radial(H2,560,1.3)*hx('#ffb070')*(.10+.45*w));go=ramp(t,8.06,8.95,soft)
    for q,v,k in((A,1-.96*go,.55*(1-go)+.12),(B,1.,.45+.75*w)):x=tone(q,hx('#0d0610'),1.);rim=np.clip(gb(x[...,3],6)*(1-x[...,3])*2.1,0,1)[...,None];f=over(screen(f,rim*GOLD*k),x*v)
    u=ramp(t,7.44,8.10,bez(.5,0,.3,1));p=(H1[0]+(H2[0]-H1[0])*u,H1[1]+(H2[1]-H1[1])*u-190*math.sin(math.pi*u));on=ramp(t,6.4,6.8);m=new();heart(m,p,(25+5*beat)*on,on*(1-ramp(t,8.1,8.5)));e=np.zeros((H,W,3),F32)
    if 0<u<1 or 7.4<t<8.6:                                                     # the sparks it leaves behind
        r=np.random.default_rng(3);n=260;s=r.uniform(0,1,n);T=7.44+.66*s;U_=np.array([ramp(x,7.44,8.10,bez(.5,0,.3,1)) for x in T]);a=t-T;k=(a>0)&(a<.8);X=H1[0]+(H2[0]-H1[0])*U_+r.normal(0,14,n)*(1+2*a);Y=H1[1]+(H2[1]-H1[1])*U_-190*np.sin(math.pi*U_)+r.normal(0,14,n)*(1+2*a)+26*a;k&=(X>2)&(X<1916)&(Y>2)&(Y<1076);splat(e,X[k]*U,Y[k]*U,((1-a[k]/.8)[:,None]*hx('#ffb27a')*r.uniform(.4,1.2,n)[k,None]*max(U*U,.3)*2.).astype(F32))
    if t>8.0:
        S,R,G=soul();q=np.clip((t-8.06-R[:,0]*.42)/(.62+.30*R[:,1]),0,1);q=q*q*(3-2*q);w_=np.sin(q*math.pi);X=S[:,0]*(1-q)+(H2[0]+G[:,0]*46)*q+w_*70*np.sin(R[:,2]*6.3+q*4);Y=S[:,1]*(1-q)+(H2[1]-60+G[:,1]*80)*q-w_*(120+260*R[:,3])+w_*40*np.cos(R[:,4]*6.3+q*5);v=np.clip((t-8.02)*3,0,1)*(1-np.clip((q-.86)/.14,0,1)*.93)*(.35+.65*R[:,5]);k=(X>2)&(X<1916)&(Y>2)&(Y<1076);C=GOLD*(1-R[:,1:2])+hx('#ff8f6a')*R[:,1:2]*.7+BLUE*R[:,2:3]*.25;splat(e,X[k]*U,Y[k]*U,(C*v[:,None])[k].astype(F32)*max(U*U,.3)*1.25)
    f=screen(f,np.minimum(1.2,e*1.5+gb(e,2.2)*6+gb(e,9)*20));f=glow(f,m,hx('#ff7a6a'),12,1.2);return screen(f,radial(p,(70+34*beat)*(1+.8*ramp(t,8.0,8.6)),1.2)*hx('#ff8a70')*on*(.75+.4*beat)*(1-.55*ramp(t,8.4,9.2)))
# ---------- 5: what is missing? he is all she sees
@one
def close():
    C=art('wink');return C,Rig(C).turn([(180,-60),(1640,-60),(1640,1000),(900,1120),(300,1000)],(900,1250),lambda t:.4*math.sin(t*1.1),70).wave([(220,0),(560,0),(500,1090),(260,1090)],(420,0),18,2.4,2.,20,0.)
@one
def weyes():
    L=lids('weye');o=copy.copy(L[0]);return [feather(p,close()[0],(985,372),like=o) for p in L]
BLINK=((10.44,),.11,.05,.30)
def weye(t=0.):return weyes()[int(round(shut(t,*BLINK)*5))],wrig()
@one
def wrig():p=weyes()[0];return Rig(p).turn([(196,84),(248,84),(248,170),(196,170)],(219,128),lambda t:(0,1+.10*math.sin(t*2.)),12).move([(150,90),(196,90),(196,134),(150,134)],lambda t:(1.1*math.sin(t*3),.8*math.sin(t*3.7+1)),8).move([(258,92),(296,92),(296,122),(258,122)],lambda t:(-1.*math.sin(t*3+1),.8*math.sin(t*3.7)),8)
def s_eye(t):
    d=ramp(t,9.1,11.4,lin);px=(1208-d,498+3*d);z=5.1*math.exp(.26*d);ro=-8+6*d;C,rc=close();o=lay(C,px,(960,540),z,ro,rc(t));w,rw=weye(t);f=over4(o,lay(w,(px[0]-985,px[1]-372),(960,540),z,ro,rw(t)))[...,:3];c,s_=math.cos(math.radians(ro))*z,math.sin(math.radians(ro))*z;P=lambda x,y:(960+c*(x-px[0])-s_*(y-px[1]),540+s_*(x-px[0])+c*(y-px[1]));e=P(1209,499);k=ramp(t,9.5,10.5,glide);m=new();g=radial(e,62*z,4.)
    L=f.mean(2,keepdims=True);b=pair()[1];o=lay(b,(1010,430),(e[0]+3*z*math.sin(t*.8),e[1]+4*z),.150*z,ro*.6,pair()[3](t*.7));q=np.clip(o[...,3:],0,1)*radial(e,60*z,7.)*np.clip((.92-L)*6,0,1)*ramp(t,9.30,10.0)*max(0,1-3*shut(t,*BLINK));q=gb(q[...,0],1.6)[...,None];f=f*(1-q*.80)+hx('#06200e')*q*.80;f=screen(f,np.clip(gb(q[...,0],5)[...,None]-q,0,1)*hx('#e8ffb0')*.8);op=1-.9*shut(t,*BLINK);f=f*(1+g*.10);f=screen(f,sky(420,9,(1.,5.)).draw((0,0,t*.5),t*.6)*g*1.3*op);f=screen(f,radial((200,120),1000,1.3)*hx('#ffb35c')*.20);ring(m,e,75*z*(1.15-.15*k),k,1.8,-t*20,.8);ring(m,e,88*z*(1.2-.2*k),k,1.3,t*14,.55,48);return glow(f,m,hx('#f2ffe0'),9,.65*op)
# ---------- 6: nothing left to give: the colours leave her
INK=one(lambda:np.random.default_rng(12).uniform(0,1,(26,5)))
def s_empty(t):
    p,r=cry();q=ramp(t,10.8,12.7,soft);z=1.24+.12*q;f=flat(hx('#fbfaf9'))-(noise(21,520,t*.25)[...,None]**2)*.16;m=new()
    for x,y,s,a,b in INK():
        k=ramp(t,11.0+a*.9,11.5+a*.9,out)
        if k>0:cv2.circle(m,(int((60+x*1000)*U*16),int((40+y*1000)*U*16)),int((2+26*s**5)*k*U*16),float(.10+.4*b*b),-1,cv2.LINE_AA,4)
    f=ink(f,m,hx('#20262b'));o=lay(p,(1000,470),(1130,500),z,-1.+1.4*q,r(t*.75));l=(o[...,:3]@np.array([.11,.59,.30],F32))[...,None];n=noise(63,420,t*.3)[...,None];v=np.clip((ramp(t,11.4,12.5,soft)*1.9-.45-n*.9+(_gx()-900)[...,None]/2600)/.5,0,1);c=o[...,:3]*(1-v)+l*np.array([1.03,1.,.98],F32)*v;f=over(f,np.dstack([c,o[...,3]]));return f
# ---------- 7: she looks for an answer in a face that shows none
def s_blank(t):x=kf(t,(12.0,9.),(14.3,31.,lin));f=cam(clip('con',x),1.06+.34*ramp(t,12.1,14.4,soft),(960,330),0,(0,60*ramp(t,12.1,14.4,soft)));return screen(f,dust(150,41,tuple(hx('#fff4e0')),(1.6,5.),(-36,-14)).draw(t,.4))
# ---------- 8: the door stays open; behind it she waits, day after day, with what he left behind
@one
def tower():
    g=Pic('keyb',2000);b=plate('keyb',2000);r=Rig(g).wave([(-40,685),(190,745),(420,655),(600,595),(680,685),(560,785),(400,835),(160,915),(-40,915)],(640,685),34,1.9,3.2,20,math.pi/2).wave([(-40,1035),(240,975),(470,865),(560,975),(470,1185),(250,1425),(60,1425),(-40,1305)],(570,945),30,1.7,3.,26,1.2).turn([(520,625),(840,625),(850,915),(560,915)],(690,905),lambda t:1.6*math.sin(t*1.5-.6),40);return b,g,r
@one
def doors():
    m=new()
    for a,b in((0,960),(960,1920)):
        for d,w,v in((44,2.4,.9),(62,1.2,.5)):poly(m,[(a+d,d),(b-d,d),(b-d,1080-d),(a+d,1080-d),(a+d,d)],1,w,v)
        poly(m,[(a+62,760),(b-62,760)],1,1.2,.5)
    ring(m,(906,560),20,1,2.6);ring(m,(1014,560),20,1,2.6);sign(m,place(SC,-128,620,(470,400)),SP,1,1.6,7,.9);sign(m,place(PLE,14,430,(1450,400)),PP,1,1.6,7,.9);b=grad(hx('#241830'),hx('#0b0713'),90)*(.75+.5*noise(9,60,0,4)[...,None]);return glow(ink(b,m,GOLD,.42),m,GOLD,10,.16,0.)
def swing(f,th,li):
    """two doors that open towards the viewer"""
    g=doors();r=math.radians(th);s=2300/(2300-960*math.sin(r));X=960+(960*math.cos(r)-960)*s;h=540*s
    for sd in(0,1):
        a,b=(0,960) if not sd else (960,1920);S=np.float32([[0,0],[960,0],[960,1080],[0,1080]])*U;D=np.float32([[0,0],[X,540-h],[X,540+h],[0,1080]])*U
        if sd:S=np.float32([[0,0],[960,0],[960,1080],[0,1080]])*U;D=np.float32([[1920-X,540-h],[1920,0],[1920,1080],[1920-X,540+h]])*U
        M=cv2.getPerspectiveTransform(S,D);t_=g[:,round(a*U):round(b*U)];o=cv2.warpPerspective(t_,M,(W,H),flags=cv2.INTER_LINEAR);k=cv2.warpPerspective(np.ones(t_.shape[:2],F32),M,(W,H),flags=cv2.INTER_LINEAR)[...,None];e=np.exp(-np.abs((_gx()-X) if not sd else (_gx()-1920+X))/(60+150*li))[...,None];f=f*(1-k)+(o*(1-.45*math.sin(r))+e*k*hx('#ffd9a0')*.75*li)*k
    return f
@one
def cards():
    """what he left behind: small pictures of him"""
    L=[]
    for n,b,c,h in(('sun',1920,(1235,470),430),('f02',2048,(830,250),300),('tears',1920,(968,520),450),('whip',1920,(960,560),520),('bow',1920,(650,430),330)):
        a=cv2.imread(AS+n+'.png',-1)[...,:3];k=a.shape[1]/b;x,y=c[0]*k,c[1]*k;h*=k;M=np.float32([[300/(2*h),0,150-x*300/(2*h)],[0,300/(2*h),150-y*300/(2*h)]]);q=cv2.warpAffine(cv2.GaussianBlur(a,(0,0),max(.3,h/420)),M,(300,300),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE).astype(F32)/255;l=q.mean(2,keepdims=True);q=(q*.62+l*np.array([.78,.93,1.08],F32)*.38)*.94+.03;p=np.ones((390,336,3),F32)*hx('#f3ead8');p[18:318,18:318]=q;L.append(np.dstack([p,np.ones((390,336),F32)]))
    return L
def card(f,k,at,z,a,v,b=0.):
    c=cards()[k];s=z*U;r=math.radians(a);M=np.float32([[s*math.cos(r),-s*math.sin(r),0],[s*math.sin(r),s*math.cos(r),0]]);M[:,2]=np.array(at)*U-M[:,:2]@np.array([168,195]);o=cv2.warpAffine(c,M,(W,H),flags=cv2.INTER_AREA if s<.6 else cv2.INTER_LINEAR);o=gb(o,b) if b else o;d=gb(np.roll(o[...,3],(round(12*U),round(8*U)),(0,1)),12)[...,None]*.45*v;f=f*(1-d);return over(f,o*v)
FALL=((15.46,0,1180,330,.80,-7),(15.76,1,1500,210,.62,6),(16.06,2,1690,560,.92,9),(16.36,3,1290,700,.66,-4),(16.56,4,1010,170,.50,11))
def s_wait(t):
    b,g,r=tower();q=ramp(t,13.9,17.4,soft);z=1.44-.10*q;c=(955-60*q,740-26*q);ph=.30+.72*ramp(t,14.3,17.0,soft);n=.5-.5*math.cos(2*math.pi*ph*.5);du=abs(math.sin(math.pi*ph));tint=(1-n)*WHT+n*hx('#22306e')*.82;tint=tint*(1-.45*du)+.45*du*hx('#ff9a58');f=lay(b,c,(960,540),z)[...,:3]*tint;s=(960+(1500-c[0])*z,540+(420-c[1])*z);f=screen(f,radial(s,560,1.1)*hx('#fff3d6')*.25*(1-n));f=screen(f,np.exp(-((_gy()-1080)/420)**2)[...,None]*hx('#ff7a3c')*du*.5);f=screen(f,sky(1500,31,(1.,9.)).draw((0,0,.4),t*.6,v=1.5*n**1.5,roll=ph*.5)*np.clip(1.25-_gy()/1300,0,1)[...,None])
    for t0,k,x,y,s_,a in FALL:                                                 # they drift down past her, one for every word
        v=ramp(t,t0,t0+.5,soft);u=t-t0
        if v>0:f=card(f,k,(x+22*math.sin(u*1.3+k),y-70*(1-ramp(t,t0,t0+1.2,out))+34*u),s_,a+5*math.sin(u*1.5+k*2),v*.96,2.4 if s_<.6 else 0.)
    f=over(f,(lambda o:np.dstack([o[...,:3]*(tint*.75+.25),o[...,3]]))(fig(g,'keyb',c,(960-6*math.sin(t*.7),540),z*1.03,0,r(t*.7),-60-40*n,rim=hx('#ffe2b0')*(1-n)+hx('#9fc0ff')*n,k=.25+.2*n,w=9)));f=f+dust(240,5,tuple(hx('#ffe6b0')),(1.,3.),(120,-14)).draw(t,.5)
    if t<15.6:
        o=ramp(t,14.42,15.55,bez(.45,0,.25,1));li=ramp(t,13.8,14.5,soft);fl=1-ramp(t,14.45,15.5,soft);f=f*(1-.55*fl)+hx('#ffdba6')*.62*fl;f=swing(f,1.2*li+94*o,li);f=screen(f,np.exp(-np.abs(_gx()-960)/(5+30*li+500*o))[...,None]*hx('#ffd9a0')*li*(1-o)*.95)
    return f
# ---------- 9: she reaches for him, and it was never real
def ghost(t):p,r=reach();z=1.42+.16*ramp(t,16.6,19.7,lin);return lay(p,(1290,430),(960,540),z,.8*math.sin(t*.8),r(t))[...,:3],z,r(t)
going=lambda t:ramp(t,17.55,19.40,bez(.40,.15,.70,.85))*1.30-.16               # how far the wind has come
@one
def sand():
    """when each spot of the picture lets go, and 26000 grains with its colours"""
    x=np.clip(np.hypot((_gx()-560)/1500,(_gy()-340)/1050),0,1)*.72+(noise(77,190,0,4)-.5)*.55+.06;r=np.random.default_rng(8);g=cv2.GaussianBlur(r.normal(0,1,(540,960)).astype(F32),(0,0),1.1);g=cv2.resize(g/g.std(),(W,H),interpolation=cv2.INTER_LINEAR)*.022;n=26000;X,Y=r.uniform(4,1914,n),r.uniform(4,1074,n);i,j=(Y*U).astype(int),(X*U).astype(int);T=np.linspace(17.4,19.6,300);c=ghost(17.6)[0][i,j]*1.05+.04
    return (x+g)[...,None],X,Y,np.interp(x[i,j],[going(q) for q in T],T)-.05,c,r.uniform(0,1,(n,4))
def s_ghost(t):
    f,z,D=ghost(t);p,_=reach();f=focus(f,lay(deep('f02',2048),(1290,430),(960,540),z,0,D)[...,2],.78,.8,7);f=screen(f,rays(t*.7,(1330,420))*hx('#ffdf9a')*.14);
    if t>17.4:                                                                 # he turns to sand, the wind takes him; an empty sky is left, then night
        b=(grad(hx('#e9bd68'),hx('#a8703a'),70)+(noise(31,420,t*.2)[...,None]-.5)*np.array([.10,.16,.20],F32)+radial((960,420),800,1.3)*hx('#ffe2a0')*.16)
        x,X,Y,T,c,R=sand();m=np.clip((going(t)-x)/.035+.5,0,1);f=f*(1-m)+b*m;a=(t-T)/(.55+.75*R[:,0]);k=(a>0)&(a<1);a=a[k];q=R[k];u=a**1.5;XX=(X[k]-u*(190+330*q[:,1])+18*np.sin(q[:,2]*6.3+a*4))*U;YY=(Y[k]-u*(60+190*q[:,3])+16*np.sin(q[:,1]*6.3+a*5))*U;e=np.zeros((H,W,4),F32);l=(XX>1)&(YY>1)&(XX<W-2)&(YY<H-2);v=(np.minimum(1,a*8)*(1-a)**1.2*(.5+.8*q[:,2]))[:,None]
        if l.any():splat(e,XX[l],YY[l],(np.hstack([c[k],np.ones((k.sum(),1),F32)])*v)[l].astype(F32));e=gb(e,1.5)*24*U*U+gb(e,.7)*3;e=e/np.maximum(1,e[...,3:]);f=over(f,e)
        n=ramp(t,18.35,19.45,soft);f=f*(1-.93*n)+hx('#150a1c')*n*.5;f=screen(f,np.minimum(1,e[...,:3]*1.2+gb(e[...,:3],7)*1.5)*n*.8)
    return screen(f,dust(420,17,tuple(hx('#ffc980')),(1.2,5.),(-150,-70)).draw(t,.35+.45*ramp(t,17.6,19.3)))
# ---------- 10, 11: do not hide it
TR=[[(596,470),(612,540),(606,640),(612,740),(640,850)],[(1352,470),(1342,560),(1350,660),(1345,760),(1310,870)],[(800,500),(860,545),(930,600),(968,640),(970,690)],[(1120,500),(1070,560),(1010,610),(975,645),(970,690)]]
@one
def tears():p=Pic('tears',1920);return p,plate('tears',1920,18,8),Rig3(p).near('tears',lambda t:(30*math.sin((t-20.)*1.1),10*math.sin(t*1.3))).turn([(560,-20),(1390,-20),(1390,400),(560,400)],(975,900),lambda t:.5*math.sin(t*2.),60).move([(800,820),(1140,820),(1140,960),(800,960)],lambda t:(0,2.2*math.sin(t*8)*math.exp(-abs(math.sin(t*1.5))*1.2)),26).move([(600,360),(800,360),(800,500),(590,500)],lambda t:(2.2*math.sin(t*6)*.7,0),14).move([(1100,360),(1330,360),(1340,500),(1100,500)],lambda t:(2.2*math.sin(t*6+.4)*.7,0),14).wave([(220,0),(560,0),(500,420),(280,560)],(560,100),14,1.6,2.,30).wave([(1380,0),(1680,0),(1660,480),(1420,420)],(1400,100),14,1.7,2.,30)
def s_tears(t):
    p,b,r=tears();z=1.12+.12*ramp(t,19.2,21.4,lin);f=lay(b,(960+60*math.sin(t*.5),540),(960,540),z*1.12,2*math.sin(t*.4),blur=6)[...,:3];f=screen(f,rays(t*.5,(960,-120))*hx('#8fd8ff')*.30);y=500+6*math.sin(t*1.);L=lids('tears');im=L[int(round(shut(t,(20.24,),.12,.06,.32)*(len(L)-1)))];f=over(f*np.array([1.02,.86,.80],F32),fig(im,'tears',(968,500),(960,y),z,.5*math.sin(t*.8),r(t),-90,rim=hx('#cdf2ff'),dark=hx('#4a4490'),k=.40,w=18));m=new();g=new()
    for i,P in enumerate(TR):
        Q=np.array([(960+(a-968)*z,y+(b_-500)*z) for a,b_ in P]);l=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]
        for s in(0.,.5):e=((t-19.2+i*.31+s*1.9)%1.9)/1.9;e=e**1.5;poly(m,Q,e,5.5,.85,max(0,e-.2));a,b_=[np.interp(e*l[-1],l,Q[:,j]) for j in(0,1)];cv2.circle(g,(int(a*U*16),int(b_*U*16)),int(5*U*16),1.,-1,cv2.LINE_AA,4)
    f=screen(f,np.minimum(1,gb(m,1.2)*.7+gb(g,1.)+gb(g,9)*2.)[...,None]*hx('#eaf6ff'));return f+dust(140,8,tuple(hx('#dfeeff')),(1.4,5.),(-14,-40)).draw(t,.35)
def s_near(t):f=cam(clip('cry',12.+27*ramp(t,20.7,22.9,lin)),1.06+.10*ramp(t,20.7,22.9,lin),(1000,470),.8-1.2*ramp(t,20.7,22.9,lin));f=screen(f,np.exp(-np.abs(_gx()-1090)/80)[...,None]*hx('#cfe8ff')*(.12+.12*pulse(t,21.84,1.)));return f+dust(140,8,tuple(hx('#dfeeff')),(1.4,5.),(-14,-40)).draw(t,.35)
# ---------- 12: she has known all along
@one
def smile():p=Pic('fade',1920,keep=True);return p,Rig3(p).near('fade',lambda t:(36*math.sin((t-23.2)*1.1),8*math.sin(t*1.2))).turn([(620,-60),(1300,-60),(1260,520),(1000,620),(760,540)],(990,760),lambda t:2.2*math.sin((t-22.5)*1.7),90).wave([(560,200),(740,200),(740,560),(560,560)],(720,60),20,2.5,2.4,34,0.).wave([(1240,0),(1620,0),(1620,560),(1300,560)],(1220,60),26,2.6,2.6,50,.3)
def s_smile(t):
    p,r=smile();q=ramp(t,22.1,24.9,lin);f=lay(p,(985,330),(1090,500),1.84+.12*q,-2.2+2.6*q,r(t))[...,:3];f=np.clip(f,0,1)**1.45*np.array([.93,.93,.98],F32);f=screen(f,radial((300,200),1000,1.3)*hx('#ffd0a0')*.22+radial((1750,900),900,1.4)*hx('#ff9fc0')*.16);R=np.random.default_rng(5);m=new()
    for i in range(16):
        x,y,a=R.uniform(60,1860),R.uniform(60,1020),R.uniform(22.8,24.4);v=max(0,1-abs(t-a)/.45)
        if v>0:star4(m,(x,y),(30+40*R.uniform())*v,v*.9)
    f=glow(f,m,hx('#fff2d0'),8,.9);f=leaves(2).draw(f,t*.6,.9);return screen(f,dust(280,21,tuple(hx('#fff0d0')),(1.4,5.),(80,-34)).draw(t,.5))
# ---------- 13: the music stops; two star signs, one line
@one
def grains():
    im=s_smile(24.2);l=cv2.resize(1-im.mean(2).clip(0,1),(480,270),interpolation=cv2.INTER_AREA).clip(.02,1)**1.6;r=np.random.default_rng(2);n=5600;k=r.choice(l.size,n,p=(l/l.sum()).ravel());S0=np.stack([k%480*4+r.uniform(0,4,n),k//480*4+r.uniform(0,4,n)],1);Q1,Q2=place(PLE,14,470,(430,430)),place(SC,-128,900,(1290,560))
    def lines(Q,L,m):G=[(Q[a],Q[b]) for s in L for a,b in zip(s,s[1:])];w=np.array([np.hypot(*(b-a)) for a,b in G]);i=r.choice(len(G),m,p=w/w.sum());u=r.uniform(0,1,m)[:,None];return np.array([G[j][0] for j in i])*(1-u)+np.array([G[j][1] for j in i])*u+r.normal(0,1.6,(m,2))
    T=np.vstack([lines(Q1,PP,n//3),lines(Q2,SP,n-n//3)]);S0=S0[np.argsort(S0[:,0]+r.normal(0,260,n))];return S0,T,np.stack([r.uniform(.35,.75,n),r.uniform(.65,.92,n),np.ones(n)],1).astype(F32),r.uniform(0,1,(n,5)),Q1,Q2
def signs(f,t,Q1,Q2,g,k):
    m=new();sign(m,Q1,PP,g,1.5,7,.85);sign(m,Q2,SP,g,1.5,7,.85);f=glow(f,m,BLUE,10,.9*g) if g>0 else f
    if k>0:n=new();A,B=Q1['A'],Q2['l'];poly(n,[(A[0]*(1-u)+B[0]*u,A[1]*(1-u)+B[1]*u-150*math.sin(u*math.pi)) for u in np.linspace(0,1,50)],k,2.4);f=glow(f,n,GOLD,14,1.2)
    return f
def night(t,z,v=1.):return screen(grad(hx('#070b26'),hx('#241c44'),90),sky(900,3,(1.,9.)).draw((0,0,z),t,v=v))
@one
def bow():p=Pic('bow',1920);return p,Rig(p).turn([(440,100),(860,100),(860,520),(620,560),(440,480)],(640,640),lambda t:1.5*math.sin(t*1.1),60).wave([(340,320),(520,320),(520,560),(340,560)],(520,450),16,1.4,2.,22).turn([(1100,140),(1560,140),(1540,560),(1240,600),(1100,520)],(1330,660),lambda t:1.5*math.sin(t*1.05+2),60).wave([(1440,220),(1720,220),(1720,1100),(1560,1100),(1460,560)],(1450,240),30,1.8,2.6,36,0.)
@one
def night_bow():
    """the two of them, taken out of the white light"""
    p=Pic('bow',1920);c=(p.m[0][...,:3]/np.maximum(p.al[...,None],.02)).clip(0,255)/255;l=c.mean(2,keepdims=True);c=(l+(c-l)*1.7).clip(0,1)**2.1*np.array([.80,.80,.92],F32)*1.05;al=np.clip((p.al-.35)/.5,0,1);p.al=al;p.set(c*255,al);return p
def s_stars(t):
    S0,T,C,R,A1,A2=grains();u=t-.62;f=night(t*.6,(t-24)*.06);q=np.clip((u-23.55-R[:,0]*.30)/(.80+.25*R[:,1]),0,1);q=q*q*q*(q*(q*6-15)+10);w=np.sin(q*math.pi);X=(S0[:,0]*(1-q)+T[:,0]*q+w*(110+150*R[:,2])*np.cos(R[:,3]*6.3+q*3)+w*70)*U;Y=(S0[:,1]*(1-q)+T[:,1]*q+w*(80+120*R[:,2])*np.sin(R[:,3]*6.3+q*3)-w*70)*U;b=np.zeros((H,W,3),F32);k=(X>1)&(Y>1)&(X<W-2)&(Y<H-2);v=(np.clip((u-23.5)*4,0,1)*(1.1-.62*q)*(.5+.5*R[:,4]))[:,None]*(1-ramp(t,25.3,25.75));mix=(q**3)[:,None];up=ramp(t,25.45,26.5,bez(.45,0,.2,1))
    if v.max()>0:splat(b,X[k],Y[k],((C*(1-mix)+BLUE*mix)*v)[k].astype(F32)*max(U*U,.3)*1.3);f=screen(f,np.minimum(1.2,b*1.5+gb(b,2.2)*6+gb(b,9)*20))
    B1,B2=place(PLE,14,300,(330,190)),place(SC,-128,520,(1540,210));Q1,Q2=[{k:P[k]*(1-up)+G[k]*up for k in P} for P,G in((A1,B1),(A2,B2))];f=signs(f,t,Q1,Q2,ramp(t,25.0,25.45,soft),ramp(t,25.12,25.56,bez(.5,0,.25,1)));h=pulse(t,25.54,1.5);f=screen(f,radial((960,470),420,1.3)*GOLD*(.34*up+.40*h));m=new();k=ramp(t,25.52,27.0,out)
    if 0<k<1:ring(m,(960,430),80+1050*k,1,3.5*(1-k)+.8,0,.8*(1-k));f=glow(f,m,GOLD,12,1.)
    x=ramp(t,25.50,26.35,io)
    if x>0:
        q=ramp(t,25.5,27.6,out);p,r=bow();o=fig(night_bow(),'bow',(930,430),(960,690-32*q),1.50+.05*q,0,r(t),-90,rim=hx('#ffdf9c'),dark=hx('#2c2a66'),k=.5,w=10,r=1.2);rim=np.clip(gb(o[...,3],7)*(1-o[...,3])*2,0,1)[...,None];f=over(screen(f,rim*hx('#ffd9b0')*.5*x),o*x)
    f=screen(f,dust(240,33,tuple(hx('#ffe0a0')),(1.4,5.),(16,-26)).draw(t,.6));f=tell(f,t,25.75,26.5,28.2,'found you',(960,860),WHT,200,'m',.9);n=new();word(n,'Re:ZERO official art, Shinichirou Otsuka   footage @gullijayo   song: limerence',(960,1046),'serif',30,1,ramp(t,26.2,26.6),2,'m');f=f*(1-np.clip((_gy()-930)/110,0,1)[...,None]*.8*ramp(t,26.0,26.5));return ink(f,n,WHT)*(1-ramp(t,26.95,27.55))
SHOT=[s_map,s_hold,s_you,s_mine,s_give,s_eye,s_empty,s_blank,s_wait,s_ghost,s_tears,s_near,s_smile,s_stars]
# my own words for what each line means: written with the voice (first word, last word, gone), place, colour
INKY=hx('#20262b')
SAY=[(1.60,3.15,3.80,"don't let me go again",(1800,1000),WHT,'r'),(3.86,4.60,5.12,'only you',(90,1000),WHT,'l'),(5.24,6.10,6.50,'my one master',(1800,1000),WHT,'r'),(6.62,7.60,8.10,'take my heart',(960,1010),WHT,'m'),(8.14,8.98,9.46,'and the rest of me',(960,1010),WHT,'m'),(9.60,10.60,11.00,'is it not enough?',(80,1000),DK,'l'),(11.16,12.00,12.40,"I'm all empty",(70,250),INKY,'l'),(12.52,13.40,13.92,'say something',(1800,1000),INKY,'r'),(14.46,15.10,15.62,'400 years, still waiting',(1800,1000),WHT,'r'),(15.72,16.50,16.98,'with pieces of you',(1800,1000),WHT,'r'),(17.10,18.10,18.95,'only a ghost',(1800,190),hx('#3c1a10'),'r'),(19.72,20.70,21.06,"don't pretend",(1800,1000),WHT,'r'),(21.16,21.90,22.44,'I can see you',(130,800),hx('#2a2f3a'),'l'),(22.66,23.40,24.40,'it was you',(64,210),hx('#6a2a44'),'l'),(23.36,23.95,24.40,'all along',(120,350),hx('#6a2a44'),'l')]
def fade(c,d0,d1,k=.03):return (c-d0,c+d1,lambda t,a,b:(lambda q:a*(1-q)+b*q+k*math.sin(q*math.pi))(ramp(t,c-d0,c+d1,io)),'mix')
TRANS={1:fade(1.56,.34,.44),2:fade(3.74,.34,.22),3:iris(5.14,4.92,5.74,(960,520)),4:fade(6.46,.34,.30),5:fade(9.44,.34,.30,.10),6:fade(11.02,.32,.26,.06),7:fade(12.34,.30,.30),8:fade(13.96,.36,.12,0),9:fade(16.94,.34,.26),10:fade(19.52,.28,.30),11:fade(21.04,.26,.30),12:fade(22.50,.32,.36,.08),13:fade(24.45,.40,.42)}
# time, seconds before / after, zoom before / after: a small breath of the camera from scene to scene
MOVE=[(c,.55,1.0,1.05,.965,0,0,0) for c in(1.56,3.74,6.46,9.44,11.02,12.34,16.94,19.52,21.04,22.50)]
def pose(t):
    """size, place and turn of the camera: a slow drift that never stops, plus the moves"""
    e=1-ramp(t,26.,27.4);z=1.022+.010*math.sin(t*.55);x,y,r=8*math.sin(t*.6+1)*e,5*math.sin(t*.75)*e,.28*math.sin(t*.42)*e
    for c,a,b,zo,zi,dx,dy,ro in MOVE:
        if c-a<t<c:p=((t-c+a)/a)**3;z*=zo**p;x-=dx*p;y-=dy*p;r+=ro*p
        elif c<=t<c+b:p=(1-(t-c)/b)**5;z*=zi**p;x+=dx*p;y+=dy*p;r-=ro*p
    c,s=z*math.cos(math.radians(r)),z*math.sin(math.radians(r));return np.array([[c,-s,(960+x-c*960+s*540)*U],[s,c,(540+y-s*960-c*540)*U]])
def shoot(f,t):
    """the camera with a real shutter: as many exposures as the speed needs"""
    A,B=pose(t-.45/FPS),pose(t+.45/FPS);K=np.array([[0,0,1],[W,0,1],[0,H,1],[W,H,1],[W/2,H/2,1]]).T;d=float(np.abs(A@K-B@K).max());n=int(np.clip(math.ceil(d/(5*U+1)),1,44));o=0
    for j in range(n):o=o+cv2.warpAffine(f,pose(t+((j+.5)/n-.5)*.9/FPS),(W,H),flags=cv2.INTER_CUBIC if n==1 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    return np.maximum(o/n,0)
LOOK=[(0.,'#0a1238','#e8f0ff',.35,.10,1.),(1.7,'#2c0e20','#ffe2b8',.45,.16,1.),(3.9,'#1c1440','#fff0d8',.45,.18,1.05),(5.4,'#3a1420','#ffe8c0',.45,.14,1.04),(6.7,'#140a26','#ffe6cc',.40,.14,1.04),(9.6,'#10281c','#fffbe8',.35,.14,1.04),(11.2,'#141a30','#fffdf8',.25,.10,1.),(12.6,'#101c30','#fff2e4',.35,.14,.96),(14.1,'#101a48','#fff0d8',.40,.14,1.04),(17.1,'#301018','#ffeec4',.35,.12,1.03),(19.7,'#141444','#e4f2ff',.45,.16,1.),(21.2,'#0c1a34','#fff2e6',.4,.14,.96),(22.7,'#301830','#fff4ee',.35,.12,1.04),(24.7,'#080c30','#fff0d0',.38,.14,1.04)]
def tone_at(t):
    """the colours of the moment; they flow into each other"""
    P=[(a,hx(b),hx(c),d,e,g) for a,b,c,d,e,g in LOOK];i=max(k for k,q in enumerate(P) if q[0]<=t+1e-9);A=P[i]
    if i+1<len(P) and t>P[i+1][0]-.35:q=ramp(t,P[i+1][0]-.35,P[i+1][0]);B=P[i+1];return [x*(1-q)+y*q for x,y in zip(A[1:],B[1:])]
    return A[1:]
FAST=[(5.0,5.7,2),(14.55,15.45,7),(7.48,8.08,5)]
def raw(t):
    n=len(SHOT);k=max(i for i in range(n) if CUT[i]<=t+1e-9);f=None
    for i in(k,k+1):
        T=TRANS.get(i)
        if T and T[0]<=t<T[1]:f=T[2](t,SHOT[i-1](t),SHOT[i](t));break
    f=SHOT[k](t) if f is None else f
    for a,e,b,s,at,c,an in SAY:f=tell(f,t,a,e,b,s,at,c,150,an,0. if c.mean()<.5 else .6)
    return f
def frame(i):
    t=i/FPS;n=max([1]+[k for a,b,k in FAST if a<=t<b]);n=min(n,2) if U<.6 and not os.environ.get('FINE') else n;f=raw(t) if n==1 else sum(raw(min(END-1e-3,max(0,t+((j+.5)/n-.5)*.8/FPS))) for j in range(n))/n
    w=lambda a,b:ramp(t,a-.2,a+.2)*(1-ramp(t,b-.2,b+.2));br=max(w(9.44,13.9),w(22.5,24.4));return finish(haze(grade(shoot(np.clip(f,0,1.6),t),*tone_at(t)),.16-.06*br),i,.22-.10*br,.90+.03*br,.35,.85-.45*br,.012)
if __name__=='__main__':
    o=sys.argv[1];a,b,s=[int(x) for x in sys.argv[2:5]];os.makedirs(o,exist_ok=True)
    for i in range(a,min(b,N-1)+1,s):
        p=f'{o}/{i:05d}.png'
        if not os.path.exists(p):cv2.imwrite(p,(frame(i)*255+.5).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])
