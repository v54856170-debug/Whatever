"""MIZAR & ALCOR: two stars that travel together.   python edit.py OUTDIR first last step      (FPS and U in the environment)
Original characters (chars.js), moved as puppets (actor.py); shots cut to the beat of the song, 80.7 a minute."""
import sys,functools;from kit import *;from kit import _gx,_gy;from actor import Actor,blink,ORDER
FPS=float(os.environ.get('FPS','30'));END=27.6;N=round(END*FPS);one=functools.lru_cache(None);A=one(lambda:Actor('mizar'));B=one(lambda:Actor('alcor'))
CUT=[0,1.56,3.81,5.32,7.55,9.08,10.57,12.06,13.56,15.07,16.58,18.05,19.56,21.06,22.56,24.07,25.52,END]
OR,TEAL,DK,CREAM,RED,NIGHT,BLUE,GOLD=map(hx,('#f0813c','#2a9189','#141a3c','#fff6e8','#ff3b46','#05071a','#a9c8ff','#ffd76e'))
# the Plough: right ascension, declination; the middle star of the handle is the pair
D_=dict(a=(165.93,61.75),b=(165.46,56.38),g=(178.46,53.69),d=(183.86,57.03),e=(193.51,55.96),z=(200.98,54.93),h=(206.89,49.31));LN=['abgdezh','da']
def plough(size,at,rot=0.):
    r=math.radians(rot);P={k:np.array([-(x-186)*math.cos(math.radians(y)),-(y-56)]) for k,(x,y) in D_.items()};P={k:np.array([v[0]*math.cos(r)-v[1]*math.sin(r),v[0]*math.sin(r)+v[1]*math.cos(r)]) for k,v in P.items()};X=[v[0] for v in P.values()];s=size/(max(X)-min(X));c=np.mean(list(P.values()),0);return {k:(v-c)*s+np.array(at) for k,v in P.items()}
sky=one(lambda n,s,d:Stars(n,s,d));dust=one(lambda *a:Dust(*a))
def night(t,z=0.,top='#0a1038',low='#3a2c66',v=1.):return screen(grad(hx(top),hx(low),90),sky(900,3,(1.,9.)).draw((0,0,z),t,v=v))
def hills(f,t,x=0.,y=0.,C=('#232a5e','#18204c','#0c1233')):
    for i,c in enumerate(C):X=_gx()+x*(.25+.35*i);h=770+92*i+y*(.3+.35*i)+(60-10*i)*np.sin(X/(330-60*i)+i*2.1)+(22)*np.sin(X/(131-20*i)+i);m=np.clip((_gy()-h)*U+.5,0,1)[...,None];f=f*(1-m)+hx(c)*m
    return f
def s1(t):
    Q=plough(1250,(960,520),-8);z=kf(t,(0,.90),(1.02,1.08,soft),(1.60,30,bez(.8,0,.7,.35)));c=kf(t,(0,(960.,540.)),(.25,(960.,540.)),(1.28,tuple(Q['z']),io));P={k:np.clip((v-np.array(c))*z+(960,540),-9000,9000) for k,v in Q.items()};f=screen(flat(NIGHT)+radial((960,560),950,1.6)*hx('#18235c')*.8,sky(900,3,(1.,9.)).draw((c[0]*.0005,0,t*.12+(z-.9)*.5),t,v=ramp(t,-.1,.5)));m=new();sign(m,P,LN,ramp(t,.10,1.05,bez(.5,0,.2,1)),1.8,8);k=ramp(t,.90,1.22,out)
    if k>0:
        p=P['z'];s=min(z,4);ring(m,p,(36+14*k)*s,k,1.5,-60);ring(m,p,(62+28*k)*s,k,1.2,120,.6,24);cv2.circle(m,(int((p[0]+17*s)*U*16),int((p[1]-9*s)*U*16)),int(4*s**.6*U*16),float(k),-1,cv2.LINE_AA,4)
        if z<4:poly(m,[(p[0]+66*s,p[1]-66*s),(p[0]+120*s,p[1]-112*s),(p[0]+120*s+330,p[1]-112*s)],k,1.4,.9);word(m,'Mizar  &  Alcor',(p[0]+124*s,p[1]-112*s-16),'thin',46,k,.95,3)
    f=glow(f,m,BLUE,12,.95*ramp(t,.02,.2));return screen(f,radial(tuple(P['z']),30*z**1.25,1.2)*hx('#d6e4ff')*ramp(t,.75,1.2)*1.1)
