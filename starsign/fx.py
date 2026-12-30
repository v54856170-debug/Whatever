"""The small animation kit of this edit: layers with a puppet warp ("tweening"), eased key frames, line graphics that draw themselves, particles, light.
All places are in units of a 1920 x 1080 picture; U=0.5 python ... gives a half-size preview."""
import os,math,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1);U=float(os.environ.get('U','1'));W,H=round(1920*U),round(1080*U);AS=os.environ.get('AS','assets')+'/';FD=os.environ.get('FD','fonts')+'/';F32=np.float32
hx=lambda h:np.array([int(h[i:i+2],16)/255 for i in(5,3,1)],F32)             # '#rrggbb' -> blue, green, red
# ---------- time: the curves of a graph editor
def bez(x1,y1,x2,y2):
    t=np.linspace(0,1,400);X=3*(1-t)**2*t*x1+3*(1-t)*t*t*x2+t**3;Y=3*(1-t)**2*t*y1+3*(1-t)*t*t*y2+t**3;return lambda x:float(np.interp(x,X,Y))
lin=lambda x:x;io=bez(.65,0,.35,1);sharp=bez(.85,0,.10,1);out=bez(.16,1,.3,1);inn=bez(.7,0,.84,0);soft=bez(.45,.05,.55,.95);glide=bez(.08,.82,.17,1)
def back(x,s=1.9):x-=1;return x*x*((s+1)*x+s)+1
def kf(t,*K):
    """key frames (time, value[, curve that leads to it])"""
    if t<=K[0][0]:return K[0][1]
    for a,b in zip(K,K[1:]):
        if t<b[0]:q=(b[2] if len(b)>2 else io)((t-a[0])/(b[0]-a[0]));return a[1]+(b[1]-a[1])*q if not isinstance(a[1],tuple) else tuple(u+(v-u)*q for u,v in zip(a[1],b[1]))
    return K[-1][1]
