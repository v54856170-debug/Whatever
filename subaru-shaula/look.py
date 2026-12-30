"""What turns a still picture into a shot: eyelids, light with a drawn shadow, depth, focus, impact pictures, the last pass of the camera.
Built after Japanese guides for "seishiga MAD" (edits from still pictures), see README."""
from kit import *;from kit import _gx,_gy;import functools
one=functools.lru_cache(None)
step=lambda x:(lambda q:q*q*(3-2*q))(np.clip(x,0,1))
# ---------- eyelids: the upper lid comes down over the eye, the lower one stays
EYES=dict(
 point=(1920,(74,72,116),[([(700,374),(715,360),(740,352),(770,354),(792,366),(808,384)],[(700,404),(730,424),(760,421),(790,412),(808,388)],30),([(908,372),(920,352),(940,336),(965,331),(990,340),(1010,352)],[(908,376),(930,396),(955,402),(985,396),(1010,356)],30)]),
 sun=(1920,None,[([(974,424),(1000,416),(1040,412),(1080,413),(1110,422),(1154,448)],[(974,428),(1006,474),(1060,492),(1110,490),(1154,452)],20),([(1310,448),(1335,426),(1370,414),(1410,412),(1460,414),(1502,424)],[(1310,452),(1350,488),(1400,492),(1450,486),(1502,428)],20)]),
 tears=(1920,None,[([(552,404),(600,380),(660,374),(720,386),(770,402),(822,438)],[(552,470),(610,512),(680,508),(750,502),(822,442)],26),([(1096,424),(1130,388),(1180,370),(1240,362),(1310,370),(1352,384)],[(1096,428),(1130,486),(1200,494),(1270,488),(1352,420)],26)]),
 weye=(440,None,[([(98,150),(125,122),(155,98),(190,80),(225,70),(262,60),(300,52),(345,54),(374,68)],[(98,154),(130,178),(170,188),(225,190),(280,184),(330,152),(360,116),(374,72)],44)]))
def skin(c,x0,x1,y0,y1,u,l,k):
    """the colour of the lid: taken only from skin around the eye, never from lashes, brows or the eye itself"""
    p=int(.45*(x1-x0));X0,X1,Y0,Y1=max(0,x0-p),min(c.shape[1],x1+p),max(0,y0-p),min(c.shape[0],y1+p);g=min(1,220/(X1-X0));q=cv2.resize(c[Y0:Y1,X0:X1],None,fx=g,fy=g,interpolation=cv2.INTER_AREA).astype(F32);h,w=q.shape[:2];y,x=np.mgrid[0:h,0:w].astype(F32);x=x/g+X0;y=y/g+Y0;U_=np.interp(x,np.arange(x0,x1),u);L_=np.interp(x,np.arange(x0,x1),l);s=(x>x0)&(x<x1)
    m=np.median(q[s&(y>L_+14*k)&(y<L_+44*k)],0);W_=np.exp(-(np.abs(q-m).sum(2)/45)**2)*~((x>x0-12*k)&(x<x1+12*k)&(y>U_-14*k)&(y<L_+8*k))+1e-4;b=.16*(x1-x0)*g;f=(cv2.GaussianBlur(q*W_[...,None],(0,0),b)+m*2e-3)/(cv2.GaussianBlur(W_.astype(F32),(0,0),b)+2e-3)[...,None];return cv2.resize(f,(X1-X0,Y1-Y0),interpolation=cv2.INTER_CUBIC)[y0-Y0:y1-Y0,x0-X0:x1-X0].clip(0,255)
@one
def lids(n):
    """seven drawings of the picture, eyes open ... eyes closed"""
    b,hair,E=EYES[n];p0=Pic(n,b);k=p0.k;q=p0.m[0];h,w=q.shape[:2];col=(q[...,:3]/np.maximum(q[...,3:]/255.,.02)).clip(0,255).astype(np.uint8);out=[p0]
    for c in(.25,.5,.72,.88,1.):
        X,Y=None,None;a=col.copy()
        for up,lo,hl in E:
            u,l=np.array(up,F32)*k,np.array(lo,F32)*k;x0,x1=max(0,int(u[0,0])),min(w,int(u[-1,0])+1);y0,y1=max(0,int(u[:,1].min()-(hl+40)*k)),min(h,int(l[:,1].max()+14*k));y,x=np.mgrid[y0:y1,x0:x1].astype(F32);s=lambda P:cv2.GaussianBlur(np.interp(np.arange(x0,x1),P[:,0],P[:,1]).astype(F32)[None],(0,0),5*k)
            U_,L_=s(u),s(l);hb=hl*k;z=1-.50*c;d=np.maximum(0,L_-U_)*c;n_=U_+d;top=U_-hb-34*k;b0=n_-hb*z;Yy=y.copy();e=step(np.minimum(x-x0,x1-x)/(10*k))
            R=skin(col,x0,x1,y0,y1,U_[0],L_[0],k)
            A=(y>top)&(y<b0);Yy=np.where(A,top+(y-top)*(U_-hb-top)/np.maximum(b0-top,1),Yy);B=(y>=b0)&(y<n_);Yy=np.where(B,U_-hb+(y-b0)/z,Yy);C=(y>=n_)&(y<L_);Yy=np.where(C,U_+(y-n_)*(L_-U_)/np.maximum(L_-n_,2) if c<.95 else L_+4*k,Yy);Yy=Yy*e+y*(1-e);a[y0:y1,x0:x1]=cv2.remap(a,x,Yy.astype(F32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
            v=step((y-top)/(26*k))*step((b0-y)/(3*k)+.5)*e
            if hair:m=np.abs(a[y0:y1,x0:x1].astype(F32)-np.array(hair,F32)).sum(2)<78;nn,LL,ST,_=cv2.connectedComponentsWithStats(cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8)));m=np.isin(LL,[i for i in range(1,nn) if ST[i,4]>.05*m.size]);v=v*(1-cv2.GaussianBlur(cv2.dilate(cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8)),np.ones((5,5),np.uint8)).astype(F32),(0,0),1.2))
            v=v[...,None];a[y0:y1,x0:x1]=(a[y0:y1,x0:x1]*(1-v)+R*v).astype(np.uint8)
        o=object.__new__(Pic);o.w,o.h,o.k=p0.w,p0.h,p0.k;o.al=p0.al;o.bb=p0.bb;o.set(a,p0.al);out.append(o)
    return out