def s2(t):
    q=kf(t,(1.5,0.),(2.7,1.,bez(.45,0,.12,1)));d=ramp(t,2.4,3.9,lin);f=night(t,t*.05);f=screen(f,radial((1400,250),620,1.3)*hx('#8fb2ff')*.35);m=new();ring(m,(1400,250),150,q,2,t*20,.8);ring(m,(1400,250),186,q,1.3,-t*30,.5,36);f=glow(f,m,BLUE,10,.7);f=hills(f,t,-240*(1-q)+50*d,150*(1-q));z=1.62-.62*q+.04*d
    f=over(f,A()(t,(620-20*d,1010+330*(1-q)),z,-1.5,-5+7*q+1.5*math.sin(t*1.6),-.2+.95*q,-.75*q,blink(t,2.42),(.5*q,-.8*q),wind=1.7));f=screen(f,dust(260,5,tuple(hx('#bfe9ff')),(1.,3.),(230,-26)).draw(t,.45));k=ramp(t,2.35,3.3,out);m=new()
    if k>0:
        x=1130;word(m,str(int(round(83*ramp(t,2.35,3.05,bez(.3,0,.25,1))))),(x,600),'thin',240,1,ramp(t,2.35,2.6));word(m,'light years',(x+275,600),'pen',138,ramp(t,2.8,3.3,soft));poly(m,[(x,646),(x+640,646)],k,2)
        for i in range(33):
            if i/32<=k:poly(m,[(x+20*i,646),(x+20*i,646+(26 if i%8==0 else 12))],1,1.4,.85)
        word(m,'and one light I know',(x+2,712),'serif',36,ramp(t,2.75,3.35,soft),.9,6);f=f*(1-gb(m,20)[...,None]*.3)
    return ink(f,m,WHT,.97)
LB=one(lambda:[(r.uniform(-140,1920),r.uniform(-60,1080),r.choice([60,90,130,190,250]),r.uniform(0,6.3),r.uniform(.6,1.)) for r in [np.random.default_rng(8)] for _ in range(120)])
def s3(t):
    T=[3.81,4.18,4.55,4.80,4.99];k=max([0]+[i for i,x in enumerate(T) if t>=x]);u=t-T[k];l=ramp(t,3.72,4.,out);p=1+.55*pulse(t,T[k],.22);f=flat(BLK)+boxes(LB(),t)*hx('#b9c6f0')*.5*l*np.clip(R_/900,.12,1)[...,None]*p+rays(t)*hx('#cfdcff')*l*p+radial((960,470),430,1.5)*hx('#e6edff')*.75*l*p
    P=[(A,dict(yaw=-.9,head=-8),1.15),(B,dict(yaw=.9,head=9),.95),(A,dict(yaw=.8,pitch=-.7,head=10),1.3),(B,dict(yaw=-.8,pitch=.6,head=-9),1.2),(A,dict(yaw=0.,head=0),1.05)][k];z=P[2]*(1+.16*math.exp(-u*9)+.10*u)*(1+.05*k);o=P[0]()(t,(960,540+390*z),z,(-1)**k*2.2*math.exp(-u*7),wind=1.5,**P[1]);q=ramp(t,5.02,5.28,inn);f=over(f,tone(o,BLK,1-.85*q));m=new()
    for j in range(3):ring(m,(960,470),330+130*j+420*ramp(u,0,.9,out),1,1.3,j*70,.32,(0,36,0)[j])
    f=glow(f,m*(o[...,3]<.4),WHT,8,.6);f=cap(f,t,3.95,4.86,'side by side',(90,900),WHT,132,g=.7);f=cap(f,t,4.40,5.15,'never close',(1340,250),WHT,132,g=.7);return f+q*2.2
def s4(t):
    a=kf(t,(5.26,1.),(5.72,0.,bez(.12,.85,.25,1)));z=.98+.05*ramp(t,5.6,7.6,lin)+.10*(1-ramp(t,5.26,5.8,out))+.035*pulse(t,6.78,.3);R=kf(t,(6.74,0.),(7.12,1450.,out));f=grad(hx('#fdfdff'),hx('#dfe7f7'),70);c=(960,500);m=new()
    if R>0:e=np.clip((R-np.hypot(_gx()-c[0],_gy()-c[1]))*U+.5,0,1)[...,None];f=f*(1-e)+grad(GOLD,OR,60)*e
    k=ramp(t,5.45,6.3,out);ring(m,c,410*(.7+.3*k),k,2,-120+t*14,.8);ring(m,c,452*(.7+.3*k),k,1.4,60-t*22,.6,40);ring(m,c,610,ramp(t,5.6,6.6,out),1.2,200,.3)
    for i in range(12):x=math.radians(i*30+t*14);poly(m,[(c[0]+math.cos(x)*472,c[1]+math.sin(x)*472),(c[0]+math.cos(x)*(500+26*(i%3==0)),c[1]+math.sin(x)*(500+26*(i%3==0)))],k,1.6,.7)
    f=ink(f,m,DK if R<900 else WHT,.62);g=t>6.78;h=kf(t,(6.7,0.),(6.84,1.,out),(7.2,.6));o=B()(t,(1370+1250*a,1000),z,3*a,-7-5*h+math.sin(t*2),-.85,.1,blink(t,6.15),(-1,.1),'open' if g else 'smile','happy' if g else None);s=A()(t,(550-1250*a,1010),z,-3*a,7+5*h+math.sin(t*2+1),.85,-.05,blink(t,6.0),(1,-.1),'open' if g else 'smile','happy' if g else None,wind=1.2);al=np.maximum(o[...,3],s[...,3]);sh=gb(np.roll(al,(round(16*U),round(10*U)),(0,1)),22)[...,None]*.26;f=f*(1-sh)+hx('#2a2c50')*sh;f=over(over(f,s),o);h=pulse(t,6.80,.35)
    if h>.02:
        n=new()
        for i in range(10):x=math.radians(i*36);r0,r1=60+230*(1-h),120+300*(1-h);poly(n,[(960+math.cos(x)*r0,300+math.sin(x)*r0),(960+math.cos(x)*r1,300+math.sin(x)*r1)],1,6,h)
        f=ink(f,n,WHT)
    return cap(f,t,5.85,7.5,'there you are',(960,170),DK if t<6.8 else WHT,150,anchor='m')