ramp=lambda t,a,b,e=io:e(min(1,max(0,(t-a)/(b-a))))
pulse=lambda t,t0,d=.25:math.exp(-(t-t0)/d*3) if t>=t0 else 0.
# ---------- pictures
class Pic:
    """a picture with alpha; sizes in pixels of the original"""
    def __init__(s,n,base,keep=False,clean=6,raw=False):
        a=cv2.imread(AS+n+'.png',-1);h,w=a.shape[:2];s.w,s.h=base,base*h/w;s.k=w/base;al=a[...,3].astype(F32)/255
        if raw:pass
        elif keep:al[:]=1
        else:                                                                  # soft edges get the colour of the inside: no bright rims
            so=(al>.97).astype(F32);r=int(clean*s.k/2)*2+1;c=a[...,:3].astype(F32);d=cv2.blur(so,(r,r))[...,None];q=cv2.blur(c*so[...,None],(r,r))/np.maximum(d,1e-3);m=((al<.97)[...,None]&(d>.02)).astype(F32);a[...,:3]=(c*(1-m)+q*m).clip(0,255).astype(np.uint8)
        s.al=al;s.set(a[...,:3],al);y,x=np.where(al[::4,::4]>0);s.bb=(x.min()*4/s.k-3,y.min()*4/s.k-3,x.max()*4/s.k+7,y.max()*4/s.k+7) if len(x) else (0,0,1,1)
    def set(s,c,al):
        q=np.dstack([(c.astype(F32)*al[...,None]+.5).astype(np.uint8),(al*255+.5).astype(np.uint8)]);s.m=[q]
        while min(s.m[-1].shape[:2])>160:s.m.append(cv2.resize(s.m[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    def cut(s,poly,blur=3,inv=False):
        """a part of it: only what is inside the polygon (pixels of the original)"""
        m=mask(s,[poly],blur,1.);m=1-m if inv else m;o=object.__new__(Pic);o.w,o.h,o.k=s.w,s.h,s.k;q=s.m[0].astype(F32)*m[...,None];o.m=[(q+.5).astype(np.uint8)];o.al=s.al*m
        while min(o.m[-1].shape[:2])>160:o.m.append(cv2.resize(o.m[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
        return o
def mask(p,polys,blur,res=None):
    k=p.k if res else 1/8.;h,w=p.m[0].shape[:2] if res else (int(p.h/8)+2,int(p.w/8)+2);m=np.zeros((h,w),np.uint8)
    for q in polys:cv2.fillPoly(m,[np.round(np.array(q,float)*k*16).astype(np.int32)],255,cv2.LINE_AA,4)
    return cv2.GaussianBlur(m,(0,0),max(.3,blur*k)).astype(F32)/255
def plate(n,base,grow=14,soft_=5):
    """the background without the figure: the hole is filled from its surroundings"""
    a=cv2.imread(AS+n+'.png',-1);h,w=a.shape[:2];s=960/w;c=cv2.resize(a[...,:3],None,fx=s,fy=s,interpolation=cv2.INTER_AREA).astype(F32);m=cv2.resize(a[...,3],(c.shape[1],c.shape[0]),interpolation=cv2.INTER_AREA);m=1-(cv2.dilate(m,np.ones((grow,grow),np.uint8))>8).astype(F32);C=[(c*m[...,None],m)]
    while min(C[-1][1].shape)>4:q,v=C[-1];g=lambda x:cv2.resize(cv2.GaussianBlur(x,(0,0),1),(max(1,x.shape[1]//2),max(1,x.shape[0]//2)),interpolation=cv2.INTER_AREA);C.append((g(q),g(v)))
    f=C[-1][0]/np.maximum(C[-1][1],1e-3)[...,None]
    for q,v in C[-2::-1]:f=cv2.resize(f,(q.shape[1],q.shape[0]),interpolation=cv2.INTER_LINEAR);v=np.minimum(1,v)[...,None];f=np.where(v>1e-3,q/np.maximum(v,1e-3),f)*np.minimum(1,v*4)+f*(1-np.minimum(1,v*4))
    f=cv2.resize(f,(w,h),interpolation=cv2.INTER_CUBIC);M=cv2.GaussianBlur(cv2.resize(1-m,(w,h)),(0,0),soft_)[...,None];f=a[...,:3]*(1-M)+f*M;o=object.__new__(Pic);o.w,o.h,o.k=base,base*h/w,w/base;o.al=np.ones((h,w),F32);o.set(f.clip(0,255),o.al);return o
class Rig:
    """the joints: parts (soft masks) that turn around a point, move or wave"""
    def __init__(s,p):s.p=p;s.L=[];h,w=int(p.h/8)+2,int(p.w/8)+2;s.y,s.x=np.mgrid[0:h,0:w].astype(F32)*8
    def turn(s,poly,piv,f,blur=40):s.L.append(('t',mask(s.p,[poly],blur),piv,f));return s
    def move(s,poly,f,blur=40):s.L.append(('m',mask(s.p,[poly],blur),None,f));return s
    def wave(s,poly,root,amp,per=1.6,lag=2.4,blur=26,ang=None,ph=0.):
        """hair and cloth: nothing at the root, more and later the farther away"""
        m=mask(s.p,[poly],blur);d=np.hypot(s.x-root[0],s.y-root[1]);L=float(d[m>.5].max()) if (m>.5).any() else 1.;d=np.minimum(1,d/L);u=np.array([s.x-root[0],s.y-root[1]]);n=np.maximum(np.hypot(*u),1);nx,ny=(-u[1]/n,u[0]/n) if ang is None else (math.cos(ang),math.sin(ang));s.L.append(('w',m*d**1.35*amp,(d*lag,nx,ny,2*math.pi/per,ph),None));return s
    def __call__(s,t):
        D=np.zeros((*s.x.shape,2),F32)
        for k,m,a,f in s.L:
            if k=='t':
                c=f(t);z=1.
                if isinstance(c,tuple):c,z=c
                c=-math.radians(c);x,y=s.x-a[0],s.y-a[1];D[...,0]+=m*((math.cos(c)*x-math.sin(c)*y)/z-x);D[...,1]+=m*((math.sin(c)*x+math.cos(c)*y)/z-y)
            elif k=='m':v=f(t);D[...,0]-=m*v[0];D[...,1]-=m*v[1]
            else:l,nx,ny,w_,ph=a;v=np.sin(w_*t-l+ph)*.75+np.sin(w_*1.73*t-l*1.6+1.1+ph)*.25;D[...,0]-=m*v*nx;D[...,1]-=m*v*ny
        return D
_g=np.mgrid[0:H,0:W].astype(F32)[::-1]/U
def lay(p,piv,at,z=1.,r=0.,field=None,blur=0.,op=1.):
    """-> the picture on the screen (premultiplied): its point piv is at `at`, size z, turned r"""
    c,s=math.cos(math.radians(r))/z,math.sin(math.radians(r))/z;x,y=_g[0]-at[0],_g[1]-at[1];sx=c*x+s*y+piv[0];sy=-s*x+c*y+piv[1]
    if field is not None:d=cv2.remap(field,sx/8,sy/8,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);sx=sx+d[...,0];sy=sy+d[...,1]
    f=p.k/(z*U);m=int(np.clip(math.floor(math.log2(max(f,1))+.35),0,len(p.m)-1));k=p.k/2**m;o=cv2.remap(p.m[m],sx*k+(k-1)/2 if k>1 else sx*k-.25,sy*k,cv2.INTER_LINEAR if f<2 or m else cv2.INTER_AREA if False else cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0).astype(F32)/255
    if blur>.3:o=gb(o,blur)
    return o*op if op<1 else o
def region(p,piv,at,z,r,pad=0):
    """the part of the screen a picture covers"""
    c,s=math.cos(math.radians(r))*z,math.sin(math.radians(r))*z;x0,y0,x1,y1=p.bb;C=[(at[0]+c*(x-piv[0])-s*(y-piv[1]),at[1]+s*(x-piv[0])+c*(y-piv[1])) for x in(x0-pad,x1+pad) for y in(y0-pad,y1+pad)];X,Y=[q[0]*U for q in C],[q[1]*U for q in C];return (slice(max(0,int(min(Y))),min(H,int(max(Y))+2)),slice(max(0,int(min(X))),min(W,int(max(X))+2)))
def samp(p,piv,at,z,r,field,R):
    """lay(), but only that part"""
    c,s=math.cos(math.radians(r))/z,math.sin(math.radians(r))/z;x,y=_g[0][R]-at[0],_g[1][R]-at[1];sx=c*x+s*y+piv[0];sy=-s*x+c*y+piv[1]
    if field is not None:d=cv2.remap(field,sx/8,sy/8,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);sx=sx+d[...,0];sy=sy+d[...,1]
    f=p.k/(z*U);m=int(np.clip(math.floor(math.log2(max(f,1))+.35),0,len(p.m)-1));k=p.k/2**m;return cv2.remap(p.m[m],sx*k-.25,sy*k-.25,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0).astype(F32)/255
def gb(a,s):
    """gaussian blur, big ones on a smaller picture"""
    s*=U
    if s<.3:return a
    k=1
    while s/k>5:k*=2
    if k==1:return cv2.GaussianBlur(a,(0,0),s)
    q=cv2.resize(a,(max(2,a.shape[1]//k),max(2,a.shape[0]//k)),interpolation=cv2.INTER_AREA);return cv2.resize(cv2.GaussianBlur(q,(0,0),s/k,borderType=cv2.BORDER_REPLICATE),(a.shape[1],a.shape[0]),interpolation=cv2.INTER_LINEAR)
over=lambda b,o:b*(1-o[...,3:])+o[...,:3]
def tone(o,c,m=1.):return np.dstack([o[...,:3]*(1-m)+c*o[...,3:]*m,o[...,3]])
screen=lambda b,l:1-(1-np.minimum(b,1))*(1-np.clip(l,0,1))
def flat(c):b=np.empty((H,W,3),F32);b[:]=c;return b
def grad(a,b,ang=90,mid=.5,k=1.):
    q=math.radians(ang);v=(_g[0]-960)/1920*math.cos(q)+(_g[1]-540)/1080*math.sin(q)+1-mid-.5+.0;v=np.clip((v-.0)*k,0,1)[...,None];return a*(1-v)+b*v
R_=np.hypot(_g[0]-960,_g[1]-540)
def radial(at,r,p=2.):return np.exp(-((np.hypot(_g[0]-at[0],_g[1]-at[1])/r)**p))[...,None]
# ---------- lines, dots, words
SH=6
def poly(m,P,q=1.,w=2.,v=1.,start=0.):
    """draw the part start..q of a line (0..1) into the mask m"""
    P=np.asarray(P,float)*U
    if q<=start:return m
    L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];a,b=start*L[-1],q*L[-1];s=np.r_[a,L[(L>a)&(L<b)],b];Q=np.stack([np.interp(s,L,P[:,0]),np.interp(s,L,P[:,1])],1);t=np.zeros_like(m) if v<1 else m;cv2.polylines(t,[np.round(Q*2**SH).astype(np.int32)],False,float(v) if t is m else 1.,max(1,round(w*U)),cv2.LINE_AA,SH)
    if t is not m:np.maximum(m,t*v,out=m)
    return m
def ring(m,at,r,q=1.,w=2.,a0=-90.,v=1.,dash=0,sq=1.,tilt=0.):
    n=max(24,int(r));A=np.radians(a0+np.linspace(0,360,n+1));c,s=math.cos(tilt),math.sin(tilt);X,Y=np.cos(A)*r,np.sin(A)*r*sq;P=np.stack([at[0]+X*c-Y*s,at[1]+X*s+Y*c],1)
    if not dash:return poly(m,P,q,w,v)
    for i in range(dash):
        if i/dash<q:poly(m,P,min(q,(i+.55)/dash),w,v,i/dash)
    return m
new=lambda:np.zeros((H,W),F32)
def ink(b,m,c,v=1.):m=(np.clip(m,0,1)*v)[...,None];return b*(1-m)+c*m
def glow(b,m,c,s=10,v=1.,core=1.):
    """a line of light"""
    g=gb(m,s)*2.2+gb(m,s*.3)*.9;return screen(b,(np.clip(g,0,1.5)[...,None]*c*v))*1.+np.clip(m,0,1)[...,None]*core*v*.9
_F={}
def font(n,s):
    if (n,s) not in _F:_F[n,s]=ImageFont.truetype(FD+{'pen':'mrs-saint-delafield-latin-400-normal.woff2','pen2':'herr-von-muellerhoff-latin-400-normal.woff2','serif':'cormorant-garamond-latin-400-normal.woff2','thin':'italiana-latin-400-normal.woff2','jp':'shippori-mincho-japanese-700-normal.woff2','jl':'shippori-mincho-japanese-400-normal.woff2'}[n],s)
    return _F[n,s]
_W={}
def word(m,s,at,f='pen',size=90,q=1.,v=1.,space=0,anchor='l',edge=.10,rot=0.):
    """a word that writes itself from the left (q 0..1)"""
    if q<=0 or v<=0:return m
    key=(s,f,size,space)
    if key not in _W:
        F=font(f,max(4,round(size*U)));n=0;p=round(size*U*.7);im=Image.new('L',(round(F.getlength(s)+space*U*len(s))+2*p,round(size*U*2.2)));d=ImageDraw.Draw(im)
        if space:
            x=p
            for ch in s:d.text((x,size*U*1.4),ch,255,F,anchor='ls');x+=F.getlength(ch)+space*U
        else:d.text((p,size*U*1.4),s,255,F,anchor='ls')
        _W[key]=(np.asarray(im).astype(F32)/255,p)
    a,p=_W[key];h,w=a.shape;x=at[0]*U-p-(0 if anchor=='l' else (w-2*p)/2 if anchor=='m' else w-2*p);y=at[1]*U-size*U*1.4;g=np.clip((q*(1+edge)-(np.arange(w)-p)/max(1,w-2*p))/edge,0,1) if q<1 else np.ones(w);a=a*g[None].astype(F32)*v;M=cv2.getRotationMatrix2D((w/2,h/2),-rot,1);M[:,2]+=(x,y);np.maximum(m,cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR),out=m);return m
# ---------- sky and dust
class Stars:
    """points in space; the camera flies through them"""
    def __init__(s,n,seed=1,depth=(1.,9.),spread=2.6):r=np.random.default_rng(seed);s.P=np.stack([r.uniform(-spread,spread,n),r.uniform(-spread*.62,spread*.62,n),r.uniform(*depth,n)],1);s.m=r.pareto(1.7,n).clip(0,7)*.5+.25;s.c=np.stack([np.ones(n),r.uniform(.80,.98,n),r.uniform(.68,1.,n)],1).astype(F32);s.t=r.uniform(0,6.3,n);s.d=depth
    def draw(s,cam=(0,0,0),t=0.,f=900,v=1.,roll=0.):
        z=(s.P[:,2]-cam[2]-s.d[0])%(s.d[1]-s.d[0])+s.d[0]*.35;x,y=s.P[:,0]*s.d[1]*.5-cam[0],s.P[:,1]*s.d[1]*.5-cam[1];c,q=math.cos(roll),math.sin(roll);x,y=x*c-y*q,x*q+y*c;X,Y=(960+f*x/z)*U,(540+f*y/z)*U;b=np.zeros((H,W,3),F32);k=(X>2)&(Y>2)&(X<W-3)&(Y<H-3);A=s.m*v*(1.6/z)**.9*(.75+.25*np.sin(t*5+s.t));splat(b,X[k],Y[k],(A[k,None]*s.c[k]).astype(F32));return b*1.1+gb(b,1.6)*5*min(1,U*1.4)+gb(b,7)*22*U*U
def splat(b,X,Y,C):
    i,j=np.floor(X).astype(int),np.floor(Y).astype(int);u,v=(X-i)[:,None],(Y-j)[:,None];h,w=b.shape[:2];n=b.shape[2]
    for a,c,q in((0,0,(1-u)*(1-v)),(1,0,u*(1-v)),(0,1,(1-u)*v),(1,1,u*v)):
        k=(j+c)*w+i+a;V=C*q
        for z in range(n):b[...,z]+=np.bincount(k,V[:,z],h*w).reshape(h,w).astype(F32)
class Dust:
    """grains that drift past the lens"""
    def __init__(s,n,seed,col,size=(1.,3.),v=(60,-12)):r=np.random.default_rng(seed);s.r=r.uniform(0,1,(n,6));s.v=v;s.c=col;s.z=size
    def draw(s,t,a=1.,n=1.):
        b=np.zeros((H//2,W//2,3),F32);r=s.r;d=.4+1.3*r[:,2];X=((r[:,0]*2100+t*s.v[0]*d+30*np.sin(t*1.3+r[:,3]*6.3))%2100-90)*U/2;Y=((r[:,1]*1260+t*s.v[1]*d+22*np.sin(t*1.7+r[:,4]*6.3))%1260-90)*U/2
        for lo,hi,sg in((0,.55,s.z[0]),(.55,.88,(s.z[0]+s.z[1])/2),(.88,1.01,s.z[1]*2.4)):
            k=(r[:,2]>=lo)&(r[:,2]<hi)&(X>1)&(Y>1)&(X<W//2-2)&(Y<H//2-2)&(r[:,5]<n);q=np.zeros_like(b);splat(q,X[k],Y[k],np.ones((k.sum(),1),F32)*s.c*(.5+.5*r[k,3:4]).astype(F32));sg=max(.45,sg*U/2);b+=cv2.GaussianBlur(q,(0,0),sg)*sg*sg*6.3*.62
        return cv2.resize(b,(W,H),interpolation=cv2.INTER_LINEAR)*a
def noise(seed,cell,t=0.,oct_=3):
    """smooth moving noise, 0..1"""
    r=np.random.default_rng(seed);o=np.zeros((H//4,W//4),F32);A=0
    for k in range(oct_):
        c=cell/2**k;n,m=int((1080+60/U)/c)+5,int((1920+60/U)/c)+5;a,b=r.uniform(0,1,(n,m)),r.uniform(0,2*math.pi,(n,m));q=(.5+.5*np.sin(b+t*(1.3+a*1.4)*(1+.4*k))).astype(F32);q=cv2.resize(q,(round(m*c*U/4),round(n*c*U/4)),interpolation=cv2.INTER_CUBIC);o+=q[8:8+H//4,8:8+W//4]*.55**k;A+=.55**k
    return cv2.resize(o/A,(W,H),interpolation=cv2.INTER_LINEAR)
# ---------- the lens
_v=np.clip(1-(R_/1500)**2.4*.62,0,1)[...,None].astype(F32)
def finish(f,seed=0,bloom=.30,thr=.72,ca=0.,vig=1.,grain=.020):
    """light bleeds, the edges get darker, a little film grain"""
    f=np.clip(f,0,1.6)
    if bloom:l=np.maximum(f-thr,0);f=f+gb(l,14)*bloom*1.5+gb(l,46)*bloom*1.7
    if ca:
        k=ca*.0011
        for c,s in((0,1+k),(2,1-k)):M=np.float32([[s,0,W/2*(1-s)],[0,s,H/2*(1-s)]]);f[...,c]=cv2.warpAffine(f[...,c],M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    f=f*(1-vig+vig*_v)
    if grain:f=f+(np.random.default_rng(seed).normal(0,1,(H,W,1)).astype(F32)*grain*(1.15-.75*np.clip(f.mean(2,keepdims=True),0,1)))
    return np.clip(f,0,1)
def zoomblur(f,at,k,n=7):
    if k<.004:return f
    o=np.zeros_like(f)
    for i in range(n):s=1+k*i/(n-1);M=np.float32([[s,0,at[0]*U*(1-s)],[0,s,at[1]*U*(1-s)]]);o+=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return o/n
def cam(f,z=1.,at=(960,540),r=0.,d=(0,0)):
    """moves the finished picture"""
    M=cv2.getRotationMatrix2D((at[0]*U,at[1]*U),-r,z);M[:,2]+=(d[0]*U,d[1]*U);return cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def blot(t,at,r,seed=3,edge=70,rough=150):
    """an ink blot that grows: 0..1"""
    a=np.arctan2(_g[1]-at[1],_g[0]-at[0]);d=np.hypot(_g[0]-at[0],_g[1]-at[1]);n=noise(seed,260,t*1.4,3)-.5;w=n*rough*2*min(1,r/260)+(np.sin(a*5+1)+np.sin(a*9+2.4)*.6)*min(26,r*.09);return np.clip((r-d+w)/edge+.5,0,1)[...,None]
