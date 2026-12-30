"""Star signs, words, light boxes, circles and the transitions between shots."""
from fx import *
WHT=np.ones(3,F32);BLK=np.zeros(3,F32)
def sign(m,Q,L,q,w=1.6,rr=7,v=1.):
    """lines that draw themselves, and a small ring at every star"""
    for s in L:
        P=[Q[c] for c in s];poly(m,P,q,w,v);l=np.r_[0,np.cumsum([np.hypot(*(b-a)) for a,b in zip(P,P[1:])])];l=l/max(l[-1],1)
        for c,x in zip(s,l):
            g=min(1,max(0,(q-x)*9+(.02 if x==0 and q>0 else 0)))
            if g>0:z=back(g);ring(m,Q[c],rr*z,1,1.4,v=v);cv2.circle(m,tuple(int(round(j*U*64)) for j in Q[c]),int(max(1.2,rr*.36*z)*U*64),float(v),-1,cv2.LINE_AA,6)
def cap(f,t,a,b,s,at,c=WHT,size=92,face='pen',anchor='l',g=.0,v=.92,rot=0.):
    """handwriting: writes itself from a on, is gone at b"""
    if a<=t<=b:
        m=word(new(),s,at,face,size,ramp(t,a,a+.55,soft),v*(1-ramp(t,b-.28,b)),anchor=anchor,edge=.22,rot=rot)
        if U>.7:m=cv2.dilate(m,np.ones((2,2),np.uint8))
        if g:f=f*(1-np.clip(gb(m,14)[...,None]*2.2,0,1)*g)
        f=ink(f,m,c)
    return f
def duo_(o,dark,light,k=1.,g=1.):
    a=np.maximum(o[...,3:],1e-3);l=((o[...,:3]@np.array([.11,.59,.30],F32))[...,None]/a).clip(0,1)**g;c=dark*(1-l)+light*l;return np.dstack([o[...,:3]*(1-k)+c*o[...,3:]*k,o[...,3]])
def star4(m,at,r,v=1.,a=0.):
    for k in range(4):x=a+k*math.pi/2;poly(m,[at,(at[0]+math.cos(x)*r*(1 if k%2 else .62),at[1]+math.sin(x)*r*(1 if k%2 else .62))],1,1.6,v)
    return m
def rays(t,at=(960,470),seed=4):
    a=np.arctan2(_ry:=(_gy()-at[1]),(_gx()-at[0]));d=np.hypot(_gx()-at[0],_ry);v=0
    for k,(n,w,p) in enumerate(((3,1.1,.3),(7,-.8,1.9),(13,1.7,4.),(23,-2.3,2.2))):v=v+np.maximum(0,np.sin(a*n+t*w+p))**2.2*(.6,.55,.5,.35)[k]
    return (v*np.exp(-d/620)*1.5)[...,None]
def _gx():return np.broadcast_to((np.arange(W,dtype=F32)/U)[None],(H,W))
def _gy():return np.broadcast_to((np.arange(H,dtype=F32)/U)[:,None],(H,W))
def boxes(B,t,s=1.):
    m=np.zeros((H//4+1,W//4+1),F32)
    for x,y,z,p,v in B:
        a=max(0,math.sin(t*3.2+p))**1.6*v;z=z*s;X,Y=(x+22*math.sin(t*.7+p))*U/4,(y-t*26%40)*U/4;t_=np.zeros_like(m);cv2.rectangle(t_,(int(X),int(Y)),(int(X+z*U/4),int(Y+z*U/4)),a,-1);m=np.maximum(m*.92,t_)*1.
    return cv2.resize(cv2.GaussianBlur(m,(0,0),1.6*max(U,.5)),(W,H),interpolation=cv2.INTER_LINEAR)[...,None]
def pat(k,t,c):
    """moving stripes, dots or stars behind a panel"""
    x,y=_gx(),_gy()
    if k==0:v=np.clip((np.sin((x+y*.35-t*170)/34)-.55)*4,0,1)
    elif k==1:X,Y=(x+t*60)%72-36,(y+t*60+36*(((x+t*60)//72)%2))%72-36;v=np.clip((15-np.hypot(X,Y))*U*.8,0,1)
    else:a=np.arctan2(y-520,x-960);v=np.clip((np.sin(a*18+t*1.6)-.0)*np.hypot(x-960,y-520)/60,0,1)
    return v[...,None]*c
def circle(m,at,r,t,q=1.,sq=1.,v=1.,tilt=0.):
    """a magic circle: rings, a turning star and little signs"""
    a=t*40;ring(m,at,r,q,2.4,a,v,0,sq,tilt);ring(m,at,r*.93,q,1.4,-a,v*.8,0,sq,tilt);ring(m,at,r*.80,q,5,a*1.4,v*.55,44,sq,tilt);ring(m,at,r*.66,q,2,-a*1.2,v*.9,0,sq,tilt);ring(m,at,r*.30,q,2,a,v*.9,0,sq,tilt);c,s=math.cos(tilt),math.sin(tilt)
    for o in(0,36):
        P=[]
        for k in range(6):x=math.radians(-90+k*144+o-a*.8);X,Y=math.cos(x)*r*.66,math.sin(x)*r*.66*sq;P.append((at[0]+X*c-Y*s,at[1]+X*s+Y*c))
        poly(m,P,q,2,v*.9)
def flash(c,d0,d1,col=WHT,k=1.):
    def f(t,a,b):q=ramp(t,c-d0,c,inn) if t<c else 1-ramp(t,c,c+d1,out);g=a if t<c else b;return g*(1-q*k)+col*q*k+g*q*.6
    return (c-d0,c+d1,f,'cut')
def inkblot(c,d0,d1,p0,p1,seed,col=BLK):
    def f(t,a,b):
        if t<c:m=blot(t,p0,1500*ramp(t,c-d0,c,bez(.55,0,.75,.55))-40,seed,60);return a*(1-m)+col*m
        m=blot(t,p1,1650*ramp(t,c,c+d1,bez(.35,.1,.5,1))-40,seed+1,90);return col*(1-m)+b*m
    return (c-d0,c+d1,f,'cut')
def dim(c,d0,d1):
    def f(t,a,b):
        if t<c:q=ramp(t,c-d0,c,io);l=a.mean(2,keepdims=True);k=np.clip((l-.55*q-.1)/.35,0,1)*q+(1-q);return a*k*(1-q**3)
        return b
    return (c-d0,c+d1,f,'cut')
def melt(c,d0,d1,k=1.4):
    def f(t,a,b):q=ramp(t,c-d0,c+d1,io);l=a.mean(2,keepdims=True)+.0;m=np.clip((q*1.7-.35-(1-l)*.7*(1-q))/.35+.0,0,1)*q**.5;s=math.sin(q*math.pi);return (a*(1-m)+b*m)*(1+.35*k*s)+.10*k*s
    return (c-d0,c+d1,f,'mix')
def disc(c,d0,d1,at,col):
    def f(t,a,b):
        r=1500*ramp(t,c-d0,c+d1,glide);e=np.clip((r-np.hypot(_gx()-at[0],_gy()-at[1]))*U+.5,0,1)[...,None];m=new();ring(m,at,r+4,1,8);ring(m,at,r+44,1,2.5,0,.7);return glow(a*(1-e)+b*e,m,col,12,1.1)
    return (c-d0,c+d1,f,'mix')