def s5(t,base=None):
    w=2300;x0=kf(t,(7.42,w),(7.78,-w*.12,glide));x1=kf(t,(8.14,w),(8.46,980.,glide),(8.62,960.),(8.94,470.,glide),(9.02,470.),(9.16,-900.,inn));x2=kf(t,(8.6,w),(8.94,900.,glide),(8.98,885.),(9.12,-900.,bez(.7,0,.5,1)));f=base if base is not None else flat(DK);X=_gx()+.17*(_gy()-540);E=lambda x:np.clip((X-x)*U*.98+.5,0,1)[...,None]
    def pan(f,x,xr,bg,o,ed=9):e=E(x);e=e*(1-E(xr)) if xr<w else e;s=E(x-ed)*(1-E(x));sh=np.clip(1-(x-X)/90,0,1)[...,None]*(X<x)[...,None]*.45;f=f*(1-sh);f=f*(1-e)+over(bg,o)*e;return f*(1-s)+s
    def bgs(k,c1,c2,cx):n=new();[star4(n,(cx+dx,dy),r,1.,t*.6+i) for i,(dx,dy,r) in enumerate(((-330,240,90),(330,180,60),(300,820,110)))];return ink(flat(hx(c1))+pat(k,t,hx(c2)-hx(c1))*.7,gb(n,1.5),WHT,.7)
    if x0<w-60 and x1>-300:cx=(max(x0,0)+min(x1,1920))/2 if x1<1920 else 960;q=x0+w*.12;f=pan(f,x0,x1,bgs(0,'#1f7d7b','#2a9a90',cx),A()(t,(cx+q*.35,1000),1.05,0,kf(t,(7.45,14.),(7.8,-7.,glide),(8.1,5.),(9.2,-3.)),kf(t,(7.45,.9),(7.8,-.5,glide),(9.,.3)),0,mouth='open',eyes='happy' if t>7.8 else None))
    if x1<w-60:cx=(x1+min(x2,1920))/2;q=max(0,x1-980);f=pan(f,x1,x2,bgs(1,'#d9652c','#f0924e',cx),B()(t,(cx+q*.35,1000),1.05,0,kf(t,(8.18,-14.),(8.45,7.,glide),(9.2,-2.)),kf(t,(8.18,-.9),(8.5,.5,glide),(9.2,0.)),0,blink(t,8.55),(.4,-.2),'open'))
    if x2<w-60:u=ramp(t,8.90,9.14,bez(.75,0,.8,.6));cx=(max(x2,0)+1920)/2;q=max(0,x2-900);z=1.05*(1+u*2.6);f=pan(f,x2,w*9,bgs(2,'#5a4a9c','#7b69c4',cx),A()(t,((cx+q*.35)*(1-u)+(960-90*z)*u,1000*(1-u)+(540+228*z)*u),z,0,6*(1-u),.3*(1-u),0,1.,(0,0)))
    return f
