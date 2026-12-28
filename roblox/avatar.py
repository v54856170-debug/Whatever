"""Dresses the R6 rig like the avatar: yellow shirt with black tie, brown belt, taupe trousers, brown shoes, a suspicious face, plaid cap and black glasses.
Cap and glasses are Roblox's own public models (avatar/*.mesh, .png). Shirt, trousers and face are painted here by hand after the avatar's public picture.   python avatar.py   paints them into avatar/"""
import os,re,math,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));Q=256   # texture pixels per stud
hexc=lambda h:np.array([int(h[i:i+2],16)/255 for i in(1,3,5)]);SKIN=hexc('#594233');SHIRT=hexc('#d0c578');SHD=hexc('#5d5726');PANT=hexc('#8a7266');PSH=hexc('#33261f');BELT=hexc('#7d3d2b');SHOE=hexc('#70392a')
ss=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
class Cloth:
    """a strip going once round a block (right side, front, left side, back); u in studs from the back right edge, v in studs from the top"""
    def __init__(s,w,h):
        s.w,s.h=w,h;s.V,s.U=np.mgrid[0:int(h*Q),0:int(w*Q)].astype(np.float32);s.U=(s.U+.5)/Q;s.V=(s.V+.5)/Q;s.c=np.zeros((int(h*Q),int(w*Q),3),np.float32)
    def noise(s,fx,fy,seed):
        r=np.random.default_rng(seed);nx,ny=max(2,int(s.w*fx)),max(2,int(s.h*fy));g=r.random((ny+1,nx));g=np.concatenate([g,g[:,:1]],1);x=s.U/s.w*nx;y=s.V/s.h*ny;i=np.minimum(x.astype(int),nx-1);j=np.minimum(y.astype(int),ny-1);a,b=ss(x-i),ss(y-j);return (g[j,i]*(1-a)+g[j,i+1]*a)*(1-b)+(g[j+1,i]*(1-a)+g[j+1,i+1]*a)*b
    def fill(s,m,c):m=np.clip(m,0,1)[...,None];s.c=s.c*(1-m)+c*m
    def fold(s,x0,y0,x1,y1,w,k,col,clip=1.,bend=0.):
        """a soft crease: dark on one side, fading out towards both ends"""
        for o in(-s.w,0,s.w):
            dx,dy=x1-x0,y1-y0;L=dx*dx+dy*dy;t=np.clip(((s.U-x0-o)*dx+(s.V-y0)*dy)/L,0,1);n=((s.U-x0-o)*dy-(s.V-y0)*dx)/math.sqrt(L)+bend*np.sin(np.pi*t);d=np.hypot(((s.U-x0-o)*dx+(s.V-y0)*dy)/L-t,0)*math.sqrt(L);wd=w*(.25+.75*np.sin(np.pi*np.clip(t*.85+.12,0,1)));m=np.exp(-(np.where(n>0,n/wd,n/(wd*.38))**2)-(d/(w*.7))**2)*min(.9,k*1.35)*(1-.5*t);s.fill(m*clip,col)
            s.fill(np.exp(-((n+wd*.8)/(wd*.55))**2-(d/(w*.7))**2)*k*.22*np.sin(np.pi*t)*clip,np.minimum(1,s.base*1.13))
    def band(s,v0,v1,soft=.012):return ss((s.V-v0)/soft+.5)*ss((v1-s.V)/soft+.5)
    def edge(s,xs,w,k,col,clip=1.):
        for x in xs:
            for o in(-s.w,0,s.w):s.fill(np.exp(-((s.U-x-o)/w)**2)*k*clip,col)
    def poly(s,pts,soft=.007):
        m=np.ones_like(s.U);A=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(pts,pts[1:]+pts[:1]));sg=1 if A>0 else -1
        d=np.full_like(s.U,9.)
        for a,b in zip(pts,pts[1:]+pts[:1]):l=math.hypot(b[0]-a[0],b[1]-a[1]);d=np.minimum(d,sg*((b[0]-a[0])*(s.V-a[1])-(b[1]-a[1])*(s.U-a[0]))/l)
        return ss(d/soft+.5),d
