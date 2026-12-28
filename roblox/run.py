"""A smooth run for an R6 rig: stands, dips, eases into the run, runs, eases out, stands again. Same space and helpers as motion.py (x right, y up, faces -z, studs).
The shapes (how a foot travels through the air, when the body is low and high, twist, arm swing) follow motion capture of a real runner (humanoid3d_run in the open pybullet data), stretched to solid R6 limbs.
A planted foot never slides: it stays on its spot in the world until it lifts. loop(p) is one endless cycle on the spot for Roblox Studio."""
import numpy as np
from motion import R,V,ss,sm,cl,lerp,mat,resp,PARTS,SIZE,wrap
NAME="R6 Run";FPS=24;DUR=8.0;CYC=16/24;TOP=10.8;DUTY=.29     # one cycle = two steps = 16 pictures; top speed in studs/s; part of the cycle a foot is down
# ---------- speed: eased in and out. The road is a whole number of floor tiles long, so the clip loops
T_GO,T_UP,T_DN,T_ST=1.12,2.30,5.55,6.75
HZ=960;TT=np.arange(0,DUR+1/HZ,1/HZ);e1=np.array([ss((t-T_GO)/(T_UP-T_GO)) for t in TT]);e2=np.array([ss((t-T_DN)/(T_ST-T_DN)) for t in TT]);k=e1*(1-e2);LEN=round(k.sum()/HZ*TOP/4)*4;TOP=LEN*HZ/k.sum();v=k*TOP;X=np.cumsum(v)/HZ;X-=X[0];acc=np.gradient(v,1/HZ)
cad=np.where(k>0,(.62+.38*np.sqrt(k)),0)/CYC*np.array([sm(T_GO-.02,T_GO+.10,t)*(1-sm(T_ST-.12,T_ST-.02,t)) for t in TT])
PH=np.cumsum(cad)/HZ;PH=PH-PH[0]
ix=lambda t:int(cl(t*HZ,0,len(TT)-1));at=lambda A,t:float(np.interp(t,TT,A))
# ---------- measured shapes, over one cycle; 0 = the right foot lands
def per(vals,n=4):
    y=np.array(vals,float);N=len(y);c=np.fft.rfft(y)/N;return lambda p:float(c[0].real+2*sum((c[j]*np.exp(2j*np.pi*j*p)).real for j in range(1,n+1)))
rot=lambda a,s=1:a[-s:]+a[:-s]
BOB=per(rot([.78,.77,.77,.79,.81,.84,.87,.88,.89,.89,.84,.80]*2),4);BM=.826
ARM=per(rot([25.7,44.4,64.6,83.0,95.9,103.5,106.3,101.1,89.4,74.9,59.1,43.5,25.6,7.8,-5.4,-15.6,-22.9,-27.1,-29.8,-29.4,-25.4,-18.7,-9.6,8.0]),3)
TW=per(rot([-3.1,-7.3,-9.4,-8.7,-4.5,2.0,5.5,6.7,6.3,5.2,5.6,6.9,3.1,7.3,9.4,8.7,4.5,-2.0,-5.5,-6.7,-6.3,-5.2,-5.6,-6.9]),1);TWM=max(abs(TW(i/50)) for i in range(50))
# the foot in the air: how far it has come (0 = where it lifted, 1 = where it lands; it trails first and reaches past the spot last), and how high it is
SU=np.linspace(0,1,13);SP=np.array([0,-.10,-.13,-.04,.17,.43,.69,.90,1.05,1.13,1.14,1.08,1.0]);SH=np.array([0,.27,.58,.84,.97,.95,.80,.62,.46,.34,.24,.12,0])
def cat(xs,ys,u,m0,m1):
    h=xs[1]-xs[0];i=min(int(u/h),len(xs)-2);f=u/h-i;m=lambda j:m0*h if j==0 else m1*h if j==len(xs)-1 else (ys[j+1]-ys[j-1])/2;a,b=ys[i],ys[i+1];return (2*f**3-3*f*f+1)*a+(f**3-2*f*f+f)*m(i)+(-2*f**3+3*f*f)*b+(f**3-f*f)*m(i+1)