Z=one(lambda:{k:Pic('zoom_'+k,430,raw=True) for k in('face','white','iris','lash','locks','hair')})
def s6(t):
    p=Z();u=ramp(t,10.2,10.6,bez(.7,0,.9,.55));z=kf(t,(9.,9.5),(9.62,5.6,glide),(10.3,6.3,lin))*(1+u*14);c=kf(t,(9.,(290.,134.)),(9.62,(278.,120.),glide),(10.25,(283.,124.),lin),(10.5,(290.,132.)));r=kf(t,(9.,-9.),(9.7,-2.,out),(10.6,3.));at=(960,540);o=np.zeros((H,W,4),F32);b=1+.10*pulse(t,10.08,.5);a=lambda k,pv=c,zz=z:lay(p[k],pv,at,zz,r);f=flat(hx('#ffeadd'));f=over(f,a('face'));wh=a('white');f=over(f,wh);ir=lay(p['iris'],(290+(c[0]-290)/b,134+(c[1]-134)/b),at,z*b,r);f=over(f,ir*wh[...,3:]);f=over(f,a('lash'));f=over(f,a('locks',(c[0]+2*math.sin(t*2.4),c[1])));f=over(f,lay(p['hair'],(c[0]-1.5+2.5*math.sin(t*1.9),c[1]+2),at,z*1.04,r))
    e=(960+(290-c[0])*z,540+(134-c[1])*z);gm=(ir[...,3]*wh[...,3])[...,None];f=screen(f,sky(420,9,(1.,5.)).draw((0,0,t*1.3),t)*gm*1.6+gm*radial((e[0],e[1]+14*z),30*z,2.)*hx('#7dffe6')*(.12+.6*pulse(t,10.08,.4)));f=screen(f*.94,radial((200,120),1000,1.3)*hx('#ffb35c')*.26);m=new();k=ramp(t,9.45,10.05,out)
    if u<.25:ring(m,e,58*z*(1.25-.25*k),k,1.8,-t*40,.8);ring(m,e,68*z*(1.3-.3*k),k,1.5,t*30,.6,48);f=glow(f,m*(1-u*4),hx('#d8fff6'),9,.8)
    return cap(f*(1-u**3),t,9.55,10.35,'I see you',(110,990),DK,150)
INK=one(lambda:np.random.default_rng(12).uniform(0,1,(26,5)))
TR=[[(486,722),(478,770),(496,820),(528,862)],[(714,722),(722,770),(704,820),(672,862)]]
def tears(f,act,t,K,c='#8fd0ff',per=1.1):
    m=new();g=new()
    for i,P in enumerate(TR):
        Q=np.array([act.pt(p,t,**K) for p in P]);L=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]
        for s in(0.,.55):e=((t+i*.31+s*per)%per)/per;e=e**1.5;poly(m,Q,e,7,.95,max(0,e-.3));x,y=[np.interp(e*L[-1],L,Q[:,j]) for j in(0,1)];cv2.circle(g,(int(x*U*16),int(y*U*16)),int(8*U*16),1.,-1,cv2.LINE_AA,4)
    return ink(ink(f,np.maximum(m,g),hx(c),.9),gb(g,2)*.6,WHT)
def s7(t):
    q=ramp(t,10.45,11.2,out);f=flat(hx('#fbfaf9'))-(noise(21,520,t*.4)[...,None]**2)*.16;m=new()
    for x,y,s,a,b in INK():
        k=ramp(t,10.55+a*.8,10.75+a*.8,out)
        if k>0:cv2.circle(m,(int((60+x*900)*U*16),int((40+y*1000)*U*16)),int((2+26*s**5)*k*U*16),float(.12+.5*b*b),-1,cv2.LINE_AA,4)
    f=ink(f,m,DK);K=dict(at=(1290-60*(1-q)+2*math.sin(t*29),1020),z=1.92-.22*q+.05*ramp(t,11,12.2,lin),r=-1.5,head=kf(t,(10.5,4.),(11.1,-6.,out),(12.1,-9.)),yaw=-.55,pitch=.7);f=over(f,A()(t,open_=.80*blink(t,11.32),gaze=(-.4,.7),mouth='sad',brow=1.,wind=.8,**K));f=tears(f,A(),t,K);return cap(f,t,10.95,11.95,"your light is going out",(60,330),DK,126)
def s8(t):
    q=ramp(t,11.9,13.7,lin);f=grad(hx('#1b2a6b'),hx('#5a86c9'),90);f=screen(f,rays(t*.8,(700,-160))*hx('#a9d8ff')*.5);K=dict(at=(700,1030+6*math.sin(t*1.4)),z=1.95-.20*ramp(t,11.9,12.7,out)-.02*q,r=.6*math.sin(t*1.1),head=5+math.sin(t*2),yaw=.4,pitch=-.2);f=over(f,B()(t,open_=.85*blink(t,12.62),gaze=(.3+.10*math.sin(t*9),-.4),mouth='sad' if t<12.85 else 'open',brow=1.,**K));f=tears(f,B(),t,K,'#d8f0ff');f=f+dust(160,8,tuple(hx('#cfe6ff')),(1.4,5.),(-20,-70)).draw(t,.4);return cap(f,t,12.4,13.5,"then I'll stay close",(1180,480),WHT,134,g=.4)