def shirt_body():
    s=Cloth(6,2);s.base=SHIRT;s.fill(s.V*0+1,SHIRT);s.fill((s.noise(5,2,1)-.5)*.35,SHD);s.fill((s.V/2)**2*.12,SHD);s.edge([1,3,4,6],.11,.60,SHD,.55+.45*s.noise(1,4,3))
    F=1.   # the front starts here
    for x0,y0,x1,y1,w,k in((.12,.42,.46,1.02,.055,.62),(.20,.80,.52,1.62,.045,.42),(.60,.45,.80,1.30,.030,.30),(.10,1.0,.20,1.66,.08,.45),(1.88,.40,1.66,.92,.05,.55),(1.86,.62,1.52,1.45,.05,.40),(1.62,.5,1.44,1.15,.03,.28),(1.92,1.05,1.80,1.66,.07,.42),(.78,1.36,.90,1.68,.055,.50),(.42,1.40,.36,1.68,.05,.36),(1.40,1.34,1.26,1.68,.05,.48),(1.66,1.36,1.60,1.68,.045,.36)):s.fold(F+x0,y0,F+x1,y1,w,k,SHD)
    for x0,y0,x1,y1,w,k in((.15,.35,.60,1.10,.06,.5),(1.85,.35,1.40,1.10,.06,.5),(.70,.7,.86,1.5,.04,.34),(1.30,.7,1.14,1.5,.04,.34),(.95,.25,1.0,1.2,.035,.25),(.35,1.2,.30,1.66,.06,.42),(1.65,1.2,1.70,1.66,.06,.42)):s.fold(4+x0,y0,4+x1,y1,w,k,SHD)
    for f in(0,3):
        for x0,y0,x1,y1 in((.25,.3,.42,1.0),(.75,.35,.58,1.1),(.4,1.0,.34,1.62),(.66,1.05,.7,1.62)):s.fold(f+x0,y0,f+x1,y1,.06,.42,SHD)
    s.fill(np.exp(-((s.V-1.63)/.07)**2)*.5,SHD);s.fill(np.exp(-(s.V/.05)**2)*.28,SHD)
    # button line, neck, collar, tie
    c=F+1;s.fill(np.exp(-((s.U-c-.115)/.006)**2)*.45*s.band(.12,1.62),SHD);m,_=s.poly([(c-.15,-.02),(c+.15,-.02),(c+.03,.13),(c-.03,.13)]);s.fill(m,SKIN*.72)
    for g in(-1,1):
        P=[(c+g*.13,-.03),(c+g*.46,-.03),(c+g*.44,.06),(c+g*.29,.33),(c+g*.045,.10)];P=P if g>0 else P;m,d=s.poly(P);s.fill(np.exp(-(np.minimum(d+.02,0)/.05)**2)*(d<.0)*.6*(s.V<.5),SHD);s.fill(m,np.minimum(1,SHIRT*1.03));s.fill(m*np.exp(-((d-.03)/.006)**2)*.35,SHD);s.fill(m*np.exp(-(d/.010)**2)*.85,SHD*.7)
    T=hexc('#0b0a0b');m,d=s.poly([(c-.075,.045),(c+.075,.045),(c+.050,.17),(c-.050,.17)]);s.fill(m,T*1.5);m,d=s.poly([(c-.046,.165),(c+.046,.165),(c+.112,1.50),(c,1.63),(c-.112,1.50)]);s.fill(np.exp(-(np.minimum(d,0)/.045)**2)*(d<0)*.55*s.band(.1,1.7),SHD);s.fill(m,T);s.fill(m*np.exp(-((s.U-c+.02)/.03)**2)*.35,hexc('#2a282c'));s.fill(np.exp(-((s.V-.17)/.008)**2)*.8*m,T*.2)
    # waistband, belt, loops, top of the trousers
    s.fill(s.band(1.655,9),PANT);s.fill(np.exp(-((s.V-1.655)/.014)**2)*.8,PSH);s.fill(s.band(1.695,1.835),BELT);s.fill(s.band(1.695,1.835)*np.exp(-((s.V-1.735)/.028)**2)*.30,hexc('#b0644c'));s.fill(np.exp(-((s.V-1.695)/.013)**2)*.85+np.exp(-((s.V-1.838)/.016)**2)*.9,PSH*.6);s.fill(np.exp(-((s.V-1.90)/.05)**2)*.35,PSH)
    for x in(.5,1.5,2.5,3.5,4.4,5.,5.6):s.fill(ss((.036-abs(s.U-x))/.008+.5)*s.band(1.665,1.86),PANT*.95);s.fill(np.exp(-((abs(s.U-x)-.036)/.008)**2)*.8*s.band(1.665,1.86),PSH*.7)
    return s.c