# ---------- every step: when a foot lifts, when it lands, where it stands
def steps(off):
    ph=PH-off;out=[];n0=int(np.floor(ph[0]))-1
    for n in range(n0,int(np.floor(ph[-1]))+3):
        lift=np.searchsorted(ph,n+DU(n,ph));land=np.searchsorted(ph,n+1)
        if lift<len(ph) and lift>0:out.append((min(lift,len(ph)-1),min(land,len(ph)-1),land>=len(ph)))
    return out
def DU(n,ph):       # slow steps keep the foot down longer
    i=min(np.searchsorted(ph,n+.3),len(ph)-1);return lerp(.62,DUTY,cl(k[i]**.7))
OFF={'R':.60,'L':.10};SX={'R':.5,'L':-.5}
def track(s):
    st=[];pos=0.
    for a,b,end in steps(OFF[s]):
        if end:break
        du=DU(np.floor(PH[b]-OFF[s]+1e-6),PH-OFF[s]);S_=v[b]*du/max(cad[b],1e-3)*(1 if v[b]>0 else 0);new=X[b]+.47*min(S_,2.3)
        if new<=pos+.02:continue
        st.append([a,b,pos,new]);pos=new
    # the last two steps bring the feet under the body
    end=X[-1];st=[q for q in st if q[0]/HZ<T_ST-.18]
    if abs(st[-1][3]-end)>.02:
        a=max(st[-1][1]+int(.10*HZ),int((T_ST-(.16 if s=='R' else -.10))*HZ));st.append([a,a+int(.30*HZ),st[-1][3],end])
    return st
FT={s:track(s) for s in'RL'}
def foot(s,t):
    i=t*HZ;z=0.;y=0.;w=0.
    for a,b,z0,z1 in FT[s]:
        if i>=b:z=z1;continue
        if i<=a:break
        u=(i-a)/(b-a);kk=cl((z1-z0)/6.);T_=(b-a)/HZ;Xi=np.interp(i,np.arange(len(X)),X);r0,r1=z0-X[a],z1-X[b];D=max(r1-r0,1e-3)
        big=cl((D-.6)/1.4);sp=lerp(ss(u),cat(SU,SP,u,-v[a]*T_/D,-v[b]*T_/D),big);z=Xi+r0+D*sp;y=cat(SU,SH,u,2.2,-1.2)*lerp(.22,.56,cl(D/2.3))*lerp(.55,1,cl(1.3*k[b]));w=1.;break
    return z,max(0.,y),w
# ---------- the body leans into speeding up and back when it brakes; a spring carries it, so it swings a little past and settles
def spring(target,per_,z):
    om=2*np.pi/per_;y=np.zeros(len(target));p=target[0];q=0.
    for i,g in enumerate(target):q+=(om*om*(g-p)-2*z*om*q)/HZ;p+=q/HZ;y[i]=p
    return y