def s9(t):
    a=kf(t,(13.46,1.),(13.86,0.,glide));dr=(t-13.8)*26;inv=.0 if not 14.32<t<14.70 else 1.;X=_gx()+.42*(_gy()-540);e=np.clip((X-960)*U*.92+.5,0,1)[...,None];Q=plough(760,(0,0),-8);z=1.12+.05*ramp(t,13.8,15.1,lin)
    def half(act,cx,cy,c1,c2,bg,s,at,K):
        o=duo_(act(t,(cx,cy),z,**K),*(c1,c2) if not inv else (c2,c1));n=new();f=bg if not inv else flat(c2);sign(n,{k:v+np.array(at) for k,v in Q.items()},LN,ramp(t,13.8,14.7,out),2.2,8,.8);p=Q['z']+np.array(at);ring(n,p,34,ramp(t,14.2,14.6,out),2.5);return over(ink(f,n,WHT if not inv else c1),o)
    L=half(A(),500-dr,1000+1200*a,hx('#0c3038'),hx('#e4fff8'),grad(hx('#4fbfae'),hx('#15595c'),110),0,(470,240-1200*a),dict(yaw=.7,head=4,gaze=(1,0),open_=blink(t,14.15)));Rr=half(B(),1420+dr,1000-1200*a,hx('#4a1708'),hx('#ffeccb'),grad(hx('#ffb45e'),hx('#b8481c'),110),0,(1450,240+1200*a),dict(yaw=-.7,head=-4,gaze=(-1,0),open_=blink(t,14.15)));f=L*(1-e)+Rr*e;l=new();poly(l,[(960+560*.42,-20),(960-560*.42,1100)],ramp(t,13.5,13.9,out),7);f=ink(f,l,WHT);w=new();k=ramp(t,14.,14.5,soft);word(w,'Mizar',(60,970),'thin',118,k,1,6);word(w,'Zeta UMa   the horse',(76,1030),'serif',32,k,.9,5);word(w,'Alcor',(1860,970),'thin',118,k,1,6,'r');word(w,'80 UMa   the rider',(1850,1030),'serif',32,k,.9,5,'r');f=f*(1-np.clip(gb(w,18)[...,None]*2.6,0,1)*.62*(1-inv));return ink(f,w,DK if inv else WHT)
def s10(t):
    h=pulse(t,15.43,.3)+pulse(t,15.71,.34)+.6*pulse(t,15.07,.3);f=grad(hx('#1a1150'),hx('#5b3fae'),90);f=screen(f,sky(500,31,(1.,6.)).draw((0,0,t*2.2),t));m=new();g=new();q=ramp(t,15.,15.42,out);circle(m,(330,500),400*(.8+.2*q)+40*h,t,q,1.,.9);circle(m,(1590,500),400*(.8+.2*q)+40*h,-t,q,1.,.9)
    for i,s in enumerate((.8,.62,.46)):k=ramp(t,15.43+i*.07,15.8+i*.07,out);circle(g,(960,150-40*i),(300+190*i)*k,t*(1+i*.3),k,.3,.6*(1-ramp(t,16.2,16.6)))
    f=glow(f,g,hx('#a8fff0'),12,1.);f=glow(f,m,hx('#8fe9ff'),16,1.05);j=6*h;o=A()(t,(960+j*math.sin(t*83),1010+j*math.sin(t*97)),1.08+.10*ramp(t,15.,16.7,lin)+.05*h,0,2*math.sin(t*2.6),0,-.3,1.05,(0,-.3),brow=-.8,wind=2.6);rim=np.clip(gb(o[...,3],9)-gb(np.roll(o[...,3],round(14*U),0),9)*.8,0,1)[...,None];f=over(f,o);f=screen(f,rim*o[...,3:]*hx('#9ffcff')*.35);V=np.zeros((H,W,1),F32)
    for t0,y in((15.43,560),(15.71,430)):
        u=pulse(t,t0,.32)
        if u>.02:V+=(np.exp(-np.abs(_gy()-y)/(6+70*u))*u*1.5)[...,None]
    return cap(f+V*hx('#e6fbff'),t,15.75,16.5,'burn a little longer',(960,1010),WHT,140,anchor='m',g=.8)
def s11(t):
    q=ramp(t,16.4,18.3,soft);f=grad(hx('#ffcf8a'),hx('#e0705a'),75);f=screen(f,radial((960,260),900,1.4)*hx('#fff0c0')*.7);m=new();[ring(m,(960,300),260+120*i,q,1.4,t*20*(-1)**i,.6-.12*i,(0,48,0)[i]) for i in range(3)];f=ink(f,m,WHT);z=1.22-.08*q;s=.6*math.sin(t*1.7);f=over(f,B()(t,(1290-24*q,1060),z,2,-13-s,-.6,.35,eyes='lids'));f=over(f,A()(t,(640+24*q,1090),z,-2,13+s,.6,.45,eyes='lids',wind=.7));f=f*np.array([.90,.97,1.03],F32);f=screen(f,dust(240,14,tuple(hx('#ffe2b0')),(1.6,6.),(-46,-30)).draw(t,.7));return cap(f,t,16.85,17.98,'do not fade yet',(960,150),hx('#7a2f2c'),150,anchor='m')