def sleeve():
    s=Cloth(4,2);s.base=SHIRT;s.fill(s.V*0+1,SHIRT);s.fill((s.noise(5,2,5)-.5)*.32,SHD);s.edge([0,1,2,3],.13,.74,SHD,.45+.55*np.clip(1.15-abs(s.V-1.05),0,1))
    for f in range(4):
        for x0,y0,x1,y1,w,k in((.10,.82,.27,1.56,.07,.62),(.90,.82,.74,1.56,.07,.62),(.06,.20,.20,.72,.06,.40),(.94,.28,.70,.62,.05,.44),(.96,.42,.78,.95,.05,.42),(.45,.55,.40,1.3,.09,.14)):s.fold(f+x0,y0+.04*((f*7)%3-1),f+x1,y1,w,k,SHD)
    u=s.U%1;cl=1.60+.055*np.sin(2*np.pi*(s.U-.25))*0+.05*(1-abs(2*u-1));s.fill(np.exp(-((s.V-cl)/.016)**2)*.85,SHD*.8);s.fill(np.exp(-(np.maximum(s.V-cl,0)/.05)**2)*(s.V>cl)*.35,SHD);end=1.775+.03*(1-abs(2*u-1))+.012*np.sin(s.U*2*np.pi*9)*s.noise(20,2,8)
    s.fill(np.exp(-((s.V-end+.01)/.02)**2)*.6,SHD);s.fill(ss((s.V-end)/.012+.5),SKIN);s.fill(np.exp(-((s.V-end-.012)/.03)**2)*.55*(s.V>end),SKIN*.45);s.fill(np.exp(-(s.V/.05)**2)*.25,SHD);return s.c
def trousers():
    s=Cloth(4,2);s.base=PANT;s.fill(s.V*0+1,PANT);s.fill((s.noise(5,2,11)-.5)*.30,PSH);s.edge([0,1,2,3],.10,.80,PSH,.35+.65*np.clip(1.2-abs(s.V-1.15),0,1))
    for f in range(4):
        for x0,y0,x1,y1,w,k in((.05,.18,.26,.62,.07,.52),(.95,.18,.76,.62,.07,.52),(.08,.70,.27,1.25,.06,.60),(.92,.70,.75,1.25,.06,.60),(.5,.9,.55,1.6,.06,.16),(.97,.32,.62,.40,.035,.42),(.98,.24,.66,.18,.03,.36),(.98,.42,.70,.62,.035,.40)):s.fold(f+x0,y0,f+x1,y1,w,k,PSH)
    u=s.U%1;cl=1.74+.035*(1-abs(2*u-1));s.fill(np.exp(-((s.V-cl)/.012)**2)*.85,PSH);s.fill(np.exp(-((s.V-cl-.022)/.012)**2)*.35,np.minimum(1,PANT*1.2));e=cl+.075;s.fill(ss((s.V-e)/.012+.5),SHOE);s.fill(np.exp(-((s.V-e)/.018)**2)*.8,PSH*.6);s.fill(np.exp(-((s.V-e-.06)/.025)**2)*.35*(s.V>e),hexc('#a35c45'));s.fill(ss((s.V-1.955)/.02),SHOE*.45);return s.c
