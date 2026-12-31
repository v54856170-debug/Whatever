"""Puts the pictures together: python film.py PICTURES OUT.mp4 SONG          the whole film (1920x1080, 60 a second)
                                   python film.py PICTURES --still OUT.jpg n n n   single pictures side by side
Close shot: wall with the star (it sinks and gets smaller exactly as in the clip), Alice, a shaft of light.  Hall: the finished picture plus glow and haze from the gate.  Both: glow, motes of light, colours; at the start two black bars open."""
import sys,os,subprocess,numpy as np,cv2;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);import dance as DA
from multiprocessing import Pool
cv2.setNumThreads(1);W,H=1920,1080;Q=W/1024;IN=''
F=lambda c:np.array(c[::-1],np.float32)                                        # colours are written as R,G,B
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def between(a,b,n=5):
    """pictures between two moments: every part is moved along the way it takes from a to b (optical flow)"""
    al=a.shape[2]==4;g=[cv2.resize(cv2.cvtColor(q[...,:3],cv2.COLOR_BGR2GRAY)//2+(q[...,3]//2 if al else 0),(W//2,H//2),interpolation=cv2.INTER_AREA) for q in(a,b)];D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);f,k=[cv2.resize(cv2.GaussianBlur(D.calc(g[u],g[1-u],None),(0,0),2),(W,H))*2 for u in(0,1)];p=lambda q:np.dstack([q[...,:3].astype(np.float32)*q[...,3:]/255,q[...,3]]) if al else q.astype(np.float32);a,b=p(a),p(b);L=[]
    for m in range(1,n+1):t=m/(n+1);L.append(cv2.remap(a,xx-t*f[...,0],yy-t*f[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*(1-t)+cv2.remap(b,xx-(1-t)*k[...,0],yy-(1-t)*k[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*t)
    return L
def merge(p):
    """fast pictures were drawn at several moments (name.png, name_1.png, name_2.png ...); their average, with pictures in between, is motion blur -> name_m.png"""
    if os.path.exists(p[:-4]+'_m.png'):return
    j=1;L=[cv2.imread(p,-1)]
    while os.path.exists(p[:-4]+f'_{j}.png'):L.append(cv2.imread(p[:-4]+f'_{j}.png',-1));j+=1
    if j==1:return
    al=L[0].shape[2]==4;s=0;n=0
    for a,b in zip(L,L[1:]):
        for q in[(np.dstack([a[...,:3].astype(np.float32)*a[...,3:]/255,a[...,3]]) if al else a.astype(np.float32))]+between(a,b):s=s+q;n+=1
    q=s/n
    if al:q=np.dstack([q[...,:3]/np.maximum(q[...,3:]/255,1e-3),q[...,3]])
    cv2.imwrite(p[:-4]+'_m.png',np.clip(q,0,255).round().astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,3])
def rd(p):m=p[:-4]+'_m.png';return cv2.imread(m if os.path.exists(m) else p,-1)
def blur(a,s,k=4):
    b=cv2.resize(a,(W//k,H//k),interpolation=cv2.INTER_AREA);return cv2.resize(cv2.GaussianBlur(b,(0,0),s/k),(W,H),interpolation=cv2.INTER_LINEAR)
def over(d,p):
    """layer with see-through background on d"""
    q=rd(p).astype(np.float32);a=q[...,3:]/255;return d*(1-a)+q[...,:3]*a,a
# ---------- the star wall; drift measured in the clip: how far the middle has sunk and half the width, in its pixels
TF=np.arange(0,48,4.);DYS=np.polyfit(TF,[-16,0,15,30,44,57,70,82,94,106,117,127],3);HALF=np.polyfit(TF,[470,462,455,446,437,429,422,415,410,406,403,400],3)
_st=None
def wall(f):
    global _st
    if _st is None:_st=cv2.resize(cv2.imread(HERE+'/tex/star.png'),None,fx=6,fy=6,interpolation=cv2.INTER_NEAREST).astype(np.float32)
    s=float(np.polyval(HALF,f))/186*Q/6;cx,cy=(500+.30*f*.5)*Q,(325+float(np.polyval(DYS,f)))*Q;M=np.array([[s,0,cx-320*6*s],[0,s,cy-250*6*s]],np.float32);b=cv2.GaussianBlur(cv2.warpAffine(_st,M,(W,H),flags=cv2.INTER_AREA if s<1 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT),(0,0),1.8);e=np.hypot((xx-cx)/(620*Q/1.875*1.05),(yy-cy-40*Q)/(330*Q/1.875*1.5));l=(.52+.58*np.exp(-e*e*.75)-.17*(1-yy/H))[...,None];g=b.mean(2,keepdims=True)*F((.74,1.02,1.16));m=.45*(1-np.exp(-e*e*.9))[...,None];return (b*(1-m)+g*m)*l,(cx,cy)
def ramp(f,a,b):q=min(1,max(0,(f-a)/(b-a)));return q*q*(3-2*q)
def shaft(x0,x1,w0,w1,soft=1.):
    """a beam from the top (x0) to the bottom (x1), w wide"""
    t=yy/H;c=(x0+(x1-x0)*t)*W;w=(w0+(w1-w0)*t)*W;return np.exp(-((xx-c)/w)**2*2)*(1-.45*t)*soft
# ---------- motes of light: small squares that rise slowly and glimmer
R=np.random.default_rng(12);MO=np.c_[R.random((70,2)),R.random(70)*.8+.2,R.random((70,3))]
def motes(d,t,k=1.):
    g=np.zeros((H//2,W//2),np.float32)
    for x,y,z,a,b,c in MO:
        px=(x+.018*np.sin(t*(.5+a)+b*6.3)+.012*t*(a-.5))%1;py=(y-t*(.020+.045*z))%1;l=(.35+.65*(.5+.5*np.sin(t*(1.6+2*c)+a*6.3)))*z;s=1.2+2.0*z*z;X,Y=px*W/2,py*H/2;x0,y0=int(X-s),int(Y-s);n=int(2*s+2)
        for j in range(max(0,y0),min(H//2,y0+n)):
            for i in range(max(0,x0),min(W//2,x0+n)):
                v=max(0,min(1,s-abs(i+.5-X)+.0))*max(0,min(1,s-abs(j+.5-Y)));g[j,i]=max(g[j,i],l*v)
    g=cv2.resize(g+cv2.GaussianBlur(g,(0,0),4)*1.6,(W,H),interpolation=cv2.INTER_LINEAR);return d+g[...,None]*F((190,238,255))*.75*k
def glow(d,lo,k,s):
    """what is brighter than lo shines over its edges"""
    b=np.clip(d-lo,0,None);return d+blur(b,s)*k+blur(b,s*3.2,8)*k*.7
def curve(d,lift,gain,gamma):x=np.clip(d/255,0,None);x=np.where(x>.82,.82+(1-np.exp(-(x-.82)/.18))*.18,x);return (F(lift)+(255-F(lift))*(x*gain)**gamma)
VIG=np.clip(1.06-.30*(((xx/W-.5)*1.05)**2+((yy/H-.5)*.95)**2)*2.2,0,1)[...,None].astype(np.float32)
def close(i,r,t):
    f=i/60*24;d,(cx,cy)=wall(f);L=IN+'/%s/%04d.png';back=blur(d,30)
    k=ramp(f,13,34);b=((shaft(1.02,.80,.035,.070)+.55*shaft(.93,.72,.012,.026)+.35*shaft(1.10,.93,.02,.05))*k)[...,None]*F((96,190,214))*.62;d=d+b*.7
    q=rd(L%('A',i));a=blur(np.roll(q[...,3].astype(np.float32)/255,(30,24),(0,1)),24)[...,None];d=d*(1-.38*a);n,a=over(d,L%('A',i));rim=np.clip(blur(1-a[...,0],11)[...,None],0,1)*a;d=n+rim*np.clip(back*1.5,0,235)*.55
    d=d+b*.35
    d=motes(d,t);d=glow(d,168,.40,14);return tone(curve(d*VIG,(5,13,25),1.13,.98),CLEAR,1.)
_door=None
# colours of the clip: what our brightness (first row) has to become, for red, green and blue; the hall in the clip lies in a pale blue haze
HAZE=[([0,13,30,52,130,181,255],[24,34,54,80,168,210,255]),([0,34,55,75,101,205,252],[46,68,88,106,124,220,254]),([0,60,95,125,155,186,245],[66,100,124,150,170,212,255])]
CLEAR=[([0,18,54,148,255],[5,20,56,156,255]),([0,36,92,179,255],[7,38,94,196,255]),([0,54,118,192,250],[5,56,124,204,255])]
def tone(d,T,k):
    L=np.arange(256,dtype=np.float32);t=[L*(1-k)+np.interp(L,*c).astype(np.float32)*k for c in T[::-1]];d=np.clip(d,0,255);return np.stack([np.interp(d[...,c],L,t[c]) for c in range(3)],-1).astype(np.float32)
def hall(i,r,t):
    f=i/60*24;d=rd(IN+'/B/%04d.png'%i)[...,:3].astype(np.float32);k=ramp(f,3,34);g=np.exp(-(((xx/W-.495)/.30)**2+((yy/H-.36)/.52)**2))
    d=d*(1-.26*k*np.exp(-((xx/W-.50)/.17)**4-((yy/H-.84)/.13)**4))[...,None]                       # the floor in front of the gate stays blue
    d=d*F((.90,1.0,.98));d=d*np.clip(d/255,.0,1)**.10;air=(.05+(.03+.09*k)*g)[...,None];d=d*(1-air)+(F((92,166,214))*(1-k*g[...,None])+F((188,240,255))*k*g[...,None])*air
    b=(shaft(.36,.10,.03,.10)+.8*shaft(.44,.34,.02,.07)+.8*shaft(.56,.66,.02,.07)+shaft(.63,.86,.03,.09))*k;d=d+b[...,None]*F((110,190,220))*.10
    d=motes(d,t,.9);d=glow(d,196,.30+.12*k,16);return tone(curve(d*VIG,(5,15,28),1.16,1.0),HAZE,.85)
BAR=[272,230,192,162,140,122,106,92,80,69,60,52,45,38,32,27,23,19,16,12,10,7,5,4,2,1,0]
def picture(n):
    s,i,r=DA.where(n);d=(close if s=='A' else hall)(i,r,n/60)
    e=np.interp(n/60*24,range(len(BAR)),BAR)*Q
    if e>0:a=np.clip(yy[:,:1]-e+1,0,1)*np.clip(H-e-yy[:,:1],0,1);d=d*a[...,None]
    rng=np.random.default_rng(n);return np.clip(d+(rng.random((H,W,1),dtype=np.float32)-.5)*1.6,0,255).round().astype(np.uint8)
def _set(p):global IN;IN=p
if __name__=='__main__':
    IN=sys.argv[1]
    import glob
    with Pool(4) as p:p.map(merge,sorted(q[:-6]+'.png' for q in glob.glob(IN+'/*/*_1.png')),1)
    if sys.argv[2]=='--still':
        with Pool(4,_set,(IN,)) as p:L=p.map(picture,[int(v) for v in sys.argv[4:]])
        c=2 if len(L)>1 else 1;L=[cv2.resize(a,(W//c,H//c),interpolation=cv2.INTER_AREA) for a in L];L+=[L[0]*0]*(-len(L)%c);cv2.imwrite(sys.argv[3],np.vstack([np.hstack(L[j:j+c]) for j in range(0,len(L),c)]),[cv2.IMWRITE_JPEG_QUALITY,93]);sys.exit()
    import shutil;ff=os.environ.get('FFMPEG') or shutil.which('ffmpeg')
    q=subprocess.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','60','-i','-','-i',sys.argv[3],'-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-c:a','copy','-movflags','+faststart',sys.argv[2]],stdin=subprocess.PIPE)
    with Pool(4,_set,(IN,)) as p:
        for a in p.imap(picture,range(DA.N),4):q.stdin.write(a.tobytes())
    q.stdin.close();sys.exit(q.wait())