def s12(t):
    v=ramp(t,18.45,19.45,io);h=pulse(t,18.82,.3)+pulse(t,19.19,.3);f=grad(hx('#2c1f52'),hx('#0d0c22'),90)*(1-v)+grad(hx('#7a0f1e'),hx('#16040a'),90)*v;f=screen(f,rays(t*1.4,(960,420))*RED*.6*v);j=7*v;K=dict(at=(960+j*math.sin(t*71),1020+j*math.sin(t*89)),z=1.70+.16*v,head=kf(t,(18.,6.),(18.7,0.,out),(19.6,-6.)),yaw=.2,pitch=.5*v);o=B()(t,open_=.9*blink(t,18.5),gaze=(0,.4),mouth='sad',brow=1.,**K);f=over(f,duo_(o,hx('#1c0510'),hx('#ff8a80'),.8*v));c=(960,470);m=new()
    for i in range(16):
        x=math.radians(i*22.5+9*math.sin(i*7));k=ramp(t,18.5+.03*i,19.3+.015*i,out);P=[(c[0]+math.cos(x+.10*math.sin(n*2.3+i))*r,c[1]+math.sin(x+.10*math.sin(n*2.3+i))*r) for n,r in enumerate(np.linspace(90,1150,9))];poly(m,P,k,2.6,.9)
    f=glow(f,m,RED,14,1.1);f=f*(1-.35*v*np.clip(R_/1000,0,1)[...,None])
    if h>.12:r=np.random.default_rng(int(t*30));[f.__setitem__(slice(y,y+n),np.roll(f[y:y+n],int(d*U*h),1)) for y,n,d in zip(r.integers(0,H-40,9),r.integers(6,round(70*U)+8,9),r.integers(-150,150,9))]
    return cap(f,t,18.25,19.25,"don't let go",(80,560),WHT,150,g=.6)
NV=one(lambda:(lambda r:(r.uniform(0,6.2832,7000),r.power(1.6,7000),r.uniform(0,1,(7000,2))))(np.random.default_rng(4)))
def s13(t):
    a,r,R=NV();x=ramp(t,19.56,20.32,inn);y=ramp(t,20.32,21.2,bez(.05,.75,.2,1));c=(960,540);f=flat(NIGHT)+radial(c,900,1.5)*hx('#4a1030')*.6;h=pulse(t,20.32,.35)+.7*pulse(t,20.69,.3);b=np.zeros((H,W,3),F32);rad=(120+780*r)*(1-x)+6 if t<20.32 else 1500*y*(.15+.85*r)*(.6+.4*R[:,0]);A_=a+(5*x*(1.2-r) if t<20.32 else 6.*(1.2-r)*0+.35*y*(R[:,1]-.5)+5*(1.2-r));X,Y=(c[0]+np.cos(A_)*rad)*U,(c[1]+np.sin(A_)*rad*.92)*U;k=(X>1)&(Y>1)&(X<W-2)&(Y<H-2);C=(OR if t<20.32 else GOLD)*(1-R[:,1:2])+BLUE*R[:,1:2];splat(b,X[k],Y[k],(C*(.5+.5*R[:,:1]))[k].astype(F32)*max(U*U,.3)*(1.2-.5*y));f=screen(f,np.minimum(1.3,b*1.4+gb(b,2.4)*8+gb(b,10)*26));m=new()
    for j,t0 in enumerate((20.32,20.42,20.69)):
        k=ramp(t,t0,t0+.7,out)
        if 0<k<1:ring(m,c,60+1150*k,1,9*(1-k)+1,0,1-k)
    if t<20.32:[ring(m,c,(520-150*i)*(1-x)+14,1,2,t*200*(-1)**i,.8,(0,30,0)[i]) for i in range(3)]
    f=glow(f,m,hx('#ffc890'),14,1.2);f=screen(f,radial(c,40+260*x*(t<20.32)*.3+700*h,1.2)*hx('#fff0d8')*(.5+h))
    if t>20.36:
        for act,sx,yw in((A(),-1,.8),(B(),1,-.8)):f=over(f,tone(act(t,(960+sx*(330+60*y),1150-60*y),.92,0,-sx*6,yw,wind=2.4),hx('#12030c'),1.))
    return zoomblur(f,c,.10*min(1,h))
def s14(t):
    q=ramp(t,20.98,21.45,glide);u=ramp(t,21.74,22.12,glide);f=grad(hx('#0b1d5c'),hx('#2f9bc4'),60);r=np.random.default_rng(6);m=new()
    for i in range(70):y,l,s,o=r.uniform(-300,1380),r.uniform(160,760),r.uniform(2600,5200),r.uniform(0,3200);x=2600-(t*s+o)%3400;poly(m,[(x,y-.22*x+210),(x+l,y-.22*(x+l)+210)],1,r.choice([2,3,6]),r.uniform(.2,.8))
    f=screen(f,(m+gb(m,6)*.8)[...,None]*hx('#d6f6ff')*.75);j=3*math.sin(t*61);K=dict(wind=3.2,brow=-.9);f=over(f,B()(t*1.6,(1370+900*(1-q)-60*u,1030+j-30*u),1.0+.08*u,-7,-4+5*math.sin(t*5),-.35,-.2,1.,(-.6,-.2),'smile' if t<21.8 else 'open',**K));f=over(f,A()(t*1.6,(600-1000*(1-q)+60*u,1070-j),1.06+.08*u,-7,-2+5*math.sin(t*5+1),-.35,-.2,1.,(-.6,-.2),'smile' if t<21.8 else 'open',**K));return cap(f,t,21.5,22.45,'I would find you anywhere',(960,170),WHT,140,anchor='m',g=.5)