dip=lambda t0,t1,a:np.array([a*(np.sin(np.pi*cl((t-t0)/(t1-t0)))**2) for t in TT])
LEAN=spring(k*18+np.where(acc>0,acc*.95,acc*1.35)+dip(.70,1.52,10)-dip(6.62,7.3,3),.42,.62);DROP=spring(dip(.68,1.56,.56)+dip(5.7,6.9,.26)+dip(6.75,7.45,.20)+k*.16,.40,.62);K=spring(k,.30,.95);BACK=spring(dip(.62,1.40,1.),.34,.7)
def pose(p,kk,lean,drop,feet,Z,t=None,back=0.,br=0.,push=0.):
    """p phase, kk how much run (0..1), feet {side: (forward, up, in the air)}, Z forward position of the body"""
    c=lambda f,lag:f(p-lag);tw=c(TW,.01)/TWM*15*kk;roll=3.6*np.sin(2*np.pi*(p-.10))*kk
    y=3-drop+(c(BOB,0)-BM)/.06*.155*kk+.014*br;QT=R('y',tw)@R('x',-lean-1.0*br)@R('z',roll)
    # the body turns around the hips, not around the belly
    P=V(0,y-1,-Z)+R('x',-lean*.35)@V(0,1,0);G={};out={}
    hip={s:P+QT@V(SX[s],-1,0) for s in'RL'};low=0.
    for s in'RL':
        z,h,air=feet[s];d=abs(-z-hip[s][2]);reach=np.sqrt(max(.3,2.10**2-d*d))
        if air<.5:low=max(low,hip[s][1]-reach)
    P=P-V(0,low*(1-cl(kk*1.6)),0);out['Torso']=mat(QT,P)
    look=-.85*c(TW,.03)/TWM*15*kk;nk=P+QT@V(0,1,0);QH=QT@R('y',look)@R('x',.72*lean+2.2*np.sin(4*np.pi*(p-.16))*kk-1.2*br+3*back)@R('z',-.7*roll);out['Head']=mat(QH,nk+QH@V(0,.5,0))
    for s,n,o in((1,'Right Arm',0.),(-1,'Left Arm',.5)):
        a=(c(ARM,o+.02)-38.)/68.;a=np.sin(np.pi/2*cl(a,-1,1));f=lerp(2+1.2*br,10+60*a,kk)-46*back*(1 if s==1 else .75);oo=lerp(3+br,6-13*a,kk)+8*back;QA=QT@R('x',f)@R('z',s*oo)@R('y',s*8*a*kk);sh=P+QT@V(s*1.5,.5+.10*a*kk,-.12*a*kk);out[n]=mat(QA,sh+QA@V(0,-.5,0))
    for s,n in(('R','Right Leg'),('L','Left Leg')):
        z,h,air=feet[s];H=P+QT@V(SX[s],-1,0);F=V(SX[s]*(1-.25*kk),h,-z);ax=H-F;L=np.linalg.norm(ax);ax/=L;zz=R('y',tw*.4)@V(0,0,1);xx=np.cross(ax,zz);xx/=np.linalg.norm(xx);Q=np.stack([xx,ax,np.cross(xx,ax)],1)
        if L>2.10:F=H-ax*2.10
        elif air>.5:     # a slanted leg may only go a little way up into the body, or its corner comes out through the shirt
            up=QT@V(0,1,0);ca=cl(ax@up,-1,1);sa=np.sqrt(max(1e-4,1-ca*ca));m=min(.75,(.515-.478*ca)/sa);x=(2-L)-m;F=H-ax*(L+.04*np.log1p(np.exp(cl(x/.04,-40,40))))
        C=F+Q@V(0,1,0);lo=min((C+Q@V(i*.5,-1,j*.5))[1] for i in(-1,1) for j in(-1,1))
        if lo<h:C=C+V(0,h-lo,0)      # its lowest corner is what touches the floor
        out[n]=mat(Q,C)
    return out
def frame(t):
    br=np.sin(2*np.pi*t/(DUR/3))*(1-at(K,t));return pose(at(PH,t),cl(at(K,t),0,1.05),at(LEAN,t),at(DROP,t),{s:foot(s,t) for s in'RL'},at(X,t),t,at(BACK,t),br)
def cam(t):         # where the camera looks (x,y,z), its angle from the front, height angle, distance
    return (0.,2.75,-(.0+at(XC,t))),-54+3*np.sin(2*np.pi*t/DUR),6.5,14.8
g=np.exp(-.5*(np.arange(-HZ,HZ+1)/(.26*HZ))**2);g/=g.sum();XC=np.convolve(np.concatenate([np.zeros(HZ),X,np.full(HZ,X[-1])]),g,'valid')
# ---------- the endless cycle for Studio, on the spot
def loop(q):
    p=q%1;du=DUTY;S_=TOP*CYC*du;T_=(1-du)*CYC;ft={}
    for s in'RL':
        u=(p-OFF[s])%1
        if u<du:ft[s]=(.47*S_-TOP*CYC*u,0.,0.)
        else:
            w=(u-du)/(1-du);r0=-.53*S_;ft[s]=(r0+S_*cat(SU,SP,w,-TOP*T_/S_,-TOP*T_/S_),max(0,cat(SU,SH,w,2.2,-1.2)*lerp(.22,.56,cl(S_/2.3))),1.)
    return pose(p,1.,18.,.16,ft,0.)
# ---------- for Studio, on the spot: the endless run, and the whole clip with start and stop
def still(t):
    f=frame(t)
    for m in f.values():m[2,3]+=at(X,t)
    return f
SEQ=[('Run',16,True,lambda i:loop(i/16)),('Run Start Stop',round(DUR*FPS),True,lambda i:still(i/FPS))]