def shut(t,T,a=.075,h=.03,b=.17):
    """0 open .. 1 closed; it falls faster and faster and opens softly"""
    k=0.
    for t0 in T:
        x=t-t0;k=max(k,0. if x<0 or x>a+h+b else (x/a)**2 if x<a else 1. if x<a+h else (1-(x-a-h)/b)**2.2)
    return k
def eyes(n,t,*T):
    L=lids(n);return L[int(round(shut(t,T)*(len(L)-1)))]
# ---------- depth and light
@one
def deep(n,base):
    """a small picture with the slope to the right, the slope down, the nearness and the outline of the figure"""
    a=cv2.imread(AS+n+'.png',-1)[...,3];w=960;h=round(960*a.shape[0]/a.shape[1]);d=cv2.resize(cv2.imread(AS+f'z_{n}.png',-1).astype(F32)/65535,(w,h),interpolation=cv2.INTER_CUBIC).clip(0,1);s=cv2.GaussianBlur(d,(0,0),16);gx=cv2.Sobel(s,-1,1,0,ksize=5)/128*105;gy=cv2.Sobel(s,-1,0,1,ksize=5)/128*105;B=np.zeros((h,w),F32);B[8:-8,8:-8]=1;B=cv2.blur(B,(9,9));q=np.dstack([np.tanh(-gx)*.5+.5,np.tanh(-gy)*.5+.5,(.12+.88*d)*B,cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA).astype(F32)/255]);o=object.__new__(Pic);o.w,o.h,o.k=base,base*h/w,w/base;o.m=[(q*255+.5).astype(np.uint8)]
    while min(o.m[-1].shape[:2])>160:o.m.append(cv2.resize(o.m[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    return o
class Rig3(Rig):
    """joints as before, and the whole picture in depth: near parts follow the camera more"""
    def near(s,n,f):
        d=deep(n,s.p.w).m[0][...,2].astype(F32)/255;s.Z=cv2.GaussianBlur(cv2.resize(d,(s.x.shape[1],s.x.shape[0]),interpolation=cv2.INTER_AREA),(0,0),1.6)-.5;s.f=f;return s
    def __call__(s,t):
        D=Rig.__call__(s,t)
        if hasattr(s,'Z'):x,y=s.f(t);D[...,0]-=s.Z*x;D[...,1]-=s.Z*y
        return D
def lit(o,N,ang,rim=hx('#ffd9a0'),dark=hx('#3a2f66'),k=.42,r=.9,w=14,edge=.40):
    """light from the direction ang (degrees, 0 = right, -90 = above): one drawn shadow on the far side, a bright edge on the near side"""
    dx,dy=math.cos(math.radians(ang)),math.sin(math.radians(ang));a=N[...,3]*o[...,3];s=(N[...,0]*2-1)*dx+(N[...,1]*2-1)*dy;s=step((s+edge*.75)/edge/1.6);m=((1-s)*k*np.minimum(1,a+.0))[...,None];c=o[...,:3]*(1-m*(1-dark))
    X=np.float32([[1,0,-dx*w*U],[0,1,-dy*w*U]]);b=cv2.warpAffine(a,X,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);e=np.clip(a-gb(b,2.2),0,1)*np.clip(a*1.4-.2,0,1)*step((N[...,2]-.05)/.06);return np.dstack([np.minimum(1.4,c+(e*r)[...,None]*rim),o[...,3]])
def focus(f,z,at,k=1.,s=9):
    """only what lies at the depth `at` is sharp"""
    if k<.02:return f
    w=gb(step((np.abs(z-at)-.10)/.34)*k,5)[...,None];return f*(1-w)+gb(f,s)*w
# ---------- the last pass
def grade(f,sh,hi,k=.5,con=.15,sat=1.):
    """dark parts take one colour, bright parts the other"""
    l=np.clip(f@np.array([.11,.59,.30],F32),0,1)[...,None];f=f+(f-l)*(sat-1);q=l*l*(3-2*l);g=f*(1-con)+f*q/np.maximum(l,.02)*con;t=sh*(1-l)**2*.55+0*l;return np.maximum(0,(g*(1-k)+(g*(hi*l+(1-l)*1.))*k)+t*k*.5)
def haze(f,k=.16,s=22):
    """diffusion: the picture breathes a little light"""
    return screen(f,gb(np.clip(f,0,1)**1.5,s)*k)
def impact(f,t,t0,at,seed=1):
    """impact pictures: black and white, then the negative, then white; three short beats and gone"""
    u=(t-t0)*60
    if not 0<=u<7:return f
    l=gb(np.clip(f@np.array([.11,.59,.30],F32),0,1),1.2);a=np.arctan2(_gy()-at[1],_gx()-at[0]);d=np.hypot(_gx()-at[0],_gy()-at[1]);r=np.random.default_rng(seed+int(u//3));v=sum(np.sin(a*n+p) for n,p in zip((11,19,31,47),r.uniform(0,6.3,4)))/4;x=np.clip((l-.44+np.clip((d-330)/900,0,1)*v*.9)*14+.5,0,1)[...,None]
    if u<3:return x*np.ones(3,F32)*hx('#fff4ea')
    if u<6:return (1-x)*hx('#ffe9e4')+x*hx('#14030a')
    return f*.35+.65
class Leaves:
    """petals that cross the lens: far ones small, near ones big and soft"""
    def __init__(s,n,seed,col,v=(240,120),size=(7,34)):r=np.random.default_rng(seed);s.r=r.uniform(0,1,(n,8));s.v=v;s.c=[hx(c) for c in col];s.z=size
    def draw(s,f,t,op=1.):
        for sg,lo,hi in((1.,0,.5),(3.5,.5,.8),(13.,.8,1.01)):
            m=[new() for _ in s.c];hit=False
            for q in s.r[(s.r[:,0]>=lo)&(s.r[:,0]<hi)]:
                d=.35+1.4*q[0]**2;x=(q[1]*2500+t*s.v[0]*d+60*math.sin(t*1.1+q[3]*6.3))%2500-290;y=(q[2]*1500+t*s.v[1]*d+40*math.sin(t*1.4+q[4]*6.3))%1500-210;z=s.z[0]+(s.z[1]-s.z[0])*q[0]**2;a=math.degrees(t*(1.2+2*q[5])+q[6]*6.3);b=max(.16,abs(math.sin(t*(1.6+q[7])+q[4]*6.3)));cv2.ellipse(m[int(q[7]*len(m))%len(m)],(int(x*U*16),int(y*U*16)),(max(1,int(z*U*16)),max(1,int(z*.55*b*U*16))),a,0,360,float(.5+.5*b),-1,cv2.LINE_AA,4);hit=True
            if hit:
                for k,c in zip(m,s.c):f=ink(f,gb(k,sg),c,op*(.9 if sg<3 else .62))
        return f
def corners(m,t,a,x0=70,y0=60,s=46):
    """a thin frame that opens"""
    k=ramp(t,a,a+.5,out)
    for x,y,u,v in((x0,y0,1,1),(1920-x0,y0,-1,1),(x0,1080-y0,1,-1),(1920-x0,1080-y0,-1,-1)):poly(m,[(x+u*s*k,y),(x,y),(x,y+v*s*k)],1,1.6,.8*k)
def fig(p,n,piv,at,z,ro=0.,fld=None,ang=-150,**k):
    """a figure with its light"""
    return lit(lay(p,piv,at,z,ro,fld),lay(deep(n,p.w),piv,at,z,ro,fld),ang,**k)
_C={}
def held(key,cx,fn):
    """what is drawn once for all exposures of a picture and then only slides"""
    if key not in _C:_C[key]=(cx,fn())
    c0,o=_C[key];d=(cx-c0)*U;return o if abs(d)<.02 else cv2.warpAffine(o,np.float32([[1,0,d],[0,1,0]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
@one
def _bokeh(seed,n):r=np.random.default_rng(seed);return r.uniform(0,1,(n,6))
def bokeh(f,t,seed,n,c,op=.5,r0=(20,95)):
    """lights far behind, out of focus"""
    m=new()
    for q in _bokeh(seed,n):x=(q[0]*2200+t*(20+60*q[2]))%2200-140;y=q[1]*1080+30*math.sin(t*.9+q[3]*6);v=(.35+.65*q[4])*(.7+.3*math.sin(t*2+q[5]*6.3));k=new();cv2.circle(k,(int(x*U*16),int(y*U*16)),int((r0[0]+(r0[1]-r0[0])*q[2]**2)*U*16),float(v),-1,cv2.LINE_AA,4);np.maximum(m,k,out=m)
    return screen(f,(gb(m,3)*op)[...,None]*c)