def s15(t):
    q=ramp(t,22.4,24.2,lin);f=grad(hx('#fff3dc'),hx('#ffc3b8'),60);f=screen(f,radial((1500,120),1000,1.3)*hx('#ffe0a0')*.5);R=np.random.default_rng(5);m=new()
    for i in range(18):
        x,y,a=R.uniform(60,1860),R.uniform(60,1020),R.uniform(22.6,24.);v=max(0,1-abs(t-a)/.3)
        if v>0:star4(m,(x,y),(30+44*R.uniform())*v,v)
    f=ink(f,gb(m,1.2),hx('#f2a84a'));f=over(f,A()(t,(1080,1030),1.72-.14*ramp(t,22.4,23.2,out),0,-6+9*q+math.sin(t*2.6),-.3+.6*q,-.1,mouth='open' if t>22.95 else 'smile',eyes='happy' if t>22.95 else None,open_=blink(t,22.95),wind=1.5));f=f-dust(300,21,tuple(hx('#ffc98a')),(1.4,5.),(150,-60)).draw(t,.18)*np.array([.9,.5,.1],F32);return cap(f,t,23.0,23.95,'every night',(80,600),hx('#5a2a3c'),160)
@one
def a16():
    im=s15(24.0);l=cv2.resize(1-im.mean(2),(480,270),interpolation=cv2.INTER_AREA).clip(.02,1)**1.6;r=np.random.default_rng(2);n=5200;k=r.choice(l.size,n,p=(l/l.sum()).ravel());S0=np.stack([k%480*4+r.uniform(0,4,n),k//480*4+r.uniform(0,4,n)],1);Q=plough(1180,(960,440),-8);G=[(Q[a],Q[b]) for s in LN for a,b in zip(s,s[1:])];w=np.array([np.hypot(*(b-a)) for a,b in G]);i=r.choice(len(G),n,p=w/w.sum());u=r.uniform(0,1,n)[:,None];T=np.array([G[j][0] for j in i])*(1-u)+np.array([G[j][1] for j in i])*u+r.normal(0,1.8,(n,2));return S0,T,np.stack([r.uniform(.45,.9,n),r.uniform(.65,.92,n),np.ones(n)],1).astype(F32),r.uniform(0,1,(n,5)),Q
def s16(t):
    S0,T,C,R,Q=a16();n=ramp(t,23.75,24.75,io);f=night(t,(t-24)*.1,v=n)*n;q=np.clip((t-23.7-R[:,0]*.45)/(.8+.25*R[:,1]),0,1);q=q*q*q*(q*(q*6-15)+10);w=np.sin(q*math.pi);X=(S0[:,0]*(1-q)+T[:,0]*q+w*(150+190*R[:,2])*np.cos(R[:,3]*6.3+q*3.4))*U;Y=(S0[:,1]*(1-q)+T[:,1]*q+w*(110+150*R[:,2])*np.sin(R[:,3]*6.3+q*3.4)-w*90)*U;b=np.zeros((H,W,3),F32);k=(X>1)&(Y>1)&(X<W-2)&(Y<H-2);v=(np.clip((t-23.7)*4,0,1)*(1.1-.62*q)*(.5+.5*R[:,4]))[:,None];mix=(q**3)[:,None];splat(b,X[k],Y[k],((C*(1-mix)+BLUE*mix)*v)[k].astype(F32)*max(U*U,.3)*1.3);f=screen(f,np.minimum(1.2,b*1.5+gb(b,2.2)*6+gb(b,9)*20));g=ramp(t,24.75,25.2,out);m=new()
    if g>0:sign(m,Q,LN,g,1.6,8,.85);f=glow(f,m,BLUE,10,.9*g)
    k=ramp(t,25.05,25.5,bez(.6,0,.2,1))
    if k>0:n=new();p=Q['z'];ring(n,p,90-46*k,k,2.4);cv2.circle(n,(int((p[0]+20)*U*16),int((p[1]-12)*U*16)),int(5*k*U*16),1.,-1,cv2.LINE_AA,4);f=glow(f,n,GOLD,14,1.2)
    return f
def s17(t):
    q=ramp(t,25.46,27.4,out);Q=plough(1040,(960,285-16*q),-8);h=pulse(t,25.52,.6);f=night(t,.12+(t-25.4)*.05);m=new();sign(m,Q,LN,1,1.6,8,.8);f=glow(f,m,BLUE,10,.9);f=screen(f,radial(tuple(Q['z']),110+500*h,1.2)*GOLD*(.5+h));f=hills(f,t,40*q,-20*q);z=.66-.03*q;f=over(f,B()(t,(1130,1010),z,0,-9,-.45,-.6,blink(t,26.5),(-.4,-.9),'smile',wind=1.4));f=over(f,A()(t,(790,1020),z,0,9,.45,-.6,blink(t,26.4),(.4,-.9),'smile',wind=1.6));m=new()
    for j in range(3):
        k=ramp(t,25.52+j*.07,26.6+j*.1,out)
        if 0<k<1:ring(m,tuple(Q['z']),60+1150*k,1,5*(1-k)+.8,0,1-k)
    f=glow(f,m,GOLD,12,1.2) if m.max()>0 else f;f=screen(f,dust(260,33,tuple(hx('#ffe0a0')),(1.4,5.),(24,-46)).draw(t,.6));return cap(f,t,25.95,27.9,'found you',(1440,800),WHT,170,g=.5)*(1-ramp(t,26.75,27.5))
SHOT=[s1,s2,s3,s4,s5,s6,s7,s8,s9,s10,s11,s12,s13,s14,s15,s16,s17]
TRANS={1:flash(1.56,.10,.34,hx('#eaf2ff')),2:dim(3.81,.26,.0),3:flash(5.32,.05,.26),5:flash(9.08,.05,.12,hx('#c8f5ea'),.5),6:inkblot(10.57,.02,.40,(960,540),(1180,430),5),7:inkblot(12.06,.30,.42,(1190,560),(968,470),11),8:flash(13.56,.05,.22),9:disc(15.07,.06,.34,(960,480),hx('#9feaff')),10:flash(16.58,.14,.55,hx('#fff0e0'),.92),11:melt(18.05,.16,.18,.35),12:flash(19.56,.05,.18,RED,.85),13:flash(21.06,.05,.14,hx('#d0f4ff'),.85),14:flash(22.56,.10,.50,hx('#fffaf0'),1.),16:flash(25.52,.0,.42,hx('#fff2e2'),1.15)}
FAST=[(1.28,1.60,5),(1.6,2.3,3),(5.26,5.5,14),(5.5,5.74,6),(7.42,7.62,20),(7.62,7.8,6),(8.14,8.32,14),(8.32,8.46,5),(8.6,8.78,14),(8.78,8.95,6),(8.95,9.2,20),(9.2,9.62,5),(10.2,10.6,8),(13.56,13.75,14),(13.75,13.86,6),(15.4,15.9,3),(20.2,20.8,3),(20.98,21.2,14),(21.2,21.42,6),(21.42,22.56,3)]
def raw(t):
    k=max(i for i in range(17) if CUT[i]<=t+1e-9)
    if 23.62<=t<24.55:a,b=s15(t),s16(t);q=ramp(t,23.62,24.52,soft);n=noise(77,150,t*.8,4)[...,None];x=(_gx()/1920*.62)[...,None]+n*.75;e=q*1.75-.12;m=np.clip((e-x)/.10,0,1);g=np.clip(1-np.abs(e-x)/.055,0,1)*(1-ramp(t,24.3,24.5));return a*(1-m)+b*m+g*GOLD*.9
    if 7.42<=t<7.8:return s5(t,s4(t))
    for i in(k,k+1):
        T=TRANS.get(i)
        if T and T[0]<=t<T[1]:
            if T[3]=='cut':g=SHOT[k](t);return T[2](t,g,g)
            return T[2](t,SHOT[i-1](t),SHOT[i](t))
    return SHOT[k](t)
def frame(i):
    t=i/FPS;n=max([1]+[k for a,b,k in FAST if a<=t<b]);n=min(n,2) if U<.6 else n;f=raw(t) if n==1 else sum(raw(min(END-1e-3,max(0,t+((j+.5)/n-.5)*.5/FPS))) for j in range(n))/n;h=sum(pulse(t,c,.22)*v for c,v in((6.78,.6),(10.08,.9),(15.43,1.4),(15.71,1.4),(18.82,.8),(19.19,.8),(20.32,1.8),(20.70,1.2),(25.52,1.6)));br=5.3<t<9.1 or 10.7<t<12 or 22.6<t<23.9;return finish(f,i,.16 if br else .20,.90 if br else .94,.6+4*h,.45 if br else .9,.018)
if __name__=='__main__':
    o=sys.argv[1];a,b,s=[int(x) for x in sys.argv[2:5]];os.makedirs(o,exist_ok=True)
    for i in range(a,min(b,N-1)+1,s):
        p=f'{o}/{i:05d}.png'
        if not os.path.exists(p):cv2.imwrite(p,(frame(i)*255+.5).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])