def flat(w,d,base,sh,seed,k=.5):
    s=Cloth(w,d);s.base=base;s.fill(s.V*0+1,base);r=np.random.default_rng(seed)
    for i in range(int(5*w)):x=r.random()*w;y=r.random()*d;s.fold(x,y,x+(r.random()-.3)*.7,y+(r.random()-.5)*.25,.045,k*r.random(),sh)
    return s.c
def face():
    """colour and mask 1024 x 1024 across the front of the head, -1..1 both ways"""
    n=1024;y,x=np.mgrid[0:n,0:n];x=(x+.5)/n*2-1;y=1-(y+.5)/n*2;d=np.full((n,n),9.)
    def line(p,w0,w1,wm=None):
        nonlocal d;wm=wm or max(w0,w1);K=60
        for i in range(K):
            t=i/K;a,b,c=[np.array(v) for v in p];A=(1-t)**2*a+2*t*(1-t)*b+t*t*c;t2=(i+1)/K;B=(1-t2)**2*a+2*t2*(1-t2)*b+t2*t2*c;v=B-A;q=np.clip(((x-A[0])*v[0]+(y-A[1])*v[1])/(v@v+1e-12),0,1);w=(1-t)*(1-t)*w0+2*t*(1-t)*wm+t*t*w1;d=np.minimum(d,np.hypot(x-A[0]-q*v[0],y-A[1]-q*v[1])-w)
    for g in(-1,1):
        d=np.minimum(d,np.maximum(abs(x-g*.265)-.058,abs(y-.195)-.078));line([(g*.150,.262),(g*.28,.292),(g*.46,.262)],.013,.004,.017);line([(g*.150,.098),(g*.29,.128),(g*.485,.062)],.012,.005,.017)
        for a in(.262,.098):line([(g*.152,a+.012),(g*.150,a),(g*.152,a-.022)],.010,.005,.010)
    line([(-.40,-.47),(0,-.355),(.40,-.47)],.004,.004,.052);d=np.minimum(d,np.maximum.reduce([(-.505-y)*-1-0*x if False else y+.500-0*x,-(y+.545),abs(x)*.75-(-.500-y)-.004]));return np.clip(.5-d*n/2/1.6,0,1)
def mesh(name):
    t=open(f'{HERE}/avatar/{name}.mesh',encoding='ascii').read().split('\n',2);v=np.array([[float(q) for q in g.split(',')] for g in re.findall(r'\[([^\]]*)\]',t[2])]).reshape(-1,3,3);return v[:,0]*.5,v[:,1],v[:,2,:2]
# where they sit on an R6 head (Roblox space, from the middle of the head): attachment points of the head and of the item, plus how the player turned the cap
def seat(name):
    from motion import R,V,mat
    I=np.eye(3)
    if name=='cap':return mat(I,V(0,.6,0))@mat(R('y',30)@R('x',1.8),V(0,.07,0))@np.linalg.inv(mat(I,V(.009,0,.0997))),1.
    return mat(I,V(0,0,-.6))@np.linalg.inv(mat(I,V(0,-.2,-.4003))),.5
def paint():
    import subprocess
    from concurrent.futures import ProcessPoolExecutor as E
    with E(4) as ex:
        a,b,c=[ex.submit(f) for f in(shirt_body,sleeve,trousers)];top=flat(1,1,SHIRT,SHD,4);T={'torso':a.result(),'arm':b.result(),'leg':c.result(),'torso_top':flat(2,1,SHIRT,SHD,3),'arm_top':top,'torso_bottom':flat(2,1,PANT,PSH,6,.3),'leg_top':flat(1,1,PANT,PSH,7,.3),'arm_bottom':flat(1,1,SKIN,SKIN*.6,8,.2),'leg_bottom':flat(1,1,SHOE*.45,SHOE*.2,9,.2)}
    f=face()[...,None];T['face']=(1-f)*SKIN+f*np.array([.012,.011,.013])
    for n,a in T.items():
        q=(np.clip(a,0,1)*255+.5).astype(np.uint8);h,w=q.shape[:2];subprocess.run(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-i','-',f'{HERE}/avatar/{n}.png'],input=q.tobytes(),check=True)
if __name__=='__main__':paint()
